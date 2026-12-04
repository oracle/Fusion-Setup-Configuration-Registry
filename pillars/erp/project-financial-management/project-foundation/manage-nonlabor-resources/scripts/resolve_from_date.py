"""Resolve Nonlabor business start dates locally; no framework imports or Fusion calls."""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

OMITTED = object()


def _capture_instant():
    return datetime.now(timezone.utc)


def calendar_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}([/-])\d{2}\1\d{2}', value):
        raise ValueError('Date must be YYYY-MM-DD or YYYY/MM/DD; blank/null/clear is not omission')
    try:
        return date.fromisoformat(value.replace('/', '-'))
    except ValueError as exc:
        raise ValueError('Date must be a valid calendar date') from exc


def resolve_from_date(operation, supplied=OMITTED, *, baseline=OMITTED,
                      timezone_name=None, captured_at=None):
    if operation not in ('create', 'update'):
        raise ValueError('Operation must be create or update')
    if operation == 'update' and baseline is OMITTED:
        raise ValueError('Update requires an independently resolved baseline date')
    if supplied is not OMITTED:
        return {'StartDateActive': calendar_date(supplied).isoformat(), 'provenance': 'supplied'}
    if operation == 'update':
        return {'StartDateActive': calendar_date(baseline).isoformat(), 'provenance': 'preserved'}
    if (not isinstance(timezone_name, str) or not timezone_name
            or timezone_name in ('localtime', 'posixrules')
            or timezone_name.startswith(('posix/', 'right/'))):
        raise ValueError('Omitted create date requires an established business IANA timezone')
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError('Business IANA timezone is invalid or unavailable') from exc
    instant = _capture_instant() if captured_at is None else captured_at
    if not isinstance(instant, datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError('Captured instant must be a timezone-aware datetime')
    return {'StartDateActive': instant.astimezone(zone).date().isoformat(),
            'provenance': 'defaulted', 'business_timezone': timezone_name,
            'captured_at': instant.astimezone(timezone.utc).isoformat()}


def resolve_batch_from_dates(requests, *, timezone_name=None, captured_at=None):
    """Resolve one captured instant per batch; errors return no partial result.

    Requests follow independent resource/assignment identity resolution.
    Scoped requests retain their exact native row binding. Full parent/child
    containment stays with design enforcement. Empty end is an open interval.
    """
    if not isinstance(requests, list) or not all(isinstance(r, dict) for r in requests):
        raise ValueError('Requests must be a list of resource date intent objects')
    needs_clock = any(r.get('operation') == 'create' and 'from_date' not in r for r in requests)
    instant = _capture_instant() if needs_clock and captured_at is None else captured_at
    results = []
    for request in requests:
        binding = {}
        if 'scope' in request:
            scope, key = request['scope'], request.get('row_key')
            expected = {'NlrName', 'Name'} if scope == 'assignment' else {'NlrName'}
            if (scope not in ('resource', 'assignment') or not isinstance(key, dict)
                    or set(key) != expected
                    or any(not isinstance(v, str) or not v.strip() for v in key.values())):
                raise ValueError('Scoped dates require the exact resource or assignment row key')
            binding = {'scope': scope, 'row_key': dict(key)}
        result = resolve_from_date(request.get('operation'), request.get('from_date', OMITTED),
                                   baseline=request.get('baseline_from_date', OMITTED),
                                   timezone_name=timezone_name, captured_at=instant)
        if request.get('operation') == 'update' and 'to_date' not in request:
            if 'baseline_to_date' not in request:
                raise ValueError('Update interval validation requires the baseline end date, including known blank')
            end = request['baseline_to_date']
        else:
            end = request.get('to_date', OMITTED)
        if end is not OMITTED and end != '' and calendar_date(end) < calendar_date(result['StartDateActive']):
            raise ValueError('End date must be on or after resolved start date')
        results.append({**binding, **result})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operation', choices=('create', 'update'))
    parser.add_argument('--batch-file', type=Path, help='JSON list of scoped date requests; one instant per batch')
    parser.add_argument('--captured-at', help='Shared timezone-aware ISO instant when continuing batch preparation')
    parser.add_argument('--from-date', default=OMITTED)
    parser.add_argument('--baseline-from-date', default=OMITTED)
    parser.add_argument('--baseline-to-date', default=OMITTED)
    parser.add_argument('--to-date', default=OMITTED)
    parser.add_argument('--timezone', help='Established workflow/project business IANA timezone')
    args = parser.parse_args()
    try:
        instant = datetime.fromisoformat(args.captured_at) if args.captured_at is not None else None
        if instant is not None and (instant.tzinfo is None or instant.utcoffset() is None):
            raise ValueError('Captured instant must be timezone-aware')
        keys = ('from_date', 'baseline_from_date', 'baseline_to_date', 'to_date')
        if args.batch_file:
            if args.operation is not None or any(getattr(args, k) is not OMITTED for k in keys):
                raise ValueError('Batch input cannot be combined with single-row date arguments')
            requests = json.loads(args.batch_file.read_text())
            if not isinstance(requests, list) or not requests or any(
                    not isinstance(r, dict) or 'scope' not in r for r in requests):
                raise ValueError('Batch input must be a nonempty list of scoped date requests')
        else:
            if args.operation is None:
                raise ValueError('Supply --operation or --batch-file')
            request = {'operation': args.operation}
            request.update({k: getattr(args, k) for k in keys if getattr(args, k) is not OMITTED})
            requests = [request]
        result = resolve_batch_from_dates(requests, timezone_name=args.timezone, captured_at=instant)
    except (ValueError, OSError) as exc:
        parser.exit(2, json.dumps({'status': 'blocked', 'failure_class': 'input_validation', 'message': str(exc)}) + '\n')
    print(json.dumps(result if args.batch_file else result[0], indent=2))


if __name__ == '__main__':
    main()
