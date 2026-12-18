"""Event detail intake bindings. Describe is evidence, never write authorization."""

DETAILS = (
    ('Summary', 'learningItemShortDescription', 'text'),
    ('Learning Objective', 'learningItemObjective', 'text'),
    ('Description', 'learningItemLongDescription', 'text'),
    ('Ideal Learner', 'learningItemIdealLearner', 'text'),
    ('Publisher', 'learningItemPublisher', 'owner'),
    ('Instruction Language', 'learningItemSupportedLanguages', 'owner'),
    ('Training Supplier', 'eventTrainingSupplierNumber', 'owner'),
    ('CAP Choice', None, 'cap'),
    ('Cover Art', None, 'media'),
    ('Trailer', None, 'media'),
)


def questions(state):
    answers = state.get('event_details', {})
    skipped = set(state.get('event_details_skipped', []))
    for label, attr, kind in DETAILS:
        if kind == 'cap' and answers.get(label, state.get(label)) == 'Custom' and not answers.get('CAP Number', state.get('CAP Number')):
            return [{'key': 'event_details.CAP Number', 'question': 'Provide a CAP name or number, or list available profiles for selection.'}]
        value = answers.get(label, state.get(label, state.get('inputs', {}).get('event', {}).get(attr)))
        if kind == 'cap' and value not in ('Verified default', 'Custom'):
            value = None
        if value not in (None, '') or (label in skipped and kind != 'cap'):
            continue
        if kind == 'cap':
            return [{'key': 'event_details.' + label, 'question': 'Which Catalog Administration Profile (CAP) should administer this event?',
                     'options': ['Verified default', 'Custom']}]
        options = ['Provide attachment' if kind == 'media' else 'Provide value', 'Leave unspecified']
        if kind == 'text':
            options = ['Enter manually', 'Generate', 'Leave unspecified']
        if kind == 'owner':
            options.insert(1, 'Show available values')
        guidance = (' Attach an image for Cover Art or an MP4 for Trailer. The Events asset workflow uploads it after verified Draft creation and before activation; rendition links are read-only.'
                    if kind == 'media' else '')
        return [{'key': 'event_details.' + label,
                 'question': (f'{label} (optional): enter it manually, Generate with Fusion AI, or leave unspecified.'
                              if kind == 'text' else f'{label} (optional): provide an attachment or leave unspecified.'
                              if kind == 'media' else f'{label} (optional): provide a value or leave unspecified.') + guidance,
                 'options': options}]
    if answers.get('CAP Choice', state.get('CAP Choice')) == 'Custom' and not answers.get('CAP Number', state.get('CAP Number')):
        return [{'key': 'event_details.CAP Number', 'question': 'Provide a CAP name or number, or list available profiles for selection.'}]
    return []


def answer(state, label, choice, *, value=None):
    """Handle a descriptive-field choice; Generate is an action, never field text."""
    from copy import deepcopy
    from event_generation import FIELDS, request
    if label not in FIELDS or choice not in ('Enter manually', 'Generate', 'Leave unspecified'):
        raise ValueError('EVT-DETAIL: select a supported descriptive field and intake choice')
    if choice == 'Generate':
        return request(state, [label])
    result = deepcopy(state)
    if choice == 'Enter manually':
        if not isinstance(value, str) or not value.strip():
            raise ValueError('EVT-DETAIL: provide the manual text')
        result.setdefault('event_details', {})[label] = value
        result['event_details_skipped'] = [f for f in result.get('event_details_skipped', []) if f != label]
    else:
        from event_generation import context
        if context(state)['values'][label]:
            raise ValueError('EVT-DETAIL: preserve supplied text or explicitly edit it before skipping')
        result['event_details_skipped'] = list(dict.fromkeys([*result.get('event_details_skipped', []), label]))
    return result


def qualify_text(registered, attributes):
    result = {}
    for label, attr, kind in DETAILS:
        if kind != 'text':
            continue
        meta = attributes.get(attr, {})
        if attr in registered and meta.get('updatable') is True and meta.get('allowChanges') != 'never':
            # The verified Redwood Summary control adds a business limit absent
            # from this field's REST Describe on previously observed target.
            maximum = int(meta['maxLength']) if meta.get('maxLength') else None
            if label == 'Summary':
                maximum = min(maximum, 255) if maximum else 255
            result[label] = {'attribute': attr, 'maxLength': maximum}
    return result


def map_text(row, qualified):
    result = {}
    for label, attr, kind in DETAILS:
        value = row.get(label)
        if value in (None, '') or kind != 'text':
            continue
        meta = qualified.get(label, {})
        if meta.get('attribute') != attr:
            raise ValueError(f'EVT-DETAIL: {label} needs current writable Describe and loader registration')
        if not isinstance(value, str):
            raise ValueError(f'EVT-DETAIL: {label} must be text')
        if meta.get('maxLength') and len(value) > int(meta['maxLength']):
            raise ValueError(f'EVT-DETAIL: {label} exceeds {meta["maxLength"]} characters')
        result[attr] = value
    return result


def unresolved(row, qualified=None):
    # Resource identities and media must be resolved by their existing owners.
    # Keeping these as explicit blockers prevents accepted answers being lost.
    from event_detail_references import map_values
    from event_media import selected_plans
    result = []
    for label, _, kind in DETAILS:
        if kind not in ('owner', 'media') or row.get(label) in (None, ''):
            continue
        try:
            if kind == 'owner':
                map_values({label: row[label]}, (qualified or {}).get('event_references', {}))
            else:
                selected_plans({label: row[label]}, (qualified or {}).get('event_media', {}))
        except ValueError:
            result.append(label)
    return result


def coverage(describe, sections):
    """One disposition for every described attribute, recursively, including outputs."""
    from event_policy_mappings import MAPPINGS
    maps = {'learningEvents': {a: label for label, a, _ in DETAILS if a},
            'activities': {'title': 'Activity Title', 'startDate': 'Start', 'endDate': 'End',
                           'timezone': 'Time Zone', 'classrooms': 'Classroom', 'instructors': 'Instructor Number',
                           'virtualClassroomURL': 'Meeting URL', 'providerType': 'Provider',
                           'providerInstructorAccountId': 'Provider Account', 'onlineMeetingType': 'Online Meeting'}}
    maps['learningEvents'].update({'learningItemTitle': 'Title', 'learningItemVisibility': 'Visibility',
        'learningItemCatalogProfileNumber': 'CAP Number', 'learningItemParentNumber': 'Course Number',
        'eventCapacityEnabled': 'Capacity Limits', 'eventCapacityMinimum': 'Minimum Capacity',
        'eventCapacityMaximum': 'Maximum Capacity'})
    for sheet, section in [('Events', 'learningEvents'), ('Activities', 'activities')]:
        maps[section].update({a: label for label, a, *_ in MAPPINGS[sheet]})
    rows = []
    def visit(name, meta, path):
        for a in meta.get('attributes', []):
            attr = a['name']; label = maps.get(name, {}).get(attr, '')
            writable = a.get('updatable') is True and a.get('allowChanges') != 'never'
            registered = attr in sections.get(name, [])
            if not writable:
                disposition = 'Read-only output; never submit'
            elif label:
                disposition = 'Business input; validate current owner and registration'
            elif attr in ('learningItemId', 'learningItemNumber', 'activityId', 'activityNumber', 'activityType', 'learningItemType', 'learningItemStatus'):
                disposition = 'Skill-managed identity, type or lifecycle; no free-form create input'
            else:
                disposition = 'Not exposed in intake; separate owner-qualified workflow required'
            rows.append({'resource': path, 'attribute': attr, 'label': label,
                'rest_required': bool(a.get('mandatory')), 'writable': writable,
                'registered': registered, 'allowChanges': a.get('allowChanges', ''),
                'default': a.get('defaultValue', ''), 'disposition': disposition,
                'description': a.get('annotations', {}).get('description', '')})
        for child, info in meta.get('children', {}).items():
            visit(child, info, path + '/' + child)
    visit('learningEvents', describe['Resources']['learningEvents'], 'learningEvents')
    described = {(r['resource'].split('/')[-1], r['attribute']) for r in rows}
    for section, attrs in sections.items():
        for attr in attrs:
            if (section, attr) not in described:
                rows.append({'resource': section, 'attribute': attr, 'label': '',
                    'rest_required': None, 'writable': None, 'registered': True,
                    'allowChanges': '', 'default': '',
                    'disposition': 'Loader-only field absent from REST Describe; Core/owner qualification required',
                    'description': ''})
    return rows


def annotate_spec(spec, describe, sections):
    """Explain business requirements and REST requirements separately in Excel."""
    from copy import deepcopy
    result = deepcopy(spec)
    rows = coverage(describe, sections)
    by_label = {(r['resource'], r['label']): r for r in rows if r['label']}
    for sheet in result['sheets']:
        resource = {'Events': 'learningEvents', 'Activities': 'learningEvents/activities'}.get(sheet['title'])
        for field in sheet['fields']:
            if sheet['title'] == 'Events' and field['name'] in ('Cover Art', 'Trailer'):
                field['guidance'] += (' REST: assets/assetBinaries attachment stage; optional business input; '
                    'separate approved upload after verified Draft creation. Not a Data Loader column.')
                continue
            row = by_label.get((resource, field['name']))
            if not row:
                continue
            field['guidance'] += (' REST: ' + row['attribute'] + '; ' +
                ('required' if row['rest_required'] else 'optional') +
                '; ' + ('registered' if row['registered'] else 'not registered: upload blocked') +
                '; ' + ('writable.' if row['writable'] else 'read-only: never submit.'))
    result['instructions'].append(['Requirements',
        'Row 2 shows Required, Optional, or Dependent (conditionally required) business input. Row 3 identifies REST mandatory and registration separately. Generated/defaulted identities can be REST mandatory without requiring user entry. REST fields not exposed in intake are catalogued in the companion field-coverage workbook; they are not implied to be supported.'])
    return result
