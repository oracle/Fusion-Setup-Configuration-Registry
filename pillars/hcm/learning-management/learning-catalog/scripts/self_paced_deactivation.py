"""Immediate, source-aligned deactivation contract; Core owns every write.

The server derives ORA_INACTIVE from the date. Never send that status directly.
See references/deactivation.md for inspected server/UI source and scope.
"""
from copy import deepcopy
from datetime import date, datetime, time, timezone
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import time as elapsed_time

import self_paced_fields as fields

DATE = 'learningItemInactiveDate'
REASON = 'learningItemInactiveReasonCode'
COMMENT = 'learningItemStatusComment'
FIELDS = {DATE, REASON, COMMENT}
SOURCE = 'self_paced_deactivation.collect'
CONTRACT = 'references/deactivation.md'


def instant(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})', value):
        raise ValueError('SPL-DEACTIVATION-DATE: an explicit timezone-aware timestamp is required')
    return datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(timezone.utc)


def prepare(calendar_date, administrator_timezone, reason_code, *, comment=None, wire_format='local_midnight_v1'):
    """Use the discovered Fusion preference, never the machine/chat timezone."""
    if not isinstance(calendar_date, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', calendar_date):
        raise ValueError('SPL-DEACTIVATION-DATE: YYYY-MM-DD is required')
    try:
        zone = ZoneInfo(administrator_timezone)
        local = datetime.combine(date.fromisoformat(calendar_date), time(), zone)
    except (TypeError, ValueError, ZoneInfoNotFoundError):
        raise ValueError('SPL-DEACTIVATION-DATE: a valid calendar date and Fusion administrator timezone are required') from None
    utc = local.astimezone(timezone.utc)
    # Reject nonexistent local midnight (some zones change offsets at midnight).
    if utc.astimezone(zone).replace(tzinfo=None) != local.replace(tzinfo=None):
        raise ValueError('SPL-DEACTIVATION-DATE: local midnight does not exist in this timezone')
    if local.replace(fold=1).utcoffset() != local.replace(fold=0).utcoffset():
        raise ValueError('SPL-DEACTIVATION-DATE: local midnight is ambiguous in this timezone')
    if wire_format == 'calendar_date_utc_v2':
        # The lifecycle helper compares calendar days. Converting local
        # midnight to an instant can move a positive-offset user's date to
        # yesterday. Preserve the resolved calendar day in the UTC wire value.
        # This is not UTC-now; require_today still uses the Fusion preference.
        utc = datetime.combine(local.date(), time(), timezone.utc)
    elif wire_format != 'local_midnight_v1':
        raise ValueError('SPL-DEACTIVATION-DATE: unsupported date wire contract')
    result = {DATE: utc.isoformat().replace('+00:00', 'Z'), REASON: fields.scalar(REASON, reason_code)}
    if comment is not None:
        result[COMMENT] = fields.scalar(COMMENT, comment)
    return result


def payload(request):
    values = request['inputs']
    intent = request.get('deactivation_intent', {})
    if (not isinstance(intent, dict) or set(intent) != {'date', 'administrator_timezone'}
            or request.get('artifact_sha256') is not None
            or values.get('effectiveDateIntent', 'current') != 'current'
            or request.get('relationships') or request.get('audience_intent')
            or request.get('create_linkage') or request.get('proposal_binding')):
        raise ValueError('SPL-DEACTIVATION-SCOPE: separate immediate deactivation with the resolved Fusion timezone is required')
    result = prepare(intent['date'], intent['administrator_timezone'], values.get(REASON), comment=values.get(COMMENT),
                     wire_format=request.get('deactivation_date_transport', 'local_midnight_v1'))
    if {k: values[k] for k in FIELDS if k in values} != result:
        raise ValueError('SPL-DEACTIVATION-DATE: inputs differ from the accepted date, reason or timezone')
    return result


def require_today(request, now=None):
    payload(request)
    now = now or datetime.now(timezone.utc)
    intent = request['deactivation_intent']
    if now.tzinfo is None or date.fromisoformat(intent['date']) != now.astimezone(ZoneInfo(intent['administrator_timezone'])).date():
        raise ValueError('SPL-DEACTIVATION-DATE: only today in the resolved Fusion administrator timezone is supported; refresh the preview after a date rollover')


def reason_options(describe, reads, today):
    """Discover all enabled/effective choices before asking for a selection."""
    from community_create_resolver import resource
    from self_paced_content_contract import lookup_route
    from self_paced_references import _active
    from self_paced_state import ROOT, VERSION
    route, query = lookup_route(resource(describe, ROOT), reads.host, REASON)
    lookup_type = query['finder'].split('=', 1)[1]
    eligible = reads.pages(route, query)
    setup = reads.pages('/fscmRestApi/resources/' + VERSION + '/commonLookups/' + lookup_type + '/child/lookupCodes')
    codes = [row.get('LookupCode') for row in eligible]
    if any(not isinstance(code, str) or not code.strip() for code in codes) or len(set(codes)) != len(codes):
        raise ValueError('SPL-DEACTIVATION-REASON: malformed or duplicate target reason choices')
    result = []
    for code in codes:
        fields.scalar(REASON, code)
        rows = [row for row in setup if row.get('LookupCode') == code]
        if len(rows) != 1 or not {'EnabledFlag', 'StartDateActive', 'EndDateActive'} <= rows[0].keys():
            raise ValueError('SPL-DEACTIVATION-REASON: incomplete current reason configuration')
        row = rows[0]
        if row['EnabledFlag'] not in ('Y', 'N'):
            raise ValueError('SPL-DEACTIVATION-REASON: reason enabled state is unresolved')
        for key in ('StartDateActive', 'EndDateActive'):
            if row[key] is not None:
                try:
                    date.fromisoformat(row[key][:10])
                except (ValueError, TypeError):
                    raise ValueError('SPL-DEACTIVATION-REASON: malformed reason validity date') from None
        if _active(row, today):
            name = row.get('Meaning')
            if not isinstance(name, str) or not name.strip():
                raise ValueError('SPL-DEACTIVATION-REASON: readable reason names are unavailable')
            result.append({'code': code, 'name': name})
    if not result:
        raise ValueError('SPL-DEACTIVATION-REASON: no enabled effective reasons are available')
    return {'lookup_type': lookup_type, 'choices': sorted(result, key=lambda row:(row['name'].casefold(), row['code']))}


def collect(request, describe, reads, now=None):
    """Read the exact advertised LOV plus enabled/effective common lookup codes."""
    from community_create_resolver import resource
    from self_paced_content_contract import lookup_route
    from self_paced_references import _active
    from self_paced_state import ROOT, VERSION
    require_today(request, now)
    route, query = lookup_route(resource(describe, ROOT), request['host'], REASON)
    lookup_type = query['finder'].split('=', 1)[1]
    eligible = reads.pages(route, query)
    setup = reads.pages('/fscmRestApi/resources/' + VERSION + '/commonLookups/' + lookup_type + '/child/lookupCodes')
    selected = request['inputs'][REASON]
    matches = [r for r in eligible if r.get('LookupCode') == selected]
    enabled = [r for r in setup if r.get('LookupCode') == selected]
    today = date.fromisoformat(request['deactivation_intent']['date'])
    if len(matches) != 1 or len(enabled) != 1 or not _active(enabled[0], today):
        raise ValueError('SPL-DEACTIVATION-REASON: select one currently enabled, effective reason from the target lookup')
    return {'source': SOURCE, 'lookup_type': lookup_type, 'code': selected,
            'meaning': enabled[0].get('Meaning'), 'eligible': deepcopy(matches[0]),
            'enabled': deepcopy(enabled[0])}


def impact_summary(fact):
    """Observed impact is disclosure, not a zero-use eligibility requirement.

    Aggregate metrics and returned whereUsed identities may differ.
    Keep the aggregate count and visible identities separate; never infer that
    a count mismatch means the associations must be deleted.
    """
    from self_paced_state import METRICS, page_items, item_id
    rows = page_items(fact['collections']['metrics'])
    if len(rows) != 1 or item_id(rows[0].get('learningItemId')) != item_id(fact['parent']['learningItemId']):
        raise ValueError('SPL-DEACTIVATION-IMPACT: exact complete metrics identity required')
    counts = {k: str(fields.number(rows[0][k])) for k in METRICS}
    visible = page_items(fact['collections']['whereUsed'])
    identities = []
    for row in visible:
        identity = item_id(row.get('learningItemId'))
        number = row.get('learningItemNumber')
        if not isinstance(number, str) or not number.strip() or identity in identities:
            raise ValueError('SPL-DEACTIVATION-IMPACT: complete unique visible dependency identities required')
        identities.append(identity)
    return {'usage': counts, 'reported_where_used_count': counts['whereUsedCount'],
            'visible_dependencies': [{'number': row['learningItemNumber'], 'id': str(row['learningItemId'])}
                                     for row in visible],
            'requires_processing_witness': any(fields.number(v) for v in counts.values()) or bool(visible)}


def processing_ready(request, before, observed, submission):
    """Used items need the receipt-correlated terminal server change request."""
    required = (impact_summary(before)['requires_processing_witness']
                or impact_summary(observed)['requires_processing_witness'])
    outcome = change_requests(request, observed, submission)
    return outcome == 'terminal_deactivation_observed' or (not required and outcome == 'none_observed')


def assess(request, fact, now=None):
    from self_paced_state import page_items
    from self_paced_references import _active
    require_today(request, now)
    parent = fact['parent']
    if (not FIELDS <= parent.keys() or parent.get('learningItemStatus') != 'ORA_ACTIVE'
            or parent.get(DATE) is not None or parent.get(REASON) is not None):
        raise ValueError('SPL-DEACTIVATION-STATE: Active item without a scheduled deactivation is required')
    hints = page_items(fact['collections']['userActionHints'])
    # Server returns a comma-delimited enum list, not independent grant booleans.
    if (len(hints) != 1 or not isinstance(hints[0].get('canManageLearningItem'), str)
            or 'CAN_DEACTIVATE' not in {v.strip() for v in hints[0]['canManageLearningItem'].split(',')}):
        raise ValueError('SPL-DEACTIVATION-ACCESS: current item must advertise CAN_DEACTIVATE')
    impact_summary(fact)  # Complete observations; nonzero usage is permitted by Fusion.
    if page_items(fact['collections']['changeRequests']) or page_items(fact['collections']['messages']):
        raise ValueError('SPL-DEACTIVATION-PENDING: resolve existing changes or messages before deactivation')
    proof = fact.get('deactivation', {})
    reason = request['inputs'][REASON]
    if (proof.get('source') != SOURCE or not proof.get('lookup_type') or proof.get('code') != reason
            or proof.get('eligible', {}).get('LookupCode') != reason
            or proof.get('enabled', {}).get('LookupCode') != reason
            or not _active(proof['enabled'], date.fromisoformat(request['deactivation_intent']['date']))):
        raise ValueError('SPL-DEACTIVATION-REASON: current snapshot-bound reason lookup evidence is required')


def lifecycle(parent):
    """Published/draft flags are not a success witness for deactivation."""
    return parent.get('learningItemStatus') == 'ORA_INACTIVE'


def change_requests(request, observed, submission):
    """Classify one new receipt-bound terminal request; never discard raw rows.

    Public changeRequests may omit actionType; the returned parent child link,
    exact reason, creation interval and verified parent transition bind this
    bounded witness. Unknown/multiple/historical rows cannot complete it.
    """
    from self_paced_state import page_items, item_id
    from course_parent_readback import timestamp
    rows = page_items(observed['collections']['changeRequests'])
    if not rows:
        return 'none_observed'
    if any(row.get('processingStatus') == 'ORA_PROCESSING_ERROR' for row in rows):
        return 'failed'
    try:
        if request.get('operation') != 'deactivate' or len(rows) != 1 or not submission:
            return 'requires_owner_evaluation'
        row = rows[0]
        item_id(row['changeRequestId'])
        if (row.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED'
                or row.get('reasonCode') != request['inputs'][REASON]
                or row.get('actionType', 'ORA_INACTIVATE') != 'ORA_INACTIVATE'
                or not timestamp(submission['submission_started_at']) <= timestamp(row['creationDate']) <= timestamp(observed['checked_at'])):
            return 'requires_owner_evaluation'
        return 'terminal_deactivation_observed'
    except (ValueError, TypeError, KeyError, AttributeError):
        return 'requires_owner_evaluation'


def wait_for_processing(request, submission, observed, read_once, *,
                        clock=elapsed_time.monotonic, sleep=elapsed_time.sleep,
                        emit=lambda value: None, timeout=1800, interval=30, before=None):
    """Bounded independent reads only; this function cannot submit or retry writes."""
    from self_paced_processing import signals
    from self_paced_state import page_items
    if request.get('operation') != 'deactivate' or not 0 < interval <= 60 or not 0 < timeout <= 1800:
        raise ValueError('SPL-DEACTIVATION-SCOPE: bounded deactivation polling parameters required')
    before = before or observed
    started, polls = clock(), 0
    while True:
        current = signals(observed, request, submission)
        elapsed = clock() - started
        result = {'status':'pending', 'elapsed_seconds':elapsed, 'polls':polls,
            'receipt':deepcopy(submission['receipt']), 'environment':request['environment'],
            'operation':'deactivate', 'learning_item_number':request['object_key'],
            'parent_status':observed.get('parent', {}).get('learningItemStatus'),
            'change_requests':[{k:row.get(k) for k in ('changeRequestId','processingStatus')}
                               for row in page_items(observed['collections']['changeRequests'])],
            'next_action':'Resume read-only completion for the same receipt; never repeat the PATCH'}
        if observed.get('errors') or not current['complete']:
            return {**result, 'status':'blocked'}, observed
        if (current['processing_failure_observed'] or result['parent_status'] not in
                ('ORA_ACTIVE', 'ORA_PENDING_PROCESSING', 'ORA_INACTIVE')):
            return {**result, 'status':'failed'}, observed
        if (lifecycle(observed['parent']) and current['content'] == 'active_observed'
                and current['messages'] == 'none_observed'
                and processing_ready(request, before, observed, submission)):
            return {**result, 'status':'ready_for_verification'}, observed
        if elapsed >= timeout:
            return {**result, 'status':'timeout'}, observed
        emit({**result, 'state':'waiting_for_deactivation_processing'})
        sleep(min(interval, timeout-elapsed))
        if clock() - started >= timeout:
            return {**result, 'elapsed_seconds':clock()-started, 'status':'timeout'}, observed
        observed = read_once()
        polls += 1
