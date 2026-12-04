"""Resolve the task's From Date locally; no Fusion calls or import operations."""
import argparse
from datetime import date, datetime, timezone
import json
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

OMITTED = object()


def calendar_date(value):
    """Accept normalized ISO/native calendar dates; never interpret empty as omitted."""
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}([/-])\d{2}\1\d{2}', value):
        raise ValueError('From/To Date must be a valid YYYY-MM-DD or YYYY/MM/DD calendar date; blank or clear is not omission')
    try:
        return date.fromisoformat(value.replace('/', '-'))
    except ValueError as exc:
        raise ValueError('From/To Date is not a valid calendar date') from exc


def resolve_from_date(operation, supplied=OMITTED, *, baseline=OMITTED,
                      timezone_name=None, captured_at=None):
    if operation not in ('create', 'update'):
        raise ValueError('Operation must be create or update; other task gates still apply')
    if supplied is not OMITTED:
        return {'StartDateActive': calendar_date(supplied).isoformat().replace('-', '/'), 'provenance': 'supplied'}
    if operation == 'update':
        if baseline is OMITTED:
            raise ValueError('Omitted update From Date requires a complete resolved baseline')
        return {'StartDateActive': calendar_date(baseline).isoformat().replace('-', '/'), 'provenance': 'preserved'}
    if not isinstance(timezone_name, str) or not timezone_name:
        raise ValueError('Omitted create From Date requires a confirmed business IANA timezone')
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError('Business IANA timezone is invalid or unavailable') from exc
    instant = datetime.now(timezone.utc) if captured_at is None else captured_at
    if not isinstance(instant, datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError('Captured instant must be a timezone-aware datetime')
    effective = instant.astimezone(zone).date()
    return {'StartDateActive': effective.isoformat().replace('-', '/'), 'provenance': 'defaulted',
            'business_timezone': timezone_name,
            'captured_at': instant.astimezone(timezone.utc).isoformat()}


def validate_interval(from_date, to_date=OMITTED):
    start = calendar_date(from_date)
    if to_date is not OMITTED and calendar_date(to_date) < start:
        raise ValueError('To Date must be on or after the resolved From Date')


def resolve_to_date(operation, supplied=OMITTED, *, baseline=OMITTED, clear=False):
    """Resolve business intent locally; a clear is not a native CSV encoding.

    execution_ready covers this helper's serialization only, never approval,
    complete task readiness, submission or persisted-state verification.
    """
    if operation not in ('create', 'update'):
        raise ValueError('Operation must be create or update')
    if clear and supplied is not OMITTED:
        raise ValueError('To Date set and clear intents conflict')
    if clear:
        if operation != 'update':
            raise ValueError('To Date clearing is update only')
        return {'desired_state': {'EndDateActive': ''}, 'provenance': 'clear', 'execution_ready': False,
                'required_serialization': 'unverified native To Date clear encoding'}
    if supplied is not OMITTED:
        return {'EndDateActive': calendar_date(supplied).isoformat().replace('-', '/'), 'provenance': 'supplied', 'execution_ready': True}
    if operation == 'update':
        if baseline is OMITTED:
            raise ValueError('Omitted update To Date requires a complete resolved baseline')
        if baseline == '':
            return {'EndDateActive': '', 'provenance': 'preserved', 'execution_ready': True}
        return {'EndDateActive': calendar_date(baseline).isoformat().replace('-', '/'), 'provenance': 'preserved', 'execution_ready': True}
    return {'EndDateActive': '', 'provenance': 'omitted', 'execution_ready': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operation', required=True, choices=('create', 'update'))
    parser.add_argument('--from-date', default=OMITTED)
    parser.add_argument('--baseline-from-date', default=OMITTED)
    parser.add_argument('--timezone', help='Confirmed workflow business IANA timezone; needed only for omitted create date')
    dates = parser.add_mutually_exclusive_group()
    dates.add_argument('--to-date', default=OMITTED)
    dates.add_argument('--clear-to-date', action='store_true')
    parser.add_argument('--baseline-to-date', default=OMITTED)
    args = parser.parse_args()
    try:
        result = resolve_from_date(args.operation, args.from_date,
                                  baseline=args.baseline_from_date, timezone_name=args.timezone)
        # Preserve the old CLI output when no To Date option is provided.
        if args.operation == 'update' or args.to_date is not OMITTED or args.clear_to_date or args.baseline_to_date is not OMITTED:
            end = resolve_to_date(args.operation, args.to_date, baseline=args.baseline_to_date, clear=args.clear_to_date)
            if end.get('EndDateActive'):
                validate_interval(result['StartDateActive'], end['EndDateActive'])
            result['to_date'] = end
    except ValueError as exc:
        parser.exit(2, json.dumps({'status': 'blocked', 'failure_class': 'input_validation', 'message': str(exc)}) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
