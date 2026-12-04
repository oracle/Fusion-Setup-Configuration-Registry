"""Offline exact-name identity and business-choice resolution; no Fusion calls.

Evidence envelopes are task-owned acquisition records, not invented Fusion API
fields: environment, snapshot_id, captured_at (aware ISO timestamp), source,
complete=true. Identity evidence adds rows of documented publicWorkers fields.
Optional assignment evidence adds by_person, mapping internal PersonIds to rows
of JobName/DepartmentName/BusinessUnitName. Optional visibility evidence adds
certified=true, the exact normalized options, and visible_person_ids. Only a
separately certified authority can produce that visibility evidence; publicWorkers
or assignment dates/primary flags cannot certify it. The caller owns acquisition,
certification, freshness policy and declared execution routes.

The CLI prints only consultant_view. Native IDs are returned separately to Python
callers in internal_resolution, never as customer input or business choice labels.
Identity, visibility and native person_scope/import eligibility remain distinct.
"""
import argparse
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


FLAG_NAMES = ('IncludeTerminatedAssignments', 'IncludeFutureDatedPeople')
IDENTITY_FACTS = ('PersonNumber', 'DisplayName', 'ListName', 'WorkEmail')
CONTEXT_FIELDS = ('JobName', 'DepartmentName', 'BusinessUnitName')


class PersonChoiceError(ValueError):
    def __init__(self, code, message):
        self.error_code = code
        super().__init__(message)


@dataclass
class PersonChoiceResult:
    consultant_view: dict
    internal_resolution: dict | None = field(default=None, repr=False)
    normalized_options: dict = field(default_factory=dict, repr=False)


def _hold(code, message):
    raise PersonChoiceError(code, message)


def visibility_options(proposal):
    """Normalize omission only; strings, numbers, null and truthiness are invalid."""
    if not isinstance(proposal, Mapping):
        _hold('person_input_invalid', 'Proposal must be an object.')
    result = {}
    for key in FLAG_NAMES:
        value = proposal.get(key, False)
        if type(value) is not bool:
            _hold('visibility_options_invalid', f'{key} must be a literal boolean; omission defaults to false.')
        result[key] = value
    return result


def _instant(value, label):
    try:
        parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
        if not isinstance(parsed, datetime) or parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError()
        return parsed.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        _hold('person_snapshot_invalid', f'{label} requires an aware ISO timestamp.')


def _envelope(evidence, environment, now, not_before, *, snapshot_id=None):
    if not isinstance(evidence, Mapping) or evidence.get('complete') is not True:
        _hold('person_evidence_incomplete', 'Require a complete acquisition record.')
    if evidence.get('environment') != environment:
        _hold('person_snapshot_changed', 'Evidence belongs to a different selected environment.')
    for key in ('source', 'snapshot_id'):
        if not isinstance(evidence.get(key), str) or not evidence[key].strip():
            _hold('person_snapshot_invalid', f'Acquisition requires {key} provenance.')
    if snapshot_id is not None and evidence['snapshot_id'] != snapshot_id:
        _hold('person_snapshot_changed', 'Reference evidence belongs to a different identity snapshot.')
    boundary = _instant(not_before, 'not_before')
    captured = _instant(evidence.get('captured_at'), 'captured_at')
    if boundary > now:
        _hold('person_snapshot_invalid', 'The workflow freshness boundary cannot be future-dated.')
    if not boundary <= captured <= now:
        _hold('person_snapshot_stale', 'Acquisition predates the workflow boundary or is future-dated; reacquire and review choices.')


def _person_id(value):
    if type(value) is int and value > 0:
        return str(value)
    if isinstance(value, str) and value.strip() and value == value.strip():
        return value
    _hold('person_identity_invalid', 'An internal candidate lacks a usable PersonId.')


def _candidates(name, rows):
    if not isinstance(rows, list) or any(not isinstance(row, Mapping) for row in rows):
        _hold('person_evidence_incomplete', 'Identity acquisition requires a native rows array.')
    candidates = {}
    for row in rows:
        if not any(row.get(key) == name for key in ('DisplayName', 'ListName')):
            continue
        person_id = _person_id(row.get('PersonId'))
        if not isinstance(row.get('PersonNumber'), str) or not row['PersonNumber'].strip():
            _hold('person_identity_invalid', 'Exact-name candidates require textual PersonNumber internally.')
        facts = candidates.setdefault(person_id, {})
        for key in IDENTITY_FACTS:
            if key not in row:
                continue
            value = row[key]
            if value is not None and not isinstance(value, str):
                _hold('person_identity_invalid', 'Candidate name/email facts must be textual or null.')
            if key in facts and facts[key] != value:
                _hold('person_identity_conflict', 'Repeated facts for the same person conflict; reacquire identity evidence.')
            facts[key] = value
    # A contradictory duplicate cannot evade consistency just by losing the name match.
    for row in rows:
        raw_id = row.get('PersonId')
        if raw_id is None:
            continue
        person_id = str(raw_id)
        if person_id in candidates:
            for key in IDENTITY_FACTS:
                if key in row and key in candidates[person_id] and row[key] != candidates[person_id][key]:
                    _hold('person_identity_conflict', 'Repeated facts for the same person conflict; reacquire identity evidence.')
    return candidates


def resolve_person_choice(proposal, identity_evidence, *, environment, selection=None,
                          assignment_evidence=None, visibility_evidence=None,
                          now=None, not_before):
    """Resolve unique identity or return numbered, snapshot-bound business choices.

    selection is {number: <literal integer>, snapshot_token: <reviewed token>}.
    Reinvoke with CURRENT evidence and options, not a persisted candidate mapping.
    Options/evidence/name/context changes invalidate that old token. A unique
    exact identity or a distinguishable numbered choice can resolve before
    visibility, with an explicit execution hold. Selection never proves eligibility.
    """
    options = visibility_options(proposal)
    name = proposal.get('PersonDisplayName')
    if not isinstance(name, str) or not name.strip():
        _hold('person_input_invalid', 'Require the unchanged person name shown in the UI.')
    if not isinstance(environment, str) or not environment.strip():
        _hold('person_input_invalid', 'Require the selected environment binding.')
    current_time = _instant(now if now is not None else datetime.now(timezone.utc), 'now')
    _envelope(identity_evidence, environment, current_time, not_before)
    snapshot_id = identity_evidence['snapshot_id']
    candidates = _candidates(name, identity_evidence.get('rows'))

    contexts = {}
    if assignment_evidence is not None:
        _envelope(assignment_evidence, environment, current_time, not_before, snapshot_id=snapshot_id)
        by_person = assignment_evidence.get('by_person')
        if not isinstance(by_person, Mapping):
            _hold('person_evidence_incomplete', 'Assignment context requires by_person rows.')
        for person_id in candidates:
            rows = by_person.get(person_id, [])
            if not isinstance(rows, list) or any(not isinstance(row, Mapping) for row in rows):
                _hold('person_evidence_incomplete', 'Assignment context requires row arrays.')
            facts = set()
            for row in rows:
                values = tuple('' if row.get(key) is None else row[key] for key in CONTEXT_FIELDS)
                if any(not isinstance(value, str) for value in values):
                    _hold('person_evidence_incomplete', 'Business assignment context must be textual.')
                if any(values):
                    facts.add(values)
            contexts[person_id] = sorted(facts)

    eligibility = 'unresolved'
    if visibility_evidence is not None:
        _envelope(visibility_evidence, environment, current_time, not_before, snapshot_id=snapshot_id)
        if visibility_evidence.get('certified') is not True:
            _hold('person_eligibility_unresolved', 'Visibility authority has not been separately certified.')
        if visibility_evidence.get('options') != options or any(
                type(visibility_evidence.get('options', {}).get(key)) is not bool for key in FLAG_NAMES):
            _hold('person_snapshot_changed', 'Certified visibility is not bound to these exact options.')
        visible_ids = visibility_evidence.get('visible_person_ids')
        if not isinstance(visible_ids, list):
            _hold('person_eligibility_unresolved', 'Certified visibility requires explicit visible-person decisions.')
        visible_ids = {_person_id(value) for value in visible_ids}
        if not visible_ids <= candidates.keys():
            _hold('person_eligibility_unresolved', 'Visibility refers to identities outside this exact-name snapshot.')
        candidates = {key: value for key, value in candidates.items() if key in visible_ids}
        eligibility = 'verified'

    # Bind the full acquisition, including labels and optional context, not just row count.
    binding = {'name': name, 'options': options, 'environment': environment,
               'not_before': _instant(not_before, 'not_before').isoformat(),
               'identity': identity_evidence, 'assignments': assignment_evidence,
               'visibility': visibility_evidence}
    try:
        token = hashlib.sha256(json.dumps(binding, sort_keys=True, separators=(',', ':'),
                                          ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()
    except (TypeError, ValueError):
        _hold('person_evidence_incomplete', 'Acquisition records must contain ordinary JSON values.')

    # IDs provide stable internal ordering only; no candidate is preferred by it.
    ordered_ids = sorted(candidates)
    choices = []
    for number, person_id in enumerate(ordered_ids, 1):
        choice = {'number': number, 'name': name}
        if contexts.get(person_id):
            choice['assignments'] = [dict(zip(('job', 'department', 'employment_business_unit'), values))
                                     for values in contexts[person_id]]
        email = candidates[person_id].get('WorkEmail')
        if email:
            choice['email'] = email
        choices.append(choice)

    view = {'status': 'choice_required', 'choices': choices, 'snapshot_token': token,
            'eligibility': eligibility,
            'identity_resolved': False, 'execution_ready': False,
            'scope_note': 'Identity and profile visibility are distinct. Native person_scope, email, interval and import checks remain required.'}
    explicit_options = {key: options[key] for key in FLAG_NAMES if key in proposal}
    if explicit_options:
        view['visibility_options'] = explicit_options
    if selection is not None:
        if not isinstance(selection, Mapping) or selection.get('snapshot_token') != token:
            _hold('person_snapshot_changed', 'Choices/options/evidence changed; review a fresh numbered list.')
        number = selection.get('number')
        if type(number) is not int or not 1 <= number <= len(ordered_ids):
            _hold('person_choice_invalid', 'Select one listed number; native identifiers are not customer choices.')
        signatures = [json.dumps({key: value for key, value in choice.items() if key != 'number'},
                                 sort_keys=True) for choice in choices]
        if signatures.count(signatures[number - 1]) != 1:
            _hold('person_choice_context_unresolved', 'These people have indistinguishable business context; acquire stronger business evidence before selection.')
        view['selected_choice'] = number
        person_id = ordered_ids[number - 1]
    elif len(ordered_ids) == 1:
        person_id = ordered_ids[0]
        view['selected_choice'] = 1
    elif not ordered_ids:
        view['status'] = 'no_match'
        view['next_action'] = 'Diagnose declared lookup/access/visibility evidence; options were not widened.'
        return PersonChoiceResult(view, normalized_options=options)
    else:
        return PersonChoiceResult(view, normalized_options=options)

    view.update(status='identity_resolved', identity_resolved=True)
    facts = candidates[person_id]
    internal = {'PersonId': person_id, 'PersonNumber': facts['PersonNumber'],
                'PersonDisplayName': name, 'matched_name_fields': [key for key in ('DisplayName', 'ListName') if facts.get(key) == name],
                'directory_email_present': 'WorkEmail' in facts,
                'eligibility': eligibility, 'snapshot_token': token,
                'environment': environment, 'snapshot_id': snapshot_id,
                'visibility_options': dict(options)}
    if 'WorkEmail' in facts:
        internal['WorkEmail'] = facts['WorkEmail']
    return PersonChoiceResult(view, internal, options)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON arguments to resolve_person_choice; output contains business choices only.')
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding='utf-8'))
        if not isinstance(payload, dict):
            _hold('person_input_invalid', 'Input must be an object.')
        result = resolve_person_choice(**payload)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, json.dumps({'status': 'held', 'error_code': getattr(error, 'error_code', 'person_input_invalid'),
                                   'message': str(error)}) + '\n')
    print(json.dumps(result.consultant_view, ensure_ascii=False))


if __name__ == '__main__':
    main()
