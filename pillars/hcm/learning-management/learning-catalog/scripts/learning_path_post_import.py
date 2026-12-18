"""Learning Path continuation using existing Learning and unchanged Core services.

Receipts/status/checkpoints are durable; source, canonical rows and approvals stay
in the retained host. No direct Fusion mutation transport or automatic retries.
"""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import json
import time

from catalog_access import fingerprint
from community_create_handoff import shared
from community_create_resolver import VERSION
from course_load_result import diagnostics, integer, STATUS
from course_submission import receipt, validate_receipt
from course_run_state import persist
import learning_path_audience as audience

ROOT = f'/hcmRestApi/resources/{VERSION}/learningPaths'
SKIP = {'PathImportKey', 'PathSectionImportKey', 'RestAction'}
TERMINAL = {'Succeeded', 'Failed', 'Warning', 'Cancelled', 'Partially Succeeded'}


def status(raw, accepted):
    """Bind the complete Core status/diagnostic read to the accepted load."""
    validate_receipt(accepted)
    if str(raw.get('RequestId')) != accepted['RequestId']:
        raise ValueError('LPT-LOAD: wrong status request')
    rows = raw.get('dataSets')
    if rows == [] and raw.get('dataSetCount') == 0 and raw.get('queriedDataSetIds') == []:
        return {'status': 'Not available yet', 'terminal': False}
    if not isinstance(rows, list) or len(rows) != 1 or raw.get('dataSetCount') != 1:
        raise ValueError('LPT-LOAD: expected one complete data set')
    row = rows[0]
    if (str(row.get('DataSetRequestId')) != accepted['RequestId']
            or row.get('UcmContentId') != accepted['ContentId']
            or row.get('DataSetName') != accepted['dataSetName']
            or list(map(str, raw.get('queriedDataSetIds', []))) != [str(row.get('DataSetId'))]):
        raise ValueError('LPT-LOAD: status/diagnostics belongs to another receipt')
    details = diagnostics(raw)
    state = STATUS.get(row.get('DataSetStatus'), row.get('DataSetStatus', 'Unknown'))
    complete = all(isinstance(raw.get(k), list) for k in ('dataSetErrors', 'nonFsmErrorLogs', 'nonFsmErrorLogErrors'))
    clean = complete and raw.get('errorCount') == 0 and not details
    result = {'status': state, 'terminal': state in TERMINAL,
              'total': integer(row.get('ObjectTotalCount')), 'loaded': integer(row.get('ObjectLoadedCount')),
              'failed': integer(row.get('ObjectErrorCount')), 'diagnostics': details,
              'diagnostics_complete': complete, 'diagnostics_clean': clean}
    result['successful'] = (state == 'Succeeded' and clean and result['total'] > 0
                            and result['total'] == result['loaded'] and result['failed'] == 0)
    return result


def monitor(accepted, reader, save, *, stopped=lambda: False, notify=lambda value: None,
            clock=time.monotonic, sleep=time.sleep, seconds=1800):
    """Interruptible active-turn polling; one read per 30 seconds, no writes."""
    if not 0 < seconds <= 1800: raise ValueError('LPT-LOAD: maximum window is 30 minutes')
    started = clock(); value = {'status': 'monitoring', 'terminal': False}
    due = started + 30
    while True:
        if stopped(): return {**value, 'monitor_status': 'stopped'}
        if clock() - started >= seconds: return {**value, 'monitor_status': 'timed_out'}
        if clock() < due:
            sleep(min(1, due-clock())); continue
        value = status(reader(accepted), accepted)
        value['elapsed_seconds'] = clock()-started
        save(value); notify(value)
        if value['terminal']: return value
        due = clock()+30


def self_link(row):
    values = row.get('links', []) + row.get('@context', {}).get('links', [])
    links = list(dict.fromkeys(l.get('href') for l in values if l.get('rel') == 'self'))
    if len(links) != 1 or not isinstance(links[0], str):
        raise ValueError('LPT-READBACK: exact returned item self link required')
    return links[0]


def item(reads, row, resource):
    from urllib.parse import urlsplit
    link = self_link(row); parsed = urlsplit(link); target = urlsplit(reads.host)
    prefix = resource + '/'
    if (parsed.scheme != 'https' or parsed.hostname != target.hostname
            or (parsed.port or 443) != (target.port or 443) or parsed.username or parsed.password
            or not parsed.path.startswith(prefix) or '/' in parsed.path[len(prefix):]
            or parsed.query or parsed.fragment):
        raise ValueError('LPT-READBACK: item self link must match the selected origin and component')
    return reads.get(link)


def compare(expected, actual, ignored=SKIP):
    warnings = []
    for key, value in expected.items():
        if key in ignored: continue
        # ADF numeric fields can return numbers while the captured rows are text.
        if key=='learningItemPublishStartDate' and len(str(value))==10 and str(actual.get(key,''))[:10]==str(value): continue
        if key in ('learningItemMinimumEffortInSeconds','learningItemMaximumEffortInSeconds') and actual.get(key) is not None:
            from decimal import Decimal
            if Decimal(str(actual[key]))==Decimal(str(value)): continue
        if str(actual.get(key)) != str(value):
            if key in ('learningItemShortDescription', 'learningItemLongDescription', 'activitySectionDescriptionLong'):
                warnings.append('Optional description readback differs: ' + key)
            else: raise ValueError('LPT-READBACK: supplied field differs: ' + key)
    return warnings


def verify(request, planned, reads):
    """Complete parent/section/activity readback, preserving Draft and access."""
    expected = planned['learningPaths'][0]
    title = expected['learningItemTitle']
    from learning_path_duplicate_check import query
    selection = query(title, 0)
    # Duplicate checking omits links; readback needs authoritative item links.
    selection.pop('fields', None); selection.pop('onlyData', None)
    matches = reads.pages(ROOT, selection)
    if len(matches) != 1 or matches[0].get('learningItemTitle') != title:
        raise ValueError('LPT-READBACK: resolve one exact created title; never recreate it')
    parent_link = self_link(matches[0])
    parent = item(reads, matches[0], ROOT)
    if str(parent.get('learningItemId')) != str(matches[0].get('learningItemId')):
        raise ValueError('LPT-READBACK: parent identity changed at item readback')
    if (parent.get('learningItemType') != 'ORA_SPECIALIZATION'
            or not str(parent.get('learningItemId', '')).isdecimal()
            or not parent.get('learningItemNumber')):
        raise ValueError('LPT-READBACK: Learning Path identity required')
    warnings = compare(expected, parent)
    from urllib.parse import urlsplit
    section_root = parent_link + '/child/activitySections'
    sections = reads.pages(section_root)
    if len(sections) != len(planned['activitySections']):
        raise ValueError('LPT-READBACK: missing or unexpected sections')
    ids = set()
    for expected_section in planned['activitySections']:
        selected = [s for s in sections if str(s.get('activitySectionDisplayOrder')) == str(expected_section['activitySectionDisplayOrder'])]
        if len(selected) != 1: raise ValueError('LPT-READBACK: ambiguous section order')
        link = self_link(selected[0])
        section = item(reads, selected[0], urlsplit(section_root).path)
        sid = str(section.get('activitySectionId', ''))
        if not sid.isdecimal() or sid in ids: raise ValueError('LPT-READBACK: invalid section identity')
        if 'learningItemNumber' in expected_section:
            number=expected_section['learningItemNumber']
            if number!=parent['learningItemNumber'] or section.get('learningItemNumber',number)!=number:
                raise ValueError('LPT-READBACK: section parent number differs')
        # Some section responses omit the parent number. Its returned self link
        # is independently constrained to this exact parent's child collection.
        ids.add(sid); warnings += compare(expected_section, section, SKIP | {'learningItemNumber'})
        activity_root = link + '/child/activities'
        activities = reads.pages(activity_root)
        wanted = [a for a in planned.get('activities', []) if a['PathSectionImportKey'] == expected_section['PathSectionImportKey']]
        if len(activities) != len(wanted): raise ValueError('LPT-READBACK: missing or unexpected activities')
        orders = set()
        for expected_activity in wanted:
            selected = [a for a in activities if str(a.get('activityDisplayOrder')) == str(expected_activity['activityDisplayOrder'])]
            if len(selected) != 1: raise ValueError('LPT-READBACK: ambiguous activity order')
            actual = item(reads, selected[0], urlsplit(activity_root).path)
            warnings += compare(expected_activity, actual)
            order = str(actual['activityDisplayOrder'])
            if order in orders: raise ValueError('LPT-READBACK: duplicate activity order')
            orders.add(order)
    return {**parent, 'verificationWarnings': warnings}


def audience_prepare(request, parent, reads, project):
    """Recollect exact identity/group/access evidence and prepare only missing links."""
    from catalog_identity import collect as identity
    selected = deepcopy(request)
    for key in ('creation_adapter', 'capture_fingerprint', 'source_binding'): selected.pop(key, None)
    selected.update(operation='update', object_key=parent['learningItemNumber'], object_id=str(parent['learningItemId']),
                    scope={'private_audience': True}, inputs={'learning_path': {
                        'learningItemNumber': parent['learningItemNumber'], 'learningItemVisibility': 'PRIVATE'}})
    selected, evidence = identity(selected, properties=reads.properties, token_cache=reads.token_cache, no_proxy=True)
    fact = audience.collect(selected, evidence, reads)
    schema, _ = reads.audience_loader()
    prepared = audience.plan(selected, fact, evidence, reads, schema=schema)
    return selected, evidence, fact, prepared, schema


def index_owner():
    return shared('learning_path_ess_consent', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_followup.py')


def index_plan(request, project, setup_fingerprint):
    if request.get('task') != 'manage-learning-paths' or request.get('operation') != 'create': return None
    from self_paced_post_import import ingest_payload
    context = {'skill_id': 'hcm.learning-management.learning-catalog.manage-learning-paths',
        'task_name': 'Manage Learning Paths', 'task_code': 'CUSTOM_LEARNING_PATHS',
        'project_id': Path(project).name, 'operation_ref': request.get('row_id') or request['inputs']['learning_path']['PathImportKey'], 'setup_fingerprint': setup_fingerprint,
        **{k: request[k] for k in ('principal', 'runbook_ref', 'environment', 'host')}}
    return index_owner().prepare(context, [{'id': 'oscs', 'purpose': 'Refresh Learning Path search indexing',
        'scope': 'Global fa-hcm-learningitem index, not only this Learning Path',
        'trigger': 'Terminal successful Learning Path creation and exact hierarchy readback; no conflicting ingest. Preserve Draft status and Private access.',
        'after': [], 'payload': ingest_payload()}])


def index_run(consent, accepted, project, client, *, verified, accepted_at, stopped=lambda: False, notify=lambda value: None,
              existing_request_id=None):
    """Reuse Common consent/Core ESS and Course duplicate/status primitives."""
    from course_post_import import duplicate_check, monitor as monitor_ess
    owner = index_owner(); plan = owner.validate(consent['preview']); context = plan['context']
    if (verified is not True or client.context != context or Path(client.project).resolve() != Path(project).resolve()):
        raise ValueError('LPT-ESS: complete verified setup and same target client required')
    prerequisites = {'setup_outcome': 'verified', 'job_ready': True, 'duplicate_check': 'clear',
        'evidence_ref': 'Learning Path verified creation/hierarchy and Core ESS payload/session checks; submission authorization is Fusion-enforced'}
    # Validate receipt binding even for a retained setup-only decision.
    owner.handoff(consent, context, accepted, plan['jobs'], 'oscs', prerequisites)
    if stopped() or consent['decision'] != 'approve': return {'status': 'deferred'}
    directory = Path(project)/'state/manage-learning-paths/ess-followups'
    from community_create_handoff import inside
    if directory.is_symlink() or not inside(directory, project): raise ValueError('LPT-ESS: unsafe journal')
    # A new source capture or consent must not erase uncertainty from a previous
    # attempt. Reconcile an existing reservation before any new global ingest.
    retained_path = None
    journal_key = owner.digest({'plan': consent['preview']['plan_sha256'], 'receipt': accepted, 'job': 'oscs'})
    for path in directory.glob('*.json'):
        if path.is_symlink(): raise ValueError('LPT-ESS: unsafe journal file')
        retained = json.loads(path.read_text())
        if retained.get('status') in ('submission_reserved', 'submission_uncertain'):
            return {'status': 'blocked', 'reason': 'Reconcile the existing uncertain Learning Path index reservation; never replay', 'journal': str(path)}
        if path.name == journal_key+'.json':
            envelope = retained.get('envelope', {})
            if (retained.get('status') != 'submitted' or not str(retained.get('request_id', '')).isdecimal()
                    or int(retained['request_id']) < 1 or envelope.get('audit_context', {}).get('context') != context
                    or envelope.get('audit_context', {}).get('setup_receipt') != accepted
                    or envelope.get('request_payload') != plan['jobs'][0]['payload']
                    or existing_request_id is not None and str(existing_request_id) != str(retained['request_id'])):
                return {'status': 'blocked', 'reason': 'Reconcile the retained Learning Path index journal; never replay'}
            existing_request_id, retained_path = str(retained['request_id']), path
    payload = plan['jobs'][0]['payload']
    # Core validates the exact payload and current target/principal. A successful
    # list read is not labelled proof of submit permission; Fusion enforces it.
    client.core.validate_request_payload(payload)
    duplicate = duplicate_check(client.recent(payload['jobDefinitionId']), accepted_at, client.core.summarize_status)
    if duplicate['status'] == 'blocked' or stopped(): return duplicate if not stopped() else {'status': 'stopped'}
    if existing_request_id is not None and duplicate.get('request_id') not in (None, str(existing_request_id)):
        return {'status': 'blocked', 'reason': 'Conflicting retained and recent index requests; never replay'}
    existing = existing_request_id or duplicate.get('request_id')
    ready = owner.handoff(consent, context, accepted, plan['jobs'], 'oscs',
        prerequisites, existing_request_id=existing, submission_state='submitted' if existing else None)
    if ready['status'] not in ('ready_for_core_submission', 'resume_tracking'): return ready
    directory.mkdir(parents=True, exist_ok=True)
    if ready['status'] == 'resume_tracking':
        key = ready['request_id']
        path = retained_path or directory/('tracking-'+key+'.json')
        if not path.exists(): persist(path, {'status': 'tracking_existing', 'request_id': key}, project)
    else:
        envelope = ready['ess_delegation_contract']
        try: import jsonschema
        except ImportError: raise ValueError('LPT-ESS: install learning-management-common/requirements.txt in the selected Python runtime before ESS submission') from None
        from community_create_handoff import REPO
        jsonschema.validate(envelope, json.loads((REPO/'schemas/ess-delegation-contract.schema.json').read_text()))
        path = owner.reserve(directory, envelope)
        if stopped(): return {'status': 'stopped', 'journal': str(path)}
        result = client.submit_once(envelope)
        execution = result.get('execution_result', {})
        key = str(execution.get('requestId', ''))
        if execution.get('submitted') is not True or not key.isdecimal() or int(key) < 1:
            raise ValueError('LPT-ESS: uncertain submission; reconcile reserved journal, never replay')
        saved = json.loads(path.read_text()); saved.update(status='submitted', request_id=key)
        persist(path, saved, project)
    def save(value):
        saved = json.loads(path.read_text()); saved['monitor'] = value; persist(path, saved, project)
    return monitor_ess(key, client.read_once, save, stopped=stopped, notify=notify)


def search(parent, reads, *, page_reader=None, clock=time.monotonic):
    """Reuse SPL's fixed specialist catalog read; match authoritative ID/number."""
    from self_paced_search import search_page, PAGE_SIZE, MAX_PAGES, SECONDS
    page_reader = page_reader or search_page
    started = clock(); seen = set(); total = None; matched = False
    for index in range(MAX_PAGES):
        remaining = SECONDS-(clock()-started)
        if remaining <= 0: return {'status': 'unverified', 'reason': 'Search deadline reached'}
        page = page_reader(reads, parent['learningItemTitle'], index*PAGE_SIZE, remaining)
        rows = page.get('items'); count = page.get('count'); more = page.get('hasMore'); reported = page.get('totalResults')
        if (not isinstance(rows, list) or type(count) is not int or count != len(rows) or count > PAGE_SIZE
                or page.get('offset') != index*PAGE_SIZE or page.get('limit') != PAGE_SIZE
                or type(more) is not bool or type(reported) is not int or reported < index*PAGE_SIZE+count
                or total is not None and reported != total or more and count != PAGE_SIZE
                or not more and reported != index*PAGE_SIZE+count):
            return {'status': 'unverified', 'reason': 'Incomplete specialist search'}
        total = reported
        for row in rows:
            key = str(row.get('learningItemId', '')); number = row.get('learningItemNumber')
            if not key.isdecimal() or not number or key in seen:
                return {'status': 'unverified', 'reason': 'Malformed or repeated search identities'}
            seen.add(key)
            if key == str(parent['learningItemId']):
                if (number != parent['learningItemNumber'] or row.get('learningItemType') != 'ORA_SPECIALIZATION'
                        or row.get('learningItemTitle') != parent['learningItemTitle']):
                    return {'status': 'unverified', 'reason': 'Indexed Learning Path identity differs'}
                matched = True
        if not more: return {'status': 'searchable' if matched else 'search_pending', 'complete': True}
    return {'status': 'unverified', 'reason': 'Search page budget reached'}
