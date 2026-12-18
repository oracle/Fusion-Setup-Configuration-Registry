"""Deterministic checks for native FSM row preparation, after target lookups."""
from datetime import date

from pillars.erp.financials.intercompany.scripts.balancing_input import (
    CODES, CreateComparison, InvalidCreateRow, select_new_creates,
)


def validate_balancing_rule_create(operation: str) -> None:
    """Require create intent for both intercompany FSM tasks before reference resolution."""
    if not isinstance(operation, str) or operation.strip().casefold() != 'create':
        raise ValueError('Intercompany balancing setup only supports creating new rules')


def validate_dates(start: date, end: date | None,
                   conflicting_intervals: list[tuple[date, date | None]]) -> None:
    """Use resolved dates and only competing rows in the native conflict scope.

    Keep all competing baseline intervals. The caller supplies the effective
    native start date when relying on a confirmed default.
    """
    if type(start) is not date or (end is not None and type(end) is not date):
        raise InvalidCreateRow('Use resolved start and end days for the conflict check')
    if end is not None and end < start:
        raise InvalidCreateRow('EndDate precedes StartDate')
    for previous_start, previous_end in conflicting_intervals:
        if type(previous_start) is not date or (previous_end is not None and
                                                type(previous_end) is not date):
            raise ValueError('Unresolved baseline date')
        if previous_end is not None and previous_end < previous_start:
            raise ValueError('Invalid baseline date range')
        if ((end is None or previous_start <= end)
                and (previous_end is None or start <= previous_end)):
            raise InvalidCreateRow('Overlapping effective dates')


def prepare_create_batch(task_code, candidates, baseline, headers, *, conflict_scope, effective_dates):
    """Classify the whole batch before checking intervals of new rows.

    The caller resolves native conflict scopes and effective day pairs from target
    evidence. Baseline rows, including skipped matches, still constrain new rows.
    """
    baseline = list(baseline)
    new, skipped = select_new_creates(task_code, candidates, baseline, headers)
    intervals = {conflict_scope(row): [] for row in new}
    if intervals:
        for _, row in baseline:
            scope = conflict_scope(row)
            if scope in intervals:
                intervals[scope].append(effective_dates(row))
        for row in new:
            competing = intervals[conflict_scope(row)]
            start, end = effective_dates(row)
            validate_dates(start, end, competing)
            competing.append((start, end))
    return new, skipped


def prepare_create_rows(task_code, inputs, baseline, headers, *, resolve_row, conflict_scope, effective_dates):
    """Classify (intent, input) pairs, preserving original one-based record numbers.

    resolve_row performs the declared row checks and returns a complete (key, native row).
    It raises InvalidCreateRow for a row-local failure. Shared lookup, transport and
    baseline failures propagate before any accepted subset is returned.
    """
    baseline = list(baseline)
    comparison = CreateComparison(task_code, headers, baseline)
    intervals = {}
    uncertain_scopes = set()
    for _, row in baseline:
        scope = conflict_scope(row)
        if scope is None:
            raise ValueError('Unresolved baseline conflict scope')
        try:
            dates = effective_dates(row)
            validate_dates(*dates, [])
        except ValueError:
            uncertain_scopes.add(scope)
            continue
        intervals.setdefault(scope, []).append(dates)

    accepted, repeats, rejected = {}, [], {}
    seen = set()
    for number, (intent, source) in enumerate(inputs, 1):
        try:
            validate_balancing_rule_create(intent)
        except ValueError as exc:
            rejected[number] = str(exc)
            continue
        try:
            key, row = resolve_row(source)
        except InvalidCreateRow as exc:
            rejected[number] = str(exc)
            continue
        try:
            comparison.check(key, row)
            if key in seen:
                raise ValueError('duplicate input identity')
            if comparison.is_repeat(key, row):
                repeats.append(number)
            else:
                scope = conflict_scope(row)
                if scope is None or scope in uncertain_scopes:
                    raise InvalidCreateRow('Cannot verify date overlap for this conflict scope')
                dates = effective_dates(row)
                validate_dates(*dates, intervals.get(scope, []))
                intervals.setdefault(scope, []).append(dates)
                accepted[number] = row
            seen.add(key)
        except ValueError as exc:
            rejected[number] = str(exc)
    return accepted, repeats, rejected


def validate_accounts(row: dict[str, str], fields: tuple[str, str]) -> None:
    """Validate the two account cells against the inspected 30-slot CSV format."""
    for field in fields:
        value = row.get(field)
        if not isinstance(value, str) or not value.strip():
            raise InvalidCreateRow(f'{field} must contain an account')
        if value.count('\n') != 30 or '\r' in value or not value.endswith('\n'):
            raise InvalidCreateRow(f'{field} must contain 30 LF-terminated slots')


def validate_clearing(row: dict[str, str]) -> None:
    """Check an effective native row after friendly options have been normalized."""
    for field, codes in CODES.items():
        value = row.get(field)
        if value not in (None, '') and value not in codes:
            raise InvalidCreateRow(f'Invalid native {field}')
    for field in ('Name', 'JeSourceName', 'JeCategoryName'):
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise InvalidCreateRow(f'Missing {field}')
    validate_accounts(row, ('IntraReceivableSegments', 'IntraPayableSegments'))
    # prepareForDML defaults a null clearing option to 4E. Keep the CSV unmodified.
    effective_clearing = row.get('ClearingOption') or '4E'
    has_bsv = bool(row.get('ClearingBsv', '').strip())
    if effective_clearing in ('1A', '3M') and row.get('ManyToManyOption') == '1C' and not has_bsv:
        raise InvalidCreateRow('Default clearing requires ClearingBsv')
    if effective_clearing == '4E' and has_bsv:
        raise InvalidCreateRow('4E forbids ClearingBsv')


def validate_scope(level: str, *, ledgers: tuple[int | None, int | None],
                   entities: tuple[int | None, int | None],
                   bsvs: tuple[str | None, str | None],
                   from_structure: int | None, category: str | None = None,
                   to_category: str | None = None) -> None:
    """Apply RuleLevel-dependent EO checks to target-resolved identities.

    ledgers and entities use native internal identity semantics. For a typed
    BSV scope, normalize the native All Other sentinel to the label All Other
    before evaluation. The caller verifies ledger category agreement, eligible
    scope memberships and BSV values against target evidence.
    """
    if level not in ('COA', 'Ledger', 'LE', 'Bsv'):
        raise InvalidCreateRow('Unresolved rule level')
    if level == 'COA' and (from_structure is None or from_structure < 0):
        raise InvalidCreateRow('COA scope requires a resolved from structure')
    if level != 'COA' and any(v is None or v <= 0 for v in ledgers):
        raise InvalidCreateRow('Both ledgers required for this scope')
    if level == 'LE' and (None in entities or all(v <= 0 for v in entities)):
        raise InvalidCreateRow('Both entity selectors and at least one specific entity required')
    if category is not None and to_category is not None and category != to_category:
        raise InvalidCreateRow('From and to ledger categories differ')
    if category == 'SECONDARY' and None not in ledgers and ledgers[0] != ledgers[1]:
        raise InvalidCreateRow('Secondary ledgers must match')
    if level == 'Bsv':
        if not all(bsvs) or bsvs == ('All Other', 'All Other'):
            raise InvalidCreateRow('Both BSV selectors and at least one specific BSV required')
        if (None not in entities and ledgers[0] == ledgers[1]
                and entities[0] == entities[1] and bsvs[0] == bsvs[1]):
            raise InvalidCreateRow('Both BSV endpoints resolve to the same scope')


def validate_source_mode(source: str | None, category: str | None,
                         transaction_type_id: int | None) -> None:
    """Check native resolved EO values, never write internal IDs into FSM CSV."""
    if not source or not category or transaction_type_id is None:
        raise InvalidCreateRow('Incomplete source/category or transaction type')
    journal = source != 'None' and category != 'None' and transaction_type_id == -2
    transaction = source == category == 'None' and transaction_type_id >= -1
    if not (journal or transaction):
        raise InvalidCreateRow('Incompatible journal and transaction-type selectors')
