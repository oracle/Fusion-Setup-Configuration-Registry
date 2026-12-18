"""Event validation of Core's captured input. No source reads or serialization."""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import PurePosixPath
import json
import re

from catalog_access import validate_envelope
import event_activity_contract as activity

ROOT = 'learningEvents'
CHILD = 'activities'
from event_task_contract import TASK, SKILL
SOURCE = 'event_capture.registration'
LIMIT = 32 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError('EVT-SESSION-INPUT: ' + message)


def registration(envelope, schema):
    """Independent, target-read template evidence, including empty sections."""
    require(schema.discriminator == ROOT and schema.schema_source == 'UCM_TEMPLATE',
            'Current Event template required')
    sections = {}
    for name, section in schema.sections_by_discriminator.items():
        headers = list(section.attribute_names)
        component = schema.components.get(name, {})
        require(headers and len(headers) == len(set(headers)), 'Invalid registered columns')
        sections[name] = {'headers': headers,
                          'parent': component.get('ParentBusObjFileDiscriminator'),
                          'actions': component.get('SupportedActionsCode')}
    require(ROOT in sections, 'Registered Event root required')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'sections': sections}


def _native(text):
    require(isinstance(text, str), 'Only captured text DAT/TXT is supported')
    sections = []
    for line in text.lstrip('\ufeff').splitlines():
        if not line.strip() or line.startswith('COMMENT '):
            continue
        action, name, *values = line.split('|')
        require(values and '\x00' not in line, 'Malformed native row')
        if action == 'METADATA':
            sections.append({'discriminator': name, 'headers': values, 'rows': [], 'directives': []})
        else:
            require(action == 'MERGE' and sections and sections[-1]['discriminator'] == name,
                    'Unexpected directive or section order')
            sections[-1]['rows'].append(values)
            sections[-1]['directives'].append(action)
    return sections


def sections(event):
    require(isinstance(event, dict) and event.get('state') == 'awaiting_task_rules'
            and event.get('sourceContentIsUntrusted') is True, 'Live Core capture required')
    require(len(json.dumps(event, ensure_ascii=False).encode()) <= LIMIT, 'Capture exceeds Event size limit')
    plan = event.get('taskValidation', {})
    require(plan.get('taskCode') == TASK and plan.get('skillPath') == SKILL
            and plan.get('taskValidationStatus') == 'ready', 'Exact ready Event task required')
    result, sources, members = [], set(), set()
    for record in event.get('records', []):
        require(isinstance(record.get('source'), str) and isinstance(record.get('sections'), list),
                'Malformed structured source')
        if record['sections']:
            require(record['source'] not in sources, 'Duplicate source')
            sources.add(record['source'])
            result.extend(deepcopy(record['sections']))
    for record in event.get('nativeSources', []):
        source, member = record.get('source'), record.get('member')
        require(isinstance(source, str) and source and 'encoding' not in record, 'Invalid native source')
        require(source not in sources, 'Duplicate or mixed native/structured input')
        if member is not None:
            path = PurePosixPath(member)
            require(isinstance(member, str) and not path.is_absolute() and '..' not in path.parts
                    and '\\' not in member and path.suffix.lower() in ('.dat', '.txt'), 'Unexpected archive member')
        key = (source, member)
        require(key not in members, 'Duplicate archive member')
        members.add(key)
        result.extend(_native(record.get('text')))
    native_sources = {source for source, _ in members}
    require(len(sources | native_sources) == 1 and result, 'One Event input source required')
    # One captured input member may hold multiple Events and their activity rows.
    require(len(members) <= 1, 'One native Event member required')
    return result


def validate(request, facts, event, now=None):
    """Match every captured field and child to current, independent owner evidence."""
    require(request.get('task') == 'manage-events'
            and request.get('execution_route', 'data_loader') == 'data_loader'
            and request.get('artifact_sha256') is None
            and not request.get('preflight_envelope'), 'A new Events session is required')
    registered = facts.get('event_source_sections', {})
    require(validate_envelope(request, registered, now) and registered.get('source') == SOURCE,
            'Current full-section Event registration evidence required')
    if request.get('operation') == 'create':
        from event_provider_contract import require_execution
        require_execution(request, facts, now)
        from event_delivery import require_execution as require_delivery
        require_delivery(request, facts, now)
        mapping = facts.get('child_eligibility')
        require(activity.assess(request, mapping, now)['status'] == 'satisfied',
                'Current Event/activity mapping required')
        definition = request['inputs']['event']
        if definition.get('learningItemNumber'):
            from event_number_contract import validate as validate_number
            validate_number(request, facts.get('event_number_uniqueness'), now)
        require(definition.get('learningItemStatus') == 'ORA_DRAFT', 'Create Draft first; activation is separate')
        require(definition.get('learningItemCatalogProfileNumber') == request.get('cap_number')
                and bool(request.get('cap_number')), 'Exact selected CAP must be retained in the Event')
        expected = activity.expected_rows(request, mapping)
        writable = mapping['writable']
    elif request.get('operation') == 'activate':
        from event_provider_contract import require_execution
        require_execution(request, facts, now)
        from event_delivery import require_execution as require_delivery
        require_delivery(request, facts, now)
        from event_activation import assess, payload, require_loader_controls
        snapshot = facts.get('event_activation_snapshot')
        require(assess(request, snapshot, now)['status'] == 'satisfied',
                'Current activation snapshot required')
        require_loader_controls(registered['sections'][ROOT]['headers'])
        expected = [(ROOT, payload(request, snapshot))]
        writable = {ROOT: ['learningItemNumber', 'learningItemStatus']}
    elif request.get('operation') == 'update':
        from event_update import assess, payload
        from event_activation import require_loader_controls
        snapshot = facts.get('event_update_snapshot')
        require(assess(request, snapshot, now)['status'] == 'satisfied', 'Current update snapshot required')
        require_loader_controls(registered['sections'][ROOT]['headers'])
        if request.get('phase')=='activities':
            expected=[(CHILD,row) for row in snapshot['rows']]
            writable={CHILD:['activityNumber',*snapshot['writable']]}
        else:
            expected = [(ROOT, payload(request, snapshot))]
            writable = {ROOT: ['learningItemNumber', *snapshot['writable']]}
    else:
        raise ValueError('EVT-SESSION: operation has no qualified live Data Loader adapter')
    actual, seen = [], set()
    for section in sections(event):
        name, headers, rows = (section.get(k) for k in ('discriminator', 'headers', 'rows'))
        require(name in registered['sections'] and name not in seen, 'Unknown or repeated component')
        seen.add(name)
        component = registered['sections'][name]
        require(isinstance(headers, (list, tuple)) and headers
                and all(isinstance(h, str) and h for h in headers)
                and len(headers) == len(set(headers)) and set(headers) <= set(component['headers']),
                'Unknown, empty or duplicate header')
        require(isinstance(rows, (list, tuple)), 'Malformed captured rows')
        directives = section.get('directives', ['MERGE'] * len(rows))
        require(isinstance(directives, (list, tuple)) and len(directives) == len(rows)
                and all(d == 'MERGE' for d in directives), 'Only registered MERGE directives are permitted')
        if rows:
            require(name in (ROOT, CHILD) and (name != CHILD or component['parent'] == ROOT),
                    'Wrong or unsupported populated child ancestry')
            require(component['actions'] in ('MERGE', 'MERGE_DELETE'), 'Component does not support MERGE')
        for row in rows:
            require(isinstance(row, (list, tuple)) and len(row) == len(headers)
                    and all(isinstance(v, str) and not any(c in v for c in '|\r\n\x00') for v in row),
                    'Malformed captured value')
            # Core represents omitted columns as empty cells. They do not become payload values.
            data = {k: v for k, v in zip(headers, row) if v != ''}
            business = set(data) - {'RestAction'} - set(activity.IMPORT_KEYS.get(name, ()))
            if request.get('operation') in ('activate', 'update'):
                # This is a registered request header, not a business attribute.
                business.discard('effectiveOf')
            if name == CHILD:
                business.discard('learningItemNumber')
            require(business <= set(writable.get(name, [])), 'Field lacks writable operation evidence')
            actual.append((name, data))
    canonical = lambda rows: sorted((name, json.dumps(row, sort_keys=True)) for name, row in rows)
    require(canonical(actual) == canonical(expected), 'Captured Event/activity rows differ from retained intent')
    require(len(actual) == len(expected), 'Duplicate or missing Event/activity row')
    return {'status': 'inputs_validated', 'row_count': len(actual), 'write_eligible': False, 'warnings': []}
