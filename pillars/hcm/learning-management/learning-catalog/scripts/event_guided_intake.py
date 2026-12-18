"""Business-only Events dialogue and bulk template contract. Never authorizes a load."""
from copy import deepcopy

CREATION_OUTCOMES = ('Save as Draft', 'Create and activate')


def lov_question(label, *, required=False, supplied=None, skipped=False):
    """Dialogue only. Supplied values still need the owning lookup's validation."""
    if not isinstance(label, str) or not label.strip():
        raise ValueError('A readable LOV field label is required')
    if supplied not in (None, ''):
        return {'state': 'validate_supplied', 'field': label, 'value': supplied}
    if skipped and not required:
        return {'state': 'omitted', 'field': label, 'apply_default': False}
    options = ['I know the value', 'Show available values']
    if not required:
        options.append('Leave unspecified')
    return {'state': 'ask', 'field': label,
            'question': f'{label} ({"required" if required else "optional"}): do you know the value, or would you like to see the available values?',
            'options': options}


def field(name, requirement, guidance, choices=()):
    return dict(name=name, requirement=requirement, guidance=guidance, choices=list(choices))


FIELDS = {
    'Events': [
        field('Event Reference (input only)', 'Required', 'Unique reference, e.g. E001. Repeat it on Activities and Audience. Not a Fusion number.'),
        field('Title', 'Required', 'Event title.'),
        field('Creation Outcome', 'Optional', 'Leave blank for the final review before Data Loader upload. An early preference is retained. Activation follows verified Draft creation and separate approval.', CREATION_OUTCOMES),
        field('Summary', 'Optional', 'Short description. Omit to leave unspecified.'),
        field('Description', 'Optional', 'Long description. Subject to current registration.'),
        field('Visibility', 'Optional', 'Blank proposes Public. Private requires Audience rows and a qualified association route.', ('Public', 'Private')),
        field('CAP Choice', 'Optional', 'Blank proposes the verified default CAP visible to Everyone. CAP is administration, not learner access.', ('Verified default', 'Custom')),
        field('CAP Number', 'Dependent', 'Required for Custom CAP. Resolve and verify access before load.'),
        field('Numbering', 'Optional', 'Blank proposes Fusion generated. Generated keys must be registered.', ('Fusion generated', 'Custom')),
        field('Event Number', 'Dependent', 'Required for Custom numbering; otherwise leave blank. Uniqueness checked live.'),
        field('Capacity Limits', 'Required', 'Explicit choice. Disabled means no event min/max limits.', ('Enabled', 'Disabled')),
        field('Minimum Capacity', 'Dependent', 'Required when limits Enabled. Nonnegative whole number, not greater than maximum.'),
        field('Maximum Capacity', 'Dependent', 'Required when limits Enabled. Positive whole number. Classroom capacity checked live.'),
    ],
    'Activities': [
        field('Event Reference (input only)', 'Required', 'Exact reference from Events. At least one activity per event.'),
        field('Activity Reference (input only)', 'Required', 'Unique within the event, e.g. A001. Preserve during corrections.'),
        field('Activity Title', 'Required', 'Explicit title. Ask before copying the event title.'),
        field('Delivery Mode', 'Required', 'Explicit choice. Virtual and mixed delivery require current meeting, provider and resource qualification.', ('In person', 'Virtual instructor-led', 'Mixed delivery')),
        field('Start', 'Required', 'ISO timestamp with seconds and offset, e.g. 2026-11-10T22:00:00+05:30. Text preserves timezone.'),
        field('End', 'Required', 'ISO timestamp with offset. For overnight activity enter the next calendar date.'),
        field('Time Zone', 'Required', 'IANA name, e.g. Asia/Kolkata. Offset must agree on both dates; not a fixed LOV.'),
        field('Classroom', 'Dependent', 'Required for In person or Mixed delivery. Exact classroom number, resolved live.'),
        field('Online Meeting', 'Required', 'Choose None explicitly for in-person only, Meeting URL, or Provider meeting. Never infer from a classroom.', ('None', 'Meeting URL', 'Provider meeting')),
        field('Meeting URL', 'Dependent', 'Required for Meeting URL. HTTPS joining URL. Leave blank for None; provider-generated URL must not be invented.'),
        field('Provider', 'Dependent', 'Required for Provider meeting. Use current owner lookup; no static provider list.'),
        field('Provider Account', 'Dependent', 'Required for Provider meeting. Exact existing account, validated by owner.'),
        field('Instructor Number', 'Optional', 'Required if provider contract requires an instructor. Existing identity only; route qualification required.'),
        field('Activity Number', 'Optional', 'Explicit custom number if desired; otherwise generate through verified mapping.'),
    ],
    'Audience': [
        field('Event Reference (input only)', 'Dependent', 'Required on every populated Audience row. Event must be Private.'),
        field('Audience Type', 'Dependent', 'Private needs at least one resolved Person or User Group. CAP contributors do not qualify.', ('Person', 'User Group')),
        field('Reference Type', 'Dependent', 'Person: number, exact name or work email. User Group: number or exact name.', ('number', 'name', 'email')),
        field('Audience Reference', 'Dependent', 'Person number or exact group name/number. Preserve identifiers as text.'),
    ],
}


LEGACY_FIELDS = deepcopy(FIELDS)
from event_policy_mappings import fields as policy_fields
for _sheet in ('Events', 'Activities'):
    FIELDS[_sheet].extend(policy_fields(_sheet))
    LEGACY_FIELDS[_sheet].extend(policy_fields(_sheet))
FIELDS['Events'] = [f for f in FIELDS['Events'] if f['name'] != 'Event Reference (input only)']
FIELDS['Events'][0]['guidance'] = 'Unique event title in this workbook. Select this title on Activities and Audience. Resolve duplicate titles before linking.'
FIELDS['Events'].extend([
    field('Course Link', 'Required', 'Choose Standalone or Linked to course. Course linkage is separate from activity membership.', ('Standalone', 'Linked to course')),
    field('Course Number', 'Dependent', 'Required for Linked to course. Existing course number; resolved live. Execution requires a qualified Data Loader relationship contract.'),
])
for sheet in ('Activities', 'Audience'):
    FIELDS[sheet] = [f for f in FIELDS[sheet] if f['name'] not in ('Event Reference (input only)', 'Activity Reference (input only)')]
    FIELDS[sheet].insert(0, field('Event', 'Required' if sheet == 'Activities' else 'Dependent',
        'Select the parent event title from Events. Repeat the same event for each of its activities or audience members.'))


PREVIOUS_FIELDS = deepcopy(FIELDS)
AUTOMATIC_COLUMNS = {'Creation Outcome', 'CAP Choice', 'CAP Number', 'Numbering',
                     'Event Number', 'Activity Number'}
for _sheet in FIELDS:
    FIELDS[_sheet] = [f for f in FIELDS[_sheet] if f['name'] not in AUTOMATIC_COLUMNS]

# Preserve both historical header sets before extending the current business template.
OLDER_FIELDS = deepcopy(FIELDS)
from event_detail_fields import DETAILS
_existing = {f['name']: f for f in FIELDS['Events']}
_details = []
for _label, _attr, _kind in DETAILS:
    _details.append(deepcopy(_existing.get(_label) or field(_label, 'Optional',
        'Optional. Leave blank to omit. Resolve current owner values before loading.'
        if _kind == 'owner' else
        'Optional retained attachment path: image for Cover Art, MP4 for Trailer. Validated files upload in a separate approved asset stage after verified Draft creation; read-only rendition links cannot be submitted.'
        if _kind == 'media' else 'Optional text. Validated against current REST Describe and loader registration.')))
    if _kind == 'cap':
        _details[-1] = field('CAP Choice', 'Optional', 'Blank proposes verified default; custom requires CAP Number and owner verification.', ('Verified default', 'Custom'))
        _details.append(field('CAP Number', 'Dependent', 'Required for Custom CAP. Resolve and verify access before loading.'))
FIELDS['Events'] = [FIELDS['Events'][0], *_details,
                   *[f for f in FIELDS['Events'][1:] if f['name'] not in {d[0] for d in DETAILS}]]

AUTOMATIC_COLUMNS = AUTOMATIC_COLUMNS - {'CAP Choice', 'CAP Number'}
for _field in FIELDS['Activities']:
    if _field['name'] == 'Instructor Number':
        _field['requirement'] = 'Dependent'

# Keep the preceding detail-template headers readable after adding generation intent.
DETAIL_PREVIOUS_FIELDS = deepcopy(FIELDS)
FIELDS['Events'].insert(1, field('Generate Fields', 'Optional',
    'Optional Fusion AI request: select one field, All descriptive fields, or paste comma-separated field names. '
    'Existing text is context, not overwritten until review. Return this workbook to the skill; generation must be reviewed before upload.',
    ('All descriptive fields', 'Summary', 'Learning Objective', 'Description', 'Ideal Learner')))
for _field in FIELDS['Events']:
    if _field['name'] in ('Summary', 'Learning Objective', 'Description', 'Ideal Learner'):
        _field['guidance'] += ' Use Generate Fields to request Fusion AI suggestions, reviewed before use.'
    if _field['name'] == 'Summary':
        _field['guidance'] += ' Maximum 255 characters.'

DEPENDENCIES = {
    'Events': {
        'CAP Number': ('CAP Choice = Custom', [('CAP Choice', ['Custom'])]),
        'Minimum Capacity': ('Capacity Limits = Enabled', [('Capacity Limits', ['Enabled'])]),
        'Maximum Capacity': ('Capacity Limits = Enabled', [('Capacity Limits', ['Enabled'])]),
        'Course Number': ('Course Link = Linked to course', [('Course Link', ['Linked to course'])]),
        'Waitlist Limit': ('Waitlisting = Yes', []),
        'Waitlist Maximum': ('Waitlisting = Yes AND Waitlist Limit = Yes', [('Waitlisting', ['Yes']), ('Waitlist Limit', ['Yes'])]),
        'Waitlist Joining Rule': ('Waitlisting = Yes', []),
        'Waitlist Cutoff Days': ('Waitlisting = Yes', []),
    },
    'Activities': {
        'Classroom': ('Delivery Mode = In person or Mixed delivery', [('Delivery Mode', ['In person','Mixed delivery'])]),
        'Meeting URL': ('Online Meeting = Meeting URL', [('Online Meeting', ['Meeting URL'])]),
        'Provider': ('Online Meeting = Provider meeting', [('Online Meeting', ['Provider meeting'])]),
        'Provider Account': ('Online Meeting = Provider meeting; also supply Provider', [('Online Meeting', ['Provider meeting'])]),
        'Instructor Number': ('Provider / Provider Account contract; skill checks if required', []),
        'Minimum Attendance': ('Attendance Unit is supplied', [('Attendance Unit', None)]),
        'Attendance Unit': ('Minimum Attendance is supplied', [('Minimum Attendance', None)]),
        'Insufficient Attendance Status': ('Minimum Attendance / Attendance Unit and Attendance Processing policy', []),
        'Nonattendance Status': ('Attendance Processing and delivery policy', []),
        'Breakout Rooms': ('Online Meeting / Provider / Provider Account support', []),
    },
    'Audience': {
        'Event': ('Events.Visibility = Private; select its event title', []),
        'Audience Type': ('Event refers to a Private event', [('Event', None)]),
        'Reference Type': ('Audience Type: Person = number, name or email; User Group = name or number', [('Audience Type', None)]),
        'Audience Reference': ('Audience Type and Reference Type', [('Audience Type', None), ('Reference Type', None)]),
    },
}
for _sheet, _fields in FIELDS.items():
    for _field in _fields:
        if _field['name'] in DEPENDENCIES.get(_sheet, {}):
            _text, _when = DEPENDENCIES[_sheet][_field['name']]
            _field['dependsOn'] = _text
            _field['requiredWhen'] = _when if _field['requirement'] == 'Dependent' else []


def next_questions(state):
    """Return the next small dialogue group, retaining all previous answers."""
    recovery = resource_selection_questions(state)
    if recovery:
        return recovery
    from event_generation import next_step
    generation = next_step(state)
    if generation:
        return generation
    mode = state.get('creation_mode')
    if state.get('stage') == 'final_review' and state.get('creation_outcome') not in CREATION_OUTCOMES:
        return [{'key': 'creation_outcome',
                 'question': 'Before uploading this event, would you like to Save as Draft or Create and activate? Activation follows verified Draft creation and separate approval.',
                 'options': list(CREATION_OUTCOMES)}]
    if state.get('stage') == 'final_review':
        return []
    if mode not in ('single', 'bulk'):
        return [{'key': 'creation_mode', 'question': 'Would you like to create one event or many events using an Excel upload?',
                 'options': ['One event', 'Many events (Excel upload)']}]
    if mode == 'bulk' and not state.get('workbook_received'):
        return [{'key': 'workbook', 'question': 'Provide the blank Events template, then ask the user to return the completed workbook.'}]
    if mode == 'single':
        from event_detail_fields import questions
        details = questions(state)
        if details:
            return details
    return activity_questions(state)


def activity_questions(state):
    if not state.get('activities'):
        return [{'key': 'activities', 'question': 'How many activities does this event need, and what are their titles, dates, times and time zones?'}]
    for index, activity in enumerate(state.get('activities', [])):
        prefix = f'activities.{index}.'
        for key, question, options in (
            ('Delivery Mode', 'How will this activity be delivered?', LEGACY_FIELDS['Activities'][3]['choices']),
            ('Online Meeting', 'Does this activity need a meeting URL or a provider-managed VILT meeting?', LEGACY_FIELDS['Activities'][8]['choices']),
        ):
            if activity.get(key) not in options:
                return [{'key': prefix + key, 'question': f'Activity {index+1}: {question}', 'options': options}]
        needed = []
        if activity['Delivery Mode'] in ('In person', 'Mixed delivery'):
            needed.append('Classroom')
        if activity['Online Meeting'] == 'Meeting URL':
            needed.append('Meeting URL')
        elif activity['Online Meeting'] == 'Provider meeting':
            needed.extend(['Provider', 'Provider Account', 'Instructor Number'])
        missing = [name for name in needed if not str(activity.get(name, '')).strip()]
        if missing:
            return [{'key': prefix + name, 'question': f'Activity {index+1}: provide {name}.'} for name in missing]
    return []


def resource_selection_questions(state):
    """Dialogue routing only; answers never satisfy access or loader validation."""
    if state.get('resource_filter_session_refresh_required'):
        return [{'key': 'resource_filter_session_refresh',
                 'question': 'Learning resource Set filtering changed. Sign out and sign back into Fusion; renew Core authentication, then refresh the effective profile and repeat resource lookups before continuing.',
                 'state': 'blocked_pending_session_refresh'}]
    lookup = state.get('resource_lookup')
    if not lookup:
        return []
    if lookup.get('outcome') in ('denied', 'error', 'incomplete'):
        return [{'key': 'resource_lookup_repair', 'state': 'blocked',
                 'question': 'The resource lookup failed or is incomplete. Resolve its access, authentication or lookup error before continuing; this is not an empty result.'}]
    if lookup.get('outcome') != 'empty':
        return []
    filtering = lookup.get('effective_set_filter')
    if filtering not in ('Y', 'N'):
        return [{'key': 'resource_set_filter', 'state': 'lookup_required',
                 'question': 'Read the current Learning resource Set-filter profile through its owner before offering resource recovery choices.'}]
    label = lookup.get('label') or 'Learning resources'
    options = []
    if lookup.get('required') is False:
        options.append('Continue without this optional resource')
    if filtering == 'Y':
        options.extend(['Keep filtering and repair scoped access', 'Review changing Set filtering'])
        detail = ('Set filtering is enabled and may restrict the results; an empty lookup alone does not prove missing access. '
                  'Changing the Site profile affects instructors, classrooms and suppliers across the environment and requires separate exact approval.')
    else:
        options.append('Correct the reference or choose another resource')
        detail = 'Set filtering is already disabled; changing it again will not resolve this empty lookup.'
    if lookup.get('required') is not False:
        detail += ' This resource is required for the selected delivery contract; it cannot be skipped.'
    return [{'key': 'resource_selection_recovery', 'state': 'ask',
             'question': f'No accessible matches for {label}. {detail}', 'options': options}]


def template_spec(rows=100, *, include_policies=False):
    if type(rows) is not int or not 1 <= rows <= 5000:
        raise ValueError('Template rows must be between 1 and 5000')
    if type(include_policies) is not bool:
        raise ValueError('Template policy selection must be explicit')
    sheets = [{'title': title, 'fields': deepcopy(fields)} for title, fields in FIELDS.items()]
    if not include_policies:
        from event_policy_mappings import MAPPINGS
        # Descriptions, effort and external delivery URLs belong to the basic
        # activity definition. Waitlist/completion/attendance controls do not.
        basic_details = {'Activity Description', 'Expected Effort (seconds)', 'External Details URL'}
        for sheet in sheets:
            advanced = {row[0] for row in MAPPINGS.get(sheet['title'], [])} - basic_details
            sheet['fields'] = [field for field in sheet['fields'] if field['name'] not in advanced]
    for sheet in sheets:
        if sheet['title'] in ('Activities', 'Audience'):
            sheet['fields'][0]['listFormula'] = f'INDIRECT("\'Events\'!$A$4:$A${rows+3}")'
    return {'rows': rows, 'sheets': sheets,
            'instructions': [
                ['Purpose', 'One template for one or many events, each with multiple activities. Return completed workbook to the Events skill, not directly to the Data Loader.'],
                ['Legend', 'Required = always needed. Dependent = needed when the stated condition applies. Optional = may be omitted.'],
                ['Entry rows', f'Enter data from row 4. {rows} rows per sheet are formatted with dropdowns. Leave unused rows entirely blank.'],
                ['Linkage', 'Enter unique titles on Events first. On Activities/Audience choose the parent in the Event dropdown. Two activities for one event = two rows selecting the same Event. Internal keys are generated by the skill.'],
                ['Course linkage', 'Choose Standalone or Linked to course on Events. Supply an existing Course Number for linked events. Unsupported relationship mappings block execution; they never become standalone silently.'],
                ['Corrections', 'If you rename an event, update its Event selections on Activities/Audience. Deleted, missing or ambiguous parents block validation. Save and return the corrected workbook.'],
                ['Defaults', 'Propose Public, Draft, Fusion-generated numbers and verified default CAP. Review these before Core approval.'],
                ['Skill-managed values', 'Generated numbers, internal references and CAP defaults are prepared by the skill. Request custom numbers or a different CAP in chat; explicit choices are retained and validated.'],
                ['Final review', 'The skill asks Save as Draft or Create and activate before upload. Resource availability must pass live lookup; Undefined cannot be accepted as Available. Neither save choice is prefilled or inferred.'],
                ['Delivery', 'Choose delivery and Online Meeting explicitly for every activity. Classroom selection never implies no VILT meeting.'],
                ['Lookups', 'Classrooms, providers, accounts, instructors and CAP are resolved live. Static dropdowns express business intent, not proof of backend support.'],
                ['Conditional inputs', 'Read row 3 of each sheet. In-person needs classroom. URL needs Meeting URL. Provider meeting needs provider/account plus any owner-required instructor.'],
                ['Advanced policies', 'Ask separately about enrollment, waitlists, attendance, notifications and related materials before final review. Only qualified contracts can be loaded.'],
                ['Current limits', 'In-person, Webinar and mixed URL/Teams/Zoom creation require current delivery qualification. Private Person/User Group audiences use a separately approved Data Loader session after verified Draft creation; current registration, keys, access and exact audience readback are required. Private live processing/learner acceptance is not yet certified. VILT/mixed delivery requires its supported provider contract. Preserve supplied selections and report blockers.'],
                ['Validation', 'Dropdowns assist entry; pasted values, dates, offsets, dependencies and identities are revalidated on return. Missing required inputs block the affected event.'],
                ['Execution', 'Each complete event and all its activities use one Core live session. No assumed atomic multi-event transaction. Separate approval for activation and any qualified audience session.'],
                ['Recovery', 'Keep per-event receipts and readback. Reconcile partial/uncertain loads before further writes. Never automatically replay creation.'],
            ]}


def _validate_legacy_rows(sheets):
    """Return retained business rows plus precise correction/qualification findings."""
    retained = {name: [deepcopy(row) for row in sheets.get(name, []) if any(v not in ('', None) for v in row.values())]
                for name in LEGACY_FIELDS}
    row_numbers = {name: [index for index, row in enumerate(sheets.get(name, []), 4)
                          if any(v not in ('', None) for v in row.values())] for name in LEGACY_FIELDS}
    errors, blockers = [], []
    for name in set(sheets) - set(LEGACY_FIELDS):
        errors.append(f'Unknown sheet {name}')
    for name, rows in retained.items():
        known = {f['name'] for f in LEGACY_FIELDS[name]} | {f['name'] for f in FIELDS[name]}
        for index, row in zip(row_numbers[name], rows):
            where = f'{name} row {index}'
            for key in set(row) - known:
                errors.append(f'{where}: unknown column {key}')
            for f in LEGACY_FIELDS[name]:
                value = row.get(f['name'])
                if f['requirement'] == 'Required' and (value is None or str(value).strip() == ''):
                    errors.append(f"{where}: {f['name']} is required")
                elif value not in ('', None) and f['choices'] and value not in f['choices']:
                    errors.append(f"{where}: invalid {f['name']}")
    parents = {}
    for row in retained['Events']:
        key = row.get('Event Reference (input only)')
        if key in parents:
            errors.append(f'Events: duplicate reference {key}')
        parents[key] = row
        for choice, selected, dependent in [('CAP Choice', 'Custom', 'CAP Number'), ('Numbering', 'Custom', 'Event Number')]:
            if row.get(choice) == selected and not row.get(dependent):
                errors.append(f'{key}: {dependent} is required for {selected}')
            if row.get(choice) != selected and row.get(dependent):
                errors.append(f'{key}: select {selected} to use {dependent}')
        if row.get('Capacity Limits') == 'Enabled':
            try:
                minimum, maximum = [int(str(row.get(k, ''))) for k in ('Minimum Capacity', 'Maximum Capacity')]
                if minimum < 0 or maximum < 1 or minimum > maximum:
                    raise ValueError()
            except (TypeError, ValueError):
                errors.append(f'{key}: valid whole-number minimum/maximum capacities required')
        elif any(row.get(k) not in ('', None) for k in ('Minimum Capacity', 'Maximum Capacity')):
            errors.append(f'{key}: remove min/max or enable capacity limits explicitly')
    seen, populated = set(), set()
    for row in retained['Activities']:
        key, child = row.get('Event Reference (input only)'), row.get('Activity Reference (input only)')
        if key not in parents or (key, child) in seen:
            errors.append(f'Activities: unknown parent or duplicate activity {key}/{child}')
        seen.add((key, child)); populated.add(key)
        for q in activity_questions({'activities': [row]}):
            if q['key'] != 'creation_outcome':  # Event-level choice is validated on Events rows.
                errors.append(f'{key}/{child}: {q["question"]}')
        mode, meeting = row.get('Delivery Mode'), row.get('Online Meeting')
        if mode in ('Virtual instructor-led', 'Mixed delivery') and meeting == 'None':
            errors.append(f'{key}/{child}: virtual delivery requires a meeting choice')
        if mode == 'In person' and meeting not in ('None', '', None):
            errors.append(f'{key}/{child}: confirm Mixed delivery when adding an online meeting to in-person delivery')
        if meeting != 'Meeting URL' and row.get('Meeting URL'):
            errors.append(f'{key}/{child}: Meeting URL conflicts with Online Meeting choice')
        if meeting != 'Provider meeting' and (row.get('Provider') or row.get('Provider Account')):
            errors.append(f'{key}/{child}: provider details conflict with Online Meeting choice')
        if mode == 'Virtual instructor-led' and row.get('Classroom'):
            errors.append(f'{key}/{child}: confirm Mixed delivery or explicitly remove classroom')
        if meeting == 'Meeting URL':
            from urllib.parse import urlsplit
            try:
                url = urlsplit(str(row.get('Meeting URL', '')))
                if url.scheme != 'https' or not url.hostname or url.username or url.password:
                    raise ValueError()
            except ValueError:
                errors.append(f'{key}/{child}: valid HTTPS meeting URL without credentials required')
        from datetime import datetime, timezone
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
        try:
            zone = ZoneInfo(str(row.get('Time Zone', '')))
            start, end = [datetime.fromisoformat(str(row.get(k, ''))) for k in ('Start', 'End')]
            if any(t.tzinfo is None or t.utcoffset() != t.astimezone(zone).utcoffset() for t in (start, end)):
                raise ValueError()
            if end.astimezone(timezone.utc) <= start.astimezone(timezone.utc):
                raise ValueError()
        except (ValueError, ZoneInfoNotFoundError):
            errors.append(f'{key}/{child}: valid start/end offsets and IANA zone required; end must follow start')
        # Intake is not execution. Virtual/mixed answers go through
        # event_vilt_intake and live delivery/provider/resource qualification.
    for key in parents.keys() - populated:
        errors.append(f'{key}: at least one activity is required')
    for name, number in [('Events', 'Event Number'), ('Activities', 'Activity Number')]:
        numbers = [str(row[number]).strip() for row in retained[name] if row.get(number)]
        if len(numbers) != len(set(numbers)):
            errors.append(f'{name}: duplicate custom numbers')
    from event_intake_rows import group
    try:
        group(retained['Events'], retained['Activities'], retained['Audience'])
    except ValueError as exc:
        errors.append(str(exc))
    return {'rows': retained, 'errors': errors, 'blockers': blockers,
            'requires_audience_qualification':any(r.get('Visibility')=='Private' for r in retained['Events']),
            'ready_for_live_validation': bool(parents) and not errors and not blockers}


def validate_rows(sheets, *, legacy=None, qualified_policies=None):
    """Normalize readable parent selections; preserve the original business input.

    Internal references identify intake rows, not Fusion numbers or import keys.
    Persist the normalized proposal before capture and reconcile edits on resume.
    """
    if legacy is None:
        legacy = any('Event Reference (input only)' in row for row in sheets.get('Events', []))
    if legacy:
        return _policy_results(_validate_legacy_rows(sheets), qualified_policies)
    original = deepcopy(sheets)
    normalized = {name: [] for name in FIELDS}
    errors, blockers, titles = [], [], {}
    for name, rows in sheets.items():
        if name not in FIELDS:
            errors.append(f'Unknown sheet {name}')
            continue
        known = {f['name'] for f in PREVIOUS_FIELDS[name]} | {f['name'] for f in FIELDS[name]}
        for number, row in enumerate(rows, 4):
            for key in set(row) - known:
                errors.append(f'{name} row {number}: unknown column {key}')
    for index, row in enumerate(sheets.get('Events', []), 4):
        if not any(v not in ('', None) for v in row.values()):
            normalized['Events'].append({}); continue
        title = row.get('Title')
        label = title.strip().casefold() if isinstance(title, str) else ''
        if not label or label in titles:
            errors.append(f'Events row {index}: missing or duplicate event title')
        key = f'event-row-{index}'
        titles[label] = key
        course = row.get('Course Link')
        if course not in ('Standalone', 'Linked to course'):
            errors.append(f'Events row {index}: choose Course Link')
        if course == 'Linked to course':
            if not str(row.get('Course Number') or '').strip():
                errors.append(f'Events row {index}: Course Number is required')
            blockers.append(f'{title}: course relationship requires live lookup and qualified Data Loader mapping')
        elif row.get('Course Number'):
            errors.append(f'Events row {index}: Course Number conflicts with Standalone')
        normalized['Events'].append({**{k:v for k,v in row.items() if k not in ('Course Link','Course Number')}, 'Event Reference (input only)':key})
    for name in ('Activities', 'Audience'):
        for index, row in enumerate(sheets.get(name, []), 4):
            if not any(v not in ('', None) for v in row.values()):
                normalized[name].append({}); continue
            label = row.get('Event')
            key = titles.get(label.strip().casefold() if isinstance(label,str) else '')
            if key is None:
                errors.append(f'{name} row {index}: select an existing Event title')
            converted = {k:v for k,v in row.items() if k != 'Event'}
            converted['Event Reference (input only)'] = key
            if name == 'Activities':
                converted['Activity Reference (input only)'] = f'activity-row-{index}'
            normalized[name].append(converted)
    result = _validate_legacy_rows(normalized)
    result['business_rows'] = original
    result['errors'] = errors + result['errors']
    result['blockers'] = blockers + result['blockers']
    result['ready_for_live_validation'] = result['ready_for_live_validation'] and not errors and not blockers
    return _policy_results(result, qualified_policies)


def _policy_results(result, qualified):
    from event_policy_mappings import MAPPINGS, map_values
    from event_generation import selected_fields
    result['generation_requests'] = []
    result['policy_values'] = {}
    for sheet, mappings in MAPPINGS.items():
        result['policy_values'][sheet] = []
        for index, row in enumerate(result['rows'][sheet], 4):
            selected = any(row.get(m[0]) not in ('', None) for m in mappings)
            values = {}
            if selected:
                if qualified is None:
                    result['blockers'].append(f'{sheet} row {index}: current policy lookup/registration qualification required')
                else:
                    try:
                        values = map_values(sheet, row, qualified.get(sheet, {}))
                    except ValueError as exc:
                        result['errors'].append(f'{sheet} row {index}: {exc}')
            result['policy_values'][sheet].append(values)
    from event_detail_fields import map_text, unresolved
    for index, row in enumerate(result['rows']['Events'], 4):
        try:
            generated = selected_fields(row.get('Generate Fields'))
            if generated:
                result['generation_requests'].append({'event_reference': row.get('Event Reference (input only)'),
                    'title': row.get('Title'), 'fields': generated})
                result['blockers'].append(f'Events row {index}: Generate requested; generate and review suggestions before upload')
        except (TypeError, ValueError) as exc:
            result['errors'].append(f'Events row {index}: {exc}')
        if any(row.get(label) not in (None, '') for label in ('Summary', 'Learning Objective', 'Description', 'Ideal Learner')):
            try:
                values = map_text(row, (qualified or {}).get('event_details', {}))
                result['policy_values']['Events'][index-4].update(values)
            except ValueError as exc:
                result['blockers'].append(f'Events row {index}: {exc}')
        from event_detail_references import map_values as map_references
        try:
            result['policy_values']['Events'][index-4].update(map_references(row, (qualified or {}).get('event_references', {})))
        except ValueError as exc:
            result['blockers'].append(f'Events row {index}: {exc}')
        for label in unresolved(row, qualified):
            result['blockers'].append(f'Events row {index}: {label} retained; separate owner-qualified mapping required before upload')
    result['ready_for_live_validation'] = result['ready_for_live_validation'] and not result['errors'] and not result['blockers']
    return result
