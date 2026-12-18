"""Private guided audience state and missing-answer questions. No external I/O or approval.

The host records explicit answers and supplies independently resolved definitions.
This guard prevents accidental omission/stale completion; it cannot authenticate
user intent, references or permissions. Never persist its objects or snapshots.
"""
from copy import deepcopy
import hashlib
import json

from profile_intake import WORKBOOK_SCHEMA

METHODS = tuple(WORKBOOK_SCHEMA['choices']['Selection Method'])
FAMILIES = tuple(WORKBOOK_SCHEMA['choices']['Learning Type'])
OPTIONAL_DETAILS = ('No additional details', 'Note to learners', 'Other settings')
NATIVE_TYPES = {
    'Individual': 'ORA_DEST_INDIVIDUAL', 'Person-list file': 'ORA_DEST_PERSON_FILE',
    'Direct reports': 'ORA_DEST_DIRECT', 'Full reporting hierarchy': 'ORA_DEST_ORG',
    'User group': 'ORA_LEARNING_ORGANIZATION',
    'Worker assignment filtered list': 'ORA_WORKER_ASGN_FLTRD_LST',
    'Learning assignments filtered list': 'ORA_LEARNER_ASGN_FLTRD_LST',
    'Analysis report criteria': 'ORA_DEST_ANALYSIS'}
CONTEXT_KEYS = ('environment', 'principal', 'learning_item', 'evaluate_as')
HIERARCHIES = ('Direct reports', 'Full reporting hierarchy')


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
        separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def _present(value):
    return isinstance(value, str) and bool(value.strip())


def optional_detail_questions(answers):
    """Direct choices replace the generic yes/no and description question chain."""
    if answers.get('materials') or answers.get('related_materials'):
        raise ValueError('RELATED_MATERIALS_UNSUPPORTED')
    selected = answers.get('optional_details')
    if selected is None:
        return [{'key': 'optional_details', 'title': 'Would you like to add any optional details?',
                 'options': list(OPTIONAL_DETAILS)}]
    if selected not in OPTIONAL_DETAILS:
        raise ValueError('INTAKE_OPTIONAL_DETAILS_CHOICE_REQUIRED')
    if selected == 'Note to learners' and not _present(answers.get('note_to_learners')):
        return [{'key': 'note_to_learners', 'title': 'What note should learners see?'}]
    if selected == 'Other settings' and not _present(answers.get('other_settings')):
        return [{'key': 'other_settings', 'title': 'Which other settings would you like to change?'}]
    return []


def _context(value):
    if not isinstance(value, dict) or any(not value.get(k) for k in CONTEXT_KEYS):
        raise ValueError('INTAKE_CURRENT_CONTEXT_REQUIRED')
    return {k: value[k] for k in (*CONTEXT_KEYS, 'origin', 'host') if k in value}


class AudienceDraft:
    """One editable list, including repeated methods, retained until Core capture.

    finish() records an explicit Done/only-these answer (or a supplied complete
    source table). A selected type/reference alone is never completion. Any edit
    reopens the list and discards bindings. Resolution still uses existing owners.
    """
    def __init__(self):
        self._entries = {}
        self._serial = 0
        self._revision = 0
        self._finished = False
        self._binding = None

    @property
    def revision(self):
        return self._revision

    def entries(self):
        return deepcopy(list(self._entries.values()))

    def _changed(self):
        self._revision += 1
        self._finished = False
        self._binding = None

    @staticmethod
    def _entry(key, method, reference, include_manager):
        if method not in METHODS:
            raise ValueError('INTAKE_UNSUPPORTED_AUDIENCE_METHOD')
        if reference is not None and not _present(reference):
            raise ValueError('INTAKE_AUDIENCE_REFERENCE_REQUIRED')
        if (include_manager not in (None, 'Reports only', 'Manager and reports')
                or include_manager is not None and method not in HIERARCHIES):
            raise ValueError('INTAKE_MANAGER_INCLUSION_NOT_APPLICABLE')
        return dict(key=key, method=method, reference=reference, include_manager=include_manager)

    def add(self, method, reference=None, *, include_manager=None):
        key = f'audience-{self._serial + 1}'
        entry = self._entry(key, method, reference, include_manager)
        self._entries[key] = entry
        self._serial += 1
        self._changed()
        return key

    def edit(self, key, *, method, reference=None, include_manager=None):
        if key not in self._entries:
            raise ValueError('INTAKE_UNKNOWN_AUDIENCE_ENTRY')
        entry = self._entry(key, method, reference, include_manager)
        if entry != self._entries[key]:
            self._entries[key] = entry
            self._changed()

    def remove(self, key):
        if key not in self._entries:
            raise ValueError('INTAKE_UNKNOWN_AUDIENCE_ENTRY')
        del self._entries[key]
        self._changed()

    def reopen(self):
        """Use when Add another is selected, even before its details arrive."""
        self._changed()

    def question(self, *, action=None):
        """Return one question descriptor; the host adds method-specific discovery.

        Single-choice hosts repeat the full type menu for Add another. Hosts with
        multiselect add every selected method before asking for individual details.
        Pending entries, corrections and removals must remain visible in entries().
        """
        base = {'revision': self._revision}
        if not self._entries or action == 'add':
            return dict(base, kind='method', title='Who should receive the assignment? You can combine audience types.',
                        options=list(METHODS))
        if action == 'edit':
            return dict(base, kind='edit', title='Which audience entry would you like to change or remove?',
                        entries=self.entries())
        for entry in self._entries.values():
            if entry['reference'] is None:
                result = dict(base, kind='reference', entry=deepcopy(entry))
                if entry['method'] == 'Analysis report criteria':
                    result.update(title='How would you like to select the analysis report?',
                                  options=['Browse/search reports', 'Enter exact name or catalog path'])
                return result
            if entry['method'] in HIERARCHIES and entry['include_manager'] is None:
                return dict(base, kind='include_manager', entry=deepcopy(entry),
                            title='Should this audience include the manager?',
                            options=['Reports only', 'Manager and reports'])
        if self._finished:
            return None
        return dict(base, kind='audience_action', title='Is this your complete audience, or would you like to add or change an entry?',
                    options=['Add another audience', 'Edit or remove an audience', 'Done'], entries=self.entries())

    def finish(self, *, expected_revision):
        if expected_revision != self._revision:
            raise ValueError('INTAKE_STALE_AUDIENCE_ANSWER')
        question = self.question()
        if question is not None and question['kind'] != 'audience_action':
            raise ValueError('INTAKE_AUDIENCE_DETAILS_REQUIRED')
        self._finished = True

    def respond(self, action, *, expected_revision):
        """Consume an actual audience-menu answer, including stale-reply checks."""
        if expected_revision != self._revision:
            raise ValueError('INTAKE_STALE_AUDIENCE_ANSWER')
        if action == 'Done':
            self.finish(expected_revision=expected_revision)
            return None
        if action not in ('Add another audience', 'Edit or remove an audience'):
            raise ValueError('INTAKE_AUDIENCE_ACTION_REQUIRED')
        self.reopen()
        return self.question(action='add' if action == 'Add another audience' else 'edit')

    def resolution_request(self, key, *, context):
        """Retain beside the owner request *before* resolving this business entry.

        Return it unchanged with that request's result. This local correlation
        envelope is not lookup evidence or permission to call an owner. Unchanged
        entries can reuse fresh owner results when another entry is edited.
        """
        if key not in self._entries:
            raise ValueError('INTAKE_UNKNOWN_AUDIENCE_ENTRY')
        entry = self._entries[key]
        if entry['reference'] is None or entry['method'] in HIERARCHIES and entry['include_manager'] is None:
            raise ValueError('INTAKE_AUDIENCE_DETAILS_REQUIRED')
        return dict(entry=deepcopy(entry), context=_context(context))

    def bind_resolved(self, bindings, *, context):
        """Bind *every* business entry to its native criteria and evidence sources.

        Mapping: entry key -> {request: original resolution_request, criteria:
        [...], sources: [...]}. The hierarchy
        plus manager case has two native criteria in the same entry. Files retain
        their source digest; dynamic audiences retain their native definitions.
        Existing owner and duplicate checks remain authoritative.
        """
        self._binding = None
        if not self._finished:
            raise ValueError('INTAKE_AUDIENCE_NOT_FINISHED')
        if not isinstance(bindings, dict) or set(bindings) != set(self._entries):
            raise ValueError('INTAKE_AUDIENCE_ENTRIES_MISMATCH')
        for key, entry in self._entries.items():
            binding = bindings[key]
            if not isinstance(binding, dict) or binding.get('request') != self.resolution_request(key, context=context):
                raise ValueError('INTAKE_AUDIENCE_RESOLUTION_STALE')
            expected = [NATIVE_TYPES[entry['method']]]
            report = None
            if entry['method'] == 'Analysis report criteria':
                from analysis_reports import report_reference
                report = report_reference(entry['reference'])
            if entry['include_manager'] == 'Manager and reports':
                expected.append('ORA_DEST_INDIVIDUAL')
            for field in ('criteria', 'sources'):
                rows = binding.get(field) if isinstance(binding, dict) else None
                if (not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows)
                        or [r.get('assignmentProfileCriteriaType') for r in rows] != expected):
                    raise ValueError('INTAKE_AUDIENCE_METHOD_MISMATCH')
                if len(expected) == 2 and str(rows[0].get('assignmentProfileCriteriaTypeId')) != str(rows[1].get('assignmentProfileCriteriaTypeId')):
                    raise ValueError('INTAKE_MANAGER_IDENTITY_MISMATCH')
                if report is not None and rows[0].get('reportName') != report['reportName']:
                    raise ValueError('INTAKE_REPORT_NAME_MISMATCH')
            if report is not None and report['folderPath'] is not None:
                # Compare the full original input to owner-verified source
                # evidence, never bind a same-named report in another folder.
                if binding['sources'][0].get('reportPath') != entry['reference']:
                    raise ValueError('INTAKE_REPORT_PATH_MISMATCH')
        self._binding = dict(context=_context(context), entries=deepcopy(bindings))

    def review(self, *, criteria, sources, context):
        if not self._finished:
            raise ValueError('INTAKE_AUDIENCE_NOT_FINISHED')
        if self._binding is None:
            raise ValueError('INTAKE_AUDIENCE_RESOLUTION_REQUIRED')
        if self._binding['context'] != _context(context):
            raise ValueError('INTAKE_AUDIENCE_CONTEXT_CHANGED')
        for field, actual in (('criteria', criteria), ('sources', sources)):
            expected = [row for key in self._entries for row in self._binding['entries'][key][field]]
            if actual != expected:
                raise ValueError('INTAKE_AUDIENCE_DEFINITION_CHANGED')
        return dict(revision=self._revision, entry_count=len(self._entries),
                    entries=self.entries(), binding_digest=_digest(self._binding))

    def check_current(self, review, *, sources, context):
        criteria = [] if self._binding is None else [row for key in self._entries
            for row in self._binding['entries'][key]['criteria']]
        if self.review(criteria=criteria, sources=sources, context=context) != review:
            raise ValueError('INTAKE_AUDIENCE_REVIEW_STALE')

    def close(self):
        self._entries.clear()
        self._changed()


class ProfileIntake:
    """Private per-profile answers; copying values requires scoped user consent.

    Store business answers, not resolved owner observations or live AudienceDrafts.
    The host binds actual user replies and renders shared values and target names
    before confirm_shared. This state cannot attest user identity or approve a load.
    """
    def __init__(self, profile_references):
        self._answers = {}
        self._origins = {}
        self._revisions = {}
        self._required = {}
        self._offers = {}
        self._serial = 0
        if not isinstance(profile_references, (list, tuple)) or not profile_references:
            raise ValueError('INTAKE_PROFILE_REFERENCES_REQUIRED')
        for reference in profile_references:
            self.add_profile(reference)

    def add_profile(self, reference):
        if not _present(reference) or reference in self._answers:
            raise ValueError('INTAKE_UNIQUE_PROFILE_REFERENCE_REQUIRED')
        self._answers[reference] = {}
        self._origins[reference] = {}
        self._revisions[reference] = 0
        self._required[reference] = None

    def _require_profile(self, reference):
        if not _present(reference) or reference not in self._answers:
            raise ValueError('INTAKE_UNKNOWN_PROFILE')

    @staticmethod
    def _values(values):
        if (not isinstance(values, dict) or not values
                or any(not _present(key) for key in values)):
            raise ValueError('INTAKE_PROFILE_ANSWERS_REQUIRED')
        try:
            json.dumps(values, allow_nan=False)
        except (TypeError, ValueError):
            raise ValueError('INTAKE_BUSINESS_VALUES_REQUIRED') from None
        return deepcopy(values)

    def record(self, reference, values, *, user_confirmed=False):
        """Record a reply scoped to this profile, including accepted defaults."""
        self._require_profile(reference)
        if user_confirmed is not True:
            raise ValueError('INTAKE_PROFILE_REPLY_REQUIRED')
        values = self._values(values)
        self._answers[reference].update(values)
        self._origins[reference].update({key: {'kind': 'profile_reply'} for key in values})
        self._revisions[reference] += 1
        self._required[reference] = None

    def answers(self, reference):
        self._require_profile(reference)
        return deepcopy(self._answers[reference])

    def propose_shared(self, values, *, profile_references):
        """Freeze exact proposed values/targets; nothing is applied by proposing."""
        if (not isinstance(profile_references, (list, tuple)) or len(profile_references) < 2
                or any(not _present(ref) for ref in profile_references)
                or len(set(profile_references)) != len(profile_references)):
            raise ValueError('INTAKE_EXPLICIT_SHARED_SCOPE_REQUIRED')
        for reference in profile_references:
            self._require_profile(reference)
        self._serial += 1
        body = {'serial': self._serial, 'values': self._values(values),
                'profile_references': list(profile_references),
                'before': {ref: self.answers(ref) for ref in profile_references},
                'revisions': {ref: self._revisions[ref] for ref in profile_references}}
        offer = {'body': body, 'digest': _digest(body)}
        self._offers[offer['digest']] = deepcopy(offer)
        return offer

    def _check_offer(self, offer):
        try:
            body = offer['body']
            if (self._offers.get(offer['digest']) != offer or _digest(body) != offer['digest']
                    or any(self._revisions[ref] != revision
                           for ref, revision in body['revisions'].items())):
                raise ValueError()
        except (KeyError, TypeError, ValueError, AttributeError):
            raise ValueError('INTAKE_SHARED_PROPOSAL_CHANGED') from None
        return body

    def sharing_question(self, offer):
        """Host must display field_values, targets and any existing-value changes."""
        body = self._check_offer(offer)
        def display(value):
            if isinstance(value, dict):
                return '; '.join(str(key).replace('_', ' ') + ': ' + display(item)
                                 for key, item in value.items())
            if isinstance(value, list):
                return ', '.join(display(item) for item in value)
            if value is None:
                return 'None'
            if type(value) is bool:
                return 'Yes' if value else 'No'
            return str(value)
        lines = ['Apply these values to profiles ' + ', '.join(body['profile_references']) + '?']
        lines += [key.replace('_', ' ') + ': ' + display(value) for key, value in body['values'].items()]
        for reference, before in body['before'].items():
            lines += ['Replace ' + reference + ' / ' + key.replace('_', ' ') + ': '
                      + display(before[key]) + ' → ' + display(value)
                      for key, value in body['values'].items() if key in before and before[key] != value]
        return {'key': json.dumps(['shared', body['serial']]), 'kind': 'confirm_shared',
                'title': '\n\n'.join(lines),
                'profile_references': list(body['profile_references']),
                'field_values': deepcopy(body['values']),
                'previous_answers': {ref: {key: deepcopy(before[key]) for key in body['values'] if key in before}
                                     for ref, before in body['before'].items()},
                'options': ['Apply to these profiles', 'Ask each profile separately']}

    def confirm_shared(self, offer, *, user_confirmed=False):
        body = self._check_offer(offer)
        if user_confirmed is not True:
            raise ValueError('INTAKE_SHARED_CONFIRMATION_REQUIRED')
        for reference in body['profile_references']:
            self._answers[reference].update(deepcopy(body['values']))
            self._origins[reference].update({key: {'kind': 'confirmed_shared',
                'profile_references': list(body['profile_references'])} for key in body['values']})
            self._revisions[reference] += 1
            self._required[reference] = None
        del self._offers[offer['digest']]

    def scope_questions(self, reference, questions, *, pending=()):
        """Also use for audience, renewal and other conditional owner questions."""
        self._require_profile(reference)
        result = []
        for question in questions:
            scoped = deepcopy(question)
            scoped.update(key=json.dumps([reference, question['key']]),
                answer_key=question['key'], profile_reference=reference,
                title=reference + ': ' + question['title'])
            if scoped['key'] not in pending:
                result.append(scoped)
        return result[:3]

    def questions(self, reference, *, current_choices=None, pending=()):
        return self.scope_questions(reference, next_questions(self.answers(reference),
            current_choices=current_choices), pending=pending)

    def revision(self, reference):
        self._require_profile(reference)
        return self._revisions[reference]

    def finish(self, reference, *, required_fields, expected_revision):
        """Local completeness check after all applicable owner questions resolve."""
        answers = self.answers(reference)
        if (not isinstance(required_fields, (list, tuple)) or not required_fields
                or any(not _present(key) for key in required_fields)
                or len(set(required_fields)) != len(required_fields)
                or type(expected_revision) is not int or expected_revision != self.revision(reference)
                or any(key not in answers for key in required_fields)):
            raise ValueError('INTAKE_PROFILE_ANSWERS_INCOMPLETE')
        self._required[reference] = list(required_fields)

    def review(self, reference):
        answers = self.answers(reference)
        required = self._required[reference]
        if not required or any(key not in answers for key in required):
            raise ValueError('INTAKE_PROFILE_ANSWERS_INCOMPLETE')
        return {'profile_reference': reference, 'profile_references': list(self._answers),
                'answers': answers, 'origins': deepcopy(self._origins[reference]),
                'revision': self._revisions[reference], 'required_fields': list(required)}

    def check_review(self, review):
        try:
            if (not isinstance(review, dict)
                    or _digest(review) != _digest(self.review(review.get('profile_reference')))):
                raise ValueError()
        except (KeyError, TypeError, ValueError, AttributeError):
            raise ValueError('INTAKE_PROFILE_ANSWERS_CHANGED')


def next_questions(answers, *, current_choices=None, pending=()):
    """Batch up to three related missing answers; never infer family from a title.

    answers belongs to one profile. Multi-profile hosts use ProfileIntake; never
    pass a batch-wide answers/defaults dictionary here.
    current_choices contains readable meanings from the declared fresh target
    readers. Pass confirmed profile answers, including accepted default proposals;
    retain each default's source origin in the existing defaults owner.
    Missing choices need owner discovery, not a raw
    code question. Conditional dates/renewal policies stay with their owners.
    """
    choices = current_choices or {}
    identity = [
        ('learning_reference', 'What learning should I assign? Enter its title or number.', None),
        ('learning_family', 'What type of learning is it?', FAMILIES),
        ('environment', 'Which Fusion environment should I use?', None)]
    questions = [dict(key=key, title=title, **({'options': list(options)} if options else {}))
                 for key, title, options in identity if not _present(answers.get(key))]
    if questions:
        return [q for q in questions if q['key'] not in pending]
    if answers['learning_family'] not in FAMILIES:
        raise ValueError('INTAKE_LEARNING_FAMILY_REQUIRED')
    questions = []
    if not _present(answers.get('assignment_name')):
        questions.append(dict(key='assignment_name', title='What would you like to name this assignment?'))
    for key, title in (
            ('assignment_type', 'Should this assignment be required or voluntary?'),
            ('audience_evaluation', 'Evaluate the audience once, or continuously reevaluate who matches?'),
            ('assign_as', 'Which Assign As name should learners see?')):
        if _present(answers.get(key)) or not choices.get(key):
            continue
        # Event processing is fixed by the supported scope, not an optional prompt.
        if key == 'audience_evaluation' and answers['learning_family'] == 'Event':
            continue
        options = choices[key]
        if not isinstance(options, (list, tuple)) or any(not _present(o) for o in options):
            raise ValueError('INTAKE_CURRENT_CHOICES_REQUIRED')
        supported = {'assignment_type': ('Required', 'Voluntary'),
                     'audience_evaluation': ('Once', 'Continuous')}.get(key)
        options = [o for o in options if supported is None or o in supported]
        if options:
            questions.append(dict(key=key, title=title, options=options))
    return [q for q in questions if q['key'] not in pending][:3]
