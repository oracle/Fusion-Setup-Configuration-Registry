"""ESS-only outcome and bounded read-only monitoring shared by submit and resume."""
import re
import time


def safe_execution(execution):
    """Keep bounded ESS correlation and status fields without raw service data."""
    status_fields = ("state", "cause", "processPhase", "errorType", "ecid")
    safe = {key: execution[key] for key in ("requestId", "submitted", "terminal", "success")
            if key in execution and type(execution[key]) in (int, bool, type(None))}
    for source in ("status", "status_payload"):
        status = execution.get(source)
        if not isinstance(status, dict):
            continue
        projected = {key: status[key] for key in status_fields
                     if isinstance(status.get(key), str) and re.fullmatch(r"[A-Za-z0-9_:. -]{1,120}", status[key])}
        if type(status.get("requestId")) is int:
            projected["requestId"] = status["requestId"]
        safe[source] = projected
    return safe


def annotate(result, environment, request_id):
    execution = result['execution_result']
    status = execution.get('status') or {}
    state = status.get('state') if isinstance(status, dict) else None
    if execution.get('terminal'):
        cancelled = any(word in str(state).upper() for word in ('CANCEL',))
        outcome = ('completed_successfully' if execution.get('success') is True else
                   'cancelled' if cancelled else 'failed')
        message = {'completed_successfully': 'ESS job completed successfully.',
                   'cancelled': 'ESS job was cancelled.', 'failed': 'ESS job did not complete successfully.'}[outcome]
    else:
        outcome, message = 'submitted', 'ESS job is submitted; monitoring the same request.'
    result['ess_outcome'] = {'status': outcome, 'message': message,
        'environment': environment, 'requestId': request_id, 'lastState': state,
        'completionScope': 'ESS job only', 'monitoringRequired': not bool(execution.get('terminal'))}
    if outcome == 'submitted':
        result['ess_outcome']['nextCheck'] = {'script': 'ess_status.py', 'environment': environment,
            'requestId': request_id, 'waitSeconds': 300, 'instruction': 'Resume this request; never resubmit'}
    return result


def monitor(core, props, token, request_id, *, wait_seconds, poll_interval,
            submitted=False, submit_response=None, location=None, progress=None, refresh_token=None):
    """Check briefly first, announce delays, then continue bounded polling of one ID."""
    if type(wait_seconds) is not int or wait_seconds < 0 or type(poll_interval) is not int or poll_interval < 1:
        raise ValueError('Require nonnegative wait and positive polling interval')
    deadline = time.monotonic() + wait_seconds
    remaining = wait_seconds
    delayed = False
    refreshed = False
    elapsed_windows = 0
    while True:
        window = min(10 if not delayed else 30, remaining)
        try:
            status = core.wait_for_job_request(props, token, request_id,
                wait_seconds=window, poll_interval=min(poll_interval, max(1, window)),
                fields=['@full'], timeout=60)
        except Exception as exc:
            if getattr(exc, 'status_code', None) in {401, 403} and not refreshed and refresh_token:
                token = refresh_token()
                refreshed = True
                continue
            raise
        if isinstance(status, dict) and status.get('requestId') is not None and str(status['requestId']) != str(request_id):
            raise ValueError('ESS status belongs to a different request; reconcile before continuing')
        result = core.build_result(props=props, request_id=request_id, submitted=submitted,
            submit_response=submit_response, location=location, status=status,
            wait_seconds=wait_seconds, poll_interval=poll_interval)
        result['execution_result'] = safe_execution(result['execution_result'])
        annotate(result, props['environment'], request_id)
        result['diagnostics']['elapsed_wait_seconds'] = round(time.monotonic() - (deadline - wait_seconds), 3)
        if result['execution_result'].get('terminal'):
            return result
        elapsed_windows += window
        remaining = max(0, min(wait_seconds - elapsed_windows, int(deadline - time.monotonic())))
        result['diagnostics']['timed_out_waiting'] = wait_seconds > 0 and remaining <= 0
        if progress:
            progress(result)
        delayed = True
        if remaining <= 0:
            return result
