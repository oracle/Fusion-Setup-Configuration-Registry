"""Learning interpretation of compact Core ESS reads; no IO or evidence mutation."""

ERROR_FIELDS = ('errorType', 'errorWarningMessage', 'errorWarningDetail')


def compact_success(status):
    """Recognize only an explicit SUCCEEDED state without a cause or errors."""
    return (isinstance(status, dict)
            and str(status.get('state') or '').strip().upper() == 'SUCCEEDED'
            and not str(status.get('cause') or '').strip()
            and not any(status.get(key) for key in ERROR_FIELDS))


def is_success_status(core, status):
    """Keep Core's detailed-status behavior and interpret compact Learning reads."""
    if not isinstance(status, dict) or any(status.get(k) for k in ERROR_FIELDS):
        return False
    phase = str(status.get('processPhase') or '').strip().upper()
    if phase and phase not in {'COMPLETE', 'COMPLETED', 'FINISHED', 'SUCCEEDED', 'SUCCESS'}:
        return False
    state = str(status.get('state') or '').strip().upper()
    cause = str(status.get('cause') or '').strip().upper()
    return ((state == 'SUCCEEDED' and cause in ('', 'PROCESS_SUCCESS'))
            or (state == 'WARNING' and cause == 'PROCESS_WARNING')
            or (cause == 'PROCESS_SUCCESS' and state == 'FINISHED'))


def successful_result(result):
    """Assess a Core result without rewriting its flags or raw status payload."""
    run = result.get('execution_result', {})
    raw, summary = run.get('status_payload'), run.get('status')
    if run.get('success') is True:
        evidence = [v for v in (raw, summary) if isinstance(v, dict)]
        return (run.get('terminal') is True and bool(evidence)
                and result.get('diagnostics', {}).get('timed_out_waiting') is not True
                and all(is_success_status(None, v)
                        and ('success' not in v or v['success'] is True)
                        and ('terminal' not in v or v['terminal'] is True)
                        and ('requestId' not in v or str(v['requestId']) == str(run.get('requestId')))
                        for v in evidence))
    if not isinstance(raw, dict) or not isinstance(summary, dict):
        return False
    return (run.get('terminal') is True and summary.get('terminal') is True
            and type(run.get('success')) is bool and type(summary.get('success')) is bool
            and is_success_status(None, raw) and is_success_status(None, summary)
            and str(raw.get('state')).strip().upper() == str(summary.get('state')).strip().upper()
            and type(run.get('requestId')) in (str, int)
            and str(run['requestId']).isascii() and str(run['requestId']).isdecimal()
            and int(run['requestId']) > 0
            and str(raw.get('requestId')) == str(summary.get('requestId')) == str(run['requestId'])
            and result.get('diagnostics', {}).get('timed_out_waiting') is False)
