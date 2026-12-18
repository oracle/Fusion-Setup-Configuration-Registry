#!/usr/bin/env python3
"""Assess normalized business intake locally; never resolve references or execute.

This format is an assessment contract, not a workbook parser or Fusion payload.
Supplied defaults and references remain unverified until the declared providers
check them. Passing this module is never live readiness or load approval.
"""
import argparse
import copy
from datetime import date
import hashlib
import json
from zoneinfo import ZoneInfo
import recommendation_matching as M

TYPES = {'specific', 'resources', 'objectives'}
RESOURCE_RECOMMENDERS = {
    'Career of interest gaps', 'Current role gaps', 'Skills being developed',
    'Manager-assigned skills', 'Popular with managers and peers',
    'Popular in careers of interest', 'Popular in current role',
    'Trending with managers and peers', 'Trending in careers of interest', 'Trending in current role',
}
OBJECTIVE_RECOMMENDERS = {
    'Career role recommendations', 'Skills popular in current role',
    'Skills popular in careers of interest', 'Skills popular with manager and peers',
    'Skills based on nonskill attributes on talent profile', 'Skills similar to skills on talent profile',
    'Skills based on current role gaps',
}
WORK_RECOMMENDERS = {'Skills based on your project', 'Skills based on code merges',
                     'Skills based on work tickets', 'Skills based on your work activity'}
AUTOMATIC_AUDIENCES = {'Worker assignment filtered list', 'Analysis report criteria',
                      'Organization', 'User group', 'Directs', 'Job', 'Position'}
PERSON_AUDIENCES = {'Person', 'Person number list', 'Person email list'}
MATCHING = set(M.FIELDS)
ROLE_GAPS = M.ROLE_GAPS
SKILL_GAPS = M.SKILL_GAPS
DETAILS = {'name', 'type', 'category', 'recommendAs', 'processingRule', 'startDate', 'stopDate',
           'summary', 'comments', 'priority', 'notes'}
PROFILE_FIELDS = DETAILS | {'profileKey', 'include', 'selections', 'audiences', 'matching'}


class IntakeError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise IntakeError(message)


def blank(value):
    return isinstance(value, str) and not value.strip()


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def choice_in(value, choices):
    return isinstance(value, str) and value in choices


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def assess(request):
    require(isinstance(request, dict), 'Expected an assessment object')
    require(set(request) <= {'operation', 'context', 'profiles', 'defaults'}, 'Unknown assessment fields')
    require(request.get('operation') == 'create', 'This intake only assesses creation; maintenance and withdrawal use separate contracts')
    context = request.get('context')
    require(isinstance(context, dict) and set(context) == {'operationDate', 'timeZone'}, 'Explicit operation date and timezone required')
    try:
        today = date.fromisoformat(context['operationDate'])
        ZoneInfo(context['timeZone'])
        require(today.isoformat() == context['operationDate'], 'Use YYYY-MM-DD operation date')
    except (ValueError, TypeError, KeyError) as exc:
        raise IntakeError('Invalid operation date/timezone') from exc
    profiles = request.get('profiles')
    require(isinstance(profiles, list) and bool(profiles), 'At least one profile input required')
    defaults = request.get('defaults', {})
    require(isinstance(defaults, dict), 'Defaults must be keyed by profile key')
    units, keys = [], {}
    for position, source in enumerate(profiles, 1):
        if not isinstance(source, dict):
            units.append({'sourceProfileRow': position, 'profileKey': None,
                          'status': 'blocked', 'errors': [{'field': 'profile', 'message': 'Profile rows must be objects'}],
                          'warnings': [], 'defaultsApplied': {}, 'requiredReferenceChecks': [], 'effective': {}})
            continue
        unit = {'sourceProfileRow': position, 'profileKey': source.get('profileKey'),
                'status': 'excluded', 'errors': [], 'warnings': [], 'defaultsApplied': {},
                'requiredReferenceChecks': [], 'effective': {}}
        units.append(unit)
        def error(field, message):
            unit['errors'].append({'field': field, 'message': message})
        inclusion = source.get('include', '')
        if inclusion == 'No' or blank(inclusion):
            continue
        if inclusion != 'Yes':
            error('include', 'Use explicit Yes or No; blank means excluded')
            unit['status'] = 'blocked'
            continue
        unit['status'] = 'local_ready'
        key = source.get('profileKey')
        if not nonblank(key):
            error('profileKey', 'A unique local profile key is required')
        else:
            keys.setdefault(key, []).append(unit)
        unknown = set(source) - PROFILE_FIELDS
        for field in sorted(unknown):
            error(field, 'Unrecognized input; system IDs/numbers/statuses and unknown business fields cannot be silently mapped')
        effective = {k: copy.deepcopy(v) for k, v in source.items() if k in DETAILS}
        supplied_defaults = defaults.get(key, {}) if isinstance(key, str) else {}
        if not isinstance(supplied_defaults, dict):
            error('defaults', 'Expected field-level applicable default evidence')
            supplied_defaults = {}
        for field, proof in supplied_defaults.items():
            if field not in {'category', 'recommendAs', 'processingRule', 'stopDate', 'priority'}:
                error('defaults.' + field, 'This field is not eligible for this default mechanism')
                continue
            if field in effective and not blank(effective[field]):
                continue
            if not (isinstance(proof, dict) and proof.get('applicable') is True
                    and nonblank(proof.get('basis')) and nonblank(proof.get('value'))):
                error('defaults.' + field, 'Applicable default and its source basis are required')
                continue
            effective[field] = proof['value']
            unit['defaultsApplied'][field] = {'category': 'C3', 'basis': proof['basis'],
                                             'evidenceStatus': 'supplied_not_live_verified'}
        if 'startDate' not in effective or blank(effective['startDate']):
            effective['startDate'] = today.isoformat()
            unit['defaultsApplied']['startDate'] = {'category': 'C3', 'basis': 'Supplied operation date and timezone; recompute at execution'}
        for field in list(effective):
            if blank(effective[field]) and field in {'summary', 'comments', 'priority', 'notes', 'stopDate'}:
                del effective[field]
            elif not nonblank(effective[field]):
                error(field, 'Value must be text; explicit null/zero/false is not omission')
        for field in ('name', 'type', 'recommendAs', 'processingRule'):
            if not nonblank(effective.get(field)):
                error(field, 'Required input or an applicable proven default is missing (C1)')
        profile_type = effective.get('type')
        if not choice_in(profile_type, TYPES):
            error('type', 'Choose specific, resources or objectives')
        if not choice_in(effective.get('processingRule'), {'One time', 'Recurring'}):
            error('processingRule', 'Choose One time or Recurring; no universal tenant default')
        if profile_type == 'specific' and not nonblank(effective.get('category')):
            error('category', 'Specific resources require a category or applicable default')
        if choice_in(profile_type, {'resources', 'objectives'}) and 'category' in effective:
            error('category', 'Automatic categories come from selections; correct or explicitly remove this value')
        try:
            start = date.fromisoformat(effective['startDate'])
            if start.isoformat() != effective['startDate'] or start < today:
                error('startDate', 'Use a current/future YYYY-MM-DD date in the stated environment timezone')
            if 'stopDate' in effective:
                stop = date.fromisoformat(effective['stopDate'])
                if stop.isoformat() != effective['stopDate'] or stop < start:
                    error('stopDate', 'Use YYYY-MM-DD on or after Start Date')
        except (ValueError, TypeError):
            error('dates', 'Use date-only YYYY-MM-DD values; no inferred timezone conversions')
        if effective.get('processingRule') == 'Recurring' and 'stopDate' not in effective:
            unit['warnings'].append('Recurring without stop date; no schedule is created by assessment')
        if 'notes' in effective:
            unit['requiredReferenceChecks'].append('Verify separate Notes to Recipients mapping; never substitute comments')
        selections = source.get('selections')
        normalized = []
        if not isinstance(selections, list) or not selections:
            error('selections', 'At least one selection is required')
            selections = []
        seen = set()
        for index, selection in enumerate(selections, 1):
            field = 'selections.' + str(index)
            if not isinstance(selection, dict) or set(selection) - {'kind', 'resourceType', 'reference', 'choice'}:
                error(field, 'Invalid selection fields'); continue
            fingerprint = digest(selection)
            if fingerprint in seen:
                unit['warnings'].append(field + ': identical child row collapsed; source position retained')
                next(r for r in normalized if r['selection'] == selection)['sourceRows'].append(index)
                continue
            seen.add(fingerprint)
            normalized.append({'selection': copy.deepcopy(selection), 'sourceRows': [index]})
            kind = selection.get('kind')
            if profile_type == 'specific':
                if kind != 'Specific resource' or set(selection) != {'kind', 'resourceType', 'reference'}:
                    error(field, 'Specific profiles require resource type and existing reference only')
                if not choice_in(selection.get('resourceType'), {'Learning Items', 'Career Roles'}) or not nonblank(selection.get('reference')):
                    error(field, 'Select a supported specific resource type and existing business reference')
                # Known negative rule; all actual tenant pairings still need verification.
                if effective.get('category') == 'Career role recommendations' and selection.get('resourceType') != 'Career Roles':
                    error(field, 'Career role recommendations require Career Roles')
                if selection.get('resourceType') == 'Career Roles' and effective.get('category') != 'Career role recommendations':
                    error(field, 'Career Roles require the career-role category')
            elif profile_type == 'resources':
                if kind == 'Resource type':
                    if set(selection) != {'kind', 'resourceType'} or not choice_in(selection.get('resourceType'), {'Learning Items', 'Learning Topics', 'Journeys', 'Official Communities'}):
                        error(field, 'Unsupported automatic resource type or extraneous fields')
                elif kind == 'Resource recommender':
                    if set(selection) != {'kind', 'choice'} or not choice_in(selection.get('choice'), RESOURCE_RECOMMENDERS):
                        error(field, 'Unsupported resource recommender or extraneous fields')
                else:
                    error(field, 'Automatic resources require Resource type and Resource recommender rows')
            elif profile_type == 'objectives':
                choices = OBJECTIVE_RECOMMENDERS if kind == 'Objective recommender' else WORK_RECOMMENDERS if kind == 'Work-system recommender' else set()
                if set(selection) != {'kind', 'choice'} or not choice_in(selection.get('choice'), choices):
                    error(field, 'Objective profiles require a supported objective/work-system selection')
        if profile_type == 'resources':
            kinds = {s['selection']['kind'] for s in normalized if isinstance(s['selection'].get('kind'), str)}
            if not {'Resource type', 'Resource recommender'} <= kinds:
                error('selections', 'Automatic resource profiles need both a resource type and recommender')
        audiences = source.get('audiences')
        if not isinstance(audiences, list) or not audiences:
            error('audiences', 'Explicit audience boundary required; no default audience')
            audiences = []
        normalized_audiences = []
        for index, audience in enumerate(audiences, 1):
            field = 'audiences.' + str(index)
            if not isinstance(audience, dict) or set(audience) not in ({'method', 'reference'}, {'method', 'reference', 'representation'}, {'method', 'reference', 'audienceAssurance'}) or not nonblank(audience.get('reference')):
                error(field, 'Audience method and existing reference/list are required'); continue
            if 'audienceAssurance' in audience and (audience.get('method') != 'Worker assignment filtered list'
                    or not choice_in(audience['audienceAssurance'], {'native', 'strict'})):
                error(field, 'audienceAssurance is native or strict, only for saved worker lists'); continue
            # Missing assurance retains legacy strict semantics; never weaken old input.
            duplicate = next((a for a in normalized_audiences if a['audience'] == audience), None)
            if duplicate:
                duplicate['sourceRows'].append(index)
                unit['warnings'].append(field + ': identical child row collapsed; source position retained')
                continue
            normalized_audiences.append({'audience': copy.deepcopy(audience), 'sourceRows': [index]})
            method = audience['method']
            if 'representation' in audience:
                if not choice_in(method, {'Person number list', 'Person email list'}) or not choice_in(audience['representation'], {'native_file', 'expanded_people'}):
                    error(field, 'Representation is valid only for a typed person list: native_file or expanded_people')
                elif audience['representation'] == 'native_file':
                    if not audience['reference'].startswith('file:'):
                        error(field, 'native_file requires an exact registered file reference')
                    else:
                        unit['warnings'].append(field + ': native file requires resolved entries and current Recommendations attachment registration before execution')
            elif choice_in(method, {'Person number list', 'Person email list'}) and audience['reference'].lstrip().casefold().startswith('file:'):
                error(field, 'Choose list representation: native_file or explicitly expanded_people; a file must not silently become Person criteria')
            elif choice_in(method, {'Person number list', 'Person email list'}):
                unit['warnings'].append(field + ': legacy list representation expands to individual people; new file requests must explicitly select native_file or expanded_people')
            if not choice_in(method, AUTOMATIC_AUDIENCES | PERSON_AUDIENCES):
                error(field, 'Unknown audience method')
            elif profile_type == 'resources' and method in PERSON_AUDIENCES:
                error(field, 'Person and person-list methods are not allowed for automatic resources')
            elif profile_type == 'objectives' and method != 'User group':
                # Independently observed OBJECTIVE/CAREER_ROLES/ORA_JOB on the
                # target. This permits local preparation, never live execution
                # or an inferred matrix for the other objective recommenders.
                career_job = method == 'Job' and selections and all(
                    s == {'kind': 'Objective recommender', 'choice': 'Career role recommendations'}
                    for s in selections)
                # FaaS4's native form also supports this exact skill objective
                # with a manager's Directs. Other combinations stay unqualified.
                similarity_directs = method == 'Directs' and selections and all(
                    s == {'kind': 'Objective recommender', 'choice': 'Skills similar to skills on talent profile'}
                    for s in selections)
                if not (career_job or similarity_directs):
                    error(field, 'Objective audience requires User group, the qualified career-role Job mapping, '
                          'or the skill-similarity Directs mapping')
        matching = source.get('matching', {})
        if not isinstance(matching, dict):
            error('matching', 'Expected independent switches'); matching = {}
        recommenders = {s['selection']['choice'] for s in normalized if isinstance(s['selection'].get('choice'), str)}
        matching_effects = {}
        for switch, value in matching.items():
            if switch not in MATCHING:
                error('matching.' + switch, 'Unknown matching switch'); continue
            if not isinstance(value, str) or value not in {'', 'Yes', 'No'}:
                error('matching.' + switch, 'Use Yes, No or blank; null is not a default'); continue
            if profile_type != 'resources':
                error('matching.' + switch, 'Matching switches only apply to automatic resource profiles'); continue
            applicable = recommenders & (ROLE_GAPS if switch in M.ROLE_SWITCHES else SKILL_GAPS)
            if not applicable and value:
                error('matching.' + switch, 'Explicit switch is inapplicable to these recommenders')
            if applicable:
                matching_effects[switch] = {'input': value, 'appliesTo': sorted(applicable),
                                           'defaultResolutionRequired': value == ''}
        if profile_type == 'resources' and recommenders & SKILL_GAPS:
            for switch in sorted(MATCHING - set(matching)):
                applicable = recommenders & (ROLE_GAPS if switch in M.ROLE_SWITCHES else SKILL_GAPS)
                if applicable:
                    matching_effects[switch] = {'input': '', 'appliesTo': sorted(applicable), 'defaultResolutionRequired': True}
            unit['requiredReferenceChecks'].append('Confirm each applicable switch default, skills feature prerequisites, synonym behavior and resource restrictions')
            resource_types = {M.V.RESOURCE_CATEGORIES[s['selection']['resourceType']]
                              for s in normalized if isinstance(s['selection'].get('resourceType'), str)
                              and s['selection']['resourceType'] in M.V.RESOURCE_CATEGORIES}
            explicit = {M.FIELDS[k]: {'Yes': 'Y', 'No': 'N'}[v]
                        for k, v in matching.items() if k in M.FIELDS and isinstance(v, str) and v in ('Yes', 'No')}
            for issue in M.issues(explicit, resource_types,
                                  {M.V.RESOURCE_CODES[r] for r in recommenders if r in M.V.RESOURCE_CODES}):
                error('matching', issue)
        unit['effective'] = effective
        unit['selections'] = normalized
        unit['audiences'] = normalized_audiences
        unit['matching'] = matching_effects
        unit['requiredReferenceChecks'] += ['Resolve existing resources and audiences under administrator security',
            'Verify actual category/recommender/resource combination, tenant defaults and privileges',
            'Confirm current registered route, field mapping, exact proposal approval and readback']
        if profile_type == 'objectives':
            unit['requiredReferenceChecks'].append('Apply objective-prerequisites.md: qualify configuration and applicable summary history before preview; '
                                                   'verify processing separately and retain recipient outcomes as unverified without evidence. '
                                                   'Work-system external-input and current-role popularity gates remain mandatory.')
        if unit['errors']:
            unit['status'] = 'blocked'
    for key, duplicates in keys.items():
        if len(duplicates) > 1:
            for unit in duplicates:
                unit['errors'].append({'field': 'profileKey', 'message': 'Duplicate selected parent key; do not merge conflicting profile intent'})
                unit['status'] = 'blocked'
    selected = [u for u in units if u['status'] != 'excluded']
    ready = sum(u['status'] == 'local_ready' for u in selected)
    return {'status': 'local_ready' if selected and ready == len(selected) else 'needs_correction',
            'liveReady': False, 'inputFingerprint': digest(request), 'context': copy.deepcopy(context),
            'selectedProfileCount': len(selected), 'locallyReadyCount': ready,
            'blockedCount': len(selected) - ready, 'excludedCount': len(units) - len(selected), 'units': units,
            'scope': 'Local normalized intake only; defaults, references, eligibility, execution and approval unverified'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private normalized JSON; output may contain supplied business references')
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            result = assess(json.load(stream))
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'local_ready' else 1
    except (IntakeError, ValueError, TypeError, KeyError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'failureClass': 'input validation',
                          'message': 'Invalid intake structure, context or unsupported operation'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
