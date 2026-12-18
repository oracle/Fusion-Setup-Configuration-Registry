"""Small, retained edit intake helpers; no I/O, guessing, defaults or consent."""
from copy import deepcopy
from datetime import date, datetime, timezone
import re

import lifecycle_intake as intake
from lifecycle_rules import require
import analysis_reports as reports
import profile_values as numeric

GROUPS = {
    'Initial assignments': ('assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn', 'assignmentDueInUnits'),
    'People added later': ('ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits'),
}


def due_answer(value, group):
    """Parse one unambiguous date or duration. The host assigns its named group.

    Ambiguous numeric dates, fuzzy spellings and relative dates need one
    clarification; they are not silently repaired. Native codes are subsequently
    checked against the current tenant's choices by lifecycle_intake.
    """
    require(group in GROUPS and isinstance(value, str), 'DUE_ANSWER_REQUIRED')
    mode, specific, quantity, unit = GROUPS[group]
    value = value.strip()
    duration = re.fullmatch(r'([1-9][0-9]*)\s+(days?|months?|years?)', value, re.I)
    if duration:
        number = int(duration[1]); name = duration[2].lower().rstrip('s')
        require(number <= {'day': 9999, 'month': 99, 'year': 10}[name], 'DUE_DURATION_RANGE')
        return {mode: 'ORA_RELATIVE_DATE', quantity: number,
                unit: {'day': 'ORA_DAYS', 'month': 'ORA_MONTHS', 'year': 'ORA_YEARS'}[name]}
    parsed = None
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            pass
    else:
        # Locale-independent English month names, not strptime's ambient locale.
        months = ('january february march april may june july august september october november december').split()
        match = re.fullmatch(r'(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})', value)
        if match:
            found = [n for n, month in enumerate(months, 1) if match[2].lower() in (month, month[:3])]
            if len(found) == 1:
                try:
                    parsed = date(int(match[3]), found[0], int(match[1]))
                except ValueError:
                    pass
    require(parsed is not None, 'CONFIRM_DUE_DATE_REQUIRED')
    return {mode: 'ORA_SPECIFIC_DATE', specific: parsed.isoformat()}


def merge_due(answers, value, group):
    """A correction replaces only its due group; other accepted answers survive."""
    normalized = due_answer(value, group)
    result = deepcopy(answers)
    for field in GROUPS[group]:
        result.pop(field, None)
    result.update(normalized)
    return result


def due_changes(answers, *, options, current, scope, context, today, now=None):
    """Bind explicit answers to current menus; clear only obsolete group fields."""
    require(scope in (*GROUPS, 'Both'), 'DUE_SCOPE_REQUIRED')
    selected = [g for label, g in GROUPS.items() if scope in (label, 'Both')]
    result = {}
    for mode, specific, quantity, unit in selected:
        native = intake.resolve_edit_choices(options, answers, fields=[mode],
            context=context, today=today, now=now)[mode]
        result[mode] = native
        if native == 'ORA_SPECIFIC_DATE':
            require(specific in answers, 'DUE_DATE_REQUIRED')
            result[specific] = due_answer(answers[specific], next(k for k, g in GROUPS.items() if g[0] == mode))[specific]
            for field in (quantity, unit):
                if current.get(field) is not None:
                    result[field] = None
        elif native == 'ORA_RELATIVE_DATE':
            result[unit] = intake.resolve_edit_choices(options, answers, fields=[unit],
                context=context, today=today, now=now)[unit]
            maximum = {'ORA_DAYS':9999,'ORA_MONTHS':99,'ORA_YEARS':10}.get(result[unit])
            require(maximum is not None and numeric.whole(answers.get(quantity),maximum), 'DUE_DURATION_REQUIRED')
            result[quantity] = numeric.integer(answers[quantity],maximum)
            if current.get(specific) is not None:
                result[specific] = None
            if mode == 'ongoingDueDateType':
                require(answers.get('minimumDaysToComplete') is None, 'MINIMUM_DAYS_INAPPLICABLE')
                if current.get('minimumDaysToComplete') is not None:
                    result['minimumDaysToComplete'] = None
        else:
            require(False, 'UNSUPPORTED_DUE_CHOICE', 'catalog_mismatch')
    if 'minimumDaysToComplete' in answers and result.get('ongoingDueDateType') == 'ORA_SPECIFIC_DATE':
        result['minimumDaysToComplete'] = answers['minimumDaysToComplete']
    return result


def entry_questions(answers, *, current=None, pending=()):
    """Local first-turn intake, before project creation or tenant reads.

    Keep profile_reference, project_choice and areas in the same private answer
    map. An exact supplied change is normalized to areas by the host; never
    replace it with a broader questionnaire. Readiness belongs to its owner.
    """
    result = []
    if not answers.get('profile_reference') and 'profile_reference' not in pending:
        result.append({'key': 'profile_reference',
                       'title': 'Which assignment profile? Enter its name or number.'})
    choice = answers.get('project_choice')
    require(choice is None or choice in ('New project', 'Use an existing project'),
            'PROJECT_SELECTION_REQUIRED')
    if choice is None and 'project_choice' not in pending:
        result.append({'key': 'project_choice', 'title': 'Where should this edit be tracked?',
                       'options': ['New project', 'Use an existing project']})
    # Entry collects identity/project/areas only. Audience and other business
    # questions belong after the operation-specific registration preflight.
    scope_questions = intake.edit_scope_questions(answers, current=current, pending=pending)
    result += [question for question in scope_questions if question['key'] == 'edit_areas']
    return result[:3]


def select_edit_areas(answers, selections):
    """Bind explicit checklist labels or one-based numbers; preserve other answers.

    A single-select host must use the checklist fallback, not truncate a user's
    multi-selection. Empty, unknown or ambiguous input never supplies a default.
    """
    require(isinstance(selections, (list, tuple)) and bool(selections),
            'EDIT_AREA_SELECTION_REQUIRED')
    areas = []
    for value in selections:
        if type(value) is int and 1 <= value <= len(intake.EDIT_AREAS):
            value = intake.EDIT_AREAS[value - 1]
        require(isinstance(value, str) and value in intake.EDIT_AREAS,
                'EDIT_AREA_SELECTION_REQUIRED')
        if value not in areas:
            areas.append(value)
    result = deepcopy(answers)
    result['areas'] = areas
    return result


def render_questions(questions):
    """Portable fallback when a host lacks the required selection control.

    Use native controls when they support the question's multiple flag. This
    Markdown is a displayed checklist, not a claim of clickable UI support.
    The host keeps question keys/bindings private and retains all selections.
    """
    blocks = []
    for question in questions:
        lines = [question['title']]
        if question.get('current') is not None:
            lines.append('Current: ' + str(question['current']))
        choices = question.get('options')
        if choices is not None:
            require(isinstance(choices, list) and bool(choices) and
                    all(isinstance(c, str) and c.strip() for c in choices),
                    'QUESTION_OPTIONS_REQUIRED')
            multiple = question.get('multiple', False)
            lines += ['', 'Select all that apply; reply with numbers or labels.' if multiple
                      else 'Choose one option.']
            lines += [(f'- [ ] **{i}.** {label}' if multiple else f'{i}. {label}')
                      for i, label in enumerate(choices, 1)]
        else:
            require(not question.get('multiple'), 'QUESTION_OPTIONS_REQUIRED')
        blocks.append('\n'.join(lines))
    return '\n\n'.join(blocks)


def next_questions(answers, *, current, options=None, context=None, today=None, pending=(), now=None,
                   registration_preflight=None):
    """One ordered batch of up to three missing questions, without duplicates.

    Use entry_questions before the first prompt. After workflow checks, supply
    current owner menus here; a missing menu never becomes a free-text lookup
    question. Already supplied complete dates/durations bypass rule/unit prompts.
    A current registration_preflight is mandatory for selected edit areas;
    successful creation, an active Run Book or lookup access cannot replace it.
    """
    if answers.get('areas'):
        import profile_edit_registration as registration
        registration.require_preflight(registration_preflight, answers['areas'],
                                       context=context, now=now)
    result = intake.edit_scope_questions(answers, current=current, pending=pending)
    if 'Due dates' in answers.get('areas', ()) and answers.get('due_scope') and options is not None:
        for label, alias in (('Initial assignments', 'due_initial'), ('People added later', 'due_later')):
            if answers['due_scope'] in (label, 'Both') and alias not in pending:
                result += intake.edit_due_questions(options, answers, scope=label,
                    current=current, context=context, today=today, pending=pending, now=now)
    if 'Processing frequency' in answers.get('areas', ()) and options is not None:
        result += intake.edit_questions(options, answers, fields=['processingFrequency'],
            current=current, context=context, today=today, pending=pending, now=now)
    seen = set()
    unique = []
    for question in result:
        if question['key'] not in seen and question['key'] not in pending:
            seen.add(question['key'])
            unique.append(question)
    return unique[:3]


def analysis_owner(*, identity, core_query, evaluate_as, clock=None):
    """Adapter for the existing secured report owner, with stable comparisons.

    Refreshes still validate their timestamped integrity digest. The lifecycle
    comparison retains report path, owner and modification metadata rather than
    hashing that changing observation timestamp into report identity.
    """
    clock = clock or (lambda: datetime.now(timezone.utc))

    def resolve(reference, context, current):
        report_context = dict(context, evaluate_as=evaluate_as)
        observed = reports.resolve(reference['reference'], context=report_context,
            identity=identity, core_query=core_query, identifier_kind=reference.get('identifier_kind'))
        require(not reports.validate_observation(observed, context=report_context,
                now=clock(), max_age_seconds=300), 'CURRENT_ANALYSIS_REPORT_REQUIRED', 'catalog_mismatch')
        return {'owner': 'resolve_assignment_analysis_report', 'status': 'resolved',
                'context': deepcopy(context), 'reference': deepcopy(reference),
                'observed_at': observed['observed_at'], 'report': deepcopy(observed['report']),
                'catalog': deepcopy(observed['catalog']), 'evaluate_as': evaluate_as,
                'criterion': {'assignmentProfileCriteriaType': 'ORA_DEST_ANALYSIS',
                              'reportName': observed['report']['reportName']}}
    return resolve
