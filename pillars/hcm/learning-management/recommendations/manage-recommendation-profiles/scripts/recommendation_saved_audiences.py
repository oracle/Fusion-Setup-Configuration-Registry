"""Qualify captured saved-worker-list extraction locally, without making calls.

The selected Core workflow must capture the definition and each HTTP exchange.
Neither a supplied transcript nor this result authenticates a caller or releases
the route. Keep transcripts, cursor values and member identities private.
"""
import copy
from datetime import timedelta
from urllib.parse import quote

import recommendation_contract as C
import recommendation_intake as I
import recommendation_references as R
import recommendation_selection_access as Access
from recommendation_withdrawal_guard import origin

PATH = '/hcmRestApi/redwood/11.13.18.05/workerListSearches'
METHOD = 'Worker assignment filtered list'
MAX_PAGES = 100
MAX_ROWS = 10000


def capture(audience, definition_snapshot, scope, target_origin, reader, *, clock=None, utcnow=None):
    """Consume the owning extraction adapter after workflow-selected checks.

    Resolve the full scoped definition before the search POST. The returned
    evidence is directly consumable by qualify/mapping, but still cannot pass
    REC-DEPENDENCIES until security parity and independent workers are qualified.
    This is a candidate local integration, not an enabled live execution route.
    """
    import importlib.util
    from pathlib import Path
    from datetime import datetime, timezone
    import time
    now = utcnow or (lambda: datetime.now(timezone.utc).isoformat())
    C.require(isinstance(audience, dict) and set(audience) in ({'method', 'reference'}, {'method', 'reference', 'audienceAssurance'})
              and audience['method'] == METHOD and assurance(audience) == 'strict', 'Expected an exact saved-worker-list input')
    origin(target_origin)
    definition = R.resolve({'name': audience['reference']}, normalize_definitions(definition_snapshot),
                           scope, now=now(), required_attributes={
                               'active': 'Y', 'subscriber': 'LEARNING',
                               'objectName': 'WORKER_ASSIGNMENT_EXTRACT'})
    C.require(reader.environment == scope['environment'] and reader.origin == target_origin.rstrip('/'),
              'Extraction reader differs from the selected target')
    path = Path(__file__).resolve().parents[3] / 'learning-audience/scripts/saved_list_extraction.py'
    spec = importlib.util.spec_from_file_location('recommendation_saved_list_owner', path)
    owner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(owner)
    events = owner.collect(reader.exchange, definition['id'], clock=clock or time.monotonic,
                           utcnow=now, max_pages=MAX_PAGES, max_rows=MAX_ROWS)
    captured = {'scope': copy.deepcopy(scope), 'origin': target_origin,
                'definitionSnapshot': copy.deepcopy(definition_snapshot), 'events': events,
                'checkedAt': now(), 'sourceReference': 'learning-audience.saved_list_extraction.candidate'}
    qualify(audience, captured, now=captured['checkedAt'])
    return captured


def wire_id(value, label):
    """Accept JSON integer IDs without accepting floats, booleans or coercion."""
    if type(value) is int:
        value = str(value)
    return C.identifier(value, label)


def normalize_definitions(snapshot):
    """Project actual hcmLists response fields into the existing snapshot shape."""
    C.require(isinstance(snapshot, dict) and isinstance(snapshot.get('pages'), list),
              'Expected captured definition pages')
    result = copy.deepcopy(snapshot)
    for page in result['pages']:
        C.require(isinstance(page, dict) and isinstance(page.get('items'), list), 'Malformed definition page')
        rows = []
        for item in page['items']:
            C.require(isinstance(item, dict), 'Malformed definition item')
            rows.append({'id': wire_id(item.get('ListId'), 'ListId'), 'name': item.get('Name'),
                         'active': item.get('Active'), 'subscriber': item.get('Subscriber'),
                         'objectName': item.get('ObjectName')})
        page['items'] = rows
    return result


def qualify(audience, evidence, *, now):
    """Verify a complete supplied transcript and return the original list criterion.

    Person/assignment membership is review evidence; it never replaces the dynamic
    list with fixed person criteria. A subsequent processing run may evaluate a
    different membership. Empty initial responses remain unqualified because the
    source does not distinguish all empty/security/error cases reliably.
    """
    C.require(isinstance(audience, dict) and set(audience) in ({'method', 'reference'}, {'method', 'reference', 'audienceAssurance'})
              and audience['method'] == METHOD and assurance(audience) == 'strict', 'Expected an exact saved-worker-list input')
    C.text(audience['reference'], 'saved list name')
    C.require(isinstance(evidence, dict) and set(evidence) == {
        'scope', 'origin', 'definitionSnapshot', 'events', 'checkedAt', 'sourceReference'},
        'Complete scoped definition and extraction evidence required')
    origin(evidence['origin'])
    C.text(evidence['sourceReference'], 'extraction source reference')
    scope = evidence['scope']
    snapshot = normalize_definitions(evidence['definitionSnapshot'])
    definition = R.resolve({'name': audience['reference']}, snapshot, scope, now=now,
                           required_attributes={'active': 'Y', 'subscriber': 'LEARNING',
                                                'objectName': 'WORKER_ASSIGNMENT_EXTRACT'})
    identity = definition['id']
    events = evidence['events']
    C.require(isinstance(events, list) and 2 <= len(events) <= MAX_PAGES,
              'Complete bounded extraction with a terminal exchange required')
    expected = {'method': 'POST', 'path': PATH, 'body': {'listId': int(identity)}}
    previous = None
    members, assignments, rows = {}, {}, 0
    for index, event in enumerate(events):
        C.require(isinstance(event, dict) and set(event) == {'request', 'httpStatus', 'body', 'observedAt'},
                  'Malformed extraction exchange')
        C.require(event['request'] == expected, 'Extraction request or cursor chain differs from the selected list')
        if index == 0:
            C.require(type(event['request']['body']['listId']) is int,
                      'Extraction listId must be a lossless JSON integer')
        observed = C.date(event['observedAt'], 'exchange time')
        age = (C.date(now, 'now') - observed).total_seconds()
        C.require(0 <= age <= 300, 'Stale or future-dated extraction evidence')
        if previous is not None:
            C.require(0 <= (observed - previous).total_seconds() < 60,
                      'Expired or unordered extraction cursor; do not restart automatically')
        else:
            C.require(observed >= C.date(snapshot['observedAt'], 'definition time'),
                      'Extraction predates the selected list definition')
        previous = observed
        code, body = event['httpStatus'], event['body']
        C.require(type(code) is int, 'Expected numeric HTTP status')
        if index == len(events) - 1:
            C.require(index > 0 and code == 204 and body in (None, ''),
                      'Extraction is incomplete; expiry, denial, error or a data page is not completion')
            break
        C.require(code == 200 and isinstance(body, dict) and isinstance(body.get('items'), list),
                  'Extraction failed or returned an ambiguous empty response')
        cursor = body.get('extractionId')
        C.require(isinstance(cursor, str) and 0 < len(cursor) <= 16384
                  and not any(ord(c) < 33 or ord(c) == 127 for c in cursor), 'Missing or unsafe extraction cursor')
        # Cursor is opaque, may rotate and may contain base64 characters; encode
        # exactly once as a path segment. Never persist it in proposal output.
        expected = {'method': 'GET', 'path': PATH + '/' + quote(cursor, safe='')}
        for item in body['items']:
            C.require(isinstance(item, dict), 'Malformed extracted worker')
            person = wire_id(item.get('PersonId'), 'PersonId')
            assignment = wire_id(item.get('AssignmentId'), 'AssignmentId')
            C.require(assignment not in assignments, 'Duplicate or conflicting assignment across extraction pages')
            assignments[assignment] = person
            members.setdefault(person, []).append(assignment)
            rows += 1
            C.require(rows <= MAX_ROWS, 'Extraction exceeds the bounded audience size')
    C.require(rows > 0, 'Empty extraction does not establish an eligible scoped audience')
    # totalResults is an optional assignment aggregate, not a person count or a
    # trustworthy terminal signal. Completion comes from the exact cursor chain.
    return {'input': copy.deepcopy(audience), 'id': identity, 'sourceType': 'ORA_FILTERED_LIST',
            'membership': {'scope': copy.deepcopy(scope), 'origin': evidence['origin'],
                           'observedAt': events[-1]['observedAt'],
                           'definitionObservedAt': snapshot['observedAt'],
                           'firstExtractionObservedAt': events[0]['observedAt'],
                           'validUntil': (min(C.date(snapshot['observedAt'], 'definition time'),
                                              C.date(events[0]['observedAt'], 'extraction time'))
                                          + timedelta(seconds=300)).isoformat(),
                           'workerVerificationStatus': 'unverified',
                           'definitionFingerprint': I.digest(evidence['definitionSnapshot']),
                           'extractionFingerprint': I.digest(events),
                           'sourceReference': evidence['sourceReference'],
                           'members': [{'id': key, 'assignmentIds': sorted(value)}
                                       for key, value in sorted(members.items())],
                           'distinctCount': len(members), 'assignmentCount': rows,
                           'semantics': 'evaluated_saved_list', 'liveReady': False}}


def check_proposal_membership(membership, target, unit_fingerprint, *, now):
    """Recheck supplied evidence scope/freshness at actual proposal build time."""
    C.require(isinstance(membership, dict), 'Missing saved-audience membership evidence')
    scope = membership.get('scope')
    C.require(scope == {'environment': target['environment'], 'principal': target['principal'],
                       'inputFingerprint': unit_fingerprint}, 'Saved-audience target or input scope changed')
    C.require(origin(membership.get('origin')) == origin(target['origin']), 'Saved-audience origin changed')
    if 'validUntil' in membership:
        C.require(C.date(now, 'now') < C.date(membership['validUntil'], 'validUntil'),
                  'Saved-audience evidence expired; refresh the original population')
    for field in ('observedAt', 'definitionObservedAt'):
        age = (C.date(now, 'now') - C.date(membership.get(field), field)).total_seconds()
        C.require(0 <= age <= 300, 'Saved-audience definition or membership is stale or future dated')


SELECTION_PRIVILEGE = 'WLF_RECOMMEND_BY_FILTERED_LIST_PRIV'
SELECTION_ACTION = '/vbcs/hcm/learning-resources/flows/main/page/recommendation-profile-details/actions/recommend-by-filtered-list'


def assurance(audience):
    """Absent metadata keeps legacy strict behavior; it never weakens old artifacts."""
    C.require(isinstance(audience, dict), 'Expected saved-list input')
    value = audience.get('audienceAssurance', 'strict')
    C.require(isinstance(value, str) and value in ('native', 'strict'), 'Unknown saved-list assurance')
    return value


def qualify_native(audience, evidence, *, now):
    """Check supplied definition/access observations locally, not authenticate them.

    No extractor or HTTP client is invoked. Live provider qualification remains a
    separate non-bypassable dependency, including for syntactically valid evidence.
    """
    C.require(isinstance(audience, dict) and set(audience) == {'method', 'reference', 'audienceAssurance'}
              and audience['method'] == METHOD and assurance(audience) == 'native',
              'Explicit native saved-list input required')
    C.require(isinstance(evidence, dict) and set(evidence) == {
        'scope', 'origin', 'definitionSnapshot', 'selectedItemSnapshot', 'accessObservation',
        'checkedAt', 'sourceReference'}, 'Exact native selection evidence required; no extraction fallback')
    origin(evidence['origin']); C.text(evidence['sourceReference'], 'selection provenance')
    scope = evidence['scope']
    predicates = {'active': 'Y', 'subscriber': 'LEARNING', 'objectName': 'WORKER_ASSIGNMENT_EXTRACT'}
    definition = R.resolve({'name': audience['reference']}, normalize_definitions(evidence['definitionSnapshot']),
                           scope, now=now, required_attributes=predicates)
    selected = R.resolve({'id': definition['id'], 'name': audience['reference']},
                         normalize_definitions(evidence['selectedItemSnapshot']), scope, now=now,
                         required_attributes=predicates)
    item_rows = R.records(normalize_definitions(evidence['selectedItemSnapshot']), scope, now=now)
    C.require(len(item_rows) == 1, 'Selected-item reread must contain exactly one list')
    access = evidence['accessObservation']
    access_fields = {'scope', 'origin', 'listId', 'privilege', 'action', 'decision', 'observedAt', 'sourceReference'}
    C.require(isinstance(access, dict) and set(access) in (access_fields, access_fields | {'assessment'}),
              'Complete Recommendations selection-access observation required')
    C.require(access['scope'] == scope and origin(access['origin']) == origin(evidence['origin'])
              and access['listId'] == definition['id'], 'Selection access belongs to another scope/list')
    C.require(access['privilege'] == SELECTION_PRIVILEGE and access['action'] == SELECTION_ACTION,
              'Recommendations-specific selection access required')
    if 'assessment' in access:
        Access.validate(access, scope=scope, target_origin=evidence['origin'], list_id=definition['id'], now=now)
    else:
        # Old local drafts remain readable, but cannot pass the workflow access rule.
        C.require(access['decision'] == 'allowed', 'Selection access denied or unknown')
    C.text(access['sourceReference'], 'access observation provenance')
    times = [evidence['definitionSnapshot']['observedAt'], evidence['selectedItemSnapshot']['observedAt'],
             access['observedAt'], evidence['checkedAt']]
    dates = [C.date(t, 'selection observation') for t in times]
    C.require(dates[0] <= dates[1] <= dates[3] and dates[2] <= dates[3], 'Unordered selection observations')
    C.require(all(0 <= (C.date(now, 'now') - t).total_seconds() < 300 for t in dates),
              'Native selection evidence expired or future dated')
    return {'input': copy.deepcopy(audience), 'id': selected['id'], 'sourceType': 'ORA_FILTERED_LIST',
            'selection': {'schemaVersion': 1, 'audienceAssurance': 'native',
                          'evidence': copy.deepcopy(evidence), 'fingerprint': I.digest(evidence),
                          'validUntil': (min(dates) + timedelta(seconds=300)).isoformat(),
                          'distinctCount': None, 'overlap': None,
                          'status': 'supplied_not_live_verified', 'liveReady': False}}


def check_native_selection(selection, audience, criterion, target, unit_fingerprint, *, now):
    C.require(isinstance(selection, dict) and isinstance(selection.get('evidence'), dict),
              'Missing native selection provenance')
    evidence = selection['evidence']
    C.require(evidence.get('scope') == {'environment': target['environment'], 'principal': target['principal'],
                                      'inputFingerprint': unit_fingerprint}
              and origin(evidence.get('origin')) == origin(target['origin']), 'Native selection target/input changed')
    qualified = qualify_native(audience, evidence, now=now)
    C.require(selection == qualified['selection'], 'Native selection evidence or unknown counts changed')
    C.require(criterion == {'sourceType': qualified['sourceType'], 'sourceId': qualified['id']},
              'Native selection criterion changed')


def policy(request, audience_origins):
    """Derive local assurance metadata from every exact criterion's provenance."""
    saved = [(i, c) for i, c in enumerate(request.get('profileCriteria', []))
             if c.get('sourceType') == 'ORA_FILTERED_LIST']
    origins = [a for a in audience_origins if a.get('input', {}).get('method') == METHOD]
    C.require(len(origins) == len(saved), 'Saved-list provenance coverage changed')
    rows = []
    for index, criterion in saved:
        matches = [a for a in origins if a.get('criterion') == criterion]
        C.require(len(matches) == 1, 'Missing or duplicate saved-list provenance')
        a = matches[0]; mode = assurance(a['input'])
        C.require(('selection' in a and 'membership' not in a) if mode == 'native'
                  else ('membership' in a and 'selection' not in a), 'Saved-list assurance/provenance mismatch')
        rows.append({'criterionIndex': index, 'listId': criterion['sourceId'], 'mode': mode})
    return {'schemaVersion': 1, 'criteria': rows}



def capture_native(audience, scope, target_origin, *, collection_path, identity, core_get,
                   utcnow, audit=None, clock=None):
    """REC-LOOKUPS adapter using only the selected, target-bound Core GET callback.

    The host supplies its verified subject and current Run Book/target/session;
    no session is created here. Shared Audience collection paging is reused.
    """
    import importlib.util
    from pathlib import Path
    import time
    C.require(isinstance(audience, dict) and set(audience) == {'method','reference','audienceAssurance'}
              and audience['method'] == METHOD and assurance(audience) == 'native', 'Explicit native input required')
    C.require(identity == {'userName': scope.get('principal'), 'source': 'verified_oauth_subject'},
              'Verified current-session subject required before reads')
    Access.context(scope, target_origin, '1')  # Validate target/scope before any callback.
    C.require(callable(core_get) and callable(utcnow), 'Selected Core reader and clock required')
    spec = importlib.util.spec_from_file_location('recommendation_native_list_lookup',
        Path(__file__).resolve().parents[3] / 'learning-audience/scripts/filtered_list_lookup.py')
    lookup = importlib.util.module_from_spec(spec); spec.loader.exec_module(lookup)
    path = lookup.collection_path(collection_path)
    host = target_origin.rstrip('/')
    describe = core_get(host + path + '/describe', {}, timeout=15)
    resource = describe.get('Resources', {}).get('hcmLists', {}) if isinstance(describe, dict) else {}
    required = {'ListId','Name','Active','Subscriber','ObjectName'}
    C.require(required <= {a.get('name') for a in resource.get('attributes', [])}
              and any(a.get('method') == 'GET' for a in resource.get('collection', {}).get('actions', []))
              and any(a.get('method') == 'GET' for a in resource.get('item', {}).get('actions', []))
              and any(f.get('name') == 'findByWord' for f in resource.get('collection', {}).get('finders', [])),
              'Current hcmLists metadata does not support the declared selection route')
    stamp = utcnow()
    rows = lookup.collect(lambda query, timeout: core_get(host + path, query, timeout=timeout),
                          'ORA_HCM_LIST', clock=clock or time.monotonic)
    def snapshot(items, observed):
        # collect has already verified all pages; this is a normalized complete snapshot.
        return dict(scope, observedAt=observed, sourceReference='learning-audience.filtered_list_lookup.collect',
                    pages=[{'offset':0, 'count':len(items), 'hasMore':False, 'items':copy.deepcopy(items)}])
    definitions = snapshot(rows, stamp)
    definition = R.resolve({'name': audience['reference']}, normalize_definitions(definitions), scope, now=utcnow(),
                           required_attributes={'active':'Y','subscriber':'LEARNING','objectName':'WORKER_ASSIGNMENT_EXTRACT'})
    access = Access.observe(scope=scope, target_origin=host, list_id=definition['id'], identity=identity,
                            core_get=core_get, observed_at=utcnow(), audit=audit)
    selected = core_get(host + path + '/' + definition['id'], {'fields':lookup.FIELDS}, timeout=15)
    candidate = next(row for row in rows if wire_id(row.get('ListId'), 'ListId') == definition['id'])
    C.require(isinstance(selected, dict) and all(selected.get(k) == candidate.get(k)
              for k in lookup.FIELDS.split(',') if k in candidate), 'Saved-list definition changed during reread')
    evidence = {'scope':copy.deepcopy(scope), 'origin':host, 'definitionSnapshot':definitions,
                'selectedItemSnapshot':snapshot([selected], utcnow()), 'accessObservation':access,
                'checkedAt':utcnow(), 'sourceReference':'recommendation_saved_audiences.capture_native'}
    qualify_native(audience, evidence, now=evidence['checkedAt'])
    return evidence


def access_rule(request, audience_origins, target, unit_fingerprint, *, now):
    """Saved-list subcheck for REC-LOOKUPS, not a pass for unrelated lookups.

    Host-obtained observations stay private; only warnings/expiry enter Core rule
    results. Revalidate immediately before capture, using the real current time.
    """
    try:
        selected_policy = policy(request, audience_origins)
        native = [a for a in audience_origins if a.get('input', {}).get('method') == METHOD
                  and assurance(a['input']) == 'native']
        if not any(r['mode'] == 'native' for r in selected_policy['criteria']):
            return {'source':'ora_reference_lookups.md','status':'not_applicable','issues':[],'changes':[]}
        warnings, deadlines = [], []
        for a in native:
            selection = a['selection']; evidence = selection['evidence']
            check_native_selection(selection, a['input'], a['criterion'], target, unit_fingerprint, now=now)
            summary = Access.validate(evidence['accessObservation'], scope=evidence['scope'],
                                      target_origin=target['origin'], list_id=a['criterion']['sourceId'], now=now)
            warnings.extend({'severity':'warning','message':w['message']} for w in summary['warnings'])
            deadlines.extend((C.date(summary['validUntil'], 'access expiry'), C.date(selection['validUntil'], 'selection expiry')))
        return {'source':'ora_reference_lookups.md','status':'passed','issues':warnings,'changes':[],
                'validUntil':min(deadlines).isoformat()}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {'source':'ora_reference_lookups.md','status':'blocked','issues':[{'severity':'error',
                'message':str(exc) if isinstance(exc, C.ContractError) else 'Malformed saved-list access observation'}], 'changes':[]}
