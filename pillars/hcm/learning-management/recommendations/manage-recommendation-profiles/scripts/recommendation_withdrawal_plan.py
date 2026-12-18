#!/usr/bin/env python3
"""Assess withdrawal candidates from supplied snapshots; never build an action.

Snapshot labels and reason lookups are assertions, not authoritative service
contracts. Even a candidate needs a fresh protected status check and approval.
"""
import argparse
import copy
import json

import recommendation_contract as C
import recommendation_intake as I
import recommendation_withdrawal_eligibility as E
import recommendation_withdrawal_fields as F


def request_fingerprint(request):
    return I.digest(request)


def plan(assessment, evidence):
    C.require(isinstance(assessment, dict) and isinstance(evidence, dict), 'Expected assessment and evidence')
    C.require(set(evidence) == {'proposalFingerprint', 'environment', 'sourceReference', 'statusMeanings', 'requests'}, 'Malformed withdrawal evidence')
    C.require(evidence['proposalFingerprint'] == assessment.get('proposalFingerprint'), 'Withdrawal evidence belongs to a different proposal')
    C.text(evidence['environment'], 'environment'); C.text(evidence['sourceReference'], 'sourceReference')
    C.require(isinstance(evidence['statusMeanings'], dict) and isinstance(evidence['requests'], dict), 'Expected status map and request evidence')
    units = assessment.get('withdrawals')
    C.require(isinstance(units, list), 'Expected withdrawal input units')
    keys = [u.get('request', {}).get('requestKey') for u in units if u.get('status') != 'excluded']
    C.require(set(evidence['requests']) <= set(keys), 'Unrelated withdrawal evidence')
    results, target_units = [], {}
    for unit in units:
        if unit.get('status') == 'excluded':
            results.append({'requestKey': unit.get('request', {}).get('requestKey'),
                            'source': unit.get('source'), 'status': 'excluded',
                            'liveReady': False, 'action': None, 'protectedActionVerified': False})
            continue
        request = unit.get('request', {})
        key = request.get('requestKey')
        row = {'requestKey': key, 'source': unit.get('source'), 'status': 'blocked', 'liveReady': False,
               'action': None, 'protectedActionVerified': False}
        results.append(row)
        try:
            C.require(not unit.get('defaultsApplied'),
                      'Prior fallback assessment is obsolete; capture an explicit reason for each request and reassess')
            C.require(not assessment.get('issues'), 'Unassigned workbook issues require correction')
            C.require(unit.get('status') == 'local_ready' and not unit.get('errors'), 'Withdrawal input is not locally valid')
            C.require(keys.count(key) == 1, 'Duplicate selected request key')
            C.require(set(request) <= {'requestKey', 'include', 'reference', 'reason', 'comments'} and request.get('include') == 'Yes', 'Unsupported withdrawal inputs')
            for field in ('requestKey', 'reference', 'reason'):
                C.text(request.get(field), field)
            if 'comments' in request: C.require(I.nonblank(request['comments']), 'Comments must be nonblank text when supplied')
            proof = evidence['requests'].get(key)
            proof_fields = {'requestFingerprint', 'reference', 'matches', 'reasonMatches'}
            C.require(isinstance(proof, dict) and proof_fields <= set(proof)
                      and set(proof) <= proof_fields | {'fieldConstraints'}, 'Missing or malformed request evidence')
            C.require(proof['requestFingerprint'] == request_fingerprint(request) and proof['reference'] == request['reference'], 'Stale or different withdrawal request evidence')
            matches = proof['matches']
            C.require(isinstance(matches, list) and len(matches) == 1, 'Recommendation reference is missing or ambiguous')
            record = matches[0]
            C.require(isinstance(record, dict) and set(record) == {'id', 'statusCode'}, 'Expected exact recommendation ID and current status code')
            target_id = C.identifier(record['id'], 'recommendation ID')
            C.text(record['statusCode'], 'status code')
            target_units.setdefault(target_id, []).append(row)
            eligibility = E.assess(record['statusCode'])
            meaning = eligibility['statusMeaning']
            row.update(targetId=target_id, statusMeaning=meaning, eligibility=eligibility)
            if meaning is not None:
                C.require(evidence['statusMeanings'].get(record['statusCode']) == meaning,
                          'Supplied status meaning is missing or conflicts with the exact status code')
            if eligibility['status'] == 'already_withdrawn':
                row.update(status='already_withdrawn', message='Already withdrawn; no mutation proposed')
                continue
            C.require(eligibility['eligible'], eligibility['message'])
            reasons = proof['reasonMatches']
            C.require(isinstance(reasons, list) and len(reasons) == 1, 'Withdrawal reason is missing or ambiguous')
            reason = reasons[0]
            C.require(isinstance(reason, dict) and set(reason) == {'meaning', 'code', 'enabled'}
                      and request['reason'] in (reason['meaning'], reason['code'])
                      and reason['enabled'] is True, 'Reason is disabled or does not match the request')
            C.text(reason['meaning'], 'reason meaning')
            fields = F.check(reason['code'], comments=request.get('comments', F.ABSENT),
                             constraints=proof.get('fieldConstraints'), environment=evidence['environment'])
            row.update(status='candidate', targetId=target_id, statusMeaning=meaning,
                       reasonCode=reason['code'], requestFingerprint=request_fingerprint(request),
                       evidenceStatus='supplied_not_live_verified', fieldValidation=fields)
            if 'comments' in request: row['comments'] = request['comments']
        except (C.ContractError, ValueError, KeyError, TypeError) as exc:
            row['message'] = str(exc) if isinstance(exc, C.ContractError) else 'Malformed supplied snapshot'
    for duplicates in target_units.values():
        if len(duplicates) > 1:
            intents = {(r.get('reasonCode'), r.get('comments'), r.get('statusMeaning')) for r in duplicates}
            if all(r['status'] == 'candidate' for r in duplicates) and len(intents) == 1:
                first = duplicates[0]
                first['sourceRequests'] = [{'requestKey': r['requestKey'], 'source': r.get('source')} for r in duplicates]
                for row in duplicates[1:]:
                    row.update(status='duplicate_collapsed', duplicateOf=first['requestKey'],
                               message='Identical target, reason and comments; retained source, no second action')
            elif all(r['status'] == 'already_withdrawn' for r in duplicates):
                pass
            else:
                for row in duplicates:
                    row['status'] = 'blocked'; row['message'] = 'Conflicting or unresolved requests for the same recommendation'
    result = {'status': 'candidates_assessed', 'liveReady': False, 'environment': evidence['environment'],
            'evidenceFingerprint': I.digest(evidence),
            'proposalFingerprint': assessment.get('proposalFingerprint'), 'results': results,
            'candidateCount': sum(r['status'] == 'candidate' for r in results),
            'blockedCount': sum(r['status'] == 'blocked' for r in results),
            'duplicateCount': sum(r['status'] == 'duplicate_collapsed' for r in results),
            'alreadyWithdrawnCount': sum(r['status'] == 'already_withdrawn' for r in results),
            'requiredBeforeExecution': ['Confirm authoritative status/reason mapping and protected action contract',
                                        'Qualify current tenant comment requirements and field limits; supplied policy is not live proof',
                                        'Refresh exact accessible targets and reasons',
                                        'Bind each New/Read snapshot to its exact target version; qualify atomic stale-version rejection',
                                        'Approve exact target records and intended effects',
                                        'Perform protected current-status check with mutation and per-record readback',
                                        'Stop on version conflict or uncertain write outcome; never replay automatically'],
            'scope': 'Local snapshot planning only; no action endpoint, payload, approval or race protection is implemented'}
    result['fingerprint'] = I.digest(result)
    return result


def select_subset(assessment, evidence, selected_keys, *, reviewed_fingerprint, version):
    """Bind explicit local review to a freshly recomputed batch; confer no approval.

    Blocked, excluded, duplicate and no-change rows remain in the review. A
    duplicate alias cannot silently retarget a selection to its representative.
    """
    current = plan(assessment, evidence)
    C.require(reviewed_fingerprint == current['fingerprint'],
              'Batch changed; review the current plan before selecting a subset')
    C.require(type(version) is int and version > 0, 'Positive proposal version required')
    C.require(isinstance(selected_keys, list) and bool(selected_keys)
              and all(isinstance(k, str) and k.strip() for k in selected_keys)
              and len(set(selected_keys)) == len(selected_keys),
              'Choose a nonempty unique explicit withdrawal subset')
    rows = current['results']
    selected = []
    for key in selected_keys:
        matches = [r for r in rows if r['requestKey'] == key]
        C.require(len(matches) == 1 and matches[0]['status'] == 'candidate',
                  'Selected withdrawal is missing, ambiguous or not a candidate')
        selected.append(copy.deepcopy(matches[0]))
    result = {'status': 'local_subset_review', 'version': version,
              'environment': current['environment'],
              'sourceFingerprint': current['proposalFingerprint'],
              'reviewedFingerprint': current['fingerprint'],
              'selectedKeys': list(selected_keys), 'selected': selected,
              'held': copy.deepcopy([r for r in rows if r['requestKey'] not in selected_keys]),
              'liveReady': False, 'executionEnabled': False, 'approvalVerified': False,
              'automaticRetry': False,
              'requiredBeforeExecution': current['requiredBeforeExecution']}
    result['fingerprint'] = I.digest(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    try:
        with open(args.input) as stream: data = json.load(stream)
        result = (select_subset(data['assessment'], data['evidence'], data['selectedKeys'],
                                reviewed_fingerprint=data['reviewedFingerprint'], version=data['version'])
                  if 'selectedKeys' in data else plan(data['assessment'], data['evidence']))
        print(json.dumps(result, indent=2))
        if result['status'] == 'local_subset_review':
            return 0
        return 0 if result['candidateCount'] and not result['blockedCount'] else 1
    except (C.ContractError, ValueError, TypeError, KeyError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'failureClass': 'input validation', 'message': 'Invalid withdrawal assessment or snapshot'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
