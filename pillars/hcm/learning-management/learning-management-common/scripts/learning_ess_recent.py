"""Learning recent-ESS response interpretation; transport stays with Core."""
from datetime import datetime, timedelta, timezone


def recent_requests(core, props, token, *, job_definition, since_minutes=60,
                    timeout=60, fields=None):
    if (not isinstance(job_definition, str) or not job_definition
            or any(c in job_definition for c in ('"', '\r', '\n'))
            or isinstance(since_minutes, bool) or not isinstance(since_minutes, (int, float))
            or not 0 < since_minutes <= 1440):
        raise ValueError('Exact job definition and a positive window of at most one day required')
    since = (datetime.now(timezone.utc) - timedelta(minutes=since_minutes)).isoformat()
    query = {'q': f'jobDefinitionId eq "{job_definition}" and submissionTime ge "{since}"',
             'orderBy': 'submissionTime:desc',
             'fields': fields or ','.join(core.DEFAULT_STATUS_FIELDS)}
    body = core.request_json(props, core.build_url(props, core.ESS_REQUESTS_RESOURCE, query),
                             method='GET', access_token=token, timeout=timeout).body
    items = body.get('items')
    # Only the server's explicit empty shape means no recent rows.
    if items is None and type(body.get('count')) is int and body['count'] == 0:
        items = []
    if (not isinstance(items, list) or any(not isinstance(item, dict) for item in items)
            or body.get('hasMore') not in (None, False)):
        raise ValueError('Complete recent ESS request array required; reconcile unknown results')
    return {'execution_result': {'submitted': False, 'requestId': None, 'terminal': False,
                'success': None, 'status': None, 'recent_requests': items},
            'diagnostics': {'lookup_window_minutes': since_minutes, 'read_only': True,
                            'timed_out_waiting': False},
            'audit_summary': {'environment': props.get('environment'), 'submitted': False}}
