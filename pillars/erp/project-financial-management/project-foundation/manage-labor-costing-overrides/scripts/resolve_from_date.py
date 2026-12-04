"""Resolve override dates; optional context discovery uses the existing Core GET client."""
import argparse
from datetime import date, datetime, timezone
import json
import re
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

OMITTED = object()


class DefaultContextError(ValueError):
    error_code = 'default_context_unresolved'


class FromDateRequired(ValueError):
    error_code = 'from_date_required'


class BatchDateError(ValueError):
    """No partial result; issues use one-based positions in the input collection."""
    def __init__(self, issues):
        self.issues = issues
        super().__init__('Date resolution failed for request(s): ' +
                         ', '.join(str(issue['request_index']) for issue in issues))


def _capture_instant():
    return datetime.now(timezone.utc)


def _business_zone(name):
    if not isinstance(name, str) or not name or name in ('localtime', 'posixrules') or name.startswith(('posix/', 'right/')):
        raise DefaultContextError('default_context_unresolved: a valid business IANA timezone is required')
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise DefaultContextError('default_context_unresolved: business IANA timezone is invalid or unavailable') from exc


def application_date_context(payload, *, environment_origin, project_id):
    """Interpret a fresh projected selfDetails read, not a DB transaction clock."""
    parsed = urlsplit(environment_origin)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
        raise DefaultContextError('default_context_unresolved: expected the configured HTTPS environment origin')
    if not isinstance(project_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', project_id):
        raise DefaultContextError('default_context_unresolved: selected project is required')
    if (not isinstance(payload, dict) or type(payload.get('count')) is not int or payload['count'] != 1
            or payload.get('hasMore') is not False or payload.get('offset') != 0
            or not isinstance(payload.get('items'), list) or len(payload['items']) != 1
            or not isinstance(payload['items'][0], dict)):
        raise DefaultContextError('default_context_unresolved: selfDetails must return one complete current-user result')
    item = payload['items'][0]
    zone = item.get('TimeZone')
    _business_zone(zone)
    try:
        instant = datetime.fromisoformat(item['ServerTime'].replace('Z', '+00:00'))
    except (KeyError, AttributeError, TypeError, ValueError) as exc:
        raise DefaultContextError('default_context_unresolved: selfDetails ServerTime must be an aware timestamp') from exc
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise DefaultContextError('default_context_unresolved: selfDetails ServerTime must be an aware timestamp')
    return {'business_timezone': zone, 'captured_at': instant.astimezone(timezone.utc).isoformat(),
            'calendar_policy': 'authenticated_user_calendar',
            'source': {'endpoint': '/hcmRestApi/resources/11.13.18.05/selfDetails',
                       'environment_origin': environment_origin, 'project_id': project_id,
                       'fields': ['TimeZone', 'ServerTime']}}


def acquire_application_date_context(project_id, *, framework_version=None):
    """Acquire once per preparation; all authentication/transport stays in Core."""
    if not isinstance(framework_version, str) or not re.fullmatch(r'[1-9][0-9]*', framework_version):
        raise DefaultContextError('default_context_unresolved: discovery requires the framework version resolved by the owning workflow')
    root = Path(__file__).resolve().parents[6]
    if (not isinstance(project_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', project_id)
            or not (root / 'project' / project_id).is_dir()):
        raise DefaultContextError('default_context_unresolved: select an existing project before discovery')
    env = root / 'core/auth/fusionEnv.properties'
    try:
        values = [line.split('=', 1)[1].strip() for line in env.read_text().splitlines()
                  if re.match(r'^\s*restBaseUrl\s*=', line)]
        if len(values) != 1:
            raise ValueError('missing or ambiguous origin')
        url = urlsplit(values[0])
        if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query or url.fragment:
            raise ValueError('invalid origin')
        origin = 'https://' + url.netloc
        result = subprocess.run([
            sys.executable, str(root / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
            '/hcmRestApi/resources/11.13.18.05/selfDetails', '--query', 'fields=TimeZone,ServerTime',
            '--query', 'onlyData=true', '--query', 'limit=2',
            '--header', 'REST-Framework-Version=' + framework_version],
            cwd=root, capture_output=True, text=True, timeout=60)
        if result.returncode:
            raise ValueError('Core GET failed')
        payload = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        # Do not echo raw subprocess output, configuration, or authentication diagnostics.
        raise DefaultContextError('default_context_unresolved: application context acquisition failed; diagnose the owning Core GET separately') from exc
    return application_date_context(payload, environment_origin=origin, project_id=project_id)


def calendar_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}([/-])\d{2}\1\d{2}', value):
        raise ValueError('From/To Date must be YYYY-MM-DD or YYYY/MM/DD; blank/null is not omission')
    try:
        return date.fromisoformat(value.replace('/', '-'))
    except ValueError as exc:
        raise ValueError('From/To Date is not a valid calendar date') from exc


def resolve_from_date(operation, supplied=OMITTED, *, baseline=OMITTED,
                      timezone_name=None, captured_at=None, use_today=False):
    if type(use_today) is not bool:
        raise ValueError('use_today must be a Boolean recording the user choice')
    if operation not in ('create', 'update'):
        raise ValueError('Only create and the existing supported update operations are allowed')
    if operation == 'update':
        if baseline is OMITTED:
            raise ValueError('Update identity requires the exact resolved baseline From Date')
        preserved = calendar_date(baseline)
        if supplied is not OMITTED and calendar_date(supplied) != preserved:
            raise ValueError('Changing From Date changes override identity and is unsupported')
        return {'StartDateActive': preserved.isoformat().replace('-', '/'), 'provenance': 'preserved'}
    if supplied is not OMITTED:
        return {'StartDateActive': calendar_date(supplied).isoformat().replace('-', '/'), 'provenance': 'supplied'}
    if not use_today:
        raise FromDateRequired('What From Date should I use? Would you like to use today\'s application date?')
    zone = _business_zone(timezone_name)
    instant = _capture_instant() if captured_at is None else captured_at
    if not isinstance(instant, datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise DefaultContextError('default_context_unresolved: captured instant must be a timezone-aware datetime')
    effective = instant.astimezone(zone).date()
    return {'StartDateActive': effective.isoformat().replace('-', '/'), 'provenance': 'defaulted',
            'use_today_confirmed': True,
            'business_timezone': timezone_name,
            'captured_at': instant.astimezone(timezone.utc).isoformat()}


def validate_interval(from_date, to_date=OMITTED):
    """Check bounded ends; callers keep optional-end presence/clear rules separate."""
    if to_date is not OMITTED and calendar_date(to_date) < calendar_date(from_date):
        raise ValueError('To Date must be on or after the resolved From Date')
    calendar_date(from_date)


def resolve_batch_from_dates(requests, *, timezone_name=None, captured_at=None,
                             discover_context=False, project_id=None, framework_version=None,
                             use_today=False):
    """Preserve supplied dates; use one calendar only for a confirmed today choice."""
    requests = list(requests)
    needs_clock = use_today is True and any(r.get('operation') == 'create'
        and 'from_date' not in r and 'StartDateActive' not in r for r in requests)
    context = None
    # Explicit workflow context wins; discovery is opt-in and never needed for supplied dates/updates.
    if needs_clock and discover_context and timezone_name is None:
        if captured_at is not None:
            raise DefaultContextError('default_context_unresolved: discovery cannot combine with an unrelated captured clock')
        context = acquire_application_date_context(project_id, framework_version=framework_version)
        timezone_name = context['business_timezone']
        captured_at = datetime.fromisoformat(context['captured_at'])
    instant = _capture_instant() if needs_clock and captured_at is None else captured_at
    resolved, issues = [], []
    for index, request in enumerate(requests, 1):
        try:
            result = resolve_from_date(request.get('operation'), _request_from_date(request),
                                       baseline=request.get('baseline_from_date', OMITTED),
                                       timezone_name=timezone_name, captured_at=instant, use_today=use_today)
            validate_interval(result['StartDateActive'], request.get('to_date', OMITTED))
            if context is not None and result['provenance'] == 'defaulted':
                result['date_context'] = context
            resolved.append(result)
        except ValueError as error:
            issues.append({'request_index': index,
                           'failure_class': 'input_validation',
                           'error_code': getattr(error, 'error_code', 'date_validation_failed'),
                           'message': str(error)})
    if issues:
        raise BatchDateError(issues)
    return resolved


def _request_from_date(request):
    """Accept the helper or native start key without hiding conflicting values."""
    if 'from_date' in request and 'StartDateActive' in request:
        if calendar_date(request['from_date']) != calendar_date(request['StartDateActive']):
            raise ValueError('from_date and StartDateActive must identify the same date')
    return request.get('from_date', request.get('StartDateActive', OMITTED))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operation', required=True, choices=('create', 'update'))
    parser.add_argument('--from-date', default=OMITTED)
    parser.add_argument('--baseline-from-date', default=OMITTED)
    parser.add_argument('--timezone', help='Confirmed workflow/project business IANA timezone')
    parser.add_argument('--use-today', action='store_true',
                        help='Use only after the user chooses today for omitted create starts')
    parser.add_argument('--discover-context', action='store_true',
                        help='If no business timezone is supplied, acquire the authenticated user calendar through Core GET')
    parser.add_argument('--project-id', help='Selected project for application-context discovery')
    parser.add_argument('--framework-version', help='Version resolved from the owning workflow; required only for context discovery')
    parser.add_argument('--to-date', default=OMITTED, help='Optional bounded end; clear intent is not supported')
    args = parser.parse_args()
    try:
        request = {'operation': args.operation}
        for key, value in [('from_date', args.from_date), ('baseline_from_date', args.baseline_from_date),
                           ('to_date', args.to_date)]:
            if value is not OMITTED:
                request[key] = value
        result = resolve_batch_from_dates([request], timezone_name=args.timezone,
                                         discover_context=args.discover_context, project_id=args.project_id,
                                         framework_version=args.framework_version, use_today=args.use_today)[0]
    except BatchDateError as error:
        parser.exit(2, json.dumps({'status': 'blocked', **error.issues[0]}) + '\n')
    except ValueError as error:
        parser.exit(2, json.dumps({'status': 'blocked', 'failure_class': 'input_validation',
                                  'error_code': getattr(error, 'error_code', 'date_validation_failed'),
                                  'message': str(error)}) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
