"""Validate an explicit copy from one dated Provisional version to a new Actual.

Consumes captured native records and a complete same-target native baseline.
This does not establish baseline freshness, references, import authorization,
or the resulting association/build state. Those checks remain separate.
"""
from datetime import datetime
from decimal import Decimal, InvalidOperation

PARENT = 'ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL.IndSchName'
VERSION = 'ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_REVISION.IndRateSchRevision'
ROOT = 'PJF_BURDEN_SCHEDULE.IndSchName'
NORMAL = ('PJF_BURDEN_SCHEDULE.csv', 'PJF_BURDEN_SCHEDULE_REVISION.csv',
          'PJF_BURDEN_SCHEDULE_TRANSLATION.csv', 'PJF_BURDEN_SCHEDULE_RATE_MULTIPLIER.csv')
ACTUAL = ('ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL.csv',
          'ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_REVISION.csv',
          'ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_PROVISIONAL_REVISION.csv',
          'ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_RATE_MULTIPLIER.csv')
ORG = ('Name', 'EffectiveStartDate', 'EffectiveEndDate', 'Name1',
       'EffectiveStartDate1', 'EffectiveEndDate1')


def _one(rows, message):
    if len(rows) != 1:
        raise ValueError(message)
    return rows[0]


def _name(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 30:
        raise ValueError('Invalid Actual version or schedule name')
    return value


def _rates(rows):
    result = {}
    for row in rows:
        key = tuple(row.get(x) for x in ('IndCostCode',) + ORG)
        if any(not isinstance(x, str) or not x for x in key):
            raise ValueError('Incomplete multiplier organization identity')
        if key in result:
            raise ValueError('Duplicate Actual/source multiplier')
        try:
            value = Decimal(row['MultiplierNum'])
        except (KeyError, TypeError, InvalidOperation) as exc:
            raise ValueError('Invalid multiplier') from exc
        if not value.is_finite():
            raise ValueError('Nonfinite multiplier')
        result[key] = value
    if not result:
        raise ValueError('Missing copied multipliers')
    return result


def validate_actual_copy(records, baseline):
    """Return expected derived dates after checking one explicit new copy."""
    for data in (records, baseline):
        if set(data) != set(NORMAL + ACTUAL) or any(
                not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows)
                for rows in data.values()):
            raise ValueError('Incomplete native record groups')
    if any(records[n] for n in NORMAL):
        raise ValueError('Actual copy must not modify normal members')
    parent = _one(records[ACTUAL[0]], 'Require one Actual parent')
    revision = _one(records[ACTUAL[1]], 'Require one new Actual revision')
    link = _one(records[ACTUAL[2]], 'Require one Provisional association')
    schedule = _name(parent.get('IndSchName'))
    version = _name(revision.get('IndRateSchRevision'))
    provisional = _name(link.get('IndRateSchRevision'))
    if revision.get(PARENT) != schedule or link.get(PARENT) != schedule or link.get(VERSION) != version:
        raise ValueError('Detached Actual revision or association')
    if revision.get('asmFlag') != 'T':
        raise ValueError('This copy contract requires explicit SME default T')
    header = _one([r for r in baseline[NORMAL[0]] if r.get('IndSchName') == schedule],
                  'Missing or ambiguous existing schedule')
    if header.get('IndRateScheduleType') != 'P':
        raise ValueError('Existing schedule must be Provisional')
    versions = [r for r in baseline[NORMAL[1]] if r.get(ROOT) == schedule]
    if any(r.get('IndRateSchRevision') == version for r in versions) or any(
            r.get(PARENT) == schedule and r.get('IndRateSchRevision') == version
            for r in baseline[ACTUAL[1]]):
        raise ValueError('Actual version already exists')
    source = _one([r for r in versions if r.get('IndRateSchRevision') == provisional],
                  'Missing or ambiguous Provisional source')
    if any(r.get(PARENT) == schedule and r.get('IndRateSchRevision') == provisional
           for r in baseline[ACTUAL[2]]):
        raise ValueError('Source already linked to an Actual version')
    for field in ORG:
        if not source.get(field) or revision.get(field) != source[field]:
            raise ValueError('Actual organization differs from source')
    try:
        start, end = (datetime.strptime(source[x], '%Y/%m/%d').date()
                      for x in ('StartDateActive', 'EndDateActive'))
        if start > end:
            raise ValueError('Reversed date range')
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError('Provisional source must have valid start and end dates') from exc
    multipliers = records[ACTUAL[3]]
    if any(r.get(PARENT) != schedule or r.get(VERSION) != version for r in multipliers):
        raise ValueError('Detached Actual multiplier')
    source_rates = [r for r in baseline[NORMAL[3]] if r.get(ROOT) == schedule
                    and r.get('PJF_BURDEN_SCHEDULE_REVISION.IndRateSchRevision') == provisional]
    if _rates(multipliers) != _rates(source_rates):
        raise ValueError('Actual multipliers must explicitly copy source values')
    return {'schedule': schedule, 'actual_version': version, 'provisional_version': provisional,
            'expected_start': start.isoformat(), 'expected_end': end.isoformat(),
            'multipliers': len(multipliers)}
