"""Resolve rule inputs from complete, target-bound export and GET results."""
from datetime import date, timedelta
import re

from pillars.erp.financials.intercompany.scripts.balancing_input import InvalidCreateRow, segment_lines


def unique(rows, label, *, error_type=ValueError):
    rows = list(rows)
    if len(rows) != 1:
        raise error_type(f'{label}: expected one match, found {len(rows)}')
    return rows[0]


def first_uncovered_day(row, start_key, end_key, day, end_day=None):
    """Return the first requested day outside the inclusive active interval."""
    start, end = row[start_key], row[end_key]
    last = day if end_day is None else end_day
    if last < day:
        raise InvalidCreateRow('End day precedes start day')
    if start not in ('', None) and day < date.fromisoformat(start.replace('/', '-')):
        return day
    if end not in ('', None):
        through = date.fromisoformat(end.replace('/', '-'))
        if through < day:
            return day
        if through < last:
            return through + timedelta(days=1)
    return None


def covers(row, start_key, end_key, day, end_day=None):
    return first_uncovered_day(row, start_key, end_key, day, end_day) is None


def resolve_owner(assignments, ledger, value_set, value, day, end_day=None):
    matches = (r for r in assignments if r['GL_LEDGER.Name'] == ledger
               and r['FlexValueSetCode'] == value_set and r['FlexSegmentValue'] == value
               and covers(r, 'StartDate', 'EndDate', day, end_day))
    owner = unique(matches, f'{ledger}/{value_set}/{value} on {day}', error_type=InvalidCreateRow)['LegalEntityIdentifier']
    if not owner:
        raise ValueError('Missing balancing value owner')
    return owner


def resolve_layout(instance_segments, structure_segments, instance, structure):
    """Rows must be scoped to the same GL flexfield and application."""
    layout = []
    for row in structure_segments:
        if row['KEY_FLEXFIELD_STRUCTURE.StructureCode'] != structure or row['EnabledFlag'] != 'Y':
            continue
        code = row['SegmentCode']
        detail = unique((s for s in instance_segments if s['SegmentCode'] == code and
                         s['ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_INSTANCE.StructureInstanceCode'] == instance), code)
        column = re.fullmatch(r'SEGMENT([1-9]|[12][0-9]|30)', row['ColumnName'])
        if not column or not detail['ValueSetCode']:
            raise ValueError(f'{code}: incomplete physical slot or value set')
        layout.append((int(row['SequenceNumber']), int(column[1]), code, detail['ValueSetCode']))
    if not layout or any(len({r[i] for r in layout}) != len(layout) for i in (0, 1, 2)):
        raise ValueError('Missing or ambiguous chart segment layout')
    return sorted(layout)


def account_attributes(layout, structure_segments, structure, attributes):
    """Map exported segments to COA-specific LOV attributes from target metadata."""
    result = {}
    for _, slot, code, _ in layout:
        segment = unique((r for r in structure_segments if r['SegmentCode'] == code and
                          r['KEY_FLEXFIELD_STRUCTURE.StructureCode'] == structure), code)
        aliases = [code, segment['Name'], f'SEGMENT{slot}']
        matches = []
        for alias in aliases:
            if alias in attributes:
                matches = [alias]
                break
        if not matches:
            # Fusion can encode punctuation in attribute names (e.g. Sub_2DAccount).
            def normalized(name):
                decoded = re.sub(r'_([0-9A-Fa-f]{2})', lambda m: chr(int(m[1], 16)), name)
                return re.sub('[^a-z0-9]', '', decoded.casefold())
            names = {normalized(name) for name in aliases if name}
            matches = [key for key in attributes if normalized(key.removeprefix('_')) in names]
        result[code] = unique(matches, f'{code} combination attribute')
    if len(set(result.values())) != len(layout) or set(result.values()) != set(attributes):
        raise ValueError('Incomplete or ambiguous COA-specific account attributes')
    return result


def check_eligible(row, posting_key, day, label, end_day=None):
    failed = first_uncovered_day(row, 'StartDateActive', 'EndDateActive', day, end_day)
    if row['EnabledFlag'] != 'Y' or row['SummaryFlag'] != 'N' or row[posting_key] != 'Y':
        failed = day
    if failed is not None:
        raise InvalidCreateRow(f'{label}: ineligible on {failed}')


def resolve_account(account, delimiter, layout, chart_number, dynamic_keys, combinations,
                    values_by_segment, day, end_day=None):
    """dynamic_keys maps segment codes to verified attributes; values are parent-scoped REST rows."""
    slots = [slot for _, slot, _, _ in layout]
    cell = segment_lines(account, delimiter, slots)
    pieces = account.split(delimiter)
    keys = [dynamic_keys[code] for _, _, code, _ in layout]
    if len(set(keys)) != len(keys) or not all(keys):
        raise ValueError('Ambiguous account combination attribute mapping')
    matches = (r for r in combinations if str(r['_CHART_OF_ACCOUNTS_ID']) == str(chart_number)
               and [r[k] if r[k] is not None else '' for k in keys] == pieces)
    combo = unique(matches, f'{account} in chart {chart_number}', error_type=InvalidCreateRow)
    if not combo['_CODE_COMBINATION_ID']:
        raise ValueError('Missing combination identity')
    check_eligible(combo, 'DetailPostingAllowedFlag', day, account, end_day)
    for (_, _, code, value_set), piece in zip(layout, pieces):
        if piece:
            match = unique((r for r in values_by_segment[(code, value_set)] if r['Value'] == piece),
                           f'{code}/{value_set}/{piece}', error_type=InvalidCreateRow)
            check_eligible(match, 'DetailPostingAllowed', day, f'{code}/{piece}', end_day)
    return cell


def resolve_clearing_value_set(labels, structure, layout):
    """Identify the ledger chart's GL_BALANCING instance segment value set."""
    code = unique((r for r in labels if r['FND_APP_KEY_FLEXFIELD.ApplicationId'] == '101'
                   and r['FND_APP_KEY_FLEXFIELD.KeyFlexfieldCode'] == 'GL#'
                   and r['KEY_FLEXFIELD_STRUCTURE.StructureCode'] == structure
                   and r['SegmentLabelCode'] == 'GL_BALANCING'), 'primary balancing label')[
                       'ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_SEGMENT.SegmentCode']
    return unique((value_set for _, _, segment, value_set in layout if segment == code),
                  f'{code} instance value set')
