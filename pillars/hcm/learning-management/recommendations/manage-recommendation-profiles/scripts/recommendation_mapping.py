#!/usr/bin/env python3
"""Assess bounded business-to-loader mapping using supplied reference evidence.

Outputs are local candidates, never approved payloads or live readiness. The
calling route must independently obtain and qualify reference/template evidence.
"""
import argparse
import copy
import json
from zoneinfo import ZoneInfo

import recommendation_contract as C
import recommendation_dependencies as DEP
import recommendation_intake as I
import recommendation_audiences as A
import recommendation_variants as V
import recommendation_saved_audiences as S
import recommendation_defaults as D
import recommendation_matching as MC

AUDIENCE_TYPES = {'Person': 'ORA_PERSON', 'Worker assignment filtered list': 'ORA_FILTERED_LIST',
                  'Organization': 'ORA_ORGANIZATION', 'User group': 'ORA_LEARNING_ORGANIZATION',
                  'Directs': 'ORA_DIRECTS', 'Job': 'ORA_JOB', 'Position': 'ORA_POSITION'}


def unit_fingerprint(unit):
    return I.digest({k: unit.get(k) for k in ('profileKey', 'effective', 'selections', 'audiences', 'matching')})


def lookup(proof, meaning):
    C.require(isinstance(proof, dict) and set(proof) == {'meaning', 'code'} and proof['meaning'] == meaning,
              'Lookup mapping does not match the exact business value')
    return C.text(proof['code'], 'lookup code')


def map_unit(unit, evidence, context):
    C.require(unit.get('status') == 'local_ready' and not unit.get('errors'), 'Profile is not locally valid')
    C.require(isinstance(evidence, dict) and set(evidence) - {'matching', 'matchingPrerequisites', 'resourceScope'} == {'unitFingerprint', 'environment', 'context', 'sourceReference', 'lookups', 'dates', 'resources', 'audiences'},
              'Expected bounded reference evidence without extra mappings')
    C.require(evidence['unitFingerprint'] == unit_fingerprint(unit), 'Reference evidence belongs to different profile input')
    C.require(evidence['context'] == context, 'Reference evidence context is stale or different')
    C.text(evidence['environment'], 'environment'); C.text(evidence['sourceReference'], 'sourceReference')
    effective = copy.deepcopy(unit['effective'])
    selections = [c['selection'] for c in unit['selections']]
    audiences = [c['audience'] for c in unit['audiences']]
    # Reassess semantic input; a caller-supplied local_ready flag alone is insufficient.
    reassessed = I.assess({'operation': 'create', 'context': context, 'profiles': [{
        **effective, 'profileKey': unit['profileKey'], 'include': 'Yes', 'selections': selections,
        'audiences': audiences, 'matching': {k: v['input'] for k, v in unit.get('matching', {}).items()}}]})
    C.require(reassessed['status'] == 'local_ready', 'Semantic reassessment failed')
    automatic = effective['type'] == 'resources'
    objective = effective['type'] == 'objectives'
    C.require(effective['type'] in ('specific', 'resources', 'objectives'), 'Unsupported profile type')
    recommenders = (list(selections) if objective else
                    [s for s in selections if s.get('kind') == 'Resource recommender'] if automatic else [])
    if automatic:
        C.require(all(a['method'] in I.AUTOMATIC_AUDIENCES for a in audiences), 'Unsupported automatic audience')
        selections = [s for s in selections if s.get('kind') == 'Resource type']
    C.require('notes' not in effective, 'Recipient notes mapping is unresolved; preserve input and stop')
    lookups = evidence['lookups']
    expected_lookup_fields = {'recommendAs'} | ({'recommenders'} if automatic or objective else {'category'}) | ({'priority'} if 'priority' in effective else set())
    C.require(isinstance(lookups, dict) and set(lookups) == expected_lookup_fields, 'Incomplete or extra lookup mapping')
    profile = {'recommendationProfileTitle': effective['name'], 'recommendationProfileType': C.OBJECTIVE if objective else C.RESOURCE if automatic else C.SPECIFIC,
               'dataSecurityPrivilege': D.ADMIN_PRIVILEGE, 'recommendAs': lookup(lookups['recommendAs'], effective['recommendAs']),
               'processingRule': {'One time': 'ORA_WLF_RECOM_PRULE_ONE_TIME', 'Recurring': 'ORA_WLF_RECOM_PRULE_RECURRING'}[effective['processingRule']]}
    if 'summary' in effective:
        profile['recommendationDescription'] = effective['summary']
    if 'comments' in effective:
        profile['recommendationComments'] = effective['comments']
    # Recomputed applicability is authoritative; never trust cached matching effects.
    matching = reassessed['units'][0]['matching']
    proofs = evidence.get('matching', {})
    C.require(isinstance(proofs, dict) and set(proofs) == set(matching),
              'Every applicable matching switch needs an exact effective value and default basis')
    for switch, effect in matching.items():
        proof = proofs[switch]
        C.require(isinstance(proof, dict) and set(proof) == {'value', 'code', 'basis'},
                  'Malformed matching evidence')
        C.require(proof['value'] in ('Yes', 'No') and proof['code'] == {'Yes': 'Y', 'No': 'N'}[proof['value']],
                  'Matching value/code mismatch')
        C.text(proof['basis'], 'matching source basis')
        C.require(not effect['input'] or effect['input'] == proof['value'],
                  'Effective switch contradicts explicit user input')
        profile[C.MATCHING_FIELDS[switch]] = proof['code']
    if 'priority' in effective:
        profile['priority'] = lookup(lookups['priority'], effective['priority'])
    dates = evidence['dates']
    expected_dates = {'startDate'} | ({'stopDate'} if 'stopDate' in effective else set())
    C.require(isinstance(dates, dict) and set(dates) == expected_dates, 'Explicit date transport mapping required')
    zone = ZoneInfo(context['timeZone'])
    for name, value in dates.items():
        parsed = C.date(value, name)
        local = parsed.astimezone(zone)
        C.require(local.date().isoformat() == effective[name] and local.time().isoformat() == '00:00:00',
                  'Mapped date must preserve the requested calendar day at local midnight')
        profile[name] = value
    mapped_resources, mapped_audiences, audience_origins, resource_origins = [], [], [], []
    for rows, inputs, output, kind in ((evidence['resources'], selections, mapped_resources, 'resource'),
                                       (evidence['audiences'], audiences, mapped_audiences, 'audience')):
        C.require(isinstance(rows, list) and len(rows) == len(inputs), 'Reference mapping count mismatch')
        remaining = list(inputs)
        for row in rows:
            C.require(isinstance(row, dict) and isinstance(row.get('input'), dict), 'Malformed resolved reference')
            if kind == 'resource' and 'discovery' in row:
                if row.get('input', {}).get('resourceType') == 'Career Roles':
                    import recommendation_career_roles as discovery
                else:
                    import recommendation_item_discovery as discovery
                C.require(not (automatic or objective) and set(row) == {'input', 'discovery'}
                          and row['input'] in remaining, 'Foreign or duplicate resource discovery evidence')
                scope = evidence.get('resourceScope')
                C.require(isinstance(scope, dict) and scope.get('environment') == evidence['environment'],
                          'Current resource scope required')
                resource_index = selections.index(row['input'])
                item = discovery.qualify_resource(row['input'], row['discovery'], scope,
                                                 unit_fingerprint(unit), resource_index)
                remaining.remove(row['input'])
                output.append(item)
                resource_origins.append({'input': copy.deepcopy(row['input']),
                    'discovery': copy.deepcopy(row['discovery']), 'criterion': item, 'index': resource_index,
                    'position': len(output) - 1})
                continue
            if kind == 'audience' and row['input'].get('method') == S.METHOD:
                native = S.assurance(row['input']) == 'native'
                C.require(set(row) == ({'input', 'selection'} if native else {'input', 'evaluation'}) and row['input'] in remaining,
                          'Saved lists require complete evaluated membership, not only a definition or ID')
                remaining.remove(row['input'])
                evaluation = row['selection'] if native else row['evaluation']
                C.require(isinstance(evaluation, dict) and isinstance(evaluation.get('scope'), dict),
                          'Malformed saved-list evaluation')
                C.require(evaluation['scope'].get('environment') == evidence['environment']
                          and evaluation['scope'].get('inputFingerprint') == unit_fingerprint(unit),
                          'Saved-list evaluation belongs to another target or input')
                resolved = (S.qualify_native if native else S.qualify)(row['input'], evaluation, now=evaluation.get('checkedAt'))
                item = {'sourceType': resolved['sourceType'], 'sourceId': resolved['id']}
                output.append(item)
                audience_origins.append({'criterion': item, 'input': row['input'],
                                         ('selection' if native else 'membership'): resolved['selection' if native else 'membership']})
                continue
            if kind == 'audience' and isinstance(row.get('input'), dict) and row['input'].get('method') in A.LIST_FIELDS:
                C.require(not (automatic or objective) and row['input'] in remaining, 'Person lists require a specific profile and exact input')
                remaining.remove(row['input'])
                if row['input'].get('representation') == 'native_file':
                    import recommendation_native_files as native
                    item = native.criterion(row['input'], row)
                    output.append(item)
                    audience_origins.append({'criterion': item, 'input': row['input'],
                                             'nativeFile': {'filename': row['nativeFile']['FileName'],
                                                            'sha256': row['sha256'], 'personCount': len(row['members'])}})
                    continue
                person_rows = A.person_rows(row['input'], row)
                C.require(len(output) + len(person_rows) <= A.MAX_PEOPLE, 'Expanded audience exceeds the per-profile bound')
                for position, item in enumerate(person_rows, 1):
                    output.append(item)
                    audience_origins.append({'criterion': item, 'input': row['input'],
                                             'entryPosition': position,
                                             'entryReference': row['members'][position - 1]['reference']})
                    if 'attachment' in row:
                        attachment = row['attachment']
                        audience_origins[-1]['attachment'] = {
                            'filename': attachment['filename'], 'sha256': attachment['sha256'],
                            **attachment['entries'][position - 1]['location']}
                continue
            if kind == 'audience' and isinstance(row.get('input'), dict) and row['input'].get('method') == 'Analysis report criteria':
                C.require(row['input'] in remaining, 'Foreign or duplicate Analysis reference')
                remaining.remove(row['input'])
                if 'catalog' in row:
                    import recommendation_analysis as analysis
                    item = analysis.criterion(row['input'], row, environment=evidence['environment'],
                                              input_fingerprint=unit_fingerprint(unit))
                else:
                    item = A.analysis_row(row['input'], row)
                output.append(item)
                audience_origins.append({'criterion': item, 'input': row['input']})
                if 'catalog' in row:
                    audience_origins[-1]['catalogSelection'] = copy.deepcopy(row['catalog'])
                continue
            career = kind == 'resource' and not (automatic or objective) and row.get('input', {}).get('resourceType') == 'Career Roles'
            hierarchy = kind == 'audience' and row.get('input', {}).get('method') in {'Organization', 'Directs'}
            expected = ({'input', 'objectCategory'} if automatic or objective else
                        {'input', 'id', 'identityType'} if career else {'input', 'id'}) if kind == 'resource' else {'input', 'id', 'sourceType'}
            if hierarchy:
                expected = expected | {'identityType'}
            C.require(set(row) == expected and row['input'] in remaining, 'Foreign, duplicate or unsupported reference mapping')
            remaining.remove(row['input'])
            if kind == 'resource' and (automatic or objective):
                expected_category = (V.OBJECTIVES[row['input']['choice']][1] if objective else
                                     V.RESOURCE_CATEGORIES[row['input']['resourceType']])
                C.require(row['objectCategory'] == expected_category, 'Resource type/category mismatch')
                output.append({'objectCategory': row['objectCategory']})
                continue
            identity = C.identifier(row['id'], kind + ' ID')
            if kind == 'resource':
                if career:
                    C.require(row['identityType'] == 'JobProfileId', 'Career Roles use Job Profile IDs, never worker JobIds')
                output.append({'objectCategory': V.RESOURCE_CATEGORIES[row['input']['resourceType']], 'objectId': identity})
            else:
                method = row['input']['method']
                C.require(method in AUDIENCE_TYPES and row['sourceType'] == AUDIENCE_TYPES[method], 'Audience method/provider mismatch')
                if hierarchy:
                    C.require(row['identityType'] == 'ManagerPersonId',
                              'Organization and Directs use manager PersonId, never department or organization IDs')
                output.append({'sourceType': row['sourceType'], 'sourceId': identity})
                audience_origins.append({'criterion': output[-1], 'input': row['input']})
        if kind == 'resource' and objective:
            output[:] = list({I.digest(r): r for r in output}.values())
        elif kind == 'audience' and any(a['method'] in A.LIST_FIELDS for a in audiences):
            # Explicit person lists are a fixed union; preserve all contributing
            # business references while emitting each identical criterion once.
            distinct = {}
            for r in output:
                key = I.digest(r)
                C.require(key not in distinct or r['sourceType'] == 'ORA_PERSON',
                          'Distinct nonperson references resolve to duplicate target records')
                distinct[key] = r
            output[:] = list(distinct.values())
        else:
            C.require(len({I.digest(r) for r in output}) == len(output), 'Distinct references resolve to duplicate target records')
    C.require(len(mapped_audiences) <= A.MAX_PEOPLE, 'Expanded audience exceeds the per-profile bound')
    C.require(('resourceScope' in evidence) == bool(resource_origins),
              'Resource scope requires sealed discovery evidence')
    for origin in audience_origins:
        source = next(a for a in unit['audiences'] if a['audience'] == origin['input'])
        origin['sourceRows'] = copy.deepcopy(source.get('sourceRows', []))
        origin['source'] = copy.deepcopy(source.get('source'))
    if automatic or objective:
        proofs = lookups['recommenders']
        C.require(isinstance(proofs, list) and len(proofs) == len(recommenders), 'Recommender mapping count mismatch')
        remaining = [s['choice'] for s in recommenders]
        mapped_recommenders = []
        for proof in proofs:
            C.require(isinstance(proof, dict) and proof.get('meaning') in remaining, 'Foreign or duplicate recommender mapping')
            meaning = proof['meaning']; remaining.remove(meaning)
            code = lookup(proof, meaning)
            if objective:
                C.require(code == V.OBJECTIVES[meaning][0], 'Objective lookup differs from the qualified source contract')
            elif any(r['objectCategory'] != 'LEARNING_ITEMS' for r in mapped_resources):
                C.require(code == V.RESOURCE_CODES[meaning], 'Additional resource lookup differs from the qualified source contract')
            mapped_recommenders.append({'recommendationCategory': code})
        C.require(len({r['recommendationCategory'] for r in mapped_recommenders}) == len(mapped_recommenders),
                  'Distinct recommenders resolve to duplicate codes')
    else:
        mapped_recommenders = [{'recommendationCategory': lookup(lookups['category'], effective['category'])}]
    request = {'operation': 'create', 'importKey': unit['profileKey'], 'profile': profile,
               'profileCriteria': mapped_audiences,
               'recommenderConfig': mapped_recommenders,
               'resourceConfig': mapped_resources}
    current_role = (automatic or objective) and any(
        r['recommendationCategory'] in V.CURRENT_ROLE_POPULARITY_CODES
        for r in mapped_recommenders)
    current_role = current_role or (automatic and any(
        r['choice'] in V.CURRENT_ROLE_POPULARITY_CHOICES for r in recommenders))
    C.require(not (current_role and any(a['sourceType'] == 'ORA_LEARNING_ORGANIZATION'
                                       for a in mapped_audiences)),
              'Current-role popularity/trending with a User group is not qualified: role category resolution is unverified; '
              'the inspected Fusion query omits this audience mapping. Resolve and requalify before preview.')
    saved_policy = S.policy(request, audience_origins)
    sections = C.prepare(request)
    matching_qualification = None
    if matching:
        try:
            matching_qualification = MC.qualify_site(evidence.get('matchingPrerequisites'),
                environment=evidence['environment'], context=context, fingerprint=unit_fingerprint(unit))
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            raise C.ContractError('Matching prerequisite: ' + str(exc)) from exc
    else:
        C.require('matchingPrerequisites' not in evidence, 'Matching prerequisite evidence is inapplicable')
    return {'status': 'mapped_locally', 'liveReady': False, 'request': request, 'sections': sections,
            'matchingQualification': matching_qualification,
            'savedListPolicy': saved_policy,
            'nativeCreationContract': DEP.creation_contract(request, saved_policy),
            'dependencyRequirements': DEP.requirements(request, saved_policy, creation=DEP.creation_contract(request, saved_policy)),
            'postCreationChecks': [
                'Receipt-bound identity and full child readback; verify saved settings and observe '
                'normal loader and automatic processing through the declared Core routes.'] + ([
                'Learning-item identity is verified for profile preparation, not delivery. Report inactive/unavailable '
                'resource and recipient access/engagement outcomes during processing; attribution and effective '
                'profile options control recipient exclusions. A saved profile does not prove recommendations were created.']
                if resource_origins else []) + (
                V.objective_outcome_checks([s['choice'] for s in recommenders]) if objective else []) + ([
                'Verify the persisted exact Analysis criterion and observe processing through the declared Core routes; '
                'report access, evaluated membership and delivery remain unverified unless supported current evidence establishes them. '
                'Surface known report/access/processing failures; never infer recipients from configuration or processing success.']
                if any(a['method'] == 'Analysis report criteria' for a in audiences) else []) + ([
                'Observe destination membership, effective job-profile relation-type-2 coverage and current-role recommendation outcomes '
                'after processing under the effective principal/security context; missing evidence remains unverified, not passed.']
                if current_role and any(DEP.native_current_role(a['sourceType'], i, saved_policy) for i, a in enumerate(mapped_audiences)) else []),
            'optionalMatchingBehaviorChecks': MC.behavior_checks(profile) if matching else [],
            'audienceOrigins': copy.deepcopy(audience_origins),
            'resourceOrigins': copy.deepcopy(resource_origins),
            'resourceScope': copy.deepcopy(evidence.get('resourceScope')),
            'unitFingerprint': unit_fingerprint(unit), 'mappingFingerprint': I.digest({'request': request, 'evidence': evidence}),
            'evidenceStatus': 'supplied_not_live_verified', 'environment': evidence['environment'],
            'requiredChecks': ['Current route, administrator privilege and registered template',
                               'Fresh authoritative lookups, reference identities, stage-specific save requirements and date semantics',
                               'Exact immutable Core preview and approval'] + (
                                   MC.required_checks(profile) if matching else []) + (
                                   V.objective_checks([s['choice'] for s in recommenders]) if objective else []) + (
                                   ['Verify active Career Role Job Profile identity, profile code, recipient access and existing career-interest engagement.']
                                   if not objective and any(r['objectCategory'] == 'CAREER_ROLES' for r in mapped_resources) else []) + (
                                   ['Verify every selected resource consumer is enabled on target and each recommender/resource pair is supported; '
                                    'check category-specific access, activity and existing engagement.']
                                   if automatic and any(r['objectCategory'] != 'LEARNING_ITEMS' for r in mapped_resources) else []) + (
                                   ['Refresh every expanded person reference using the Learning Audience reader, including its email-to-ID recheck; '
                                    'approve the fixed person union and preserve its provenance.']
                                   if any(a['method'] in A.LIST_FIELDS for a in audiences) else []) + (
                                   ['Validate the exact Analysis reportName and ORA_ANALYSIS fields against the current registered template; '
                                    'retain administrator and Analysis-selection privilege checks. '
                                    'Fusion may create its internal report destination. No report or audience is created by local mapping.']
                                   if any(a['method'] == 'Analysis report criteria' for a in audiences) else []) + (
                                   ['Qualify saved-list extraction transport, terminal response and administrator security on target; '
                                    'review evaluated members while preserving the dynamic list criterion. Processing may re-evaluate membership.']
                                   if any(a['method'] == S.METHOD and S.assurance(a) == 'strict' for a in audiences) else []) + (
                                   ['Qualify Recommendations-specific selection access, exact active list and supported native observation routes; '
                                    'advance count and overlap remain unknown. Refresh definition/access before Core approval.']
                                   if any(a['method'] == S.METHOD and S.assurance(a) == 'native' for a in audiences) else []) + (
                                   ['Verify an effective job-profile relationship for every current-role recipient; '
                                    'worker JobId alone is insufficient. Missing or incomplete evidence blocks preview.']
                                   if current_role and any(not DEP.native_current_role(a['sourceType'], i, saved_policy) for i, a in enumerate(mapped_audiences)) else [])}


def assess_batch(assessment, evidence):
    C.require(isinstance(assessment, dict) and isinstance(evidence, dict), 'Expected assessment and reference evidence')
    C.require(set(evidence) == {'proposalFingerprint', 'environment', 'profiles'}, 'Malformed batch reference evidence')
    C.require(evidence['proposalFingerprint'] == assessment.get('proposalFingerprint'), 'Evidence is bound to a different proposal')
    C.text(evidence['environment'], 'environment')
    C.require(isinstance(evidence['profiles'], dict), 'Expected reference evidence by profile key')
    profiles = assessment.get('profiles')
    C.require(isinstance(profiles, list), 'Expected profile units')
    selected_keys = [u.get('profileKey') for u in profiles if u.get('status') != 'excluded']
    C.require(set(evidence['profiles']) <= set(selected_keys), 'Evidence contains unrelated profile keys')
    counts = {key: selected_keys.count(key) for key in selected_keys}
    outcomes = []
    for unit in profiles:
        if unit.get('status') == 'excluded':
            continue
        result = {'profileKey': unit.get('profileKey'), 'source': unit.get('source'), 'status': 'blocked', 'liveReady': False}
        try:
            C.require(not assessment.get('issues'), 'Unassigned workbook issues require correction before mapping')
            C.require(counts[unit.get('profileKey')] == 1, 'Duplicate selected profile key')
            proof = evidence['profiles'].get(unit.get('profileKey'))
            C.require(isinstance(proof, dict) and proof.get('environment') == evidence['environment'], 'Missing or wrong-environment reference evidence')
            result.update(map_unit(unit, proof, assessment['context']))
        except (C.ContractError, I.IntakeError, ValueError, TypeError, KeyError) as exc:
            result['message'] = str(exc) if isinstance(exc, (C.ContractError, I.IntakeError)) else 'Malformed mapping evidence'
        outcomes.append(result)
    return {'status': 'mapped_locally' if outcomes and all(r['status'] == 'mapped_locally' for r in outcomes) else 'needs_correction',
            'liveReady': False, 'proposalFingerprint': assessment.get('proposalFingerprint'), 'profiles': outcomes,
            'environment': evidence['environment'], 'context': copy.deepcopy(assessment['context']),
            'withdrawalsMapped': False, 'scope': 'Separate local create candidates; no combined load, approval, template check or target verification'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private JSON with assessment and evidence')
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    try:
        with open(args.input) as stream: data = json.load(stream)
        result = assess_batch(data['assessment'], data['evidence'])
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'mapped_locally' else 1
    except (C.ContractError, I.IntakeError, ValueError, TypeError, KeyError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'failureClass': 'input validation', 'message': 'Invalid or stale mapping inputs'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
