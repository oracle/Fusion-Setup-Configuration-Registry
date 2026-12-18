#!/usr/bin/env python3
"""Offline recommendation profile preparation and persistence verification.

No authentication, HTTP, submission, or approval state is owned here. Output
from prepare is an explicit sample input for Core's workbook generator.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from datetime import datetime
from urllib.parse import urlencode
import recommendation_variants as V
import recommendation_matching as M

ROOT = 'wlfRecommendationProfiles'
PATH = '/hcmRestApi/resources/11.13.18.05/' + ROOT
CHILDREN = ('profileCriteria', 'recommenderConfig', 'resourceConfig')
# The current registered template may expose this child beneath criteria.
# Retain its header when unused; native rows require separate schema qualification.
OPTIONAL_EMPTY_CHILDREN = ('personListAttachment',)
RESOURCE = 'ORA_WLF_RECOM_TYPE_RESOURCE'
SPECIFIC = 'ORA_WLF_RECOM_TYPE_SPECIFIC'
OBJECTIVE = 'ORA_WLF_RECOM_TYPE_OBJECTIVE'
CANCELLED = 'ORA_RECOM_PROFILE_CANCELLED'
MATCHING_FIELDS = M.FIELDS
ID_AUDIENCES = {'ORA_PERSON', 'ORA_FILTERED_LIST', 'ORA_JOB', 'ORA_POSITION',
                'ORA_ORGANIZATION', 'ORA_DIRECTS', 'ORA_LEARNING_ORGANIZATION'}
CREATE_FIELDS = {
    'recommendationProfileNumber', 'recommendationProfileTitle',
    'recommendationProfileType', 'recommendationDescription', 'priority',
    'processingRule', 'startDate', 'stopDate', 'recommendAs', 'dataSecurityPrivilege',
    'recommendationComments', *MATCHING_FIELDS.values(),
}
UPDATE_FIELDS = {
    'recommendationProfileTitle', 'recommendationDescription',
    'recommendationComments', 'recommendAs', 'startDate', 'stopDate', 'processingRule',
    'recommendationStatus', 'statusChangeComments', *MATCHING_FIELDS.values(),
}


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


def text(value, field):
    require(isinstance(value, str) and bool(value.strip()), field + ' must be nonblank text')
    require(not any(c in value for c in ('\n', '\r', '|', '\x00')), field + ' contains a loader delimiter or control character')
    return value


def identifier(value, field):
    require(isinstance(value, str) and re.fullmatch(r'[1-9][0-9]*', value) is not None,
            field + ' must be a positive decimal string; do not convert IDs to numbers')
    return value


def date(value, field):
    text(value, field)
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise ContractError(field + ' must be an ISO date/time') from exc
    require(parsed.tzinfo is not None, field + ' requires an explicit time zone')
    return parsed


def profile_identity(profile):
    require(isinstance(profile, dict), 'Expected an exact profile item')
    return identifier(profile.get('recommendationProfileId'), 'recommendationProfileId')


def read_path(number=None, *, profile_id=None):
    """Build one exact, escaped collection query; caller must paginate matches."""
    if profile_id is not None:
        require(number is None, 'Supply either profile ID or number, not both')
        return PATH + '/' + identifier(profile_id, 'recommendationProfileId') + '?' + urlencode({'expand': ','.join(CHILDREN)})
    number = text(number, 'profile number')
    return PATH + '?' + urlencode({'q': "recommendationProfileNumber='" + number.replace("'", "''") + "'",
                                  'expand': ','.join(CHILDREN)})


def prepare(request):
    require(isinstance(request, dict), 'Request must be an object')
    require(set(request) <= {'operation', 'importKey', 'profile', 'baseline', *CHILDREN}, 'Unknown request fields')
    operation = request.get('operation')
    require(operation in ('create', 'update'), 'Only create and sparse root update are implemented')
    key = text(request.get('importKey'), 'importKey')
    profile = request.get('profile')
    require(isinstance(profile, dict), 'profile must be an object')
    allowed = CREATE_FIELDS if operation == 'create' else UPDATE_FIELDS
    require(set(profile) <= allowed, 'Unsupported profile fields: ' + ', '.join(sorted(set(profile) - allowed)))
    for name, value in profile.items():
        text(value, name)  # Business clearing is encoded explicitly, never as blank/null.
    # FaaS4 creation UI boundaries verified for bug 40335150 (2026-11-22).
    # These are creation limits, not a change to the maintenance contract.
    if operation == 'create':
        for field in ('recommendationProfileTitle', 'recommendationDescription',
                      'recommendationComments'):
            if field in profile:
                require(len(profile[field]) <= 250,
                        field + ' must contain no more than 250 characters on create')
    elif 'recommendationComments' in profile:
        require(len(profile['recommendationComments']) <= 4000, 'Recommendation comments exceed the supported length')
    rows = {ROOT: [], 'recommendationObjects': [], **{c: [] for c in CHILDREN}}
    parent = copy.deepcopy(profile)
    parent.update(RecommendationProfileImportKey=key, RestAction='POST' if operation == 'create' else 'PATCH')
    if operation == 'update':
        require(bool(profile), 'Update has no changes')
        require(not any(request.get(c) for c in CHILDREN), 'Child mutation is not qualified; do not replace children implicitly')
        parent['recommendationProfileId'] = profile_identity(request.get('baseline'))
        if 'recommendationStatus' in profile:
            require(profile['recommendationStatus'] == CANCELLED, 'Only cancellation is qualified for status updates')
        rows[ROOT] = [parent]
        return rows

    require('baseline' not in request, 'Create must not supply an existing baseline')
    for field in ('recommendationProfileTitle', 'recommendationProfileType',
                  'recommendAs', 'processingRule', 'startDate', 'dataSecurityPrivilege'):
        text(profile.get(field), field)
    require(profile['dataSecurityPrivilege'] == 'ORA_ADMIN', 'This task prepares administrator profiles only')
    profile_type = profile['recommendationProfileType']
    require(profile_type in (RESOURCE, SPECIFIC, OBJECTIVE), 'Unsupported recommendation profile type')
    for field in MATCHING_FIELDS.values():
        if field in profile:
            require(profile['recommendationProfileType'] == RESOURCE and profile[field] in ('Y', 'N'),
                    'Matching fields require resource-based profiles and exact Y/N codes')
    require(profile['processingRule'] in ('ORA_WLF_RECOM_PRULE_ONE_TIME', 'ORA_WLF_RECOM_PRULE_RECURRING'), 'Unsupported processing rule')
    start = date(profile['startDate'], 'startDate')
    if 'stopDate' in profile:
        require(date(profile['stopDate'], 'stopDate') >= start, 'stopDate precedes startDate')
    for child in CHILDREN:
        values = request.get(child)
        require(isinstance(values, list) and len(values) > 0, 'Create requires ' + child)
        for index, value in enumerate(values):
            require(isinstance(value, dict), child + ' rows must be objects')
            if child == 'profileCriteria':
                source = value.get('sourceType')
                if source in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST'):
                    import recommendation_native_files as native
                    require(profile_type == SPECIFIC, 'Native files require a specific-resource profile')
                    native.validate_criterion(value)
                    local_key = native.staging_key(key, index)
                    rows[child].append({'sourceType': source, 'criteriaId': local_key,
                                       'RecommendationProfileImportKey': key, 'RestAction': 'POST'})
                    rows.setdefault('personListAttachment', []).append({
                        **copy.deepcopy(value['personListAttachment'][0]), 'criteriaId': local_key, 'RestAction': 'POST'})
                    continue
                elif source == 'ORA_ANALYSIS':
                    require(set(value) == {'sourceType', 'reportName'}, 'Analysis requires reportName without a sourceId')
                    require(len(text(value.get('reportName'), 'reportName')) <= 255, 'reportName exceeds 255 characters')
                else:
                    require(source in ID_AUDIENCES and set(value) == {'sourceType', 'sourceId'},
                            'Audience requires a supported sourceType and resolved sourceId')
                    identifier(value.get('sourceId'), 'sourceId')
            elif child == 'recommenderConfig':
                require(set(value) == {'recommendationCategory'}, 'Unsupported recommender fields')
                text(value.get('recommendationCategory'), 'recommendationCategory')
                if profile_type == OBJECTIVE:
                    require(value['recommendationCategory'] in V.OBJECTIVE_CATEGORIES, 'Unknown objective recommender')
                else:
                    require(value['recommendationCategory'] not in ('ORA_WLF_RECOM_PROFILE_BASED', 'ORA_WLF_RECOM_SIMILAR_OBJECTS'),
                            'Objective recommenders require the objective contract')
            else:
                require(set(value) <= {'objectCategory', 'objectId'}, 'Unsupported resource fields')
                allowed_categories = ({'LEARNING_ITEMS', 'CAREER_ROLES'} if profile_type == SPECIFIC else
                                      {'SKILLS', 'CAREER_ROLES'} if profile_type == OBJECTIVE else
                                      set(V.RESOURCE_CATEGORIES.values()) - {'CAREER_ROLES'})
                require(value.get('objectCategory') in allowed_categories, 'Unsupported resource category for profile type')
                if profile['recommendationProfileType'] == SPECIFIC:
                    identifier(value.get('objectId'), 'objectId')
                else:
                    require('objectId' not in value, 'Resource-based profiles must omit objectId')
            rows[child].append({**copy.deepcopy(value), 'RecommendationProfileImportKey': key, 'RestAction': 'POST'})
    identities = [(r['sourceType'], r.get('sourceId', r.get('reportName', r.get('criteriaId')))) for r in rows['profileCriteria']]
    require(len(identities) == len(set(identities)), 'Duplicate audience criteria')
    categories = {r['objectCategory'] for r in rows['resourceConfig']}
    codes = {r['recommendationCategory'] for r in rows['recommenderConfig']}
    if profile_type == SPECIFIC:
        require(len(categories) == 1, 'Specific profiles require one qualified resource category')
    require(len(codes) == len(rows['recommenderConfig']), 'Duplicate recommender categories')
    require(len({(r['objectCategory'], r.get('objectId')) for r in rows['resourceConfig']}) == len(rows['resourceConfig']),
            'Duplicate resource identities')
    if profile_type in (RESOURCE, OBJECTIVE):
        require(not (codes & V.CURRENT_ROLE_POPULARITY_CODES and
                     any(source == 'ORA_LEARNING_ORGANIZATION' for source, _ in identities)),
                'Current-role popularity/trending with a User group has an unresolved audience-role mapping; '
                'confirm target category resolution and generated results before preview')
    if profile_type == OBJECTIVE:
        allowed_audiences = {'ORA_LEARNING_ORGANIZATION'}
        if categories == {'CAREER_ROLES'} and codes == {'ORA_WLF_RECOM_BST_CAREER_ROLES'}:
            allowed_audiences.add('ORA_JOB')
        if categories == {'SKILLS'} and codes == {'ORA_WLF_RECOM_SIMILAR_OBJECTS'}:
            allowed_audiences.add('ORA_DIRECTS')
        require(all(t in allowed_audiences for t, _ in identities),
                'Objective audience requires User group, the qualified career-role Job mapping, '
                'or the skill-similarity Directs mapping')
        require(len(categories) == 1 and categories == {V.OBJECTIVE_CATEGORIES[code] for code in codes},
                'Objective categories must match every recommender; mixed career/skills cross-products are unqualified')
    if profile_type == RESOURCE:
        require(all(t != 'ORA_PERSON' for t, _ in identities),
                'Automatic resources do not support Person or expanded person-list audiences')
        for issue in M.issues(profile, categories, codes):
            require(False, issue)
        if categories - {'LEARNING_ITEMS'}:
            require(codes <= set(V.RESOURCE_CODES.values()), 'Additional resource types require qualified recommender codes')
        if 'JOURNEYS' in categories:
            require(not codes & V.MANAGER_CODES, 'Journeys consumer has no manager popularity processor')
    rows[ROOT] = [parent]
    return rows


def child_items(profile, child):
    value = profile.get(child)
    require(isinstance(value, dict) and isinstance(value.get('items'), list), 'Expanded child missing: ' + child)
    require(value.get('hasMore') is False, 'Read all child pages before verifying ' + child)
    require(type(value.get('offset')) is int and value['offset'] == 0
            and type(value.get('count')) is int and value['count'] == len(value['items']),
            'Incomplete child collection metadata: ' + child)
    return value['items']


def validate_captured(record, baseline=None, *, native_schema=None, native_key_mappings=None):
    """Validate the Core session's retained rows, never reopen its workbook."""
    require(isinstance(record, dict) and isinstance(record.get('sections'), list), 'Expected a captured Core record')
    sections = {}
    for section in record['sections']:
        name = section.get('discriminator')
        require(name in (ROOT, 'recommendationObjects', *CHILDREN, *OPTIONAL_EMPTY_CHILDREN)
                and name not in sections, 'Unknown or repeated section')
        headers = section.get('headers')
        require(isinstance(headers, list) and len(headers) == len(set(headers)), 'Invalid or duplicate headers')
        values = []
        for row in section.get('rows', []):
            require(isinstance(row, list) and len(row) == len(headers), 'Malformed captured row')
            values.append({k: v for k, v in zip(headers, row) if v not in ('', None)})
        sections[name] = values
    require(len(sections.get(ROOT, [])) == 1, 'Exactly one root per submission is qualified')
    require(not sections.get('recommendationObjects'), 'recommendationObjects writes require qualification')
    native_files = {}
    if sections.get('personListAttachment'):
        import recommendation_native_files as native
        require(native_schema is not None, 'Native attachment writes require current registration')
        key_lengths = [len(a.get('criteriaId', '')) for a in sections['personListAttachment']
                       if isinstance(a.get('criteriaId'), str)]
        require(len(key_lengths) == len(sections['personListAttachment'])
                and all(n in (17, 33) for n in key_lengths), 'Invalid native staging key length')
        native.qualify_schema(native_schema, native_key_mappings, key_length=max(key_lengths))
        for attachment in sections['personListAttachment']:
            attachment = attachment.copy()
            require(attachment.pop('RestAction', None) == 'POST', 'Native attachments are create-only')
            local_key = attachment.pop('criteriaId', None)
            require(isinstance(local_key, str) and local_key and local_key not in native_files,
                    'Native attachment linkage is missing or duplicated')
            native_files[local_key] = attachment
    parent = sections[ROOT][0].copy()
    action = parent.pop('RestAction', None)
    require(action in ('POST', 'PATCH'), 'RestAction must be explicit POST or PATCH')
    key = parent.pop('RecommendationProfileImportKey', None)
    request = {'operation': 'create' if action == 'POST' else 'update', 'importKey': key, 'profile': parent}
    if action == 'PATCH':
        require(parent.pop('recommendationProfileId', None) == profile_identity(baseline), 'Update baseline does not match captured identity')
        request['baseline'] = baseline
    for child in CHILDREN:
        request[child] = []
        for row in sections.get(child, []):
            row = row.copy()
            require(row.pop('RecommendationProfileImportKey', None) == key, 'Child import key does not match root')
            require(row.pop('RestAction', None) == 'POST', 'Standalone child changes are unqualified')
            if child == 'profileCriteria' and row.get('sourceType') in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST'):
                local_key = row.pop('criteriaId', None)
                require(local_key in native_files, 'Native criterion has no unique captured attachment')
                require(local_key in (native.staging_key(key, len(request[child])),
                                      native.legacy_staging_key(key, len(request[child]))),
                        'Native staging identity changed')
                row['personListAttachment'] = [native_files.pop(local_key)]
            request[child].append(row)
    require(not native_files, 'Orphan native attachment')
    prepare(request)
    return {'status': 'passed', 'operation': request['operation'], 'scope': 'captured input only; dependency and design nodes remain required'}


def resolve_identity(evidence):
    """Offline check of receipt-bound logical rows; never fetch or infer an ID."""
    require(isinstance(evidence, dict), 'Identity evidence must be an object')
    dataset = identifier(evidence.get('dataSetId'), 'dataSetId')
    key = text(evidence.get('importKey'), 'importKey')
    root = text(evidence.get('rootDiscriminator'), 'rootDiscriminator')
    pages = evidence.get('pages')
    require(isinstance(pages, list) and bool(pages), 'Complete logical-row pages are required')
    matches, seen = [], set()
    offset = 0
    for index, page in enumerate(pages):
        require(isinstance(page, dict) and isinstance(page.get('items'), list), 'Malformed identity page')
        items = page['items']
        require(type(page.get('offset')) is int and page['offset'] == offset,
                'Identity pages must be contiguous from offset zero')
        require(type(page.get('count')) is int and page['count'] == len(items), 'Identity page count mismatch')
        require(type(page.get('hasMore')) is bool and page['hasMore'] == (index < len(pages) - 1),
                'Identity pages are incomplete or extend beyond the final page')
        require(bool(items) or not page['hasMore'], 'Nonfinal identity page is empty')
        offset += len(items)
        for row in items:
            require(isinstance(row, dict) and row.get('DataSetId') == dataset, 'Identity row belongs to a different dataset')
            line = identifier(row.get('LogicalLineId'), 'LogicalLineId')
            require(line not in seen, 'Repeated logical row; identity evidence is ambiguous')
            seen.add(line)
            if (row.get('TopDiscriminatorName') == root and
                    row.get('ChildDiscriminatorName') == root and row.get('UIUserKey') == key):
                matches.append(row)
    require(len(matches) == 1, 'Expected exactly one root matching the dataset and import key; identity is missing or ambiguous')
    row = matches[0]
    require(row.get('ImportedStatus') == 'SUCCESS' and row.get('ValidatedLoadedStatus') == 'LOADED_SUCCESS',
            'Matched logical root is not successfully loaded')
    require(row.get('SurrogateId') is not None,
            'Loader returned no target ID; identity remains unverified. Do not retry the create or infer identity by title')
    profile_id = identifier(row['SurrogateId'], 'SurrogateId')
    return {'status': 'resolved', 'profileId': profile_id, 'dataSetId': dataset,
            'importKey': key, 'scope': 'offline identity evidence only; exact profile readback is still required'}


def verify(request, actual, identity_evidence=None):
    """Verify intended persistence, never infer loader or ESS success."""
    prepared = prepare(request)
    profile_identity(actual)
    returned_number = text(actual.get('recommendationProfileNumber'), 'returned recommendationProfileNumber')
    parent = prepared[ROOT][0]
    mismatches = []
    date_diagnostics = []
    native_file_verification = []
    if request['operation'] == 'update':
        baseline_number = text(request['baseline'].get('recommendationProfileNumber'),
                               'baseline recommendationProfileNumber')
        if returned_number != baseline_number:
            mismatches.append('recommendationProfileNumber')
    if request['operation'] == 'create' and 'recommendationProfileNumber' not in request['profile']:
        require(identity_evidence is not None,
                'Generated-number verification requires receipt-bound identity evidence; a matching title is insufficient')
    if identity_evidence is not None:
        identity = resolve_identity(identity_evidence)
        require(identity['importKey'] == request['importKey'], 'Identity evidence import key differs from the request')
        if actual['recommendationProfileId'] != identity['profileId']:
            mismatches.append('recommendationProfileId')
    for field, expected in parent.items():
        if field in ('RecommendationProfileImportKey', 'RestAction', 'dataSecurityPrivilege'):
            continue
        observed = actual.get(field)
        if field in ('startDate', 'stopDate') and isinstance(observed, str):
            observed_date, expected_date = date(observed, field), date(expected, field)
            equal = observed_date == expected_date
            if not equal:
                truncated = expected_date.replace(microsecond=(expected_date.microsecond // 1000) * 1000)
                precision_loss = expected_date != truncated and observed_date == truncated
                date_diagnostics.append({
                    'field': field,
                    'classification': 'millisecond_truncation' if precision_loss else 'instant_mismatch',
                    'action': 'Preserve the mismatch; do not replay or silently normalize an approved payload.',
                })
        else:
            equal = observed == expected
        if not equal:
            mismatches.append(field)
    for child in CHILDREN:
        actual_rows = child_items(actual, child)
        expected_rows = prepared[child] if request['operation'] == 'create' else child_items(request['baseline'], child)
        expected_rows = [{k: v for k, v in r.items() if k not in ('RestAction', 'RecommendationProfileImportKey', '@context')}
                         for r in expected_rows]
        remaining = list(actual_rows)
        for position, expected in enumerate(expected_rows):
            if (request['operation'] == 'create' and child == 'profileCriteria'
                    and expected.get('sourceType') in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST')):
                import recommendation_native_files as native
                intended = request[child][position]
                index = next((i for i, row in enumerate(remaining) if native.persisted(intended, row)), None)
                observed_file = (child_items(remaining[index], 'personListAttachment')[0]
                                 if index is not None else None)
                native_file_verification.append({
                    'criterionIndex': position,
                    'metadataStatus': 'verified' if index is not None else 'failed',
                    'exactBytesStatus': ('verified' if observed_file is not None
                                         and observed_file.get('FileContents') is not None else 'unverified'),
                    'membershipStatus': 'unverified'})
            else:
                index = next((i for i, row in enumerate(remaining) if all(row.get(k) == v for k, v in expected.items())), None)
            if index is None:
                mismatches.append(child)
                break
            remaining.pop(index)
        if len(actual_rows) != len(expected_rows):
            mismatches.append(child + '.count')
    result = {'status': 'passed' if not mismatches else 'failed', 'mismatches': sorted(set(mismatches)),
            'dateDiagnostics': date_diagnostics,
            'profileId': actual['recommendationProfileId'], 'profileNumber': returned_number, 'scope': 'persistence only; loader and processing results are separate'}
    if native_file_verification:
        result['nativeFileVerification'] = native_file_verification
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'verify', 'read-path', 'validate-captured', 'resolve-identity'))
    parser.add_argument('--input', help='Request JSON; stdin when omitted')
    parser.add_argument('--actual', help='Expanded REST item JSON for verify')
    parser.add_argument('--identity', help='Private receipt-bound logical-row evidence JSON for verify')
    parser.add_argument('--dry-run', action='store_true', help='Validate preparation without emitting sample rows')
    args = parser.parse_args()
    try:
        if args.input:
            with open(args.input) as stream:
                request = json.load(stream)
        else:
            request = json.load(sys.stdin)
        if args.command == 'read-path':
            result = {'path': read_path(request.get('recommendationProfileNumber'), profile_id=request.get('recommendationProfileId'))}
        elif args.command == 'validate-captured':
            result = validate_captured(request['record'], request.get('baseline'))
        elif args.command == 'resolve-identity':
            result = resolve_identity(request)
        elif args.command == 'verify':
            require(bool(args.actual), '--actual is required')
            identity = None
            if args.identity:
                with open(args.identity) as stream:
                    identity = json.load(stream)
            with open(args.actual) as stream:
                result = verify(request, json.load(stream), identity)
        else:
            result = prepare(request)
            if args.dry_run:
                result = {'status': 'passed', 'rows': {k: len(v) for k, v in result.items()}, 'liveReady': False}
        print(json.dumps(result, indent=2))
        return 1 if result.get('status') == 'failed' else 0
    except (ContractError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'blocked', 'failureClass': 'input validation', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
