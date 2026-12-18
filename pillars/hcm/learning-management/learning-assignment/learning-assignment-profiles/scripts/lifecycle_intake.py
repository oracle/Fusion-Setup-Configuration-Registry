"""Private lifecycle questions and current displayed-choice resolution.

No external I/O, persistence or approval. The routed host supplies the current
client observation, actual user answers, independently selected context/date,
and pending question keys; keep all of them in memory until preview.
"""
from datetime import date, datetime, timezone

from lifecycle_rules import require, fingerprint, link, ROOT, CRITERIA
from assignment_intake import METHODS, NATIVE_TYPES

EDIT_AREAS = ('Audience', 'Due dates', 'Title or description', 'Processing frequency', 'Renewal rules')
AUDIENCE_ACTIONS = ('Add an audience', 'Remove an audience', 'Add and remove audiences')
EDIT_METHODS = tuple(m for m in METHODS if NATIVE_TYPES[m] != 'ORA_DEST_PERSON_FILE')
EDIT_TITLES = {
    'assignmentDueDateType': 'How should the initial assignment due date be calculated?',
    'ongoingDueDateType': 'How should the due date for people added later be calculated?',
    'assignmentDueInUnits': 'Which time unit should the initial due period use?',
    'ongoingDueInUnits': 'Which time unit should the due period for people added later use?',
    'processingFrequency': 'How often should this audience be evaluated?',
    'renewalPeriod': 'Which renewal rule should be used?',
    'renewalOption': 'When should the renewal assignment start?',
    'dueInUOM': 'Which time unit should the renewal due period use?',
    'reassignUOM': 'Which time unit should the renewal start offset use?',
    'dueMonth': 'In which month should the renewal be due?',
    'reassignOnMonth': 'In which month should renewal assignments start?',
    'validityPeriodBeginRule': 'When should completion validity begin?',
    'validityPeriodExpiryRule': 'How should completion validity expire?',
    'validityPeriodExpiryFrom': 'From which date should completion validity be calculated?',
    'validityPeriodExpiryUOM': 'Which time unit should the completion validity period use?',
    'validityPeriodExpiryMonth': 'In which month should completion validity expire?',
    'retakeRule': 'How should previous completions affect reassignment?',
    'retakeInUnitOfMeasure': 'Which time unit should the previous-completion cutoff use?',
    'existingCompletionValidityRule': 'When should the previous completion expire?',
}

FIELDS = {'outcome': 'targetAssignmentStatus', 'reason': 'statusChangeReasonCode'}
TITLES = {
    'outcome': 'What should happen to active learner assignments?',
    'reason': 'Select the cancellation reason.',
}


def _observed(options, context, today, now, *, missing, stale):
    now = now or datetime.now(timezone.utc)
    require(type(today) is date and isinstance(options, dict) and
            options.get('context') == context and options.get('product_date') == today.isoformat(),
            missing, 'catalog_mismatch')
    try:
        age = (now - datetime.fromisoformat(options['observed_at'])).total_seconds()
        require(0 <= age <= 300, stale, 'catalog_mismatch')
    except (KeyError, TypeError, ValueError):
        require(False, stale, 'catalog_mismatch')


def _rows(rows, code):
    require(isinstance(rows, list) and rows and all(isinstance(row, dict) and
            isinstance(row.get('code'), str) and row['code'].strip() and
            isinstance(row.get('meaning'), str) and row['meaning'].strip() for row in rows) and
            len({row['code'] for row in rows}) == len(rows), code, 'catalog_mismatch')


def _current(options, context, today, now):
    _observed(options, context, today, now, missing='CURRENT_CANCELLATION_CHOICES_REQUIRED',
              stale='STALE_CANCELLATION_CHOICES')
    for key in FIELDS:
        _rows(options.get(key), 'CURRENT_CANCELLATION_CHOICES_REQUIRED')


def _labels(rows):
    # Codes disambiguate genuinely repeated display meanings only.
    return [row['meaning'] if sum(other['meaning'] == row['meaning'] for other in rows) == 1
            else f"{row['meaning']} ({row['code']})" for row in rows]


def _resolve(rows, answer):
    if not isinstance(answer, str) or not answer.strip():
        return None
    matches = [row['code'] for row, label in zip(rows, _labels(rows))
               if answer in (row['code'], row['meaning'], label)]
    return matches[0] if len(matches) == 1 else None


def questions(options, answers, *, context, today, pending=(), now=None):
    """Return only unresolved questions, with the full current display menus.

    Pass pending keys until an asynchronous reply arrives. A selected default,
    a successful lookup, or elapsed time never supplies a business answer.
    """
    _current(options, context, today, now)
    result = [{'key': key, 'title': TITLES[key], 'options': _labels(options[key])}
              for key, field in FIELDS.items() if key not in pending and
              _resolve(options[key], answers.get(field)) is None]
    if options.get('comments_required') and not _comment(answers) and 'comments' not in pending:
        result.append({'key': 'comments', 'title': 'Add the required cancellation comment.'})
    return result


def _comment(answers):
    value = answers.get('statusChangeComments')
    return isinstance(value, str) and bool(value.strip())


def request(profile_number, options, answers, *, context, today, now=None):
    """Build native cancellation intent from explicit selections, never consent.

    Previously supplied codes/meanings are reused only when uniquely present in
    these current choices. Refresh expired options before calling again.
    """
    _current(options, context, today, now)
    require(not options.get('comments_required') or _comment(answers), 'CANCELLATION_COMMENT_REQUIRED')
    changes = {}
    for key, field in FIELDS.items():
        changes[field] = _resolve(options[key], answers.get(field))
        require(changes[field] is not None, 'CANCELLATION_SELECTION_REQUIRED', fields=[field])
    changes['excludeEnrollmentFromHistory'] = answers.get('excludeEnrollmentFromHistory', 'N')
    require(changes['excludeEnrollmentFromHistory'] in ('Y', 'N'), 'HISTORY_SELECTION_REQUIRED')
    if 'statusChangeComments' in answers:
        changes['statusChangeComments'] = answers['statusChangeComments']
    return {'operation': 'cancel', 'profile_number': profile_number, 'changes': changes}


def edit_scope_questions(answers, *, current=None, pending=()):
    """Local routing menus; the host retains explicit intent from any wording.

    These choices are supported workflow routes, not tenant lookup values.
    No questions does not establish reference readiness or execution approval.
    """
    result = []
    areas = answers.get('areas', [])
    if not areas:
        if 'edit_areas' not in pending:
            result.append({'key': 'edit_areas', 'title': 'What would you like to change?',
                           'options': list(EDIT_AREAS), 'multiple': True})
        return result
    require(isinstance(areas, (list, tuple)) and all(a in EDIT_AREAS for a in areas),
            'EDIT_AREA_SELECTION_REQUIRED')
    if 'Audience' in areas:
        # An explicit add/remove request already supplies its action. Do not
        # restart audience intake or demand another Done for that exact delta.
        additions, removals = answers.get('add', []), answers.get('remove', [])
        action = answers.get('audience_action')
        if not additions and not removals and action not in AUDIENCE_ACTIONS:
            if 'audience_action' not in pending:
                result.append({'key': 'audience_action', 'title': 'How should the audience change?',
                               'options': list(AUDIENCE_ACTIONS)})
        elif not additions and action in (AUDIENCE_ACTIONS[0], AUDIENCE_ACTIONS[2]):
            method = answers.get('audience_method')
            if method is None and 'audience_method' not in pending:
                result.append({'key': 'audience_method', 'title': 'Which audience would you like to add?',
                               'options': list(EDIT_METHODS)})
            elif method is not None:
                require(method in EDIT_METHODS, 'UNSUPPORTED_EDIT_AUDIENCE_METHOD')
                if method == 'Analysis report criteria' and not answers.get('report_reference'):
                    if not answers.get('report_selection') and 'report_selection' not in pending:
                        result.append({'key': 'report_selection', 'title': 'How would you like to choose the analysis report?',
                            'options': ['Browse/search reports', 'Enter exact name or catalog path']})
    if 'Due dates' in areas and current is not None and not answers.get('due_scope'):
        if 'due_scope' not in pending:
            options = ['Initial assignments']
            if current.get('processingRule') == 'ORA_WLF_ASSGN_PRULE_AUTOMATIC':
                options += ['People added later', 'Both']
            result.append({'key': 'due_scope', 'title': 'Which due date should change?', 'options': options})
    return result[:3]


def _edit_current(options, fields, context, today, now):
    # Reuse the same context/calendar/age and complete code/meaning validation
    # as cancellation, without requiring cancellation-only lists.
    require(isinstance(fields, (list, tuple)) and fields and
            all(isinstance(field, str) for field in fields) and len(set(fields)) == len(fields),
            'SELECTED_EDIT_FIELDS_REQUIRED')
    require(isinstance(options, dict) and isinstance(options.get('choices'), dict),
            'CURRENT_EDIT_CHOICES_REQUIRED', 'catalog_mismatch')
    _observed(options, context, today, now, missing='CURRENT_EDIT_CHOICES_REQUIRED',
              stale='STALE_EDIT_CHOICES')
    for field in fields:
        _rows(options['choices'].get(field), 'CURRENT_EDIT_CHOICES_REQUIRED')


def _edit_answer(field, answers, rows):
    if answers.get(field) is not None:
        return _resolve(rows, answers[field])
    date_field = {'assignmentDueDateType': 'assignmentDueDate',
                  'ongoingDueDateType': 'ongoingAssignmentDueDate'}.get(field)
    if date_field and answers.get(date_field):
        # A complete explicit date already expresses a specific-date rule.
        # Never silently repair an impossible/ambiguous date or select a code
        # that the current target did not offer.
        try:
            value = answers[date_field]
            require(isinstance(value, str) and date.fromisoformat(value).isoformat() == value,
                    'CONFIRM_DUE_DATE_REQUIRED')
        except (TypeError, ValueError):
            require(False, 'CONFIRM_DUE_DATE_REQUIRED')
        return _resolve(rows, 'ORA_SPECIFIC_DATE')
    return None


def edit_questions(options, answers, *, fields, context, today, current=None, pending=(), now=None):
    """Current lookup labels for explicitly requested fields; never native-code prompts."""
    _edit_current(options, fields, context, today, now)
    result = []
    for field in fields:
        rows = options['choices'][field]
        if field in pending or _edit_answer(field, answers, rows) is not None:
            continue
        question = {'key': field, 'title': EDIT_TITLES.get(field, 'Choose the new setting.'),
                    'options': _labels(rows)}
        if current and current.get(field) is not None:
            match = [label for row, label in zip(rows, _labels(rows)) if row['code'] == current[field]]
            if len(match) == 1:
                question['current'] = match[0]
        result.append(question)
    return result[:3]


def resolve_edit_choices(options, answers, *, fields, context, today, now=None):
    """Resolve explicit choices to native fields for the existing session validator.

    Returns only selected lookup fields. The host retains dates/quantities and
    clears inapplicable members through the existing due/renewal contracts.
    This is partial business intent, never a complete request or approval.
    """
    _edit_current(options, fields, context, today, now)
    result = {field: _edit_answer(field, answers, options['choices'][field]) for field in fields}
    for field, value in result.items():
        require(value is not None, 'EDIT_SELECTION_REQUIRED', fields=[field])
    return result


def edit_due_questions(options, answers, *, scope, context, today, current=None, pending=(), now=None):
    """Ask rule first, then only its applicable date or duration details."""
    require(scope in ('Initial assignments', 'People added later', 'Both'), 'DUE_SCOPE_REQUIRED')
    groups = [('Initial assignments', 'assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn', 'assignmentDueInUnits'),
              ('People added later', 'ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits')]
    result = []
    for label, mode, specific, quantity, unit in groups:
        if scope not in (label, 'Both'):
            continue
        _edit_current(options, [mode], context, today, now)
        selected = _edit_answer(mode, answers, options['choices'][mode])
        if selected is None:
            result.extend(edit_questions(options, answers, fields=[mode], context=context,
                today=today, current=current, pending=pending, now=now))
        elif selected == 'ORA_SPECIFIC_DATE':
            if not answers.get(specific) and specific not in pending:
                result.append({'key': specific, 'title': f'What is the new due date for {label.lower()}?'})
            if mode == 'ongoingDueDateType' and answers.get('minimumDaysToComplete',
                    (current or {}).get('minimumDaysToComplete')) is None and 'minimumDaysToComplete' not in pending:
                result.append({'key': 'minimumDaysToComplete',
                    'title': 'What is the minimum number of days people added later should have to complete it?'})
        elif selected == 'ORA_RELATIVE_DATE':
            # Validate the current unit menu before dispatching either dependent
            # question; an unavailable lookup is not a free-text-code prompt.
            _edit_current(options, [unit], context, today, now)
            if answers.get(quantity) is None and quantity not in pending:
                result.append({'key': quantity, 'title': f'How long should {label.lower()} have to complete it?'})
            result.extend(edit_questions(options, answers, fields=[unit], context=context,
                today=today, current=current, pending=pending, now=now))
        else:
            require(False, 'UNSUPPORTED_DUE_CHOICE', 'catalog_mismatch')
    return result[:3]


def report_menu(page, *, context, pending=(), now=None):
    """Render one current catalog page, including its explicit paging controls.

    Selection is still followed by analysis_reports.resolve; a browse result
    never establishes report execution or an eligible learner population.
    """
    now = now or datetime.now(timezone.utc)
    require(isinstance(page, dict) and page.get('context') == context,
            'CURRENT_REPORT_PAGE_REQUIRED', 'catalog_mismatch')
    try:
        age = (now - datetime.fromisoformat(page['observed_at'])).total_seconds()
        require(0 <= age <= 300, 'STALE_REPORT_PAGE', 'catalog_mismatch')
    except (KeyError, TypeError, ValueError):
        require(False, 'STALE_REPORT_PAGE', 'catalog_mismatch')
    rows = page.get('choices')
    require(isinstance(rows, list) and all(isinstance(row, dict) and
            isinstance(row.get('analysisReportName'), str) and row['analysisReportName'].strip()
            for row in rows) and len({r['analysisReportName'] for r in rows}) == len(rows),
            'CURRENT_REPORT_PAGE_REQUIRED', 'catalog_mismatch')
    require(page.get('next_offset') is None or type(page['next_offset']) is int and page['next_offset'] > 0,
            'CURRENT_REPORT_PAGE_REQUIRED', 'catalog_mismatch')
    if 'analysis_report' in pending:
        return None
    values = {'Report: ' + row['analysisReportName']: {'kind': 'report', 'reference': row['analysisReportName']}
              for row in rows}
    if page.get('next_offset') is not None:
        values['More reports'] = {'kind': 'action', 'action': 'more'}
    values['Search reports'] = {'kind': 'action', 'action': 'search'}
    values['Enter exact name or catalog path'] = {'kind': 'action', 'action': 'reference'}
    return {'key': 'analysis_report',
            'title': 'Choose an analysis report.' if rows else
                     'The catalog returned no reports for this search. What would you like to do?',
            'options': list(values), 'values': values,
            'next_offset': page.get('next_offset'), 'folder': page.get('folderPath'),
            'empty_is_inconclusive': not rows}


def select_report(page, answer, *, context, now=None):
    menu = report_menu(page, context=context, now=now)
    require(isinstance(answer, str) and answer in menu['values'], 'REPORT_SELECTION_REQUIRED')
    return dict(menu['values'][answer])


def removal_menu(snapshot, *, context, pending=()):
    """Bind displayed current criteria to exact removal IDs, without exposing IDs."""
    profile_path = link(snapshot['profile'], context, collection=ROOT)
    require(str(snapshot['profile'].get('learningItemId')) == context.get('learning_item'),
            'PROFILE_IDENTITY_MISMATCH', 'catalog_mismatch')
    if 'remove_audience' in pending or 'empty_audience' in pending:
        return None
    values = {}
    for index, row in enumerate(snapshot['criteria'], 1):
        require(str(row.get('assignmentProfileId')) == str(snapshot['profile']['assignmentProfileId']),
                'CRITERION_PARENT_MISMATCH', 'catalog_mismatch')
        link(row, context, collection=profile_path + '/child/' + CRITERIA)
        typ = row.get('assignmentProfileCriteriaType')
        method = next((m for m in METHODS if NATIVE_TYPES[m] == typ), 'Audience')
        reference = row.get('reportName') or row.get('assignmentProfileCriteriaSourceName') or row.get('assignmentProfileCriteriaTypeNumber')
        label = f"Entry {index}: {method}" + (f" — {reference}" if reference else '')
        key = row.get('assignmentProfileCriteriaId')
        require(key is not None and str(key).isascii() and str(key).isdigit() and int(key) > 0,
                'EXACT_CRITERION_IDS_REQUIRED')
        require(str(key) not in values.values(), 'DUPLICATE_AUDIENCE_CRITERION')
        values[label] = str(key)
    if not values:
        return {'key': 'empty_audience',
                'title': 'There are no current audience entries to remove. What would you like to do?',
                'options': ['Add audience', 'Stop'], 'multiple': False,
                'context': dict(context), 'baseline_sha256': fingerprint(snapshot)}
    return {'key': 'remove_audience', 'title': 'Which current audience entries should be removed?',
            'options': list(values), 'values': values, 'multiple': True,
            'context': dict(context), 'baseline_sha256': fingerprint(snapshot)}


def select_removals(menu, answers, *, snapshot, context):
    require(menu == removal_menu(snapshot, context=context), 'STALE_AUDIENCE_SELECTION')
    require(menu.get('key') == 'remove_audience', 'NO_CURRENT_AUDIENCE_TO_REMOVE')
    require(isinstance(answers, list) and answers and all(isinstance(a, str) and a in menu['values'] for a in answers)
            and len(set(answers)) == len(answers), 'AUDIENCE_REMOVAL_SELECTION_REQUIRED')
    return [menu['values'][answer] for answer in answers]


def select_empty_audience(menu, answer, *, snapshot, context):
    """Return an explicit next action, never a fabricated removal or approval."""
    require(menu == removal_menu(snapshot, context=context), 'STALE_AUDIENCE_SELECTION')
    require(menu.get('key') == 'empty_audience' and answer in menu['options'],
            'EMPTY_AUDIENCE_ACTION_REQUIRED')
    return {'Add audience': 'add', 'Stop': 'stop'}[answer]
