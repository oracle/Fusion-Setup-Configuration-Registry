"""Offline business checks for additional satisfaction event rule candidates."""
from decimal import Decimal, InvalidOperation
from copy import deepcopy
import re

ROOT = 'ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE'
QUERY = ROOT + '_QUERY'
BASES = {'ORA_CONTRACT_DATE', 'ORA_FIRST_FULFILLMENT_DATE', 'ORA_FULLY_SATISFIED_DATE'}
ATTRIBUTES = ROOT + '_CONTEXT_ATTRIBUTE'
CONTEXT = ROOT + '_CONTEXT'
GROUP = ROOT + '_QUERY_GROUP'
QUERY_PREFIX = 'VRM_POL_ASE_RULES_'
SOURCE_ID = re.compile(r'-[1-9][0-9]{0,17}\Z')
PERSISTED_ID = re.compile(r'[1-9][0-9]{0,17}\Z')
ATTRIBUTE_NAME = re.compile(r'[A-Z][A-Z0-9_]{0,119}\Z')
LITERAL = re.compile(r'[A-Za-z0-9_-]{1,80}\Z')
DSL = re.compile(r'SELECT \*  FROM DUAL  WHERE \(  \( ([A-Z][A-Z0-9_]{0,119})_CXT#ATTRIBUTE# EQUALS ([A-Za-z0-9_-]{1,80}) Y  \)   \)\Z')


def compile_condition(attribute, literal, rows):
    """Compile one source-backed non-valueset STRING equality, never SQL input.

    SRC-ASE-QB-CRITERIA, SRC-ASE-QB-UTIL and SRC-ASE-QB-ROW describe this
    QueryBuilder intermediate representation. Whitespace is intentional.
    """
    if not isinstance(attribute, str) or not ATTRIBUTE_NAME.fullmatch(attribute):
        raise ValueError('Restricted condition compiler requires an exact attribute name.')
    if not isinstance(literal, str) or not LITERAL.fullmatch(literal) or '--' in literal:
        raise ValueError('Restricted condition compiler requires a bounded plain string literal.')
    matches = [r for r in (rows or {}).get(ATTRIBUTES, [])
               if r.get('AttributeName') == attribute
               and str(r.get(CONTEXT + '.ApplicationId')) == '10455'
               and r.get(CONTEXT + '.ContextName') == 'VRM_POL_ASE_RULE']
    if len(matches) != 1:
        raise ValueError('evidence_unresolved: restricted condition compiler requires unique current context attribute membership.')
    if matches[0].get('DataTypeCode') != 'STRING' or matches[0].get('ValueSetCode') != '':
        raise ValueError('Restricted condition compiler supports only STRING attributes without a value set.')
    criterion = ' ( ' + attribute + '_CXT#ATTRIBUTE#' + ' EQUALS ' + literal + ' Y ' + ' ) '
    where = '( ' + criterion + ' ' + ' )'
    return 'SELECT *' + ' ' + ' FROM DUAL ' + ' WHERE ' + where


def validate_condition(statement, rows):
    """Parse then recompile exact approved DSL; arbitrary statements fail closed."""
    match = DSL.fullmatch(statement) if isinstance(statement, str) else None
    if match is None or compile_condition(match[1], match[2], rows) != statement:
        raise ValueError('Restricted condition compiler rejects noncanonical or unsupported statements.')
    return {'attribute': match[1], 'literal': match[2], 'operator': 'EQUALS', 'caseFlag': 'Y'}


def _query_name(op):
    return op.get('targetKey', {}).get('QueryName')


def _source_id(value):
    text = str(value)
    if isinstance(value, bool) or not SOURCE_ID.fullmatch(text):
        raise ValueError('Create ContingencyId requires a canonical unique negative source ID with at most18 digits.')
    return text


def _query_scope(op):
    target = op.get('targetKey', {})
    expected = {CONTEXT + '.ApplicationId': '10455', CONTEXT + '.ContextName': 'VRM_POL_ASE_RULE', GROUP + '.QueryGroupName': 'VRM_POL_ASE_QG'}
    if any(str(target.get(k)) != v for k, v in expected.items()):
        raise ValueError('Query must retain the exact task context and query-group parent identity.')


def number(value, field):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise ValueError(field + ' requires a finite number.')
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(field + ' requires a finite number.') from None
    if not result.is_finite():
        raise ValueError(field + ' requires a finite number.')
    return result


def validate_operations(blueprint, rows=None):
    """Apply task checks after generic field/evidence gates; never write data."""
    operations = blueprint.get('operations')
    if not isinstance(operations, list):
        return  # The protocol validator owns malformed request structure.
    rows = rows or {}
    roots = {r.get('ContingencyName'): dict(r) for r in rows.get(ROOT, [])}
    root_ops = [op for op in operations if isinstance(op, dict) and op.get('entity') == ROOT]
    query_ops = [op for op in operations if isinstance(op, dict) and op.get('entity') == QUERY]
    source_ids = {str(r.get('ContingencyId')) for r in roots.values()}
    created = {}
    created_names = set()
    for op in root_ops:
        if op.get('action') != 'create':
            continue
        values, target = op.get('values', {}), op.get('targetKey', {})
        if not isinstance(values, dict) or not isinstance(target, dict):
            continue
        required = {'ContingencyId', 'AdditionalSeTypeCode', 'Priority', 'EnabledFlag', 'SetId'}
        if any(values.get(f) in ('', None) for f in required) or not target.get('ContingencyName'):
            raise ValueError('evidence_unresolved: create requires explicit identity, event, Priority, EnabledFlag, SetId and paired condition query.')
        sid = _source_id(values['ContingencyId'])
        if sid in source_ids or target['ContingencyName'] in roots or target['ContingencyName'] in created_names:
            raise ValueError('Create source ID and rule name must be unique against baseline and batch.')
        if 'InUseFlag' in values:
            raise ValueError('Create must not supply system-managed InUseFlag.')
        if str(values['SetId']) != '0' or values['EnabledFlag'] not in {'Y', 'N'}:
            raise ValueError('Create requires explicit COMMON SetId0 and EnabledFlag Y or N.')
        if values['AdditionalSeTypeCode'] not in {'ORA_CUSTOMER_ACCEPTANCE', 'ORA_PAYMENT', 'ORA_PROOF_OF_DELIVERY'}:
            raise ValueError('Create event must use a source-backed task package code.')
        paired = [q for q in query_ops if q.get('action') == 'create' and _query_name(q) == QUERY_PREFIX + sid]
        if len(paired) != 1:
            raise ValueError('Create requires exactly one paired query create with the source ContingencyId in QueryName.')
        q = paired[0]; _query_scope(q)
        qv = q.get('values', {})
        if any(qv.get(f) in ('', None) for f in ('QueryUserName', 'SelectStatement', 'SequenceNum', 'EnabledFlag')):
            raise ValueError('Paired query create requires explicit label, compiled condition, sequence and enabled flag.')
        validate_condition(qv['SelectStatement'], rows)
        created[sid] = op
        created_names.add(target['ContingencyName'])
        source_ids.add(sid)
    touched_priorities = set()
    for op in operations:
        if not isinstance(op, dict):
            continue
        values = op.get('values')
        target = op.get('targetKey')
        if not isinstance(values, dict) or not isinstance(target, dict):
            continue
        if op.get('entity') == QUERY:
            query_name = _query_name(op)
            if 'SelectStatement' in values:
                validate_condition(values['SelectStatement'], rows)
            if op.get('action') == 'create':
                if not any(query_name == QUERY_PREFIX + sid for sid in created):
                    raise ValueError('Orphan query create has no paired new rule.')
            elif op.get('action') == 'update':
                matches = [rule for rule in roots.values() if query_name == QUERY_PREFIX + str(rule.get('ContingencyId'))]
                if len(matches) != 1:
                    raise ValueError('evidence_unresolved: query update requires one known owning root rule.')
                rule = matches[0]
                # Native bean view-only checks protect exactly Y. A present
                # blank exported value is nullable non-in-use state, not an
                # inferred/defaulted N. Missing or unexpected values still stop.
                if 'InUseFlag' not in rule or rule['InUseFlag'] not in ('N', ''):
                    raise ValueError('In-use or unknown-usage rule conditions are protected; preserve the task-owned query.')
                paired = [r for r in root_ops if r.get('action') == 'update' and r.get('targetKey', {}).get('ContingencyName') == rule.get('ContingencyName')]
                if len(paired) != 1:
                    raise ValueError('Query update requires a paired root update envelope for the task import hook.')
                _query_scope(op)
        if op.get('entity') != ROOT:
            continue
        name = target.get('ContingencyName')
        if not isinstance(name, (str, int, float, bool, type(None))):
            continue  # Exact scalar/key shape is owned by the protocol validator.
        before = roots.get(name, {})
        effective = {**before, **values, **target}
        if 'Priority' in values:
            priority = number(values['Priority'], 'Priority')
            if priority != priority.to_integral_value() or not 1 <= priority <= 999999:
                raise ValueError('Priority must be an integer from1 through999999 (VRM_ADDL_SE_RULE_PRIORITY_ERR).')
            touched_priorities.add(name)
        days = effective.get('ExpirationDays')
        basis_requires_days = effective.get('AseFulfillmentDateTypeCode') in BASES
        if basis_requires_days and days in ('', None):
            raise ValueError('AseFulfillmentDateTypeCode is a conditionally blocked field: ExpirationDays is required for the selected basis (VRM_DAYS_AFTER_BASIS_DATE_NULL).')
        check_positive_days = 'ExpirationDays' in values or (
            'AseFulfillmentDateTypeCode' in values and basis_requires_days
        )
        if check_positive_days and days not in ('', None) and number(days, 'ExpirationDays') <= 0:
            raise ValueError('ExpirationDays must be greater than zero (VRM_DAYS_AFTER_BASIS_DATE_ERR).')
        protected = {'ContingencyId', 'InUseFlag', 'ContingencyName', 'SetId'}
        if op.get('action') == 'update' and protected & values.keys():
            raise ValueError('Rule identity, set and usage state cannot be changed by an update.')
        if before.get('InUseFlag') == 'Y':
            editable = {'Description', 'EnabledFlag', 'Priority'}
            if any(values[field] != before.get(field) for field in values.keys() - editable):
                raise ValueError('In-use rule changes are restricted to Description, EnabledFlag and Priority.')
        roots[name] = effective
    for name in touched_priorities:
        priority = number(roots[name]['Priority'], 'Priority')
        for other, row in roots.items():
            if other != name and row.get('Priority') not in ('', None):
                try:
                    duplicate = number(row['Priority'], 'Priority') == priority
                except ValueError:
                    duplicate = False  # Preserve unrelated legacy rows; do not repair them.
                if duplicate:
                    raise ValueError('Priority conflicts with another rule (VRM_SETUP_ADDL_SE_RULE_PRIORIT).')


def reconciliation_view(blueprint, baseline_rows, candidate_rows, persisted_rows):
    """Return aliased copy plus raw ID receipts for proven same-task creates.

    Only a newly created root's ContingencyId and its paired query QueryName
    are aliased. All other persisted values remain for generic preservation
    and requirement checks. No input is mutated or raw difference discarded.
    """
    result = deepcopy(persisted_rows)
    receipts = []
    baseline_ids = {str(r.get('ContingencyId')) for r in baseline_rows.get(ROOT, [])}
    seen_new_ids = set()
    for op in blueprint.get('operations', []):
        if op.get('entity') != ROOT or op.get('action') != 'create':
            continue
        name = op.get('targetKey', {}).get('ContingencyName')
        sid = _source_id(op.get('values', {}).get('ContingencyId'))
        candidate_roots = [r for r in candidate_rows.get(ROOT, []) if r.get('ContingencyName') == name]
        source_name = QUERY_PREFIX + sid
        candidate_queries = [r for r in candidate_rows.get(QUERY, []) if r.get('QueryName') == source_name]
        if len(candidate_roots) != 1 or str(candidate_roots[0].get('ContingencyId')) != sid or len(candidate_queries) != 1:
            raise ValueError('Create reconciliation candidate source ID and paired QueryName must match the blueprint exactly.')
        _query_scope({'targetKey': candidate_queries[0]})
        if any(r.get('ContingencyName') == name for r in baseline_rows.get(ROOT, [])) or sid in baseline_ids:
            raise ValueError('Create reconciliation baseline already contains the source identity.')
        matches = [r for r in result.get(ROOT, []) if r.get('ContingencyName') == name]
        if len(matches) != 1:
            raise ValueError('Create reconciliation requires one unique persisted rule matched by name.')
        persisted_id = str(matches[0].get('ContingencyId'))
        if not PERSISTED_ID.fullmatch(persisted_id) or persisted_id in baseline_ids or persisted_id in seen_new_ids:
            raise ValueError('Persisted create ID must be positive, new and unique against baseline and batch.')
        if sum(str(r.get('ContingencyId')) == persisted_id for r in result.get(ROOT, [])) != 1:
            raise ValueError('Persisted create ID collides with another root.')
        new_name = QUERY_PREFIX + persisted_id
        paired = [q for q in blueprint.get('operations', []) if q.get('entity') == QUERY and q.get('action') == 'create' and _query_name(q) == source_name]
        if len(paired) != 1 or any(q.get('QueryName') == source_name for q in result.get(QUERY, [])):
            raise ValueError('Create reconciliation requires one paired source query and no persisted source query name.')
        queries = [q for q in result.get(QUERY, []) if q.get('QueryName') == new_name]
        if len(queries) != 1:
            raise ValueError('Create reconciliation requires one query named with the new persisted rule ID.')
        _query_scope({'targetKey': queries[0]})
        matches[0]['ContingencyId'] = sid
        queries[0]['QueryName'] = source_name
        seen_new_ids.add(persisted_id)
        receipts.append({'kind': 'source-backed-create-identity-remap', 'ContingencyName': name, 'sourceContingencyId': sid, 'persistedContingencyId': persisted_id, 'sourceQueryName': source_name, 'persistedQueryName': new_name, 'sourceIds': ['SRC-FSM-MIGRATOR-HELPER', 'SRC-ASE-AMIMPL'], 'aliasedFields': [ROOT + '.ContingencyId', QUERY + '.QueryName']})
    return result, receipts


def main():
    import argparse, json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blueprint', type=Path, required=True)
    parser.add_argument('--baseline-rows', type=Path)
    args = parser.parse_args()
    try:
        validate_operations(json.loads(args.blueprint.read_text()), json.loads(args.baseline_rows.read_text()) if args.baseline_rows else None)
    except ValueError as error:
        print(json.dumps({'status': 'FAIL', 'message': str(error)}))
        return 1
    print(json.dumps({'status': 'PASS', 'boundary': 'Offline task checks only; no Fusion calls.'}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
