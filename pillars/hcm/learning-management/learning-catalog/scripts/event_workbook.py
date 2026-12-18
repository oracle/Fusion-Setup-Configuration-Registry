"""Basic UI-labelled Events/Activities intake, distinct from the loader workbook."""
from copy import deepcopy
from pathlib import Path
from community_create_handoff import shared

EVENTS = ('Event Reference (input only)', 'Title', 'Summary', 'Description')
ACTIVITIES = ('Event Reference (input only)', 'Activity Reference (input only)', 'Activity Title',
              'Delivery Mode', 'Start', 'End', 'Time Zone', 'Classroom', 'Meeting URL')
AUDIENCE = ('Event Reference (input only)', 'Audience Type', 'Reference Type', 'Audience Reference')


def layout(schema):
    if (schema.discriminator != 'learningEvents' or schema.schema_source != 'UCM_TEMPLATE'
            or not {'learningEvents', 'activities'} <= set(schema.sections_by_discriminator)
            or schema.components['activities'].get('ParentBusObjFileDiscriminator') != 'learningEvents'):
        raise ValueError('EVT-TEMPLATE: current parent/activity BO registration required')
    columns = {k: set(s.attribute_names) for k, s in schema.sections_by_discriminator.items()}
    if (not {'learningItemTitle'} <= columns['learningEvents']
            or not {'title', 'activityType', 'startDate', 'endDate', 'timezone'} <= columns['activities']):
        raise ValueError('EVT-TEMPLATE: required business fields are not registered')
    event_headers = [EVENTS[0], EVENTS[1]]
    for label, field in (('Summary', 'learningItemShortDescription'), ('Description', 'learningItemLongDescription')):
        if field in columns['learningEvents']:
            event_headers.append(label)
    if 'learningItemVisibility' in columns['learningEvents']:
        event_headers.append('Visibility')
    activity_headers = list(ACTIVITIES[:7])
    if 'classrooms' in columns['activities']:
        activity_headers.append('Classroom')
    if 'virtualClassroomURL' in columns['activities']:
        activity_headers.append('Meeting URL')
    return [('Events', [event_headers]), ('Activities', [activity_headers]), ('Audience', [list(AUDIENCE)]),
            ('Instructions', [['Field', 'Guidance'],
             ['Event Reference (input only)', 'Unique input reference joining activities to one event; never saved as learning metadata.'],
             ['Activity Reference (input only)', 'Unique within its event; preserve across corrections.'],
             ['Title / Activity Title', 'Required business titles.'],
             ['Start / End', 'Required ISO timestamp with seconds and explicit offset; End must be after Start.'],
             ['Time Zone', 'Required IANA zone, such as Asia/Kolkata, agreeing with the timestamps.'],
             ['Delivery Mode', 'Choose an available target-supported mode; provide its classroom or meeting details.'],
             ['Defaults', 'Numbers and transport keys are prepared internally. CAP, visibility and status are reviewed before loading.'],
             ['Audience', 'Optional for Public. Private requires Person numbers, exact names/work emails or User Group names/numbers. Reference Type is number, name or email (people only). CAP is separate. Private execution remains subject to audience contract qualification.'],
             ['Next step', 'Return completed sheets for validation and proposal review. This file does not authorize creation.']])]


def write_template(schema, path, *, request=None, project=None, refresh=None, qualify=None, rows=100):
    layout(schema)  # Preserve the live registration prerequisite.
    if request is None or project is None or not callable(refresh) or not callable(qualify):
        raise ValueError('EVT-TEMPLATE: live template delivery requires current owner refresh and qualification')
    return prepare_cached_template(request, project, path, refresh=refresh, qualify=qualify, rows=rows)


def write_bulk_template(path, rows=100, *, render=False):
    """Offline scaffold renderer. Live delivery uses prepare_cached_template."""
    from event_guided_intake import template_spec
    write_spec(template_spec(rows), path, render=render)


def write_update_template(path, rows=100, *, render=False):
    """Opt-in existing-Event intake scaffold, never a loader or approval artifact."""
    from event_update_plan import template_spec
    write_spec(template_spec(rows), path, render=render)


def read_update_template(path):
    from event_update_plan import read_template
    return read_template(path)


def prepare_cached_template(request, project, path, *, refresh, qualify, rows=100):
    from event_template_cache import prepare
    return prepare(request, project, path, refresh=refresh, qualify=qualify, rows=rows)


from event_template_renderer import write_spec


def read_bulk_template(path, *, qualified_policies=None):
    """Read business rows, never convert this workbook directly into an upload."""
    from event_guided_intake import (FIELDS, LEGACY_FIELDS, PREVIOUS_FIELDS, OLDER_FIELDS,
                                    DETAIL_PREVIOUS_FIELDS, validate_rows, template_spec)
    reader = shared('event_business_workbook_reader', 'core/data-loader/scripts/xlsx_sample_workbook.py')
    workbook = reader._read_workbook(Path(path))
    if set(workbook.sheetnames) != {*FIELDS, 'Instructions'}:
        raise ValueError('EVT-INTAKE: expected Events, Activities, Audience and Instructions sheets')
    sheets = {}
    legacy = tuple(workbook.sheet('Events').rows[0]) == tuple(f['name'] for f in LEGACY_FIELDS['Events'])
    previous = tuple(workbook.sheet('Events').rows[0]) == tuple(f['name'] for f in PREVIOUS_FIELDS['Events'])
    basic_fields = {sheet['title']:sheet['fields'] for sheet in template_spec()['sheets']}
    detailed = tuple(workbook.sheet('Events').rows[0]) == tuple(f['name'] for f in FIELDS['Events'])
    older_basic = deepcopy(OLDER_FIELDS)
    from event_policy_mappings import MAPPINGS
    for name in ('Events', 'Activities'):
        advanced = {r[0] for r in MAPPINGS[name]} - {'Activity Description', 'Expected Effort (seconds)', 'External Details URL'}
        older_basic[name] = [f for f in older_basic[name] if f['name'] not in advanced]
    detail_basic = deepcopy(DETAIL_PREVIOUS_FIELDS)
    for name in ('Events', 'Activities'):
        advanced = {r[0] for r in MAPPINGS[name]} - {'Activity Description', 'Expected Effort (seconds)', 'External Details URL'}
        detail_basic[name] = [f for f in detail_basic[name] if f['name'] not in advanced]
    selected = next((candidate for candidate in (LEGACY_FIELDS, PREVIOUS_FIELDS, OLDER_FIELDS, older_basic,
                                                DETAIL_PREVIOUS_FIELDS, detail_basic, FIELDS, basic_fields)
                     if all(tuple(workbook.sheet(name).rows[0]) == tuple(f['name'] for f in fields)
                            for name, fields in candidate.items())), basic_fields)
    for name, fields in selected.items():
        rows = workbook.sheet(name).rows
        headers = tuple(f['name'] for f in fields)
        if not rows or tuple(rows[0]) != headers:
            raise ValueError('EVT-INTAKE: changed or missing headers on ' + name)
        sheets[name] = []
        for row in rows[3:]:
            if len(row) > len(headers) and any(v not in ('', None) for v in row[len(headers):]):
                raise ValueError('EVT-INTAKE: unexpected extra cells on ' + name)
            sheets[name].append(dict(zip(headers, [*row, *([''] * (len(headers)-len(row)))])))
    return validate_rows(sheets, legacy=legacy, qualified_policies=qualified_policies)


def qualify_policy_template(schema, describe, reads, *, rows=100, include_policies=False):
    """Active owner reads for the template and returned-input policy adapter."""
    from community_create_resolver import resource, attributes
    from event_guided_intake import template_spec
    from event_policy_mappings import MAPPINGS, qualify, apply_choices
    from event_live_values import policy_choices
    root = resource(describe, 'learningEvents')
    child = root.get('children', {}).get('activities', {})
    qualified = {}
    choices = {}
    spec = template_spec(rows, include_policies=include_policies)
    selected = {sheet['title']:{field['name'] for field in sheet['fields']} for sheet in spec['sheets']}
    def lookup(name):
        if name not in choices:
            choices[name] = policy_choices(reads, name)
        return choices[name]
    for sheet, section, meta in [('Events', 'learningEvents', root), ('Activities', 'activities', child)]:
        qualified[sheet] = qualify(sheet, schema.sections_by_discriminator[section].attribute_names,
                                   attributes(meta), lookup,
                                   labels=selected[sheet] & {row[0] for row in MAPPINGS[sheet]})
    from event_detail_fields import qualify_text
    qualified['event_details'] = qualify_text(schema.sections_by_discriminator['learningEvents'].attribute_names, attributes(root))
    from event_detail_references import qualify as qualify_references, apply_choices as apply_reference_choices
    qualified['event_references'] = qualify_references(
        schema.sections_by_discriminator['learningEvents'].attribute_names, root, reads)
    spec = apply_reference_choices(spec, qualified['event_references'])
    from event_detail_fields import annotate_spec
    spec = annotate_spec(spec, describe, {k: list(v.attribute_names) for k, v in schema.sections_by_discriminator.items()})
    return apply_choices(spec, qualified), qualified


from event_intake_rows import group


def source_records(request, mapping=None, *, snapshot=None, now=None):
    """Business input rows for Core's XLSX preparation, never DAT/ZIP serialization."""
    from event_activity_contract import expected_rows
    if request.get('operation') == 'activate':
        from event_activation import assess, payload
        if assess(request, snapshot, now)['status'] != 'satisfied':
            raise ValueError('EVT-WORKBOOK: current activation evidence required')
        rows = [('learningEvents', payload(request, snapshot))]
    elif request.get('operation') == 'update':
        from event_update import assess, payload
        if assess(request, snapshot, now)['status'] != 'satisfied':
            raise ValueError('EVT-WORKBOOK: current update evidence required')
        rows = ([('activities',row) for row in snapshot['rows']] if request.get('phase')=='activities'
                else [('learningEvents', payload(request, snapshot))])
    elif request.get('operation') == 'create':
        rows = expected_rows(request, mapping)
    else:
        raise ValueError('EVT-WORKBOOK: operation has no qualified Data Loader adapter')
    records = {}
    for section in ('learningEvents', 'activities'):
        selected = [row for name, row in rows if name == section]
        headers = tuple(dict.fromkeys(k for row in selected for k in row))
        records[section] = (headers, [tuple(row.get(k, '') for k in headers) for row in selected])
    return records


def write_source(schema, request, evidence, path, *, now=None):
    """Stage an XLSX input using the independently read schema, never an upload payload."""
    from event_capture import registration
    from event_provider_contract import require_execution
    require_execution(request, evidence['foundations'], now)
    from event_delivery import require_execution as require_delivery
    require_delivery(request, evidence['foundations'], now)
    stored = evidence['foundations']['event_source_sections']
    if registration(stored, schema) != stored:
        raise ValueError('EVT-WORKBOOK: source schema differs from current owner evidence')
    if request.get('operation') in ('activate', 'update'):
        from event_activation import require_loader_controls
        require_loader_controls(schema.sections_by_discriminator['learningEvents'].attribute_names)
    selected = source_records(request, evidence['foundations'].get('child_eligibility'),
        snapshot=evidence['foundations'].get('event_update_snapshot' if request.get('operation') == 'update'
                                            else 'event_activation_snapshot'), now=now)
    records = {name: (tuple(section.attribute_names), None)
               for name, section in schema.sections_by_discriminator.items()}
    for name, (headers, rows) in selected.items():
        if rows:
            if not set(headers) <= set(schema.sections_by_discriminator[name].attribute_names):
                raise ValueError('EVT-WORKBOOK: requested fields are not registered')
            records[name] = (headers, rows)
    writer = shared('event_loader_workbook_writer', 'pillars/hcm/learning-management/learning-catalog/manage-events/scripts/event_workbook_adapter.py')
    writer.write_sample_workbook(schema, records, Path(path))
