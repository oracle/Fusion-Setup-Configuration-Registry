"""Local owner handoffs with expected wire contracts; no external messaging."""
from copy import deepcopy
from catalog_access import fingerprint

OWNERS = {
    'parent_upsert': 'Data Loader REST adapter and Learning Events owners',
    'activity_patch': 'Learning Events registration and Data Loader REST adapter owners',
    'nested_activity_upsert': 'Learning Events and Data Loader REST adapter owners',
    'audience_maintenance': 'Learning audience owner',
    'media_maintenance': 'Learning asset/attachment owner',
    'materials_maintenance': 'Learning related-material owner',
    'dff': 'Learning flexfield and Data Loader owners',
    'translations': 'Learning translation owner', 'feedback': 'Learning feedback owner',
    'lifecycle': 'Learning lifecycle/enrollment owner', 'duplicate': 'Learning copy/Data Loader owners',
    'concurrency': 'Learning Events REST/Data Loader concurrency owner',
    'publisher_ui': 'Learning Catalog VBCS UI owner',
}


def expected_wire(operation, *, field=None):
    root = '/hcmRestApi/resources/11.13.18.05/learningEvents'
    headers = {'Effective-Of': 'RangeMode=UPDATE'}
    if operation in ('parent_upsert', 'nested_activity_upsert'):
        headers['Upsert-Mode'] = 'true'
        body = {'learningItemNumber': '<verified disposable fixture number>'}
        if operation == 'nested_activity_upsert':
            body['activities'] = [{'activityNumber': '<saved fixture activity number>', 'title': 'QA updated activity'}]
        else:
            body['learningItemShortDescription'] = 'QA upsert qualification'
        return {'method': 'POST', 'path': root, 'headers': headers, 'body': body}
    if operation == 'activity_patch':
        return {'method': 'PATCH', 'path': root + '/<fixture>/child/activities/<saved activity number>',
                'headers': headers, 'body': {'title': 'QA updated activity'}}
    if operation.startswith('clear:'):
        return {'method': 'PATCH', 'path': root + '/<verified disposable fixture number>',
                'headers': headers, 'body': {field or operation.split(':', 1)[1]: None},
                'candidate_only': 'Null is an investigation candidate, not a proven per-field transport; compare empty representation separately',
                'loader_null_representation': 'Requires owner-qualified per-field encoding; no sentinel inferred'}
    if operation == 'dff':
        return {'method': 'POST', 'path': root, 'headers': {'Upsert-Mode': 'true', 'Effective-Of': 'RangeMode=CORRECTION'},
                'body': {'learningItemNumber': '<fixture>', 'learningItemDFF': '<owner-qualified nested keys and fields>'}}
    return {'operation': operation, 'wire_status': 'Exact owner route/keys must be established before any source is generated',
            'source': 'Retained UI chain and current Describe; do not guess an endpoint or payload'}


def packet(operation, report, *, metadata_ref, reproduction=(), source_refs=()):
    if report.get('write_authorized') is not False:
        raise ValueError('EVT-HANDOFF: qualification report must explicitly grant no write authority')
    kind = 'clear' if operation.startswith('clear:') else operation
    owner = 'Learning field semantics and Data Loader null-transport owners' if kind == 'clear' else OWNERS.get(kind, 'Learning Events owner')
    result = {'operation': operation, 'qualification_status': report.get('status', 'Unverified'),
        'owner': owner, 'binding': deepcopy(report.get('binding', {})),
        'metadata_ref': metadata_ref, 'source_refs': list(source_refs),
        'missing_evidence': deepcopy(report.get('missing', [])),
        'expected_request': expected_wire(operation), 'reproduction': deepcopy(list(reproduction)),
        'requested_owner_action': ('Publish the supported mapping/source contract or confirm the required owner change. '
                                   'Missing template columns alone are not proof of unsupported transport.'),
        'acceptance_criteria': ['Exact target and metadata fingerprint binding',
            'Core captured-file validation proves method, header scope and existing parent/activity keys',
            'Separately approved disposable-fixture load reaches terminal success with zero errors',
            'Independent readback matches changed values, identities and all untouched stable fields',
            'Clear must persist null with explicit dependent cleanup; omission preserves the original value',
            'Learner/provider effects and same-field concurrency are verified separately'],
        'boundaries': ['Local handoff only; no owner notification or external write',
                       'No registration/Core/configuration/Fusion-source changes', 'Preserve OLC579085'],
        'executable': False, 'write_authorized': False}
    result['packet_sha256'] = fingerprint(result)
    return result
