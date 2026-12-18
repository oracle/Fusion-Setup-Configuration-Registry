"""Owner-controlled, bounded preparation of specialist title-search evidence.

Fixture references are project configuration, never search results or grants.
Live controls are refreshed for each batch; protocol checks are disclosed as offline.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import secrets
import time

from catalog_access import binding, validate_envelope
import self_paced_search as search
from learning_item_title_discovery import TitleProvider

CONFIG = 'artifacts/pillars/hcm/learning-management/learning-catalog/self-paced-search-controls.json'
OUTPUT = 'artifacts/pillars/hcm/learning-management/learning-catalog/search-qualification'
PREPARATION_SECONDS = 120


class QualificationError(ValueError):
    def __init__(self, code, message, failure_class='catalog mismatch'):
        super().__init__(message)
        self.code, self.failure_class = code, failure_class


def diagnostic(exc, stage='qualification'):
    # Only allowlisted messages leave this boundary; raw exceptions may contain URLs/tokens.
    code = getattr(exc, 'code', 'owner_read_failed')
    messages = {
        'qualification_fixtures_missing': 'Configure owner-approved Active and Draft control references for this environment.',
        'qualification_config_invalid': 'Repair the environment-bound owner control configuration.',
        'qualification_controls_failed': 'Owner search controls failed; inspect the Catalog qualification evidence.',
        'qualification_expired': 'Owner qualification expired; collect fresh controls.',
        'qualification_persistence_failed': 'Persist owner evidence in the project before continuing.',
        'qualification_required': 'Prepare current Self-Paced owner controls before title discovery.',
        'owner_access_required': 'Refresh current owner identity and access through the declared workflow.',
        'owner_read_failed': 'Owner read did not complete; resume the declared owner workflow.',
        'owner_timeout': 'Owner read exceeded its deadline; resume with a fresh bounded request.',
    }
    if code not in messages:
        code = 'owner_read_failed'
    failure = getattr(exc, 'failure_class', 'catalog mismatch')
    from catalog_identity import IdentityError
    if isinstance(exc, IdentityError):
        failure = 'auth/authz'
    elif isinstance(exc, TimeoutError):
        failure, code = 'process timeout', 'owner_timeout'
    elif isinstance(exc, OSError):
        failure = 'transport/environment'
    if failure not in {'input validation', 'catalog mismatch', 'auth/authz', 'transport/environment',
                       'Fusion API', 'process timeout', 'process failed', 'artifact persistence'}:
        failure = 'catalog mismatch'
    return {'reason_code': code, 'stage': stage, 'owner': 'learning-catalog',
            'failure_class': failure, 'message': messages[code], 'recommended_action': messages[code]}


def config(project, scope):
    root = Path(project).resolve()
    path = root / CONFIG
    if not path.resolve().is_relative_to(root):
        raise QualificationError('qualification_config_invalid', 'Unsafe configuration path')
    if not path.is_file():
        raise QualificationError('qualification_fixtures_missing', 'Owner fixture configuration required')
    try:
        data = json.loads(path.read_text())
        if (set(data) != {'environment', 'host', 'source_reference', 'active_number', 'draft_number'}
                or any(data.get(k) != scope[k] for k in ('environment', 'host'))
                or not all(isinstance(data[k], str) and data[k].strip() for k in data)
                or data['active_number'] == data['draft_number']):
            raise ValueError('Invalid configuration')
        from course_child_eligibility import number
        number(data['active_number']); number(data['draft_number'])
        return data
    except (ValueError, TypeError, KeyError, OSError):
        raise QualificationError('qualification_config_invalid', 'Invalid owner fixture configuration') from None


def _protocol_checks(request, envelope, reads):
    """Exercise actual pagination/ambiguity code with synthetic pages, never live fixtures."""
    title = 'Owner offline protocol control'
    def row(n):
        return {'learningItemId': str(n), 'learningItemNumber': 'CONTROL' + str(n),
                'learningItemTitle': title, 'learningItemTypev2': 'ORA_SELF_PACED'}
    def page(rows, offset, more, total):
        return {'items': rows, 'count': len(rows), 'offset': offset, 'limit': 25,
                'hasMore': more, 'totalResults': total}
    def run(reader):
        return search.collect(request, envelope, reads, title, probe=True, page_reader=reader)
    ambiguous = run(lambda *args: page([row(1), row(2)], 0, False, 2))
    calls = []
    def paged(_reads, _title, offset, _timeout):
        calls.append(offset)
        return page([row(n) for n in range(1, 26)], 0, True, 26) if offset == 0 else page([row(26)], 25, False, 26)
    paginated = run(paged)
    malformed = run(lambda *args: page([row(1)], 0, False, 2))
    repeated = run(lambda _r, _t, offset, _s: page([row(n) for n in range(1, 26)], 0, True, 26)
                   if offset == 0 else page([row(1)], 25, False, 26))
    if not (ambiguous['complete'] and ambiguous['status'] == 'ambiguous'
            and len(ambiguous['candidates']) == 2 and paginated['complete']
            and len(paginated['candidates']) == 26 and calls == [0, 25]
            and not malformed['complete'] and not repeated['complete']):
        raise QualificationError('qualification_controls_failed', 'Offline protocol controls failed')
    return {'ambiguity': {'result': 'pass', 'mode': 'offline'},
            'pagination': {'result': 'pass', 'mode': 'offline'}}


def prepare(project, requests, envelopes, *, deadline=None, clock=time.monotonic):
    """Qualify only this batch's validated requests; never rebind a saved envelope."""
    from self_paced_state import resolve
    from learning_item_title_discovery import child_request
    if not requests or len(requests) != len(envelopes):
        raise QualificationError('qualification_config_invalid', 'Explicit owner requests required')
    first = requests[0]
    scope = {k: first[k] for k in ('environment', 'host', 'principal', 'runbook_ref')}
    consumer = first['inputs']['consumer']
    for req, env in zip(requests, envelopes):
        if (req != child_request(scope, req['inputs']['consumer'], 'Self-Paced', req['inputs']['title'])
                or any(req['inputs']['consumer'][k] != consumer[k] for k in ('task', 'operation', 'inputFingerprint'))
                or not validate_envelope(req, env)):
            raise QualificationError('qualification_config_invalid', 'Changed batch scope or stale access evidence')
    fixtures = config(project, scope)
    started = datetime.now(timezone.utc)
    if deadline is not None and (type(deadline) not in (int, float) or not math.isfinite(deadline)):
        raise QualificationError('qualification_config_invalid', 'Invalid preparation deadline')
    stop = min(deadline, clock() + PREPARATION_SECONDS) if deadline is not None else clock() + PREPARATION_SECONDS
    def check_time():
        if clock() >= stop:
            raise QualificationError('owner_timeout', 'Qualification deadline exhausted', 'process timeout')
    check_time()
    owner = TitleProvider.from_project(project, first, envelopes[0], deadline=stop, clock=clock)
    # Existing exact-number resolver performs finder + independent returned-link read.
    class BoundedReads:
        def __getattr__(self, key):
            return getattr(owner.reads, key)
        def get(self, path, query=None):
            return owner._get(path, query, stop, clock)
    reads = BoundedReads()
    def page_reader(_reads, title, offset, timeout):
        check_time(); owner._authorize()
        result = search.search_page(owner.reads, title, offset, min(timeout, stop - clock()))
        check_time()
        return result
    checks = _protocol_checks(first, owner.evidence, owner.reads)
    for label, key, expected in (('active_match', 'active_number', 'ORA_ACTIVE'),
                                 ('draft_match', 'draft_number', 'ORA_DRAFT')):
        check_time()
        exact = resolve(reads, fixtures[key])
        found = search.collect(first, owner.evidence, owner.reads, exact['learningItemTitle'],
                               probe=True, page_reader=page_reader, clock=clock)
        if not found['complete']:
            raise QualificationError(found.get('reason_code', 'owner_read_failed'), 'Owner probe incomplete',
                                     found.get('failure_class', 'catalog mismatch'))
        if (exact['learningItemStatus'] != expected or not found['complete']
                or not any(str(row['learningItemId']) == str(exact['learningItemId'])
                           and row['learningItemNumber'] == exact['learningItemNumber']
                           and row['learningItemStatus'] == expected
                           and row['learningItemSubType'] == exact['learningItemType']
                           for row in found['candidates'])):
            raise QualificationError('qualification_controls_failed', 'Positive owner control failed')
        checks[label] = {'result': 'pass', 'mode': 'live', 'number': fixtures[key]}
    negative = search.collect(first, owner.evidence, owner.reads, 'FSCRAbsentControl' + secrets.token_hex(16),
                              probe=True, page_reader=page_reader, clock=clock)
    if not negative['complete']:
        raise QualificationError(negative.get('reason_code', 'owner_read_failed'), 'Owner probe incomplete',
                                 negative.get('failure_class', 'catalog mismatch'))
    if negative['candidates']:
        raise QualificationError('qualification_controls_failed', 'Negative owner control failed')
    checks['missing_title'] = {'result': 'pass', 'mode': 'live'}
    check_time()
    expires = min(started + timedelta(minutes=5), *(datetime.fromisoformat(e['expires_at']) for e in envelopes),
                  datetime.fromisoformat(owner.evidence['expires_at']))
    if datetime.now(timezone.utc) >= expires:
        raise QualificationError('qualification_expired', 'Qualification expired')
    root = Path(project).resolve(); directory = root / OUTPUT
    report = directory / (started.strftime('%Y%m%dT%H%M%S') + '-' + secrets.token_hex(8) + '.json')
    if not directory.resolve().is_relative_to(root):
        raise QualificationError('qualification_persistence_failed', 'Unsafe output path', 'artifact persistence')
    record = {'scope': scope, 'consumer': {k: consumer[k] for k in ('task', 'operation', 'inputFingerprint')},
              'checked_at': started.isoformat(), 'expires_at': expires.isoformat(), 'checks': checks,
              'source_reference': fixtures['source_reference'], 'route': search.ENDPOINT, 'finder': search.FINDER,
              'source_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                (Path(__file__), Path(search.__file__))}}
    try:
        directory.mkdir(parents=True, exist_ok=True)
        with report.open('x') as stream:
            json.dump(record, stream, indent=2)
    except OSError:
        raise QualificationError('qualification_persistence_failed', 'Cannot persist evidence', 'artifact persistence') from None
    check_time()
    results = []
    for req in requests:
        qualification = {'binding': binding(req), 'checked_at': started.isoformat(), 'expires_at': expires.isoformat(),
                         'source': 'reviewed_owner_evaluation', 'route': search.ENDPOINT, 'finder': search.FINDER,
                         'report_reference': str(report), 'checks': {key: {**value, 'evidence_ref': str(report) + '#' + key}
                                                                   for key, value in checks.items()}}
        if not search.qualified(req, qualification):
            raise QualificationError('qualification_expired', 'Qualification expired before handoff')
        results.append(deepcopy(qualification))
    return results


def persist_failure(project, detail):
    """Write only the allowlisted diagnostic; never persist exception text/access envelopes."""
    root = Path(project).resolve(); directory = root / OUTPUT
    try:
        if not directory.resolve().is_relative_to(root):
            raise OSError('Unsafe diagnostic path')
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / ('failure-' + secrets.token_hex(8) + '.json')
        with path.open('x') as stream:
            json.dump({'status': 'blocked', 'observedAt': datetime.now(timezone.utc).isoformat(),
                       'diagnostic': detail}, stream, indent=2)
        return str(path)
    except OSError:
        raise QualificationError('qualification_persistence_failed', 'Cannot persist diagnostic', 'artifact persistence') from None
