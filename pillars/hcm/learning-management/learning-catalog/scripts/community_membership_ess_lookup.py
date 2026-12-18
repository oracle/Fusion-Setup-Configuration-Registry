"""Complete Community ESS reads through the existing Core ESS transport.

This adapter deliberately retains the Scheduler collection's paging evidence and
full request details. The CLI's compact recent-request summaries cannot establish
absence. Successful historical requests are excluded by state, with no time
window, so an older running or paused request is not excluded.
"""
from urllib.parse import urljoin, urlsplit
import json
import re
import time


class LookupBudgetExceeded(TimeoutError):
    pass


class LookupShapeError(ValueError):
    """Only fixed, adapter-authored messages; no returned payload interpolation."""


def diagnostic(exc, stage):
    """Structured failure context without request bodies, URLs or credentials."""
    code = getattr(exc, 'status_code', getattr(exc, 'code', None))
    code = code if type(code) is int else None
    declared = getattr(exc, 'failure_class', None)
    if declared == 'input_validation':
        declared = 'input validation'
    if declared not in ('input validation', 'catalog mismatch', 'auth/authz',
                        'transport/environment', 'Fusion API', 'process timeout',
                        'process failed', 'artifact persistence', 'approval blocker'):
        declared = None
    kind = ('auth/authz' if code in (401, 403) else
            'Fusion API' if code is not None else
            declared if declared is not None else
            'input validation' if isinstance(exc, ValueError) else 'transport/environment')
    category = ('authentication' if code == 401 else 'authorization' if code == 403 else
                'query_rejected' if code == 400 else 'rate_limit' if code == 429 else
                'server_failure' if code and code >= 500 else
                'time_budget' if isinstance(exc, LookupBudgetExceeded) else
                'timeout' if isinstance(exc, TimeoutError) else
                'authentication_or_authorization' if kind == 'auth/authz' else
                'approval' if kind == 'approval blocker' else 'read_failure')
    result = {'stage': stage, 'failure_class': kind, 'error_category': category,
              'exception_type': type(exc).__name__, 'http_status': code}
    if isinstance(exc, LookupShapeError): result['validation_detail'] = str(exc)
    # Preserve only a machine error code. Server messages can echo PII or tokens.
    try:
        body = json.loads(getattr(exc, 'body', ''))
        value = body.get('code') if isinstance(body, dict) else None
        if isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,100}', value):
            result['server_code'] = value
    except (TypeError, ValueError):
        pass
    return result


def request_id(row):
    value = row.get('requestId', row.get('id'))
    value = str(value) if value is not None else ''
    if not value.isascii() or not value.isdecimal():
        raise LookupShapeError('Scheduler request identifier is missing or malformed.')
    return value


def request_identity(row, *, job, application, mode, own_receipt=False):
    """Check full identity, allowing sparse status only for our bound receipt."""
    if not isinstance(row, dict):
        raise LookupShapeError('Scheduler request detail is not an object.')
    for field, expected in (('jobDefinitionId', job), ('application', application)):
        value = row.get(field)
        if value is None and own_receipt:
            continue
        if value != expected:
            raise LookupShapeError('Scheduler request identity is missing or different.')
    parameters = row.get('requestParameters')
    if parameters is None and own_receipt:
        return
    if not isinstance(parameters, list) or any(not isinstance(p, dict) for p in parameters):
        raise LookupShapeError('Scheduler request parameters are missing or malformed.')
    matching = [p for p in parameters if p.get('name') == 'submit.argument3']
    if (len(matching) != 1 or matching[0].get('value') != mode
            or matching[0].get('paramType') not in (None, 'STRING')):
        raise LookupShapeError('Scheduler request is not a confirmed Expansion request.')


def status_flags(core, row):
    from community_create_handoff import shared
    status_owner = shared('community_learning_ess_status',
        'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_status.py')
    waiting = (not row.get('completedTime') and
               str(row.get('processPhase', '')).upper() == 'EXECUTEPAUSEDWAITFORSUBREQ')
    terminal = False if waiting else core.is_terminal_status(row)
    success = None if waiting else status_owner.is_success_status(core, row)
    success_state = str(row.get('state', '')).upper() in ('SUCCEEDED', 'SUCCESS', 'COMPLETED', 'COMPLETE', 'FINISHED')
    sparse_success = (terminal is True and success is False and success_state
        and row.get('cause') in (None, '', 'NON_TERMINAL') and not row.get('completedTime')
        and not any(row.get(k) for k in ('errorType', 'errorWarningMessage', 'errorWarningDetail')))
    result = {'terminal': terminal, 'success': None if sparse_success else success}
    if sparse_success: result['status_gap'] = 'success_state_without_completion_metadata'
    return result


def safe_next(current, href, origin, resource):
    if not isinstance(href, str) or not href:
        raise LookupShapeError('Scheduler next-page link is malformed.')
    url = urljoin(current, href)
    parts, bound = urlsplit(url), urlsplit(origin)
    if ((parts.scheme, parts.netloc) != (bound.scheme, bound.netloc)
            or parts.username or parts.password or parts.fragment or not (parts.path == resource
                or re.fullmatch(re.escape(resource) + r'/search/[1-9][0-9]*', parts.path))):
        raise LookupShapeError('Scheduler continuation leaves the bound collection.')
    return url


def lookup(core, props, token, *, target, operation_ref, job, application, mode,
           max_pages=100, max_seconds=45):
    """Inventory non-successful requests of the job, following returned links.

    Complete means a finite, explicit end of the visible result set was observed.
    It is a current read, not a promise of server-wide exclusivity. The continuation
    coordinates local submissions and never retries an uncertain write.
    """
    start = time.monotonic()
    base = {'target': target, 'operation_ref': operation_ref, 'job_definition_id': job,
            'application': application, 'mode': mode, 'read_only': True,
            'search_scope': 'all_visible_non_succeeded_requests_for_job',
            'query_variant': 'job_non_succeeded_without_time_window'}
    resource = core.ESS_REQUESTS_RESOURCE
    # SUCCEEDED is an ESS terminal state, already discarded by the local
    # inventory. Filter it on the server to avoid paging years of successful
    # history. Keep every other state, including PAUSED, and no date cutoff.
    # Unsupported/rejected queries still fail closed below.
    query = {'q': f'jobDefinitionId eq "{job}" and state ne "SUCCEEDED"'}
    url = core.build_url(props, resource, query)
    seen, ids, active, terminal = set(), set(), [], []
    page_count, row_count = 0, 0
    expected_index = None
    stage = 'ess_collection'
    def remaining_timeout():
        remaining = max_seconds-(time.monotonic()-start)
        if remaining <= 0: raise LookupBudgetExceeded('ESS inventory read budget exhausted.')
        return min(30, remaining)
    try:
        if not isinstance(max_seconds, (int, float)) or not 0 < max_seconds <= 60:
            raise LookupShapeError('ESS inventory budget must be positive and at most sixty seconds.')
        while True:
            if url in seen or page_count >= max_pages:
                raise LookupShapeError('Scheduler paging is cyclic or exceeds the bound.')
            safe_next(url, url, target['origin'], resource)
            seen.add(url)
            response = core.request_json(props, url, method='GET', access_token=token, timeout=remaining_timeout())
            page = response.body
            # Core's explicit zero-count shape is an empty collection only
            # when no continuation or contradictory total is advertised.
            if (isinstance(page, dict) and type(page.get('count')) is int
                    and page['count'] == 0 and page.get('items') in (None, [])
                    and page.get('hasMore') in (None, False)
                    and page.get('totalResults') in (None, 0)
                    and isinstance(page.get('links', []), list)
                    and all(isinstance(link, dict) and link.get('rel') != 'next'
                            for link in page.get('links', []))):
                page = {**page, 'items': [], 'hasMore': False}
            if not isinstance(page, dict) or not isinstance(page.get('items'), list):
                raise LookupShapeError('Scheduler collection must contain an items array.')
            if expected_index is not None and page.get('pageIndex') != expected_index:
                raise LookupShapeError('Scheduler did not advance the requested page.')
            page_count += 1
            for row in page['items']:
                if not isinstance(row, dict):
                    raise LookupShapeError('Scheduler collection contains a malformed request.')
                rid = request_id(row)
                if rid in ids:
                    raise LookupShapeError('Scheduler collection repeated a request during paging.')
                ids.add(rid); row_count += 1
                for field, expected in (('jobDefinitionId', job), ('application', application)):
                    if row.get(field) is not None and row[field] != expected:
                        raise LookupShapeError('Scheduler collection returned a contradictory job/application.')
                # A terminal collection row cannot be a competing active request.
                # Avoid a detail GET for each historical completed run.
                if status_flags(core, row)['terminal'] is True:
                    terminal.append(rid)
                    continue
                stage = 'ess_detail'
                detail = core.get_job_request(props, token, rid, fields=None, timeout=remaining_timeout()).body
                if not isinstance(detail, dict) or request_id(detail) != rid:
                    raise LookupShapeError('Scheduler detail does not match its collection row.')
                # An unexpected job cannot be silently discarded from a purported
                # exact-job result: query semantics must be established first.
                if detail.get('jobDefinitionId') != job or detail.get('application') != application:
                    raise LookupShapeError('Scheduler detail is missing the selected job/application.')
                if status_flags(core, detail)['terminal'] is True:
                    terminal.append(rid)
                    continue
                if not any(detail.get(k) for k in ('state', 'processPhase', 'cause')):
                    raise LookupShapeError('Scheduler request has no usable process state.')
                parameters = detail.get('requestParameters')
                if not isinstance(parameters, list) or any(not isinstance(p, dict) for p in parameters):
                    raise LookupShapeError('Active Scheduler request has no complete parameters.')
                selected = [p for p in parameters if p.get('name') == 'submit.argument3']
                if len(selected) != 1 or not isinstance(selected[0].get('value'), str):
                    raise LookupShapeError('Active Scheduler request mode is unresolved.')
                if selected[0]['value'] != mode:
                    # A known different mode is not Expansion; the backend owns
                    # whether simultaneous modes may execute.
                    continue
                request_identity(detail, job=job, application=application, mode=mode)
                active.append(rid)
            stage = 'ess_collection'
            links = page.get('links', [])
            if not isinstance(links, list) or any(not isinstance(link, dict) for link in links):
                raise LookupShapeError('Scheduler collection links are malformed.')
            next_links = [link.get('href') for link in links if link.get('rel') == 'next']
            if len(next_links) > 1:
                raise LookupShapeError('Scheduler collection has ambiguous continuation links.')
            more = page.get('hasMore')
            if more is not None and not isinstance(more, bool):
                raise LookupShapeError('Scheduler hasMore is malformed.')
            if next_links:
                if more is False:
                    raise LookupShapeError('Scheduler pagination signals conflict.')
                url = safe_next(url, next_links[0], target['origin'], resource)
                continue
            total = page.get('totalResults')
            explicit_total = isinstance(total, int) and not isinstance(total, bool) and total == row_count
            if (more is None and not explicit_total and type(page.get('pageIndex')) is int
                    and page['pageIndex'] >= 1 and type(page.get('count')) is int
                    and page['count'] == len(page['items'])):
                # ESS uses numbered search paths, not hasMore/offset paging.
                # Continue until an explicit empty page; do not assume page size.
                if not page['items']:
                    break
                expected_index = page['pageIndex'] + 1
                url = core.build_url(props, resource + '/search/' + str(expected_index),
                                     query)
                continue
            if more is True or (more is None and not explicit_total):
                raise LookupShapeError('Scheduler collection has not established its final page.')
            break
        return {**base, 'status': 'complete', 'active_request_ids': sorted(active, key=int),
                'terminal_request_ids': sorted(terminal, key=int),
                'submission_absence_confirmed': not active, 'pages_read': page_count,
                'requests_read': row_count, 'elapsed_seconds': round(time.monotonic()-start, 3)}
    except Exception as exc:
        return {**base, 'status': 'incomplete' if isinstance(exc, ValueError) else 'unknown',
                'active_request_ids': [], 'submission_absence_confirmed': False,
                'pages_read': page_count, 'requests_read': row_count,
                'elapsed_seconds': round(time.monotonic()-start, 3), **diagnostic(exc, stage),
                'reason': 'ESS discovery did not establish a complete relevant-request inventory; no submission authorized.'}
