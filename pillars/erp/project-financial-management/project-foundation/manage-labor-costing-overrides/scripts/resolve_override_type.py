"""Resolve business override meanings from PJF_EMP_RATE_OVERRIDE_TYPE, offline.

The owning Apps Common Lookups workflow acquires Standard lookup parent/codes
through the Core REST CLI. This helper reads supplied evidence only, never
imports framework Python functions, makes network calls or writes a ZIP.
Native override exports are used solely to identify/preserve an update target.
"""
import argparse
from collections.abc import Mapping
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re

TASK_CODE = 'PJF_MANAGE_LABOR_COSTING_OVERRIDES'
LOOKUP_TYPE = 'PJF_EMP_RATE_OVERRIDE_TYPE'
LOOKUP_ENDPOINT = '/fscmRestApi/resources/11.13.18.05/standardLookups/' + LOOKUP_TYPE
TYPE_COLUMNS = ('OverrideType', 'RateScheduleName', 'HourlyCostRate', 'CostRateCurrencyCode')
NATIVE_COLUMNS = (
    'PersonNumber', 'Name', 'JobCode', 'StartDateActive', 'EmailAddress',
    'EffectiveStartDate', 'EffectiveEndDate', 'EffectiveStartDate1',
    'EffectiveEndDate1', 'Name1', 'SetCode', 'Name2', 'EffectiveStartDate2',
    'EffectiveEndDate2', 'CompRuleSetName', *TYPE_COLUMNS, 'EndDateActive',
    'SetCode1', 'AttributeCategory', *(f'Attribute{i}' for i in range(1, 16)),
)
# Business choices/aliases only; native LookupCode is never defaulted here.
METHODS = {'rate': 'Rate', 'direct rate': 'Rate', 'rate schedule': 'Rate schedule'}
IDENTITY_COLUMNS = ('PersonNumber', 'Name', 'JobCode', 'SetCode', 'Name2', 'SetCode1', 'StartDateActive')


class OverrideTypeError(ValueError):
    def __init__(self, code, message):
        self.error_code = code
        super().__init__(message)


def _hold(code, message):
    raise OverrideTypeError(code, message)


def _instant(value):
    try:
        value = datetime.fromisoformat(value.replace('Z', '+00:00')) if isinstance(value, str) else value
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError()
        return value.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        _hold('type_reference_incomplete', 'Require an aware acquisition timestamp.')


def _date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        _hold('type_reference_incomplete', 'Require an ISO application/reference date.')
    try:
        return date.fromisoformat(value)
    except ValueError:
        _hold('type_reference_incomplete', 'Invalid application/reference date.')


def _bound(evidence, environment, now, not_before):
    if not isinstance(evidence, Mapping) or evidence.get('complete') is not True or evidence.get('independent') is not True:
        _hold('type_reference_incomplete', 'Require complete independently acquired reference evidence.')
    if evidence.get('environment') != environment:
        _hold('type_reference_incomplete', 'Reference evidence belongs to another selected environment.')
    for key in ('source', 'captured_at'):
        if not isinstance(evidence.get(key), str) or not evidence[key].strip():
            _hold('type_reference_incomplete', 'Require source and acquisition-time provenance.')
    boundary = _instant(not_before)
    captured = _instant(evidence['captured_at'])
    if boundary > now:
        _hold('type_reference_incomplete', 'The workflow freshness boundary cannot be future-dated.')
    if not boundary <= captured <= now:
        _hold('type_reference_stale', 'Reference acquisition predates the workflow boundary or is future-dated; reacquire through its owning workflow.')


def _lookup(evidence, environment, language, now, not_before):
    _bound(evidence, environment, now, not_before)
    if (evidence.get('lookup_type') != LOOKUP_TYPE
            or not isinstance(evidence.get('parent'), Mapping)
            or evidence['parent'].get('LookupType') != LOOKUP_TYPE
            or evidence.get('endpoint') != LOOKUP_ENDPOINT + '/child/lookupCodes'):
        _hold('type_reference_incomplete', 'Require the exact Standard lookup parent and codes resource.')
    if evidence.get('language') != language:
        _hold('type_reference_incomplete', 'Lookup meanings are not bound to the selected UI language.')
    application_day = _date(evidence.get('application_date'))
    pages = evidence.get('pages')
    if not isinstance(pages, list) or not pages:
        _hold('type_reference_incomplete', 'Require all native lookup response pages, including an empty final page.')
    rows, offset = [], 0
    for index, page in enumerate(pages):
        if not isinstance(page, Mapping) or not isinstance(page.get('items'), list):
            _hold('type_reference_incomplete', 'Lookup page requires native items.')
        if (type(page.get('count')) is not int or page['count'] != len(page['items'])
                or type(page.get('offset')) is not int or page['offset'] != offset
                or type(page.get('limit')) is not int or page['limit'] <= 0
                or page['count'] > page['limit'] or type(page.get('hasMore')) is not bool
                or page['hasMore'] != (index < len(pages) - 1)
                or (page['hasMore'] and not page['items'])):
            _hold('type_reference_incomplete', 'Lookup pagination is incomplete or inconsistent.')
        rows.extend(page['items'])
        offset += page['limit']
    codes = set()
    for row in rows:
        if not isinstance(row, Mapping):
            _hold('type_reference_incomplete', 'Lookup item must be an object.')
        for key in ('LookupCode', 'Meaning'):
            if not isinstance(row.get(key), str) or not row[key].strip():
                _hold('type_reference_incomplete', 'Lookup item requires textual code and meaning.')
        if row['LookupCode'] in codes:
            _hold('type_reference_conflict', 'Lookup contains repeated code identities; resolve acquisition or source ambiguity.')
        codes.add(row['LookupCode'])
        if row.get('EnabledFlag') not in ('Y', 'N') or any(k not in row for k in ('StartDateActive', 'EndDateActive')):
            _hold('type_reference_incomplete', 'Require explicit enabled state and reference-date fields.')
        bounds = [_date(row[k]) if row[k] not in (None, '') else None for k in ('StartDateActive', 'EndDateActive')]
        if all(bounds) and bounds[1] < bounds[0]:
            _hold('type_reference_incomplete', 'Lookup reference interval is reversed.')
    return rows, application_day


def _selected(rows, branch, application_day):
    # Match before eligibility filtering: an inactive duplicate is still ambiguous.
    matches = [(i, row) for i, row in enumerate(rows, 1)
               if row['Meaning'].strip().casefold() == branch.casefold()]
    if not matches:
        _hold('type_reference_missing', 'No lookup Meaning matches the requested supported business choice.')
    if len(matches) != 1:
        _hold('type_reference_conflict', 'Lookup Meaning is ambiguous; never select the first or fall back to configured overrides.')
    index, row = matches[0]
    start = _date(row['StartDateActive']) if row['StartDateActive'] not in (None, '') else None
    end = _date(row['EndDateActive']) if row['EndDateActive'] not in (None, '') else None
    if row['EnabledFlag'] != 'Y' or (start and application_day < start) or (end and application_day > end):
        _hold('type_reference_inactive', 'Selected lookup code is disabled or outside its inclusive application-date bounds.')
    return index, row


def _native_cells(row, columns, label):
    if not isinstance(row, Mapping) or any(k not in row or not isinstance(row[k], str) for k in columns):
        _hold('type_reference_incomplete', label + ' requires complete textual native cells, including present blanks.')


def _branch(row):
    if row['HourlyCostRate'].strip() and row['CostRateCurrencyCode'].strip() and not row['RateScheduleName'].strip():
        return 'Rate'
    if row['RateScheduleName'].strip() and not row['HourlyCostRate'].strip():
        return 'Rate schedule'
    return None


def _method(proposal):
    if 'OverrideMethod' not in proposal:
        return None
    value = proposal['OverrideMethod']
    if not isinstance(value, str) or value.strip().casefold() not in METHODS:
        _hold('override_method_unsupported', 'Require Rate/direct rate or Rate schedule; other meanings remain unsupported.')
    return METHODS[value.strip().casefold()]


def _constraint(proposal, key, value):
    if key in proposal and proposal[key] != value:
        _hold('override_type_change_unsupported', 'Supplied ' + key + ' disagrees with the resolved/preserved branch.')


def _schedule_currency_hold():
    _hold('native_schedule_currency_unsupported',
          'Explicit or preserved schedule currency is outside the inspected FSM import contract '
          '(PJF_LCO_RATE_CURR_NOT_ALLOWED). Preserve intent and hold before ZIP/import. '
          'Historical currency-bearing rows do not establish retention in the standard UI transition.')


def _currency_code(proposal, evidence, environment, language, now, not_before, update_target):
    """Pass codes unchanged; resolve an explicit name from independent native LOV pages."""
    code = proposal.get('CostRateCurrencyCode')
    name = proposal.get('CurrencyName')
    for key in ('CostRateCurrencyCode', 'CurrencyName'):
        if key in proposal and (not isinstance(proposal[key], str) or not proposal[key].strip()):
            _hold('override_input_invalid', 'Currency inputs must be nonblank text.')
    if 'CurrencyName' in proposal:
        if name != name.strip():
            _hold('override_input_invalid', 'Use the exact currency name without padding.')
        try:
            _bound(evidence, environment, now, not_before)
        except OverrideTypeError as error:
            _hold('currency_reference_invalid', str(error))
        if (evidence.get('endpoint') != '/fscmRestApi/resources/11.13.18.05/currenciesLOV'
                or evidence.get('language') != language or evidence.get('requested_name') != name):
            _hold('currency_reference_invalid', 'Currency evidence must match the declared resource, name and language.')
        pages = evidence.get('pages')
        if not isinstance(pages, list) or not pages:
            _hold('currency_reference_invalid', 'Require every currency lookup page.')
        rows, offset = [], 0
        for index, page in enumerate(pages):
            if (not isinstance(page, Mapping) or not isinstance(page.get('items'), list)
                    or type(page.get('count')) is not int or page['count'] != len(page['items'])
                    or type(page.get('offset')) is not int or page['offset'] != offset
                    or type(page.get('limit')) is not int or page['limit'] <= 0
                    or page['count'] > page['limit'] or type(page.get('hasMore')) is not bool
                    or page['hasMore'] != (index < len(pages) - 1)
                    or (page['hasMore'] and not page['items'])):
                _hold('currency_reference_invalid', 'Currency lookup pagination is incomplete or inconsistent.')
            rows.extend(page['items'])
            offset += page['limit']
        codes = set()
        for row in rows:
            if (not isinstance(row, Mapping) or any(not isinstance(row.get(k), str)
                    or not row[k].strip() for k in ('CurrencyCode', 'Name'))):
                _hold('currency_reference_invalid', 'Currency lookup needs native code and name fields.')
            if row['CurrencyCode'] in codes:
                _hold('currency_reference_invalid', 'Currency lookup repeats a code identity.')
            codes.add(row['CurrencyCode'])
        matches = [row['CurrencyCode'] for row in rows if row['Name'] == name]
        if len(matches) != 1:
            _hold('currency_name_unresolved', 'Require one exact currency name and one distinct code; do not guess.')
        if code is not None and code != matches[0]:
            _hold('currency_input_conflict', 'Supplied currency name and code disagree.')
        code = matches[0]
    if update_target is not None:
        saved = update_target['CostRateCurrencyCode']
        if code is not None and code != saved:
            _hold('override_type_change_unsupported', 'An update cannot change the saved currency.')
        code = saved
    if not isinstance(code, str) or not code.strip():
        _hold('override_input_invalid', 'Rate create requires a currency code or an exact currency name.')
    return code


def resolve_override_type(proposal, lookup_evidence, *, environment, language,
                          update_target=None, current_state_evidence=None, currency_evidence=None,
                          now=None, not_before):
    """Resolve only type/shape; the owning workflow performs all other task checks."""
    if not isinstance(proposal, Mapping):
        _hold('override_input_invalid', 'Proposal must be an object.')
    if (not isinstance(environment, str) or not environment.strip()
            or not isinstance(language, str) or not language.strip()):
        _hold('type_reference_incomplete', 'Require selected environment and UI language.')
    clock = _instant(now if now is not None else datetime.now(timezone.utc))
    rows, application_day = _lookup(lookup_evidence, environment, language, clock, not_before)
    operation = proposal.get('Operation', 'create')
    if operation not in ('create', 'update'):
        _hold('override_operation_unsupported', 'Only create or explicit update has a type contract.')
    method = _method(proposal)
    preserved = None
    if operation == 'update':
        _native_cells(update_target, NATIVE_COLUMNS, 'Exact update target')
        _bound(current_state_evidence, environment, clock, not_before)
        history = current_state_evidence.get('rows')
        if current_state_evidence.get('task_code') != TASK_CODE or not isinstance(history, list):
            _hold('type_reference_incomplete', 'Require the exact task current-state export for update preservation.')
        for row in history:
            _native_cells(row, NATIVE_COLUMNS, 'Current-state row')
        matches = [r for r in history if all(r[k] == update_target[k] for k in IDENTITY_COLUMNS)]
        if len(matches) != 1 or any(matches[0][k] != update_target[k] for k in NATIVE_COLUMNS):
            _hold('update_target_unresolved', 'Require one exact identity and its full unchanged snapshot.')
        branch = _branch(update_target)
        if branch is None:
            _hold('override_type_unsupported', 'Update target has no supported conditional shape.')
        if method is not None and method != branch:
            _hold('override_type_change_unsupported', 'An update cannot change method.')
        preserved = {k: update_target[k] for k in NATIVE_COLUMNS}
    else:
        if update_target is not None:
            _hold('override_input_invalid', 'Create cannot borrow an update target.')
        branch = method or 'Rate'
    index, selected = _selected(rows, branch, application_day)
    code = selected['LookupCode']
    if branch == 'Rate schedule' and 'CurrencyName' in proposal:
        _schedule_currency_hold()
    if operation == 'update':
        if update_target['OverrideType'] != code:
            _hold('type_reference_conflict', 'Saved target code disagrees with the authoritative lookup; do not rewrite identity or type.')
        for key in ('OverrideType', 'CostRateCurrencyCode', 'RateScheduleName'):
            _constraint(proposal, key, update_target[key])
        if branch == 'Rate schedule' and update_target['CostRateCurrencyCode'].strip():
            _schedule_currency_hold()
        if 'HourlyCostRate' in proposal:
            if branch != 'Rate':
                _hold('override_type_change_unsupported', 'A schedule update cannot supply a direct rate.')
            if not isinstance(proposal['HourlyCostRate'], str) or not proposal['HourlyCostRate'].strip():
                _hold('override_clear_unsupported', 'Requested rate cannot be blank/null.')
    else:
        _constraint(proposal, 'OverrideType', code)
        if branch == 'Rate':
            for key in ('HourlyCostRate',):
                if not isinstance(proposal.get(key), str) or not proposal[key].strip():
                    _hold('override_input_invalid', 'Rate create requires nonblank textual ' + key + '.')
            if 'RateScheduleName' in proposal and proposal['RateScheduleName'] != '':
                _hold('override_input_invalid', 'Rate create cannot supply a schedule or explicit null.')
        else:
            if not isinstance(proposal.get('RateScheduleName'), str) or not proposal['RateScheduleName'].strip():
                _hold('override_input_invalid', 'Rate schedule requires its exact schedule name.')
            if 'HourlyCostRate' in proposal:
                _hold('override_input_invalid', 'Schedule create requires hourly-rate omission.')
            if 'CostRateCurrencyCode' in proposal:
                if not isinstance(proposal['CostRateCurrencyCode'], str) or not proposal['CostRateCurrencyCode'].strip():
                    _hold('override_input_invalid', 'Schedule create requires currency omission; blank/null is not omission.')
                _schedule_currency_hold()
    result = {'branch': branch, 'native_override_type': code, 'operation': operation,
              'default_applied': operation == 'create' and method is None,
              'method_source': 'preserved_target' if operation == 'update' else 'create_default' if method is None else 'supplied',
              'lookup_type': LOOKUP_TYPE, 'lookup_meaning': selected['Meaning'],
              'reference_row_numbers': [index], 'reference_source': lookup_evidence['source'],
              'reference_environment': environment, 'reference_language': language,
              'application_date': lookup_evidence['application_date'],
              'validation_scope': 'Lookup type/meaning/code and conditional shape; native business eligibility and readback remain with Fusion.'}
    if branch == 'Rate':
        result['CostRateCurrencyCode'] = _currency_code(proposal, currency_evidence, environment,
            language, clock, not_before, update_target if operation == 'update' else None)
        result['currency_source'] = ('currencies_lov' if 'CurrencyName' in proposal
                                     else 'preserved_target' if operation == 'update' else 'supplied_code')
        result['currency_validation'] = 'deferred_to_fusion'
    if preserved is not None:
        result['preserved_target'] = preserved
        result['current_state_source'] = current_state_evidence['source']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON: proposal, lookup_evidence, environment, language, not_before; optional currency_evidence for CurrencyName and update_target/current_state_evidence.')
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding='utf-8'))
        if not isinstance(payload, dict):
            _hold('override_input_invalid', 'Input must be an object.')
        result = resolve_override_type(**payload)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, json.dumps({'status': 'held', 'error_code': getattr(error, 'error_code', 'override_input_invalid'),
                                  'message': str(error)}) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
