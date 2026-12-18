"""Assignment-profile ESS history; authentication and HTTP remain with Core.

Selected only by the profile-index preflight, sparse-status verification and
read-only recovery workflow. No submission, login or automatic write retry.
"""
import datetime as dt
import time


def history(client, application, job_definition):
    """Use the existing target/Run Book/principal-verified CoreEss session."""
    props, token = client.session()
    return query_job_requests(client.core, props, token, application=application,
                              job_definition=job_definition)


def query_job_requests(core, props, token, *, application, job_definition,
                       max_pages=100, timeout=25, budget_seconds=120):
    """Read the entire exact-job history, including old active requests.

    Uses the 26D Scheduler paginated query, not the recent-only requests list.
    An explicit empty page is required; page/row limits never imply completion.
    No response URL is followed, so query scope and origin cannot change.
    """
    if (not isinstance(application, str) or not application.isalnum()
            or not isinstance(job_definition, str) or not job_definition
            or any(c in job_definition for c in ('"', '\\', '\r', '\n'))
            or type(max_pages) is not int or not 1 <= max_pages <= 100
            or not 0 < timeout <= 60 or not 0 < budget_seconds <= 300):
        raise ValueError('Bounded exact application/job query required')
    path = '/ess/rest/scheduler/v1/query/' + application + '/requests'
    fields = 'requestId,jobDefinitionId,application,state,cause,processPhase,requestParameters,submissionTime,completedTime'
    started, items, seen = time.monotonic(), [], set()
    for page in range(1, max_pages + 1):
        remaining = budget_seconds - (time.monotonic() - started)
        if remaining <= 0:
            raise TimeoutError('ESS query incomplete: read budget exhausted')
        query = {'q': 'jobDefinitionId eq "' + job_definition + '"',
                 'orderBy': 'requestId:asc', 'fields': fields, 'pageIndex': str(page)}
        response = core.request_json(props, core.build_url(props, path, query), method='GET',
                                access_token=token, timeout=min(timeout, remaining))
        body = response.body
        rows = body.get('items')
        if rows is None and type(body.get('count')) is int and body['count'] == 0:
            rows = []  # Live Scheduler uses items:null on the explicit empty page.
        if (response.status != 200 or type(body.get('pageIndex')) is not int
                or body['pageIndex'] != page or type(body.get('count')) is not int
                or not isinstance(rows, list) or body['count'] != len(rows)
                or not isinstance(body.get('links'), list)):
            raise ValueError('ESS query incomplete: invalid page identity/count/links')
        if not rows:
            if body.get('hasMore') is True or any(str(link.get('rel')).lower() == 'next' for link in body['links']):
                raise ValueError('ESS query incomplete: empty page still has a successor')
            return {'items': items, 'complete': True, 'pages': page,
                    'observed_at': dt.datetime.now(dt.timezone.utc).isoformat(),
                    'query_path': path, 'job_definition': job_definition,
                    'application': application, 'read_only': True}
        for row in rows:
            if (not isinstance(row, dict) or row.get('jobDefinitionId') != job_definition
                    or row.get('application') != application
                    or not str(row.get('requestId', '')).isdecimal()
                    or int(row['requestId']) <= 0 or str(row['requestId']) in seen):
                raise ValueError('ESS query incomplete: duplicate or unexpected request')
            seen.add(str(row['requestId']))
            items.append(row)
    raise ValueError('ESS query incomplete: page limit reached')
