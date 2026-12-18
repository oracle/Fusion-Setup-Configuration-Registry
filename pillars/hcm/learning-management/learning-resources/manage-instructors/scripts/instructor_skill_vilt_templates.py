"""Meeting-template selection and loader contracts; no external writes.

Templates belong to an existing instructor VILT association, not the root.
Live registration/describe checks qualify every load; generated keys are omitted.
"""
import copy
import time
from dataclasses import replace
from instructor_vilt_contract import (RESOURCE, CHILD, require, fingerprint,
    business_number, clean_text, identifier, normalize)
import instructor_business_template as templates
import classroom_workflow as shared

TEMPLATES = 'providerTemplates'
FIELDS = ('providerTemplateId', 'providerTemplateNumber', 'templateId',
          'providerTemplateName', 'providerTemplateType', 'providerTemplateStatus')
WRITE_FIELDS = ('templateId', 'providerTemplateType', 'providerTemplateStatus')
ACTIVE = 'ORA_ACTIVE'


def response_items(response):
    """Map provider validation fields observed in the instructor UI.

    instructor-details-page.html:e62fd0ba8f307a22ad3f1bdda95af9a3d0727851:174-178
    uses templateName for display and templateId for selection. Its save chain
    at the same revision, lines 38-47, recognizes the special DEFAULT ID.
    Display labels are not persisted as provider template names.
    """
    items = response['result'].get('meetingTemplates') or []
    require(isinstance(items, list), 'Unsupported meeting-template response')
    result = []
    for row in items:
        require(isinstance(row, dict), 'Unsupported meeting-template response item')
        template_id = clean_text(row.get('templateId'), 240)
        name = row.get('templateName')
        if template_id == 'DEFAULT' and name in (None, ''):
            name = 'Provider default'
        result.append({'templateId': template_id, 'providerTemplateName': clean_text(name, 240),
                       'providerTemplateType': 'ORA_MEETING'})
    return result


def binding(plan):
    """Stable across add/update and proof refresh; changes in identity invalidate it."""
    return fingerprint({key: plan[key] for key in ('context', 'body', 'providerType', 'binding')})


def clean_items(items):
    require(isinstance(items, list), 'Template choices must be a complete list')
    safe = []
    for item in items:
        require(isinstance(item, dict) and set(item) == {'templateId', 'providerTemplateName', 'providerTemplateType'},
                'Unsupported provider template response mapping')
        row = {key: clean_text(item[key], 240 if key != 'providerTemplateType' else 30) for key in item}
        require(row['providerTemplateType'] == 'ORA_MEETING', 'Only meeting templates are supported')
        safe.append(row)
    require(len({row['templateId'] for row in safe}) == len(safe), 'Duplicate provider template identities')
    return safe


def catalog(items, plan, *, clock=time.time):
    safe = clean_items(items)
    page = {'context': copy.deepcopy(plan['context']), 'binding': binding(plan),
            'observedAt': clock(), 'items': safe}
    page['version'] = fingerprint(page)
    page['candidates'] = [{'label': 'M' + str(i + 1), **row} for i, row in enumerate(safe)]
    return page


def select(proof, plan, *, clock=time.time):
    require(isinstance(proof, dict) and set(proof) == {'page', 'version', 'label'}, 'Select a displayed meeting template')
    page = proof['page']
    require(isinstance(page, dict) and set(page) == {'context', 'binding', 'observedAt', 'items', 'version', 'candidates'},
            'Invalid meeting-template choices')
    require(type(page['observedAt']) in (int, float) and 0 <= clock() - page['observedAt'] <= 3600,
            'Meeting-template choices expired; separately approve fresh provider validation')
    expected = catalog(page['items'], plan, clock=lambda: page['observedAt'])
    require(page == expected and proof['version'] == page['version'],
            'Meeting-template choices changed or belong to another instructor, user, account or operator')
    rows = [row for row in page['candidates'] if row['label'] == proof['label']]
    require(len(rows) == 1, 'Use one bound returned meeting template')
    return {key: value for key, value in rows[0].items() if key != 'label'}


def choices(page, page_number=1, *, clock=time.time):
    """Apply the sole DEFAULT rule or display bounded choices; never call Fusion."""
    require(isinstance(page, dict) and set(page) == {'context', 'binding', 'observedAt', 'items', 'version', 'candidates'},
            'Use the retained meeting-template choice page')
    body = {key: page[key] for key in ('context', 'binding', 'observedAt', 'items')}
    require(page['version'] == fingerprint(body) and clean_items(page['items']) == page['items'], 'Meeting-template choices changed')
    require(type(page['observedAt']) in (int, float) and 0 <= clock() - page['observedAt'] <= 3600,
            'Meeting-template choices expired; separately approve fresh provider validation')
    expected = [{'label': 'M' + str(i + 1), **row} for i, row in enumerate(page['items'])]
    require(page['candidates'] == expected, 'Displayed meeting-template choices changed')
    total = len(expected)
    pages = max(1, (total + 9) // 10)
    require(type(page_number) is int and 1 <= page_number <= pages, 'Choose an available template page')
    start = (page_number - 1) * 10
    automatic = total == 1 and expected[0]['templateId'] == 'DEFAULT'
    return {'state': 'auto_selected' if automatic else 'selection_required' if total else 'no_templates',
            'question': None if automatic else 'Which returned meeting template would you like to add?' if total else 'No meeting templates were returned.',
            'version': page['version'], 'pageNumber': page_number, 'pageSize': 10,
            'totalCandidates': total, 'totalPages': pages,
            'nextPage': page_number + 1 if page_number < pages else None,
            'candidates': copy.deepcopy(expected[start:start + 10]),
            'selectedLabel': 'M1' if automatic else None}


def automatic_selection(page, *, clock=time.time):
    """Return a normal bound proof only for a fresh, verified sole DEFAULT."""
    dialogue = choices(page, clock=clock)
    if dialogue['state'] == 'auto_selected':
        return {'page': copy.deepcopy(page), 'version': page['version'], 'label': dialogue['selectedLabel']}
    return None


def normalize_request(value):
    require(isinstance(value, dict) and {'vilt', 'templateSelection'} <= set(value)
            and not set(value) - {'vilt', 'templateSelection', 'providerTemplateStatus'},
            'Provide the retained VILT request and bound template choice')
    result = copy.deepcopy(value)
    result['vilt'] = normalize(value['vilt'])
    require(result['vilt']['operation'] == 'update', 'Save and read back the VILT association before adding a template')
    # HCM Bronze PostLearningVirtualClassroomsTechTest.xml:80-97 posts a child
    # without status and asserts ORA_ACTIVE. Serialize it explicitly for Core's
    # mandatory field contract and disclose it in the normal load preview.
    result['providerTemplateStatus'] = clean_text(value.get('providerTemplateStatus', ACTIVE), 32)
    require(result['providerTemplateStatus'] == ACTIVE,
            'Meeting-template creation supports the source-verified Active status only')
    return result


def check_loader(schema, metadata):
    node = metadata.get('children', {}).get(CHILD, {}).get('children', {}).get(TEMPLATES, {})
    attrs = {a['name']: a for a in node.get('attributes', [])}
    require(schema.discriminator == RESOURCE and
            schema.components.get(CHILD, {}).get('ParentBusObjFileDiscriminator') == RESOURCE and
            schema.components.get(TEMPLATES, {}).get('ParentBusObjFileDiscriminator') == CHILD,
            'Template loader hierarchy differs from instructor/VILT/template')
    section = schema.sections_by_discriminator.get(TEMPLATES)
    require(section is not None and set(WRITE_FIELDS) | {'instructorProviderAccountNumber', 'RestAction'} <= set(section.attribute_names),
            'Template loader fields or parent routing are unavailable')
    details = {templates.metadata.normalize_attribute_name(a.get('AttributeName', '')): a
               for a in schema.attributes.get(TEMPLATES, ())}
    require(details.get('instructorProviderAccountNumber', {}).get('AttributeMapKeyReferenceType') == 'PARENT',
            'Template parent association routing is unverified')
    require(all(attrs.get(name, {}).get('updatable') is True and attrs[name].get('allowChanges') != 'never'
                for name in WRITE_FIELDS), 'Template REST write fields are unavailable')
    require(attrs.get('providerTemplateId', {}).get('hasDefaultValueExpression') is True,
            'Generated template identity is unverified')
    require(not any(a.get('inputRequired') is True and a['name'] not in WRITE_FIELDS for a in attrs.values()),
            'Additional mandatory template inputs are unsupported')
    require(('create', 'POST') in {(a.get('name'), a.get('method')) for a in node.get('collection', {}).get('actions', [])},
            'Template creation is not advertised')
    require('MERGE' in str(schema.components[TEMPLATES].get('SupportedActionsCode', '')),
            'Template loader creation is not registered')
    return section


def expected_values(value, plan, association, existing):
    value = normalize_request(value)
    chosen = select(value['templateSelection'], plan)
    require(str(association.get('instructorProviderAccountId')) == value['vilt']['associationId'] and
            association.get('instructorProviderAccountStatus') == value['vilt']['instructorProviderAccountStatus'] == ACTIVE,
            'Select an existing Active VILT association without changing its status')
    require(not any(str(row.get('templateId')) == chosen['templateId'] for row in existing),
            'Meeting template already exists on this association; do not create a duplicate')
    return {'RestAction': 'POST', 'instructorProviderAccountNumber': business_number(association.get('instructorProviderAccountNumber')),
            **{name: chosen[name] for name in ('templateId', 'providerTemplateType')},
            'providerTemplateStatus': value['providerTemplateStatus']}


def write_source(schema, values, output):
    sections = tuple(schema.sections_by_discriminator[name] for name in (RESOURCE, CHILD, TEMPLATES))
    templates._select_bundled_writer_runtime()
    templates.workbook_io.write_sample_workbook(replace(schema, sections=sections), {
        RESOURCE: (('instructorNumber', 'RestAction'), None),
        CHILD: (('instructorProviderAccountNumber', 'instructorNumber', 'RestAction'), None),
        TEMPLATES: (tuple(values), tuple(values.values()))}, output)


def validate_captured(session, values):
    actual = []
    for load in session.loads:
        for member in load.members:
            require(member.content is None and member.rows is not None, 'Use the captured template XLSX')
            for section, headers, rows, *extra in member.rows:
                require(section in {RESOURCE, CHILD, TEMPLATES}, 'Unexpected template source section')
                for row in rows:
                    require(section == TEMPLATES and len(headers) == len(row) and len(headers) == len(set(headers)),
                            'Template load must not write the instructor or VILT account')
                    actual.append(dict(zip(headers, map(str, row))))
    require(actual == [values], 'Captured template payload differs from the exact selection')


def verify_readback(expected, before, after):
    fields = set(WRITE_FIELDS)
    require(isinstance(expected, dict) and set(expected) == fields | {'instructorProviderAccountNumber'},
            'Incomplete template readback contract')
    matches = [row for row in after if all(str(row.get(k)) == expected[k] for k in fields)]
    require(len(matches) == 1, 'Meeting-template readback is missing or ambiguous')
    matched = matches[0]
    identifier(str(matched.get('providerTemplateId')))
    remaining = [row for row in after if row != matched]
    ordered = lambda rows: sorted(rows, key=lambda row: str(row.get('providerTemplateId')))
    require(ordered(before) == ordered(remaining), 'Existing templates changed; reconcile without replay')
    return matched
