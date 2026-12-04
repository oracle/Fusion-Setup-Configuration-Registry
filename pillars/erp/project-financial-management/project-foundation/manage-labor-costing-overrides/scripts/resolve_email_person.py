"""Resolve labor override identity with optional customer email.

No network calls or writes. Native task-export EmailAddress or independently
acquired current Workers primary emails provide identity authority. Directory
WorkEmail is never substituted. Native import still checks global uniqueness.
"""
from collections.abc import Mapping
from datetime import date, datetime, timezone
import argparse
import json
from pathlib import Path

from resolve_person_choice import PersonChoiceError, _envelope, _instant, resolve_person_choice


def resolve_email_person(proposal, native_evidence, *, environment,
                         identity_evidence=None, worker_evidence=None, application_date=None,
                         selection=None, assignment_evidence=None,
                         now=None, not_before):
    if not isinstance(proposal, Mapping):
        raise PersonChoiceError('person_input_invalid', 'Proposal must be an object.')
    email = proposal.get('EmailAddress')
    if email in (None, ''):
        email = None
    elif not isinstance(email, str) or not email.strip() or email != email.strip():
        raise PersonChoiceError('person_input_invalid', 'When supplied, email must be nonblank text without padding.')
    name = proposal.get('PersonDisplayName')
    if name is not None and (not isinstance(name, str) or not name.strip()):
        raise PersonChoiceError('person_input_invalid', 'When supplied, use the unchanged person name shown in Fusion.')
    supplied_number = proposal.get('PersonNumber')
    if supplied_number is not None and (not isinstance(supplied_number, str) or
            not supplied_number.strip() or supplied_number != supplied_number.strip()):
        raise PersonChoiceError('person_input_invalid', 'When supplied, person number must be unchanged nonblank text.')
    if email is None and name is None and supplied_number is None:
        raise PersonChoiceError('person_identity_required', 'Provide the Fusion person name, person number or email address.')
    if not isinstance(environment, str) or not environment.strip():
        raise PersonChoiceError('person_input_invalid', 'Require the selected environment binding.')
    clock = _instant(now if now is not None else datetime.now(timezone.utc), 'now')
    _envelope(native_evidence, environment, clock, not_before)
    rows = native_evidence.get('rows')
    if not isinstance(rows, list) or any(not isinstance(r, Mapping) or
            'EmailAddress' not in r or not isinstance(r.get('PersonNumber'), str) or
            not r['PersonNumber'].strip() for r in rows):
        raise PersonChoiceError('person_evidence_incomplete', 'Require complete native email/person-number facts, including explicit blanks.')
    numbers = sorted({r['PersonNumber'] for r in rows if email is not None and r['EmailAddress'] == email})
    names = {}
    facts = {}
    source = 'native_override_export'
    if worker_evidence is not None:
        _envelope(worker_evidence, environment, clock, not_before)
        if worker_evidence.get('source') != '/hcmRestApi/resources/11.13.18.05/workers':
            raise PersonChoiceError('person_evidence_incomplete', 'Require the declared Workers primary-email acquisition.')
        try:
            today = date.fromisoformat(application_date)
            if today.isoformat() != application_date:
                raise ValueError()
        except (TypeError, ValueError):
            raise PersonChoiceError('person_input_invalid', 'Require the selected application calendar date for primary-email eligibility.')
        workers = worker_evidence.get('rows')
        if not isinstance(workers, list):
            raise PersonChoiceError('person_evidence_incomplete', 'Require complete Workers identity and primary-email facts.')
        for worker in workers:
            if not isinstance(worker, Mapping):
                raise PersonChoiceError('person_evidence_incomplete', 'Malformed worker identity.')
            number, pid = worker.get('PersonNumber'), worker.get('PersonId')
            if not isinstance(number, str) or not number.strip() or not str(pid).isdigit() or int(pid) <= 0:
                raise PersonChoiceError('person_evidence_incomplete', 'Worker identity requires person number and positive internal PersonId.')
            emails = worker.get('emails')
            if (not isinstance(emails, Mapping) or emails.get('hasMore') is not False
                    or type(emails.get('offset')) is not int or emails['offset'] != 0
                    or not isinstance(emails.get('items'), list)
                    or type(emails.get('count')) is not int or emails['count'] != len(emails['items'])):
                raise PersonChoiceError('person_evidence_incomplete', 'Require every email page, including explicit empty collections.')
            current = []
            for item in emails['items']:
                if not isinstance(item, Mapping) or type(item.get('PrimaryFlag')) is not bool or 'ToDate' not in item:
                    raise PersonChoiceError('person_evidence_incomplete', 'Incomplete primary-email facts.')
                try:
                    start = date.fromisoformat(item['FromDate'])
                    end = date.fromisoformat(item['ToDate']) if item['ToDate'] is not None else date.max
                    if end < start: raise ValueError()
                except (KeyError, TypeError, ValueError):
                    raise PersonChoiceError('person_evidence_incomplete', 'Invalid primary-email dates.')
                if item['PrimaryFlag'] and start <= today <= end:
                    address = item.get('EmailAddress')
                    if not isinstance(address, str) or not address.strip() or address != address.strip():
                        raise PersonChoiceError('person_evidence_incomplete', 'Invalid primary-email address.')
                    current.append(address)
            if len(current) > 1:
                raise PersonChoiceError('person_identity_conflict', 'Worker primary email is ambiguous.')
            fact = (str(pid), tuple(current))
            if number in facts and facts[number] != fact:
                raise PersonChoiceError('person_identity_conflict', 'Conflicting repeated worker identity or primary email.')
            facts[number] = fact
            names.setdefault(number, set()).update(worker[k] for k in ('DisplayName', 'ListName')
                                                   if isinstance(worker.get(k), str) and worker[k].strip())
        # Workers is an independent primary-email authority for initial setup.
        # Existing overrides remain baseline state, never a prerequisite row.
        numbers = sorted(set(numbers) | {n for n, (_, addresses) in facts.items() if email in addresses})
        for number in numbers:
            if number in facts and facts[number][1] != (email,):
                raise PersonChoiceError('person_identity_conflict', 'Override history conflicts with current worker primary email; reacquire and reconcile.')
    if identity_evidence is not None:
        _envelope(identity_evidence, environment, clock, not_before)
        workers = identity_evidence.get('rows')
        if not isinstance(workers, list) or any(not isinstance(r, Mapping) for r in workers):
            raise PersonChoiceError('person_evidence_incomplete', 'Require a complete Public Workers identity projection.')
        for r in workers:
            number = r.get('PersonNumber')
            if worker_evidence is not None and number in facts and str(r.get('PersonId')) != facts[number][0]:
                raise PersonChoiceError('person_identity_conflict', 'Worker and Public Workers identities conflict.')
            if number in numbers or (email is None and number in facts):
                names.setdefault(number, set()).update(r[k] for k in ('DisplayName', 'ListName')
                                                       if isinstance(r.get(k), str) and r[k].strip())
    if email is None:
        number = supplied_number
        if name is not None:
            if identity_evidence is None:
                raise PersonChoiceError('person_evidence_incomplete', 'Acquire independent Public Workers name facts before selecting a person.')
            choice = resolve_person_choice(proposal, identity_evidence, environment=environment,
                selection=selection, assignment_evidence=assignment_evidence,
                now=clock, not_before=not_before)
            if choice.internal_resolution is None:
                return {'consultant_view': choice.consultant_view, 'internal_resolution': None}
            selected_number = choice.internal_resolution['PersonNumber']
            if number is not None and number != selected_number:
                raise PersonChoiceError('person_identity_conflict', 'Supplied name and person number identify different people.')
            number = selected_number
        if worker_evidence is None or number not in facts:
            raise PersonChoiceError('person_evidence_incomplete', 'Acquire the selected person’s complete current Workers primary-email facts.')
        addresses = facts[number][1]
        if not addresses:
            raise PersonChoiceError('native_person_email_required', 'The selected person has no current primary email for native FSM import; do not substitute a customer-entered address.')
        resolved = dict(proposal, PersonNumber=number, EmailAddress=addresses[0])
        result = resolve_email_person(resolved, native_evidence, environment=environment,
            identity_evidence=identity_evidence, worker_evidence=worker_evidence,
            application_date=application_date, now=clock, not_before=not_before)
        if result['internal_resolution'] is not None:
            result['internal_resolution']['email_source'] = 'derived_workers_primary_email'
        return result
    view = {'status': 'no_match', 'identity_resolved': False, 'execution_ready': False,
            'native_email_match_count': len(numbers),
            'visibility_scope': 'Terminated/future checkbox equivalence is outside requested scope.'}
    if not numbers:
        view['next_action'] = 'No matching native reference was found; diagnose reference coverage/access or confirm the supplied email. Do not substitute directory email.'
        return {'consultant_view': view, 'internal_resolution': None}
    selected = numbers
    if len(numbers) > 1 and name is None and supplied_number is None:
        view.update(status='person_name_required', next_action='This email matches multiple people. Please provide the person name shown in Fusion.')
        return {'consultant_view': view, 'internal_resolution': None}
    if name is not None:
        if identity_evidence is None and worker_evidence is None:
            raise PersonChoiceError('person_evidence_incomplete', 'Acquire independent name facts before checking the supplied person name.')
        selected = [n for n in numbers if name in names.get(n, set())]
        if len(selected) != 1:
            view.update(status='person_name_unresolved', next_action='The supplied name does not identify one of the people matching this email; obtain clearer business context.')
            return {'consultant_view': view, 'internal_resolution': None}
    if name is None and supplied_number is not None:
        selected = [n for n in numbers if n == supplied_number]
        if not selected:
            raise PersonChoiceError('person_identity_conflict', 'Supplied person number conflicts with independently resolved email identity.')
    number = selected[0]
    if proposal.get('PersonNumber') is not None and proposal['PersonNumber'] != number:
        raise PersonChoiceError('person_identity_conflict', 'Supplied person number conflicts with independently resolved email identity.')
    internal = {'PersonNumber': number, 'EmailAddress': email, 'PersonDisplayName': name,
                'environment': environment, 'native_snapshot_id': native_evidence['snapshot_id'],
                'native_email_match_count': len(numbers), 'identity_source': source}
    if worker_evidence is not None and number in facts:
        internal['PersonId'] = facts[number][0]
        internal['identity_source'] = 'workers_primary_emails'
        internal['worker_snapshot_id'] = worker_evidence['snapshot_id']
    if len(numbers) > 1:
        view.update(status='native_email_collision', identity_resolved=True,
                    next_action='The name identifies the intended person, but FSM still sees a shared email. Resolve the owning person/email data before import; a name does not bypass native email matching.')
    else:
        view.update(status='identity_resolved', identity_resolved=True,
                    next_action='Continue independent person/BU/scope, dates and operation checks; native FSM remains authoritative for global email uniqueness.')
    return {'consultant_view': view, 'internal_resolution': internal}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON arguments for resolve_email_person; prints business response only.')
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding='utf-8'))
        if not isinstance(payload, dict):
            raise PersonChoiceError('person_input_invalid', 'Input must be an object.')
        result = resolve_email_person(**payload)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, json.dumps({'status':'held', 'error_code':getattr(error,'error_code','person_input_invalid'),
                                   'message':str(error)})+'\n')
    print(json.dumps(result['consultant_view'], ensure_ascii=False))


if __name__ == '__main__':
    main()
