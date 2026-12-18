"""Course validation of Core's captured input. No source reads or serialization."""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import PurePosixPath
import json
import re

from catalog_access import validate_envelope
import course_write_preflight as write

ROOT = 'learningCourses'
CHILD = 'activities'
TASK = 'CUSTOM_COURSES'
SKILL = 'pillars/hcm/learning-management/learning-catalog/manage-courses/SKILL.md'
SOURCE = 'course_capture.registration'
LIMIT = 32 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError('CRS-SESSION-INPUT: ' + message)


def registration(envelope, schema):
    """Independent, target-read template evidence, including empty sections."""
    require(schema.discriminator == ROOT and schema.schema_source == 'UCM_TEMPLATE',
            'Current Course template required')
    sections = {}
    for name, section in schema.sections_by_discriminator.items():
        headers = list(section.attribute_names)
        component = schema.components.get(name, {})
        require(headers and len(headers) == len(set(headers)), 'Invalid registered columns')
        sections[name] = {'headers': headers,
                          'parent': component.get('ParentBusObjFileDiscriminator'),
                          'actions': component.get('SupportedActionsCode')}
    require(ROOT in sections, 'Registered Course root required')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'sections': sections}


def _native(text):
    require(isinstance(text, str), 'Only captured text DAT/TXT is supported')
    sections = []
    for line in text.lstrip('\ufeff').splitlines():
        if not line.strip():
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
    require(len(json.dumps(event, ensure_ascii=False).encode()) <= LIMIT, 'Capture exceeds Course size limit')
    plan = event.get('taskValidation', {})
    require(plan.get('taskCode') == TASK and plan.get('skillPath') == SKILL
            and plan.get('taskValidationStatus') == 'ready', 'Exact ready Course task required')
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
    require(len(sources | native_sources) == 1 and result, 'One Course input source required')
    # One captured input member may hold multiple Courses and their activity rows.
    require(len(members) <= 1, 'One native Course member required')
    return result


def validate(request, facts, event, now=None):
    """Validate every captured header/action/value against independently resolved intent."""
    require(request.get('task') == 'manage-courses' and request.get('execution_route', 'data_loader') == 'data_loader'
            and request.get('artifact_sha256') is None, 'New session request without archive binding required')
    value = write.checker_input(request, facts, now)
    if write.activation.applies(request):
        from course_field_update import LEGACY_PRESERVE as PRESERVE
        from course_baseline import validate as validate_baseline
        baseline = facts['activation_snapshot']
        validate_baseline(baseline.get('preserved_fields'), baseline.get('preservation_contract'), PRESERVE)
        require(baseline.get('preservation_complete') is True
                and all(baseline['preserved_fields'].get(k) == v for k, v in baseline['course'].items()),
                'Complete independent activation field baseline required')
    result = write.checker.validate_contract(value, captured=True)
    issues = result['issues'] + [issue for row in result['rows'] for issue in row['issues']]
    require(result['status'] == write.checker.ELIGIBLE, '; '.join(issues))
    require(write.checker._fresh_contract(value['loaderContract'], now or datetime.now(timezone.utc)),
            'Current loader evidence required')
    registered = facts.get('course_source_sections', {})
    require(validate_envelope(request, registered, now) and registered.get('source') == SOURCE,
            'Current all-section registration evidence required')
    expected = [(ROOT, row['payload']) for row in value['rows']]
    expected += [(CHILD, row['payload']) for row in value.get('activityRows', [])]
    actual, seen = [], set()
    for section in sections(event):
        name, headers, rows = (section.get(k) for k in ('discriminator', 'headers', 'rows'))
        require(name in registered['sections'] and name not in seen, 'Unknown or repeated section')
        seen.add(name)
        contract = registered['sections'][name]
        require(isinstance(headers, (list, tuple)) and headers and all(isinstance(h, str) and h for h in headers)
                and len(headers) == len(set(headers)) and set(headers) <= set(contract['headers']),
                'Unknown, duplicate or empty header')
        require(isinstance(rows, (list, tuple)), 'Malformed rows')
        directives = section.get('directives', ['MERGE'] * len(rows))
        require(isinstance(directives, (list, tuple)) and len(directives) == len(rows)
                and all(d == 'MERGE' for d in directives), 'Unsupported or incomplete row directives')
        if rows:
            require(name in (ROOT, CHILD), 'Unsupported populated child')
            require(name != CHILD or contract['parent'] == ROOT, 'Wrong activity ancestry')
            require('MERGE' in re.split(r'[,;\s]+', str(contract.get('actions') or ''))
                    or contract.get('actions') == 'MERGE_DELETE',
                    'Current component does not support MERGE')
        for row in rows:
            require(isinstance(row, (list, tuple)) and len(row) == len(headers)
                    and all(isinstance(v, str) and not any(c in v for c in ('|', '\r', '\n', '\x00')) for v in row),
                    'Non-string, malformed or unsupported value')
            actual.append((name, dict(zip(headers, row))))
    require(actual == expected, 'Captured rows differ from resolved Course intent')
    identities = [(name, row.get('learningItemNumber'), row.get('activityNumber')) for name, row in actual]
    require(len(identities) == len(set(identities)), 'Duplicate Course/activity identity')
    return {'status': 'inputs_validated', 'row_count': len(actual), 'write_eligible': False,
            'warnings': [warning for row in result['rows'] for warning in row.get('warnings', [])]}
