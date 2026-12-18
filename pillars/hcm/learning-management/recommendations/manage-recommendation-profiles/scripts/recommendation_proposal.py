"""Immutable local create proposals and conservative per-unit reconciliation.

Core owns authentication, artifact capture, approval and writes. These functions
accept supplied evidence and never authorize execution or retry an action.
"""
import argparse
import copy
import json
from zoneinfo import ZoneInfo

import recommendation_contract as C
import recommendation_intake as I
import recommendation_saved_audiences as S
import recommendation_dependencies as D
import recommendation_verification as Verification
from recommendation_withdrawal_guard import origin


def fingerprint(proposal):
    return I.digest({k: v for k, v in proposal.items() if k != 'fingerprint'})


def validate(proposal):
    C.require(isinstance(proposal, dict) and proposal.get('schemaVersion') == 1,
              'Expected versioned local proposal')
    C.require(proposal.get('fingerprint') == fingerprint(proposal), 'Proposal changed; rebuild before Core preview')
    C.require(proposal.get('executionEnabled') is False, 'Local proposals cannot authorize execution')
    C.require(isinstance(proposal.get('units'), list) and bool(proposal['units']), 'No selected profile units')
    if 'verificationPolicy' in proposal:
        C.require(proposal['verificationPolicy'] == Verification.plan(),
                  'Creation verification policy changed; diagnostics require a separate explicit request')
    keys = [u['profileKey'] for u in proposal['units']]
    C.require(len(keys) == len(set(keys)), 'Duplicate proposal keys')
    for unit in proposal['units']:
        if D.ExternalInputs.applies(unit['request']):
            C.require(unit.get('workTicketInputRequirements') == D.ExternalInputs.requirement(unit['request']),
                      'Work-ticket obligations changed; rebuild the proposal')
        C.require(unit['request']['operation'] == 'create', 'Only creation belongs in this proposal')
        C.require(unit['request']['importKey'] == unit['profileKey'], 'Parent linkage changed')
        C.require(I.digest(C.prepare(unit['request'])) == unit['sectionsFingerprint'], 'Payload sections changed')
        # Named Career Roles retain process-local qualification through preview.
        for resource in unit.get('resourceOrigins', []):
            if resource.get('input', {}).get('resourceType') == 'Career Roles':
                import recommendation_career_roles as career_roles
                criterion = career_roles.check_proposal(resource, unit.get('resourceScope'), proposal['target'],
                                                       unit.get('unitFingerprint'))
                position = resource.get('position')
                C.require(type(position) is int and 0 <= position < len(unit['request']['resourceConfig'])
                          and unit['request']['resourceConfig'][position] == criterion,
                          'Career Role proposal resource position changed')
        D.validate_creation_contract(unit['request'], unit.get('savedListPolicy'), unit.get('nativeCreationContract'))
        if 'savedListPolicy' in unit:
            C.require(unit['savedListPolicy'] == S.policy(unit['request'], unit['audienceOrigins']),
                      'Saved-list policy/provenance changed')
            C.require(unit['dependencyRequirements'] == D.requirements(unit['request'], unit['savedListPolicy'], creation=unit.get('nativeCreationContract')),
                      'Saved-list dependencies changed')
            for audience in unit['audienceOrigins']:
                if audience.get('input', {}).get('method') == S.METHOD and S.assurance(audience['input']) == 'native':
                    C.require('postSubmissionRequirements' in unit, 'Missing native outcome obligations')
                    S.check_native_selection(audience.get('selection'), audience['input'], audience['criterion'],
                                             proposal['target'], unit.get('unitFingerprint'), now=proposal['createdAt'])
        else:
            C.require(not any(a.get('input', {}).get('audienceAssurance') == 'native'
                              for a in unit.get('audienceOrigins', [])), 'Native proposal needs versioned saved-list policy')
        if 'savedListAccessRule' in unit:
            C.require(unit['savedListAccessRule'] == S.access_rule(unit['request'], unit['audienceOrigins'],
                      proposal['target'], unit.get('unitFingerprint'), now=proposal['createdAt']),
                      'Saved-list access rule changed')
        else:
            C.require(not any('assessment' in a.get('selection', {}).get('evidence', {}).get('accessObservation', {})
                              for a in unit.get('audienceOrigins', [])), 'Provider access needs a retained lookup rule')
        # Older immutable proposals retain their recorded shape. New obligations
        # cannot be edited into passes, even if a caller recomputes the hash.
        if 'nativeFileDiagnostics' in unit:
            C.require(unit['nativeFileDiagnostics'] == D.native_file_diagnostics(unit['request']),
                      'Native file diagnostics changed')
        if 'postSubmissionRequirements' in unit:
            C.require(unit['postSubmissionRequirements'] == D.post_submission_requirements(unit['request'], unit.get('savedListPolicy'), creation=unit.get('nativeCreationContract')),
                      'Post-submission obligations changed')
    return proposal


def build(mapping, selected_keys, target, context, *, version, now):
    C.require(isinstance(mapping, dict) and mapping.get('liveReady') is False, 'Expected local mapping result')
    C.require(isinstance(target, dict) and set(target) == {'environment', 'origin', 'principal'}, 'Exact target context required')
    origin(target['origin'])
    for field in ('environment', 'principal'):
        C.text(target[field], field)
    C.require(mapping.get('environment') == target['environment'], 'Mapping target differs')
    C.require(mapping.get('context') == context, 'Mapping context differs')
    C.require(type(version) is int and version > 0, 'Positive proposal version required')
    instant = C.date(now, 'now')
    C.require(instant.astimezone(ZoneInfo(context['timeZone'])).date().isoformat() == context['operationDate'],
              'Operation date is stale; reassess defaults and references')
    C.require(isinstance(selected_keys, list) and selected_keys and all(isinstance(k, str) for k in selected_keys)
              and len(selected_keys) == len(set(selected_keys)), 'Choose a nonempty unique explicit subset')
    profiles = mapping.get('profiles')
    C.require(isinstance(profiles, list), 'Expected mapped profiles')
    keys = [p.get('profileKey') for p in profiles]
    C.require(all(keys.count(k) == 1 for k in selected_keys), 'Selected profile is missing or ambiguous')
    units = []
    for key in selected_keys:
        item = profiles[keys.index(key)]
        C.require(item.get('status') == 'mapped_locally', 'Selected profile is blocked')
        request = copy.deepcopy(item['request'])
        C.require(request.get('operation') == 'create' and request.get('importKey') == key, 'Only exact create units allowed')
        C.require(request['profile']['startDate'] and C.date(request['profile']['startDate'], 'startDate').astimezone(
            ZoneInfo(context['timeZone'])).date().isoformat() >= context['operationDate'], 'Backdated profile')
        sections = C.prepare(request)
        C.require(sections == item['sections'], 'Mapped sections changed')
        resource_origins = item.get('resourceOrigins', [])
        resource_scope = item.get('resourceScope')
        C.require(isinstance(resource_origins, list) and bool(resource_origins) == (resource_scope is not None),
                  'Resource scope/provenance is missing or changed')
        resource_indices = set()
        for resource in resource_origins:
            if resource.get('input', {}).get('resourceType') == 'Career Roles':
                import recommendation_career_roles as discovery
            else:
                import recommendation_item_discovery as discovery
            criterion = discovery.check_proposal(resource, resource_scope, target, item['unitFingerprint'], now=now)
            C.require(type(resource['position']) is int and 0 <= resource['position'] < len(request['resourceConfig'])
                      and resource['position'] not in resource_indices
                      and criterion == request['resourceConfig'][resource['position']],
                      'Resource provenance does not match the mapped position')
            resource_indices.add(resource['position'])
        for audience in item.get('audienceOrigins', []):
            if 'catalogSelection' in audience:
                import recommendation_analysis as analysis
                analysis.check_proposal(audience['catalogSelection'], audience['input'], target,
                                        item['unitFingerprint'], now=now)
        saved = [a for a in item.get('audienceOrigins', []) if a.get('input', {}).get('method') == S.METHOD]
        C.require({I.digest(a['criterion']) for a in saved} == {
            I.digest(c) for c in request['profileCriteria'] if c['sourceType'] == 'ORA_FILTERED_LIST'},
            'Saved-list membership provenance is missing or unrelated')
        saved_policy = S.policy(request, item.get('audienceOrigins', []))
        if 'savedListPolicy' in item:
            C.require(item['savedListPolicy'] == saved_policy, 'Mapped saved-list policy changed')
        for audience in saved:
            if S.assurance(audience['input']) == 'native':
                S.check_native_selection(audience.get('selection'), audience['input'], audience['criterion'],
                                         target, item['unitFingerprint'], now=now)
                continue
            S.check_proposal_membership(audience.get('membership'), target, item['unitFingerprint'], now=now)
        units.append({**({'workTicketInputRequirements': D.ExternalInputs.requirement(request)}
                         if D.ExternalInputs.applies(request) else {}), 'profileKey': key, 'source': copy.deepcopy(item.get('source')),
                      'mappingFingerprint': item.get('mappingFingerprint'),
                      'unitFingerprint': item.get('unitFingerprint'),
                      'savedListPolicy': saved_policy,
                      'savedListAccessRule': S.access_rule(request, item.get('audienceOrigins', []),
                                                         target, item.get('unitFingerprint'), now=now),
                      'audienceOrigins': copy.deepcopy(item.get('audienceOrigins', [])),
                      'resourceOrigins': copy.deepcopy(resource_origins),
                      'resourceScope': copy.deepcopy(resource_scope),
                      'request': request, 'sectionsFingerprint': I.digest(sections),
                      'childCounts': {c: len(sections[c]) for c in C.CHILDREN},
                      'requiredBeforeExecution': copy.deepcopy(item['requiredChecks']),
                      'nativeCreationContract': D.creation_contract(request, saved_policy),
                      'dependencyRequirements': D.requirements(request, saved_policy, creation=D.creation_contract(request, saved_policy)),
                      'postSubmissionRequirements': D.post_submission_requirements(request, saved_policy, creation=D.creation_contract(request, saved_policy)),
                      'requiredAfterCreation': copy.deepcopy(item.get('postCreationChecks', [])),
                      'optionalMatchingBehaviorChecks': copy.deepcopy(item.get('optionalMatchingBehaviorChecks', []))})
    for unit in units:
        diagnostics = D.native_file_diagnostics(unit['request'])
        if diagnostics:
            unit['nativeFileDiagnostics'] = diagnostics
    proposal = {'schemaVersion': 1, 'version': version, 'target': copy.deepcopy(target),
                'context': copy.deepcopy(context), 'sourceFingerprint': mapping['proposalFingerprint'],
                'units': units, 'unselected': [
                    {'profileKey': p.get('profileKey'), 'status': p.get('status'), 'message': p.get('message')}
                    for p in profiles if p.get('profileKey') not in selected_keys],
                'createdAt': now, 'executionEnabled': False,
                'effects': ['Create selected profiles and children through Core Data Loader',
                            'Fusion may start recommendation processing after creation'],
                'approvalOwner': 'core.data-loader', 'additionalESSJobs': [],
                'verificationPolicy': Verification.plan(),
                'automaticRetry': False}
    if any(a.get('input', {}).get('method') in ('Person number list', 'Person email list')
           and a.get('input', {}).get('representation', 'expanded_people') == 'expanded_people'
           for u in units for a in u['audienceOrigins']):
        proposal['effects'].append('Selected list representation expands to fixed individual Person criteria; no native list file is uploaded')
    if any(a.get('input', {}).get('representation') == 'native_file' for u in units for a in u['audienceOrigins']):
        proposal['effects'].append('Native file remains one list criterion with its original bytes; attachment linkage and effective membership require separate verification')
    if any(c['sourceType'] == 'ORA_ANALYSIS' for unit in units for c in unit['request']['profileCriteria']):
        proposal['effects'].append('Fusion resolves or creates the internal Analysis destination for each exact report name')
    if any(c['sourceType'] == 'ORA_FILTERED_LIST' for unit in units for c in unit['request']['profileCriteria']):
        proposal['effects'].append('Fusion evaluates saved-list membership during processing; native count/overlap are unknown and strict evidence is a time-bound snapshot, never a fixed person list')
    proposal['fingerprint'] = fingerprint(proposal)
    return validate(proposal)


def _original_binding(proposal, unit, original, current):
    """Bind a recovery read to supplied original evidence; never grant approval."""
    C.require(isinstance(original, dict) and isinstance(current, dict),
              'Recovery requires the original receipt and refreshed evidence')
    for receipt in (original, current):
        C.require(receipt.get('proposalFingerprint') == proposal['fingerprint']
                  and receipt.get('target') == proposal['target'] and receipt.get('attempted') is True,
                  'Recovery receipt belongs to another proposal, target or attempt')
    request_id = C.identifier(original.get('requestId'), 'original requestId')
    C.require(C.identifier(current.get('requestId'), 'requestId') == request_id,
              'Recovery changed the original load request; do not replay')
    old_identity = original.get('identityEvidence')
    if old_identity is not None:
        new_identity = current.get('identityEvidence')
        C.require(isinstance(old_identity, dict) and isinstance(new_identity, dict)
                  and old_identity.get('dataSetId') == new_identity.get('dataSetId'),
                  'Recovery changed or omitted the original identity dataset')
        old_resolved, new_resolved = C.resolve_identity(old_identity), C.resolve_identity(new_identity)
        C.require(old_resolved == new_resolved and old_resolved['importKey'] == unit['profileKey'],
                  'Recovery changed the original resolved root identity')
    old_actual = original.get('actual')
    if old_actual is not None:
        verified = C.verify(unit['request'], old_actual, old_identity)
        C.require(not {'recommendationProfileId', 'recommendationProfileNumber'} & set(verified['mismatches']),
                  'Original readback did not establish a profile identity')
        new_actual = current.get('actual')
        if new_actual is not None:
            C.require(isinstance(new_actual, dict) and all(new_actual.get(k) == old_actual.get(k) for k in
                          ('recommendationProfileId', 'recommendationProfileNumber')),
                      'Recovery changed the originally observed profile identity')
    return request_id


def recover(proposal, original_receipts, receipts):
    """Reconcile refreshed evidence against original receipts, without network I/O."""
    C.require(isinstance(original_receipts, dict), 'Original receipts are required for recovery')
    return reconcile(proposal, receipts, original_receipts=original_receipts)


def reconcile(proposal, receipts, *, original_receipts=None):
    """Reconcile supplied receipt/readback evidence; preserve partial successes."""
    validate(proposal)
    C.require(isinstance(receipts, dict), 'Expected receipts by selected profile key')
    units = {u['profileKey']: u for u in proposal['units']}
    C.require(set(receipts) <= set(units), 'Unselected receipt; do not extend approved scope')
    if original_receipts is not None:
        C.require(isinstance(original_receipts, dict) and set(original_receipts) <= set(units),
                  'Unselected or malformed original receipts')
    results = []
    for key, unit in units.items():
        row = {'profileKey': key, 'source': unit.get('source'), 'status': 'Outcome unknown',
               'automaticRetry': False, 'nextAction': 'Recover original Core receipt and exact readback; do not replay'}
        if any(r['mode'] == 'native' for r in unit.get('savedListPolicy', {}).get('criteria', [])):
            # Configuration reconciliation is not a destination/delivery reader.
            if 'savedListAccessRule' in unit:
                # Historical preparation basis, never a renewed current grant.
                row['selectionAccessAtPreparation'] = copy.deepcopy(unit['savedListAccessRule'])
            if unit.get('nativeCreationContract') is not None:
                row['verificationScope'] = copy.deepcopy(unit['nativeCreationContract'])
            row['membershipStatus'] = 'unverified'
            row['recommendationOutcomeStatus'] = 'unverified'
            row['postSubmissionRequirements'] = copy.deepcopy(unit['postSubmissionRequirements'])
        if 'nativeFileDiagnostics' in unit:
            row['nativeFileDiagnostics'] = copy.deepcopy(unit['nativeFileDiagnostics'])
            row['membershipStatus'] = 'unverified'
            row['recommendationOutcomeStatus'] = 'unverified'
        results.append(row)
        try:
            receipt = receipts.get(key)
            if original_receipts is not None:
                # Retain the original ID in diagnostics even if refreshed evidence differs.
                original = original_receipts.get(key)
                if isinstance(original, dict) and 'requestId' in original:
                    row['requestId'] = C.identifier(original['requestId'], 'original requestId')
                _original_binding(proposal, unit, original, receipt)
                row['receiptBinding'] = 'original_request_preserved'
            if receipt is None:
                continue
            C.require(isinstance(receipt, dict) and set(receipt) <= {
                'proposalFingerprint', 'target', 'requestId', 'loadStatus', 'attempted',
                'actual', 'identityEvidence', 'processing', 'reuseConfirmed'}, 'Malformed receipt')
            C.require(receipt.get('proposalFingerprint') == proposal['fingerprint'] and receipt.get('target') == proposal['target'],
                      'Receipt is bound to a different proposal or target')
            C.require(type(receipt.get('attempted')) is bool, 'Explicit attempt state required')
            if 'requestId' in receipt:
                row['requestId'] = C.identifier(receipt['requestId'], 'requestId')
            actual = receipt.get('actual')
            if not receipt['attempted'] and receipt.get('reuseConfirmed') is not True:
                row.update(status='Blocked', nextAction='Review the not-attempted unit and create a new Core preview')
                continue
            if actual is not None:
                result = C.verify(unit['request'], actual, receipt.get('identityEvidence'))
                if {'recommendationProfileId', 'recommendationProfileNumber'} & set(result['mismatches']):
                    row.update(mismatches=result['mismatches'], failureClass='input validation',
                               message='Readback identity differs; persistence for the requested root is unverified')
                    continue
                row['persistence'] = result
                if result['status'] != 'passed':
                    child_mismatches = set(C.CHILDREN) | {child + '.count' for child in C.CHILDREN}
                    status = 'Partially persisted' if set(result['mismatches']) <= child_mismatches else 'Persistence mismatch'
                    row.update(status=status, nextAction='Reconcile root and every child before any new proposal')
                    continue
                if not receipt['attempted']:
                    row.update(status='Already exists/no change', nextAction='No write; exact reuse was explicitly selected')
                    continue
                if receipt.get('loadStatus') != 'SUCCESS' or 'requestId' not in row:
                    row['nextAction'] = 'Persistence observed; recover original successful load receipt before claiming creation'
                    continue
                row.update(status='Created', nextAction='Verify automatic processing and supported recipient results through Core REST; '
                           'report unavailable checks as unverified. No UI or process-log collection without an explicit deeper-diagnostics request')
                process = receipt.get('processing')
                if process is not None:
                    C.require(isinstance(process, dict) and set(process) == {'requestId', 'state'}, 'Malformed process evidence')
                    C.identifier(process['requestId'], 'process requestId')
                    row['processing'] = copy.deepcopy(process)
                    if process['state'] not in ('SUCCEEDED', 'WARNING', 'ERROR', 'FAILED', 'CANCELED'):
                        row['status'] = 'Pending processing'
                continue
            if receipt.get('loadStatus') == 'FAILED' and 'requestId' in row:
                row.update(status='Failed', nextAction='Inspect load errors and partial persistence before any newly approved retry')
        except (C.ContractError, KeyError, TypeError, ValueError) as exc:
            row.update(status='Outcome unknown', failureClass='input validation',
                       message=str(exc) if isinstance(exc, C.ContractError) else 'Malformed receipt evidence')
    failed_process = lambda r: r.get('processing', {}).get('state') in ('WARNING', 'ERROR', 'FAILED', 'CANCELED')
    complete = all(r['status'] in ('Created', 'Already exists/no change') and not failed_process(r) for r in results)
    return {'status': 'reconciled' if complete else 'needs_attention', 'results': results,
            'errors': [r for r in results if r['status'] not in ('Created', 'Already exists/no change', 'Pending processing') or failed_process(r)],
            'exitCode': 0 if complete else 1, 'liveReady': False, 'automaticRetry': False,
            'verificationPolicy': Verification.plan()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('build', 'reconcile', 'recover'))
    parser.add_argument('--input', required=True)
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            data = json.load(stream)
        result = {'build': build, 'reconcile': reconcile, 'recover': recover}[args.command](**data)
        print(json.dumps(result, indent=2))
        return result.get('exitCode', 0)
    except (C.ContractError, KeyError, TypeError, ValueError, OSError):
        print(json.dumps({'status': 'blocked', 'failureClass': 'input validation', 'liveReady': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
