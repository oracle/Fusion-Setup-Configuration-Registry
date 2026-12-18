#!/usr/bin/env python3
"""Local profile-maintenance planning and evidence verification; no submission."""
import argparse
import copy
import hashlib
import json
import sys
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import recommendation_contract as C

FIELDS = {'name': 'recommendationProfileTitle',
          'description': 'recommendationDescription', 'comments': 'recommendationComments',
          'recommendAs': 'recommendAs', 'startDate': 'startDate', 'stopDate': 'stopDate',
          'processingRule': 'processingRule'}
LIMITS = {'name': 250, 'description': 4000, 'comments': 4000}
CLEARABLE = {'description', 'comments', 'stopDate'}
ATTRIBUTION = {'ORA_RECOM_SELF', 'ORA_RECOM_LEGAL', 'ORA_WLF_SECURITY', 'ORA_RECOM_CEO_OFFICE'}
RULES = {'One time': 'ORA_WLF_RECOM_PRULE_ONE_TIME', 'Recurring': 'ORA_WLF_RECOM_PRULE_RECURRING'}
COLLECTIONS = {'audience': 'profileCriteria', 'resources': 'resourceConfig',
               'recommenders': 'recommenderConfig'}
CHILD_FIELDS = {'profileCriteria': {'sourceType', 'sourceId', 'reportName'},
                'resourceConfig': {'objectCategory', 'objectId'},
                'recommenderConfig': {'recommendationCategory'}}
PRESERVED_CHILDREN = (*C.CHILDREN, 'recommendationObjects')
CHILD_KEYS = {'profileCriteria': 'criteriaId', 'resourceConfig': 'relationId',
              'recommenderConfig': 'recommenderConfigId'}
SCOPE = {'environment', 'host', 'principal', 'runbook', 'task'}
# Transient authorization input is not a persisted profile setting.
CONFIG = (C.CREATE_FIELDS - {'dataSecurityPrivilege'}) | {
    'recommendationProfileId', 'recommendationStatus', 'statusChangeComments',
    'reasonCode', 'sourceId', 'sourceType', 'additionalProcessingParams'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
                                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def snapshot(profile):
    C.require(isinstance(profile, dict), 'Complete profile baseline required')
    C.profile_identity(profile)
    C.text(profile.get('recommendationProfileNumber'), 'profile number')
    C.text(profile.get('recommendationProfileTitle'), 'profile name')
    missing = CONFIG - set(profile)
    C.require(not missing, 'Missing baseline fields: ' + ', '.join(sorted(missing)))
    result = {key: copy.deepcopy(profile[key]) for key in sorted(CONFIG)}
    for child in PRESERVED_CHILDREN:
        # Reuse the existing completeness checks; no partial child preservation.
        rows = C.child_items(profile, child)
        if child == 'profileCriteria':
            # Criteria removal must never silently discard a person-list attachment.
            for row in rows:
                C.child_items(row, 'personListAttachment')
        result[child] = sorted(
            [{k: copy.deepcopy(v) for k, v in row.items()
              if k not in ('links', '@context')} for row in rows],
            key=lambda row: json.dumps(row, sort_keys=True, allow_nan=False))
    return result


def business_row(child, row):
    C.require(isinstance(row, dict), 'Child row must be an object')
    # Nullable readback fields are not business identity components. Preserve
    # them in the full snapshot, not in the creation-shaped comparison.
    return {k: row[k] for k in CHILD_FIELDS[child] if k in row and row[k] is not None}


def collection_change(child, before, change):
    C.require(isinstance(change, dict) and change.get('mode') in ('add', 'remove', 'replace')
              and set(change) == {'mode', 'rows'} and isinstance(change['rows'], list),
              'Child change requires explicit add/remove/replace and rows')
    wanted = change['rows']
    C.require(all(isinstance(row, dict) and set(row) <= CHILD_FIELDS[child] and row
                  for row in wanted), 'Use resolved business child fields only')
    for row in wanted:
        for key, value in row.items():
            C.text(value, key)  # New intent cannot use null/blank as omission.
    keys = [digest(row) for row in wanted]
    C.require(len(keys) == len(set(keys)), 'Duplicate requested child rows')
    oldkeys = [digest(business_row(child, row)) for row in before]
    C.require(len(oldkeys) == len(set(oldkeys)), 'Ambiguous duplicate baseline children')
    mode = change['mode']
    if mode == 'remove':
        C.require(bool(wanted) and set(keys) <= set(oldkeys), 'Removal target missing or empty')
        after = [copy.deepcopy(row) for key, row in zip(oldkeys, before) if key not in keys]
    elif mode == 'add':
        C.require(bool(wanted) and not set(keys) & set(oldkeys), 'Addition duplicates an existing row')
        after = copy.deepcopy(before + wanted)
    else:
        existing = dict(zip(oldkeys, before))
        after = [copy.deepcopy(existing.get(key, row)) for key, row in zip(keys, wanted)]
    if child == 'profileCriteria':
        retained = {digest(business_row(child, row)) for row in after}
        for key, row in zip(oldkeys, before):
            if key not in retained:
                C.require(not C.child_items(row, 'personListAttachment'),
                          'Cannot remove criteria with attachments through maintenance')
    return sorted(after, key=lambda row: json.dumps(row, sort_keys=True))


def validate_effective(before, changes):
    """Reuse creation compatibility rules for changed structural configuration only."""
    effective = {**before, **changes}
    root = {k: v for k, v in effective.items() if k in C.CREATE_FIELDS and v is not None}
    if effective['recommendationProfileType'] != C.RESOURCE:
        # Existing non-resource profiles return matching defaults that cannot
        # be supplied on create. Keep them in the preservation baseline, but
        # omit unchanged fields from this temporary creation-shaped projection.
        # Requested matching edits remain present and fail applicability checks.
        for field in C.MATCHING_FIELDS.values():
            if field not in changes:
                root.pop(field, None)
    else:
        # Existing skill-gap profiles return N defaults for role-only controls.
        # Preserve them in the baseline/readback, but do not treat an unchanged N
        # as new matching intent in this creation-shaped validation projection.
        # Explicit edits and saved Y remain subject to applicability validation.
        codes = {row.get('recommendationCategory') for row in effective['recommenderConfig']}
        role_codes = {C.M.V.RESOURCE_CODES[name] for name in C.M.ROLE_GAPS}
        other_gap_codes = {C.M.V.RESOURCE_CODES[name] for name in C.M.SKILL_GAPS - C.M.ROLE_GAPS}
        if codes & other_gap_codes and not codes & role_codes:
            for switch in C.M.ROLE_SWITCHES:
                field = C.MATCHING_FIELDS[switch]
                if field not in changes and root.get(field) == 'N':
                    root.pop(field)
    # Authorization is separately qualified; this value selects the existing admin contract.
    root['dataSecurityPrivilege'] = 'ORA_ADMIN'
    unit = {'operation': 'create', 'importKey': 'LOCAL_MAINTENANCE', 'profile': root}
    for child in C.CHILDREN:
        unit[child] = [business_row(child, row) for row in effective[child]]
    # Retained Analysis criteria may carry a server-resolved ID. Normalize
    # only the validation projection, including when adding another audience.
    # New requested Analysis rows still must satisfy the creation contract.
    for row, original in zip(unit['profileCriteria'], effective['profileCriteria']):
        if row.get('sourceType') == 'ORA_ANALYSIS' and original in before['profileCriteria']:
            row.pop('sourceId', None)
    if 'resourceConfig' not in changes and effective['recommendationProfileType'] in (C.RESOURCE, C.OBJECTIVE):
        # Automatic-resource reads include a null item identity. Creation omits
        # that key; retain it in the baseline and normalize only this projection.
        for row in unit['resourceConfig']:
            if row.get('objectId') is None:
                row.pop('objectId', None)
    C.prepare(unit)


def map_changes(before, changes, context):
    C.require(isinstance(changes, dict) and bool(changes)
              and set(changes) <= set(FIELDS) | set(COLLECTIONS) | {'matching'},
              'Unsupported or empty maintenance changes')
    mapped = {}
    if {'startDate', 'stopDate'} & set(changes):
        C.require(isinstance(context, dict) and set(context) == {'operationDate', 'timeZone'},
                  'Date edits require operationDate and timeZone')
        try:
            today = date.fromisoformat(context['operationDate'])
            zone = ZoneInfo(context['timeZone'])
        except (ValueError, TypeError, KeyError) as exc:
            raise C.ContractError('Invalid operation date or business time zone') from exc
        C.require(today.isoformat() == context['operationDate'], 'Operation date must be YYYY-MM-DD')
    for key, value in changes.items():
        if key in COLLECTIONS:
            field = COLLECTIONS[key]
            mapped[field] = collection_change(field, before[field], value)
        elif key == 'matching':
            C.require(isinstance(value, dict) and value and set(value) <= set(C.MATCHING_FIELDS),
                      'Unknown or empty matching switches')
            for switch, setting in value.items():
                C.require(setting in ('Yes', 'No') and isinstance(setting, str), 'Use exact Yes/No switches')
                mapped[C.MATCHING_FIELDS[switch]] = 'Y' if setting == 'Yes' else 'N'
        elif isinstance(value, dict):
            C.require(key in CLEARABLE and value == {'clear': True} and type(value['clear']) is bool,
                      'Explicit clearing is limited to description, comments and stopDate')
            mapped[FIELDS[key]] = None
        else:
            C.text(value, key)
            if key in LIMITS:
                C.require(len(value) <= LIMITS[key], key + ' exceeds qualified length')
            if key == 'recommendAs':
                C.require(value in ATTRIBUTION, 'Use a supported resolved Recommend As code')
            if key == 'processingRule':
                C.require(value in RULES, 'Unsupported processing rule')
                value = RULES[value]
            if key in ('startDate', 'stopDate'):
                try:
                    parsed = date.fromisoformat(value)
                except ValueError as exc:
                    raise C.ContractError('Dates must be valid YYYY-MM-DD values') from exc
                C.require(parsed.isoformat() == value, 'Dates must be YYYY-MM-DD')
                C.require(key != 'startDate' or parsed >= today, 'Backdated start is not allowed')
                value = datetime.combine(parsed, time(), zone).isoformat()
            mapped[FIELDS[key]] = value
    effective = {**before, **mapped}
    if {'startDate', 'stopDate', 'processingRule'} & set(mapped):
        start = C.date(effective['startDate'], 'startDate')
        if effective['stopDate'] is not None:
            C.require(C.date(effective['stopDate'], 'stopDate') >= start, 'Stop date precedes start')
    if set(mapped) & (set(C.CHILDREN) | set(C.MATCHING_FIELDS.values())):
        validate_effective(before, mapped)
    return {k: v for k, v in mapped.items() if v != before[k]}


def assess(request):
    C.require(isinstance(request, dict) and {'scope', 'baseline', 'changes'} <= set(request)
              and set(request) <= {'scope', 'baseline', 'changes', 'context'},
              'Expected scope, baseline and changes only')
    scope = request['scope']
    C.require(isinstance(scope, dict) and set(scope) == SCOPE, 'Exact target scope required')
    for key in SCOPE:
        C.text(scope[key], key)
    C.require(scope['task'] == 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'Wrong task')
    before = snapshot(request['baseline'])
    mapped = map_changes(before, request['changes'], request.get('context'))
    body = {'scope': copy.deepcopy(scope), 'baseline': before,
            'changes': mapped, 'businessChanges': copy.deepcopy(request['changes']),
            'context': copy.deepcopy(request.get('context'))}
    return {'status': 'local_proposal' if mapped else 'no_change',
            'executionEnabled': False, 'body': body, 'fingerprint': digest(body),
            'diff': [{'field': k, 'before': before[k], 'after': v}
                     for k, v in sorted(mapped.items())],
            'remainingGate': 'Qualified Data Loader maintenance route and write-time concurrency contract'}


def validate(proposal):
    C.require(isinstance(proposal, dict) and proposal.get('executionEnabled') is False,
              'Local proposal cannot grant execution')
    body = proposal.get('body')
    C.require(isinstance(body, dict) and set(body) == {
        'scope', 'baseline', 'changes', 'businessChanges', 'context'},
              'Invalid proposal body')
    C.require(proposal.get('fingerprint') == digest(body), 'Proposal changed; reassess')
    C.require(isinstance(body['changes'], dict) and set(body['changes']) <=
              set(FIELDS.values()) | set(C.MATCHING_FIELDS.values()) | set(C.CHILDREN),
              'Unsupported maintenance fields')
    C.require(body['changes'] == map_changes(body['baseline'], body['businessChanges'], body['context']),
              'Mapped changes differ from original business intent')
    return body


def check_current(proposal, scope, current):
    body = validate(proposal)
    C.require(scope == body['scope'], 'Target scope changed; reassess')
    C.require(snapshot(current) == body['baseline'], 'Profile drift; reassess and obtain a new preview')
    return {'status': 'baseline_matches', 'executionEnabled': False,
            'scope': 'Local drift check only; not write-time concurrency protection or approval'}


def verify(proposal, scope, actual):
    body = validate(proposal)
    C.require(scope == body['scope'], 'Readback belongs to a different target scope')
    expected = {**body['baseline'], **body['changes']}
    observed = snapshot(actual)
    mismatches = []
    for key in expected:
        if key in C.CHILDREN and key in body['changes']:
            remaining = list(observed[key])
            if key in CHILD_KEYS:
                ids = [r.get(CHILD_KEYS[key]) for r in remaining]
                if (any(not isinstance(i, str) or not i.isdecimal() or int(i) <= 0 for i in ids)
                        or len(ids) != len(set(ids))):
                    mismatches.append(key)
            for row in expected[key]:
                match = next((r for r in remaining if all(r.get(k) == v for k, v in row.items())), None)
                if match is None:
                    mismatches.append(key)
                    break
                if key == 'profileCriteria' and 'personListAttachment' not in row:
                    if C.child_items(match, 'personListAttachment'):
                        mismatches.append(key)
                remaining.remove(match)
            if remaining:
                mismatches.append(key)
        elif (key == 'recommendationObjects' and 'resourceConfig' in body['changes']
              and body['baseline']['recommendationProfileType'] == C.SPECIFIC
              and body['baseline'][key] == body['baseline']['resourceConfig']
              and observed[key] == observed['resourceConfig']):
            # Exact same-row representation observed for specific profiles. The
            # resourceConfig check above still enforces intent, retained fields,
            # unique IDs and no extra rows. Never ignore this collection globally.
            pass
        elif key in ('startDate', 'stopDate') and observed[key] is not None and expected[key] is not None:
            if C.date(observed[key], key) != C.date(expected[key], key):
                mismatches.append(key)
        elif observed[key] != expected[key]:
            mismatches.append(key)
    return {'status': 'failed' if mismatches else 'passed', 'mismatches': sorted(set(mismatches)),
            'scope': 'Supplied persistence evidence only; no loader or live execution claim'}


def mutation_plan(proposal):
    """Semantic operations only: never invent loader DELETE keys or null encoding."""
    body = validate(proposal)
    operations = []
    root = {k: v for k, v in body['changes'].items() if k not in C.CHILDREN}
    if root:
        operations.append({'kind': 'sparse_root_update', 'profileId': body['baseline']['recommendationProfileId'],
                           'fields': copy.deepcopy(root)})
    for child in C.CHILDREN:
        if child not in body['changes']:
            continue
        before, after = body['baseline'][child], body['changes'][child]
        before_keys = {digest(business_row(child, r)) for r in before}
        after_keys = {digest(business_row(child, r)) for r in after}
        for row in before:
            if digest(business_row(child, row)) not in after_keys:
                operations.append({'kind': 'remove_child', 'collection': child, 'baselineRow': copy.deepcopy(row)})
        for row in after:
            if digest(business_row(child, row)) not in before_keys:
                operations.append({'kind': 'add_child', 'collection': child, 'values': copy.deepcopy(row)})
    return {'operations': operations, 'executionEnabled': False,
            'fingerprint': proposal['fingerprint'],
            'unresolved': ['write-time concurrency', 'deployed sparse root semantics',
                           *(['child identity/action/atomicity semantics'] if any('child' in o['kind'] for o in operations) else []),
                           *(['deployed explicit clearing behavior'] if any(v is None for v in root.values()) else [])]}


def compile_candidate(proposal):
    """Compile sparse root rows for review only; never produce an authorized load.

    Backend source inspection supports omission and #NULL serialization. It does
    not establish deployed parity, registered editability or concurrency.
    """
    body = validate(proposal)
    changes = body['changes']
    C.require(changes, 'No changes to compile')
    root_changes = {k: v for k, v in changes.items() if k not in C.CHILDREN}
    profile_id = C.identifier(body['baseline']['recommendationProfileId'], 'recommendationProfileId')
    fields = {}
    for name, value in root_changes.items():
        if value is None:
            C.require(name in {FIELDS[k] for k in CLEARABLE}, 'Unsupported explicit clear')
            fields[name] = '#NULL'
        else:
            C.text(value, name)
            C.require(value.strip().upper() != '#NULL',
                      'Literal #NULL is reserved; use explicit clear intent')
            fields[name] = value
    rows = {C.ROOT: [{'recommendationProfileId': profile_id,
                      'RecommendationProfileImportKey': 'maintenance-' + proposal['fingerprint'][:24],
                      'RestAction': 'PATCH', **fields}]}
    import_key = rows[C.ROOT][0]['RecommendationProfileImportKey']
    operations = mutation_plan(proposal)['operations']
    # Audience replacement must not temporarily remove the last criterion.
    # Keep one approved load, with additions before removals in this section.
    # Deployed loader ordering is verified separately; partial outcomes never retry.
    for collection in C.CHILDREN:
        selected = [o for o in operations if o.get('collection') == collection]
        selected.sort(key=lambda o: o['kind'] == 'remove_child')
        ordered = iter(selected)
        operations = [next(ordered) if o.get('collection') == collection else o
                      for o in operations]
    for operation in operations:
        child = operation.get('collection')
        if child is None:
            continue
        row = {'recommendationProfileId': profile_id,
               'RecommendationProfileImportKey': import_key}
        if operation['kind'] == 'remove_child':
            baseline_row = operation['baselineRow']
            if 'recommendationProfileId' in baseline_row:
                C.require(baseline_row['recommendationProfileId'] == profile_id, 'Child belongs to another profile')
            key = CHILD_KEYS[child]
            child_id = C.identifier(baseline_row.get(key), key)
            C.require(sum(r.get(key) == child_id for r in body['baseline'][child]) == 1,
                      'Ambiguous child removal identity')
            row.update({key: child_id, 'RestAction': 'DELETE'})
        else:
            row.update(RestAction='POST', **operation['values'])
            for key, value in operation['values'].items():
                C.text(value, key)
                C.require(value.strip().upper() != '#NULL', 'Literal #NULL is reserved')
        rows.setdefault(child, []).append(row)
    return {'status': 'unqualified_loader_candidate', 'executionEnabled': False,
            'proposalFingerprint': proposal['fingerprint'], 'rows': rows,
            'rowsFingerprint': digest(rows),
            'evidenceLevel': 'inspected_backend_source_not_deployed_verification',
            'unresolved': ['profile-specific registered update permissions',
                           'deployed sparse/null behavior', 'write-time concurrency',
                           *(['deployed identity-only parent PATCH acceptance'] if not root_changes else []),
                           *(['profile-specific child action exclusions and atomicity']
                             if any(k in C.CHILDREN for k in changes) else []),
                           'Core session and task-rule execution integration']}


def execution_request(proposal, scope, current, *, matching_evidence=None):
    """Bounded profile metadata route; Core alone owns approval and submission.

    Current must be freshly read by the declared Core reader. This comparison
    detects observed drift, not changes after the read or while a load is queued.
    """
    body = validate(proposal)
    check_current(proposal, scope, current)
    changes = body['changes']
    C.require(changes and set(changes) <= {'recommendationProfileTitle', 'recommendationDescription',
                                         'recommendationComments', 'recommendAs',
                                         'startDate', 'stopDate', 'processingRule', *C.MATCHING_FIELDS.values()},
              'Executable maintenance supports Name/Description/Comments/Recommend As/dates/processing rule/matching only')
    if set(changes) & set(C.MATCHING_FIELDS.values()):
        # The trusted host obtains evidence through Core; this only checks its
        # scope, freshness and complete SITE value, never grants authorization.
        C.M.qualify_site(matching_evidence, environment=scope['environment'],
                         context=scope, fingerprint=proposal['fingerprint'])
    encoded = {}
    for field, value in changes.items():
        if value is None:
            C.require(field in {'recommendationComments', 'stopDate'}, 'Only Comments or Stop Date clearing is executable')
            encoded[field] = '#NULL'
        else:
            C.require(isinstance(value, str) and value.strip().upper() != '#NULL',
                      'Use explicit clear intent, not a literal loader null marker')
            encoded[field] = value
    request = {'operation': 'update', 'importKey': 'maintenance-' + proposal['fingerprint'][:24],
               'baseline': copy.deepcopy(body['baseline']), 'profile': encoded}
    C.prepare(request)
    return request


def execution_rows(proposal, scope, current, *, matching_evidence=None):
    """Prepare bounded maintenance rows; never approve or submit them."""
    body = validate(proposal)
    children = set(body['changes']) & set(C.CHILDREN)
    if not children:
        return C.prepare(execution_request(proposal, scope, current,
                                           matching_evidence=matching_evidence))
    check_current(proposal, scope, current)
    C.require(len(children) == 1 and set(body['changes']) == children,
              'Change one child collection separately from other profile changes')
    child = next(iter(children))
    baseline = body['baseline']
    if child == 'resourceConfig':
        C.require(baseline['recommendationProfileType'] == C.SPECIFIC
                  and all(r['objectCategory'] == 'LEARNING_ITEMS'
                          for r in baseline[child] + body['changes'][child]),
                  'Resource execution supports specific Learning Items only')
    if child == 'recommenderConfig':
        C.require(baseline['recommendationProfileType'] == C.RESOURCE
                  and {r['objectCategory'] for r in baseline['resourceConfig']} == {'LEARNING_ITEMS'},
                  'Recommender execution supports automatic Learning Items only')
        codes = {r['recommendationCategory'] for r in body['changes'][child]}
        C.require(codes <= set(C.V.RESOURCE_CODES.values()), 'Unqualified recommender category')
        if codes & {C.V.RESOURCE_CODES[name] for name in C.M.SKILL_GAPS}:
            C.M.qualify_site(matching_evidence, environment=scope['environment'],
                             context=scope, fingerprint=proposal['fingerprint'])
    # Exact baseline IDs for removals; recommendationObjects and attachments
    # remain preservation-only. Core owns current metadata and exact approval.
    rows = compile_candidate(proposal)['rows']
    for child in PRESERVED_CHILDREN:
        rows.setdefault(child, [])
    return rows


def validate_captured_update(record, proposal, scope, current, *, matching_evidence=None):
    """Bind retained Core rows to exact intent and a fresh baseline; no approval."""
    expected = execution_rows(proposal, scope, current, matching_evidence=matching_evidence)
    C.require(isinstance(record, dict) and isinstance(record.get('sections'), list),
              'Expected a captured Core record')
    return _validate_captured_rows(record, expected, proposal['fingerprint'])


def _validate_captured_rows(record, expected, fingerprint):
    C.require(isinstance(record, dict) and isinstance(record.get('sections'), list),
              'Expected a captured Core record')
    actual = {}
    for section in record['sections']:
        name = section.get('discriminator')
        C.require(name in (*expected, *C.OPTIONAL_EMPTY_CHILDREN) and name not in actual,
                  'Unknown or repeated captured section')
        headers = section.get('headers')
        values = section.get('rows')
        C.require(isinstance(headers, list) and all(isinstance(h, str) for h in headers)
                  and len(headers) == len(set(headers)) and isinstance(values, list),
                  'Invalid captured headers or rows')
        actual[name] = []
        for row in values:
            C.require(isinstance(row, list) and len(row) == len(headers), 'Malformed captured row')
            actual[name].append({k: v for k, v in zip(headers, row) if v not in ('', None)})
    for name in set(expected) | set(actual):
        C.require(actual.get(name, []) == expected.get(name, []),
                  'Captured update differs from the exact maintenance proposal: ' + name)
    return {'status': 'passed', 'proposalFingerprint': fingerprint,
            'approvalGranted': False, 'concurrency': 'fresh-read drift check; no atomic queued-write protection'}


def reconcile(proposal, scope, actual, load_outcome):
    """Classify supplied results without approving resubmission or synthesizing success."""
    C.require(load_outcome in ('unknown', 'pending', 'succeeded', 'failed', 'partial'), 'Unknown load outcome')
    result = verify(proposal, scope, actual)
    if load_outcome == 'succeeded' and result['status'] == 'passed':
        disposition = 'persistence_verified'
    elif load_outcome in ('pending', 'unknown'):
        disposition = 'reconcile_existing_request'
    else:
        disposition = 'review_partial_or_mismatched_result'
    return {'status': disposition, 'verification': result, 'loadOutcome': load_outcome,
            'automaticRetry': False, 'processingVerified': False, 'deliveryVerified': False}


def assess_batch(requests):
    C.require(isinstance(requests, list) and requests, 'Nonempty maintenance batch required')
    proposals = [assess(request) for request in requests]
    scope = proposals[0]['body']['scope']
    C.require(all(p['body']['scope'] == scope for p in proposals), 'Mixed target scopes in batch')
    ids = [p['body']['baseline']['recommendationProfileId'] for p in proposals]
    numbers = [p['body']['baseline']['recommendationProfileNumber'] for p in proposals]
    C.require(len(set(ids)) == len(ids) and len(set(numbers)) == len(numbers),
              'Repeated profile in batch; consolidate the business request')
    return {'status': 'local_batch_proposal', 'executionEnabled': False, 'profiles': proposals,
            'fingerprint': digest(proposals)}


def batch_execution_rows(batch, scope, current_by_id, *, evidence_by_id=None):
    """Bound 2–10 independent updates; no cross-profile atomicity or approval."""
    C.require(isinstance(batch, dict) and isinstance(batch.get('profiles'), list),
              'Expected a maintenance batch proposal')
    profiles = batch['profiles']
    C.require(2 <= len(profiles) <= 10 and batch.get('fingerprint') == digest(profiles),
              'Invalid batch size or fingerprint')
    bodies = [validate(p) for p in profiles]
    ids = [b['baseline']['recommendationProfileId'] for b in bodies]
    numbers = [b['baseline']['recommendationProfileNumber'] for b in bodies]
    C.require(len(set(ids)) == len(ids) and len(set(numbers)) == len(numbers),
              'Duplicate batch profile; consolidate intent')
    C.require(all(b['scope'] == scope for b in bodies), 'Mixed batch scopes')
    C.require(isinstance(current_by_id, dict) and set(current_by_id) == set(ids),
              'Exact current baseline for each selected profile required')
    evidence_by_id = evidence_by_id or {}
    C.require(isinstance(evidence_by_id, dict) and set(evidence_by_id) <= set(ids),
              'Unselected evidence profile')
    rows = {C.ROOT: [], **{c: [] for c in PRESERVED_CHILDREN}}
    for proposal, ident in zip(profiles, ids):
        prepared = execution_rows(proposal, scope, current_by_id[ident],
                                  matching_evidence=evidence_by_id.get(ident))
        for child, values in prepared.items():
            rows.setdefault(child, []).extend(values)
    keys = [r['RecommendationProfileImportKey'] for r in rows[C.ROOT]]
    C.require(len(set(keys)) == len(keys), 'Repeated batch import key')
    return rows


def validate_captured_batch_update(record, batch, scope, current_by_id, *, evidence_by_id=None):
    rows = batch_execution_rows(batch, scope, current_by_id, evidence_by_id=evidence_by_id)
    return _validate_captured_rows(record, rows, batch['fingerprint'])


def reconcile_batch(batch, scope, actual_by_id, outcomes_by_id):
    profiles = batch.get('profiles', [])
    C.require(2 <= len(profiles) <= 10 and batch.get('fingerprint') == digest(profiles),
              'Invalid batch proposal')
    ids = [validate(p)['baseline']['recommendationProfileId'] for p in profiles]
    C.require(len(set(ids)) == len(ids) and set(actual_by_id) == set(ids)
              and set(outcomes_by_id) == set(ids), 'Exact per-profile outcomes required')
    results = {i: reconcile(p, scope, actual_by_id[i], outcomes_by_id[i])
               for i, p in zip(ids, profiles)}
    return {'status': 'persistence_verified' if all(r['status'] == 'persistence_verified'
             for r in results.values()) else 'review_per_profile_results',
            'profiles': results, 'automaticRetry': False, 'batchAtomicityGuaranteed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private JSON with scope, baseline and changes')
    parser.add_argument('--dry-run', required=True, action='store_true')
    parser.add_argument('--action', choices=('assess', 'plan', 'batch', 'compile-candidate'), default='assess')
    args = parser.parse_args()
    try:
        with open(args.input, encoding='utf-8') as handle:
            request = json.load(handle)
        result = assess_batch(request) if args.action == 'batch' else assess(request)
        if args.action == 'plan':
            result = mutation_plan(result)
        elif args.action == 'compile-candidate':
            result = compile_candidate(result)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'blocked', 'failureClass': 'input_validation',
                          'message': str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
