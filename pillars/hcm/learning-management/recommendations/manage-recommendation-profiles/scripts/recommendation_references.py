"""Local qualification of normalized reference snapshots supplied by Core readers.

This module neither fetches records nor authenticates evidence. Its output is a
candidate only. The selected workflow must supply actual scoped reader results.
"""
import copy

import recommendation_contract as C
import recommendation_intake as I


def records(snapshot, scope, *, now, max_age_seconds=300):
    C.require(isinstance(scope, dict) and set(scope) == {'environment', 'principal', 'inputFingerprint'},
              'Exact scoped identity context required')
    for key in scope:
        C.text(scope[key], key)
    C.require(isinstance(snapshot, dict) and set(snapshot) == {
        'environment', 'principal', 'inputFingerprint', 'observedAt', 'sourceReference', 'pages'}, 'Malformed snapshot')
    C.require(all(snapshot[k] == v for k, v in scope.items()), 'Reference scope mismatch')
    C.text(snapshot['sourceReference'], 'sourceReference')
    C.require(type(max_age_seconds) is int and 0 < max_age_seconds <= 300, 'Invalid freshness bound')
    age = (C.date(now, 'now') - C.date(snapshot['observedAt'], 'observedAt')).total_seconds()
    C.require(0 <= age <= max_age_seconds, 'Stale or future-dated reference evidence')
    pages = snapshot['pages']
    C.require(isinstance(pages, list) and pages, 'Missing complete pagination')
    found, offset, seen = [], 0, set()
    for index, page in enumerate(pages):
        C.require(isinstance(page, dict) and set(page) == {'offset', 'count', 'hasMore', 'items'}, 'Malformed page')
        C.require(type(page['offset']) is int and page['offset'] == offset and type(page['count']) is int
                  and isinstance(page['items'], list) and page['count'] == len(page['items']), 'Pagination discontinuity')
        C.require(type(page['hasMore']) is bool and page['hasMore'] == (index < len(pages) - 1), 'Incomplete or extra pages')
        C.require(page['count'] > 0 or not page['hasMore'], 'Empty nonterminal page')
        for record in page['items']:
            C.require(isinstance(record, dict), 'Expected normalized reference record')
            identity = C.identifier(record.get('id'), 'reference ID')
            C.require(identity not in seen, 'Duplicate reference across pages')
            seen.add(identity); found.append(copy.deepcopy(record))
        offset += page['count']
    return found


def resolve(selector, snapshot, scope, *, now, required_attributes=None):
    C.require(isinstance(selector, dict) and selector and set(selector) <= {'id', 'number', 'name', 'email'},
              'Exact identifiers or name required; no broad scope')
    for field, value in selector.items():
        C.text(value, field)
    candidates = records(snapshot, scope, now=now)
    matches = [r for r in candidates if all(r.get(k) == v for k, v in selector.items())]
    C.require(len(matches) == 1, 'Reference absent, inaccessible, conflicting or ambiguous in supplied scope')
    selected = matches[0]
    if required_attributes is not None:
        C.require(isinstance(required_attributes, dict), 'Expected explicit eligibility predicates')
        C.require(all(k in selected and type(selected[k]) is type(v) and selected[k] == v
                      for k, v in required_attributes.items()), 'Reference eligibility not established')
    return {'status': 'qualified_locally', 'liveReady': False, 'id': selected['id'],
            'selector': copy.deepcopy(selector), 'snapshotFingerprint': I.digest(snapshot),
            'sourceReference': snapshot['sourceReference']}


def review_name(name, kind, snapshot, scope, *, now):
    """Offer complete scoped candidates; only one exact name can auto-select.

    The owning reader supplies the search and its kind-specific eligibility.
    A partial match is a suggestion, never an inferred business selection.
    """
    C.text(name, 'reference name'); C.text(kind, 'reference kind')
    candidates = records(snapshot, scope, now=now)
    C.require(len(candidates) <= 200, 'Refine the name search; too many candidates')
    choices, numbers = [], set()
    for record in candidates:
        C.require(record.get('kind') == kind, 'Reference kind mismatch')
        for field in ('number', 'name', 'status'):
            C.text(record.get(field), 'candidate ' + field)
        C.require(record['number'] not in numbers, 'Conflicting candidate number')
        numbers.add(record['number'])
        choices.append({key: record[key] for key in ('id', 'number', 'name', 'kind', 'status')})
    exact = [row for row in choices if row['name'] == name]
    # Stable ordering is for display only. It never determines identity.
    choices = sorted(exact or choices, key=lambda row: (row['name'], row['number'], row['id']))
    result = {'name': name, 'kind': kind, 'scope': copy.deepcopy(scope),
              'snapshotFingerprint': I.digest(snapshot), 'choices': choices,
              'status': 'unique_exact' if len(exact) == 1 else ('choose' if choices else 'not_found'),
              'selectedId': exact[0]['id'] if len(exact) == 1 else None,
              'liveReady': False}
    return {**result, 'fingerprint': I.digest(result)}


def select_name(review, snapshot, scope, *, now, selected_id=None, reviewed_fingerprint=None):
    """Freeze the exact match or an explicit choice from the retained review."""
    C.require(isinstance(review, dict), 'Expected a reference review')
    current = review_name(review.get('name'), review.get('kind'), snapshot, scope, now=now)
    C.require(review == current, 'Reference review changed; review the current choices')
    if selected_id is None:
        C.require(current['status'] == 'unique_exact', 'Select a reference from the displayed choices')
        selected_id = current['selectedId']
    else:
        C.identifier(selected_id, 'selected reference ID')
        C.require(reviewed_fingerprint == current['fingerprint'], 'Selection requires the exact reviewed choices')
    choices = [row for row in current['choices'] if row['id'] == selected_id]
    C.require(len(choices) == 1, 'Selected reference is not a current candidate')
    result = {'inputName': current['name'], 'identity': copy.deepcopy(choices[0]),
              'scope': copy.deepcopy(scope), 'observedAt': snapshot['observedAt'],
              'reviewFingerprint': current['fingerprint'], 'sourceReference': snapshot['sourceReference'],
              'liveReady': False}
    return {**result, 'fingerprint': I.digest(result)}


def verify_name_selection(selection, exact_snapshot, scope, *, now, required_attributes):
    """Cross-check a fresh owner ID/number read before mapping or submission.

    This is consistency checking, not authentication, eligibility discovery or
    approval. The caller obtains the exact snapshot through the declared owner.
    """
    C.require(isinstance(selection, dict) and set(selection) == {
        'inputName', 'identity', 'scope', 'observedAt', 'reviewFingerprint',
        'sourceReference', 'liveReady', 'fingerprint'}, 'Malformed name selection')
    C.require(selection['fingerprint'] == I.digest({k: v for k, v in selection.items() if k != 'fingerprint'})
              and selection['liveReady'] is False and selection['scope'] == scope,
              'Name selection or scope changed')
    age = (C.date(now, 'now') - C.date(selection['observedAt'], 'selection time')).total_seconds()
    C.require(0 <= age <= 300, 'Name selection expired; resolve the name again')
    identity = selection['identity']
    C.require(isinstance(identity, dict) and set(identity) == {'id', 'number', 'name', 'kind', 'status'},
              'Malformed selected identity')
    rows = records(exact_snapshot, scope, now=now)
    C.require(len(rows) == 1 and all(rows[0].get(k) == v for k, v in identity.items()),
              'Selected identity, name, kind or status changed; review again')
    C.require(isinstance(required_attributes, dict) and required_attributes,
              'Explicit owner eligibility predicates required')
    result = resolve({k: identity[k] for k in ('id', 'number', 'name')}, exact_snapshot, scope,
                     now=now, required_attributes=required_attributes)
    return {**result, 'identity': copy.deepcopy(identity), 'inputName': selection['inputName'],
            'selectionFingerprint': selection['fingerprint']}


def audience_union(snapshots, scope, *, now):
    """Require explicit service-established union semantics for every criterion."""
    C.require(isinstance(snapshots, list) and snapshots, 'Explicit evaluated audience snapshots required')
    members, criteria = {}, set()
    for item in snapshots:
        C.require(isinstance(item, dict) and set(item) == {'criterionKey', 'semantics', 'snapshot'}, 'Malformed audience evidence')
        key = C.text(item['criterionKey'], 'criterionKey')
        C.require(key not in criteria and item['semantics'] == 'union', 'Unknown audience logic or duplicate criterion')
        criteria.add(key)
        for record in records(item['snapshot'], scope, now=now):
            members.setdefault(record['id'], []).append(key)
    return {'status': 'evaluated_locally', 'liveReady': False,
            'members': [{'id': key, 'criteria': values} for key, values in sorted(members.items())],
            'distinctCount': len(members), 'semantics': 'supplied_service_union'}
