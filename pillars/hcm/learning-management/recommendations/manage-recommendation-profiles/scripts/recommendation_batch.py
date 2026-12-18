"""Bounded profile-batch capture and readback; Core owns approval and submission.

No HTTP transport, approval reconstruction, mutation or automatic retry lives
here. Retain these records in the active host's memory, never as session exports.
"""
from copy import deepcopy

import recommendation_contract as C
import recommendation_discovery as D
import recommendation_proposal as P


def requests(proposal, scope):
    P.validate(proposal)
    C.require(2 <= len(proposal['units']) <= 10, 'Batch requires two to ten selected profile units')
    target = proposal['target']
    C.require(target['environment'] == scope.get('environment')
              and target['origin'] == scope.get('host') and target['principal'] == scope.get('principal'),
              'Batch scope differs from the exact proposal target')
    result = {u['profileKey']: u['request'] for u in proposal['units']}
    C.require(len({r['profile']['recommendationProfileTitle'] for r in result.values()}) == len(result),
              'Generated-number batch needs distinct exact titles')
    for request in result.values():
        D.binding(request, scope)
    return result


def validate_captured(proposal, scope, record, *, native_schema=None, native_key_mappings=None):
    """Split only by exact parent key, then reuse the single-profile contract."""
    selected = requests(proposal, scope)
    C.require(isinstance(record, dict) and isinstance(record.get('sections'), list), 'Expected Core captured record')
    sections, roots = {}, []
    attachment_owners = {}
    for key, request in selected.items():
        for attachment in C.prepare(request).get('personListAttachment', []):
            link = attachment['criteriaId']
            C.require(link not in attachment_owners, 'Ambiguous native attachment ownership')
            attachment_owners[link] = key

    def owner(name, headers, row):
        if name == 'personListAttachment':
            C.require('criteriaId' in headers, 'Native attachment criterion key absent')
            link = row[headers.index('criteriaId')]
            C.require(link in attachment_owners, 'Unselected or orphan native attachment')
            return attachment_owners[link]
        C.require('RecommendationProfileImportKey' in headers, 'Parent key absent from populated section')
        return row[headers.index('RecommendationProfileImportKey')]

    for section in record['sections']:
        name = section.get('discriminator')
        C.require(name in (*C.prepare(next(iter(selected.values()))), *C.OPTIONAL_EMPTY_CHILDREN)
                  and name not in sections, 'Unknown or repeated captured section')
        headers = section.get('headers')
        C.require(isinstance(headers, list) and len(headers) == len(set(headers)), 'Invalid captured headers')
        C.require(not section.get('directives'), 'Explicit DAT directives are outside this XLSX batch contract')
        rows = section.get('rows', [])
        C.require(isinstance(rows, list), 'Malformed captured rows')
        for row in rows:
            C.require(isinstance(row, list) and len(row) == len(headers), 'Malformed captured row')
            key = owner(name, headers, row)
            C.require(key in selected, 'Unselected or orphan row in Core capture')
            if name == C.ROOT:
                roots.append(key)
        sections[name] = section
    C.require(len(roots) == len(selected) and set(roots) == set(selected), 'Missing or duplicate selected roots')
    C.require('recommendationProfileNumber' not in sections[C.ROOT]['headers'],
              'Generated numbers require omission of the number column')
    split = {}
    for key, request in selected.items():
        child_record = {'source': record.get('source'), 'sections': []}
        for section in sections.values():
            headers = section['headers']
            child_record['sections'].append({
                'discriminator': section['discriminator'], 'headers': deepcopy(headers),
                'rows': [deepcopy(row) for row in section.get('rows', [])
                         if owner(section['discriminator'], headers, row) == key] if section.get('rows') else []})
        D.captured_matches(request, child_record, native_schema=native_schema,
                           native_key_mappings=native_key_mappings)
        split[key] = child_record
    return split


def bind_submission(proposal, scope, baselines, record, receipt, now=None, *,
                    native_schema=None, native_key_mappings=None):
    """Use only after the exact Core session accepts user-approved submission."""
    current = now or D.clock()
    selected = requests(proposal, scope)
    C.require(isinstance(baselines, dict) and set(baselines) == set(selected), 'Exact per-profile baselines required')
    split = validate_captured(proposal, scope, record, native_schema=native_schema,
                              native_key_mappings=native_key_mappings)
    units = {key: D.bind_submission(request, scope, baselines[key], split[key], receipt, current,
                                    native_schema=native_schema, native_key_mappings=native_key_mappings)
             for key, request in selected.items()}
    return {'proposalFingerprint': proposal['fingerprint'], 'scope': deepcopy(scope),
            'receipt': deepcopy(receipt), 'expectedLines': sum(u['expectedLines'] for u in units.values()),
            'units': units, 'acceptedAt': current.isoformat()}


def recover(proposal, scope, reads, submission, load, qualifications, now=None):
    """Require aggregate success, then independent exact readback for every root."""
    current = now or D.clock()
    selected = requests(proposal, scope)
    C.require(submission.get('proposalFingerprint') == proposal['fingerprint'] and submission.get('scope') == scope,
              'Submission belongs to a different proposal or scope')
    C.require(set(submission.get('units', {})) == set(selected)
              and isinstance(qualifications, dict) and set(qualifications) == set(selected), 'Incomplete batch evidence')
    expected_lines = sum(sum(len(rows) for rows in C.prepare(r).values()) for r in selected.values())
    C.require(submission.get('expectedLines') == expected_lines, 'Aggregate expected line count changed')
    D.check_load(submission, scope, load, expected_roots=len(selected))
    C.require(reads.host == scope['host'] and reads.principal == scope['principal'], 'Read context changed')
    metadata = D.describe(reads)
    verified, identities = [], set()
    for key, request in selected.items():
        qualification = qualifications[key]
        D.validate_qualification(request, scope, qualification, current)
        unit = submission['units'][key]
        C.require(unit['binding'] == D.binding(request, scope)
                  and unit['requestFingerprint'] == D.fingerprint(request)
                  and unit['receipt'] == submission['receipt'], 'Per-profile receipt binding changed')
        before = unit['before']
        C.require(before.get('matches') == [] and before.get('binding') == unit['binding'], 'Invalid original baseline')
        C.require(D.stamp(before['checkedAt']) <= D.stamp(unit['acceptedAt']) <= current,
                  'Invalid batch evidence chronology')
        C.require(metadata == qualification['metadata'] == before['qualification']['metadata'], 'Metadata changed')
        found = D.search(reads, request['profile'])
        C.require(len(found) == 1, 'Missing or ambiguous batch candidate; reconcile without recreating')
        candidate = found[0]
        number_row = D.by_number(reads, candidate[D.IDENTITY[1]])
        C.require(all(number_row.get(k) == candidate.get(k) for k in D.IDENTITY), 'Independent number query disagrees')
        identity = C.profile_identity(candidate)
        C.require(identity not in identities, 'Multiple profile units resolved to one identity')
        identities.add(identity)
        actual = reads.get(C.PATH + '/' + identity, {'expand': ','.join(C.CHILDREN)})
        C.require(all(actual.get(k) == candidate.get(k) for k in D.IDENTITY), 'Independent ID read disagrees')
        expected = deepcopy(request)
        expected['profile'][D.IDENTITY[1]] = candidate[D.IDENTITY[1]]
        result = C.verify(expected, actual)
        verified.append({'profileKey': key, **result})
    return {'status': 'passed' if all(v['status'] == 'passed' for v in verified) else 'needs_attention',
            'profiles': verified, 'load_outcome': 'succeeded', 'recovery_method': 'guarded_discovery',
            'loader_returned_identity': False, 'creation_correlation': 'unverified',
            'automaticRetry': False, 'executionEnabled': False}
