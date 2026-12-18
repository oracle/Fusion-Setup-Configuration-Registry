"""Source-backed audit-selection rules layered onto the generated FSM runtime."""
from decimal import Decimal, InvalidOperation
from dependent_fields import dependencies
import argparse
import fsm_task_adapter as core
import json
from lookup_values import contracts as lov_contracts
from pathlib import Path

CRITERIA = ('RandomAuditFlag', 'TotalAmountFlag', 'ReceiptsRequiredFlag',
            'ImageReceiptMissingFlag', 'PolicyViolationsFlag',
            'EmployeeOnAuditListFlag', 'AgedExpenseFlag', 'EmploymentStatusFlag')


def validate(contract, blueprint, baseline=None):
    """Validate resulting state; preserve unknown fields without asserting their domain."""
    entity = next(e for e in contract['package']['entities'] if e['name']=='EXM_AUDIT_RULE')
    rows = baseline.rows.get(entity['name'], []) if baseline else []
    for op in blueprint['operations']:
        if op['entity'] != entity['name']:
            raise core.AdapterError('Only the audit-selection root is an implementor target.')
        matches = [r for r in rows if r.get('Name') == op['targetKey']['Name']]
        if op['action'] == 'update' and len(matches) != 1:
            raise core.AdapterError('Update requires exactly one complete retained baseline row.')
        retained = matches[0] if op['action']=='update' else {}
        if retained and retained.get('AuditTypeCode') != 'SELECTION_RULE':
            raise core.AdapterError('Existing root is outside SELECTION_RULE scope.')
        result = {**retained, **op.get('values', {})}
        subtype = result.get('AuditTypeCode', entity.get('createDefaults', {}).get('AuditTypeCode', {}).get('value'))
        if subtype != 'SELECTION_RULE':
            raise core.AdapterError('Selection-rule subtype must remain SELECTION_RULE.')
        # Blank supplied values cannot erase retained fields through this task.
        if any(v is None or v == '' for v in op.get('values', {}).values()):
            raise core.AdapterError('Explicit clearing is not qualified; omit unchanged fields.')
        for rule in dependencies():
            if result.get(rule['flag'])!='Y' and any(k in op.get('values',{}) for k in rule['fields']):
                raise core.AdapterError('Dependent fields are inactive unless '+rule['flag']+' is Yes; omit them to preserve saved values.')
        # Later/anomaly and UI-only criteria cannot be counted as verified common criteria.
        if not any(result.get(field) == 'Y' for field in CRITERIA):
            raise core.AdapterError('At least one reviewed audit criterion must be enabled; other criteria need qualification.')
        for flag, field in [('RandomAuditFlag','RandomAuditPercentage'),
                            ('TotalAmountFlag','TotalAmountLimit'), ('AgedExpenseFlag','AgedExpenseDays')]:
            value = result.get(field, '')
            if result.get(flag)=='Y' and value in ('', None):
                raise core.AdapterError(field+' is required when '+flag+' is enabled.')
            if value not in ('', None):
                try:
                    number = Decimal(str(value))
                    if not number.is_finite() or number <= 0:
                        raise InvalidOperation
                except InvalidOperation:
                    raise core.AdapterError(field+' must be a finite number greater than zero.')
        days=result.get('AgedExpenseDays')
        if days not in ('',None) and (result.get('AgedExpenseFlag')=='Y' or 'AgedExpenseDays' in op.get('values',{})):
            number=Decimal(str(days))
            if number!=number.to_integral_value():
                raise core.AdapterError('AgedExpenseDays must be a positive whole number of days, matching the UI integer converter.')
        if result.get('TotalAmountFlag')=='Y' and not result.get('TotalAmountCurrencyCode'):
            raise core.AdapterError('Currency is required for the amount criterion.')
        if result.get('EmploymentStatusFlag')=='Y' and not result.get('EmploymentStatusCode'):
            raise core.AdapterError('Employment status code is required for the employment criterion.')
        if result.get('EmploymentStatusCode') and result['EmploymentStatusCode'] not in {r['code'] for r in lov_contracts()['employment_status']['choices']}:
            raise core.AdapterError('EmploymentStatusCode must be a reviewed stored code; resolve readable labels through the workbook parser.')
    # Complete reference/assignment/UI qualification is intentionally a separate blocked gate.


def install(core):
    original = core._validate_blueprint
    def checked(contract, blueprint, baseline=None):
        original(contract, blueprint, baseline)
        validate(contract, blueprint, baseline)
    core._validate_blueprint = checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', type=Path, default=Path(__file__).resolve().parents[1]/'e2e-adapter.json')
    parser.add_argument('--blueprint', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, required=True)
    args = parser.parse_args()
    try:
        contract = core._load_contract(args.contract)
        blueprint = core._read_json(args.blueprint)
        baseline = core._read_package(args.baseline, contract)
        core._validate_blueprint(contract, blueprint, baseline)
        validate(contract, blueprint, baseline)
    except (core.AdapterError, OSError) as exc:
        print(json.dumps({'status':'invalid','message':str(exc)}))
        return 2
    print(json.dumps({'status':'valid','liveQualification':'blocked; see qualification gaps'}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
