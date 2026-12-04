#!/usr/bin/env python3
"""Offline EBS Payables Options assessment and FSM design handoff; never imports."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

MAX_XML_BYTES = 10 * 1024 * 1024
TIMING_FIELDS = ('WhenToAccountPmt', 'ReconAccountingFlag', 'WhenToAccountGainLoss')
TIMING_CHOICES = {'PAYMENT ONLY', 'CLEARING ONLY', 'BOTH'}
COMMON_NOTICE = (
    'To finish your Payables setup, review and complete these settings for each '
    'business unit through Manage Common Options for Payables and Procurement: '
    'freight account; exchange gain and loss accounts; prepayment tax difference '
    'account; invoice match option; default currency conversion rate type; whether '
    'to hold unmatched invoices; automatic offset method; bill-to location; and '
    'whether a currency conversion rate is required when entering foreign-currency '
    'transactions. This Invoice and Payment Options migration step does not '
    'configure these settings.'
)
TAX_NOTICE = (
    'Set Tolerance Percentage and Tolerance Range Amount, as applicable, through '
    'Manage Configuration Owner Tax Options for the appropriate configuration '
    'owner, Payables event class and effective dates. This migration step does '
    'not configure these settings; overall setup remains partially complete '
    'until the applicable remaining setup is completed and verified.'
)


class MigrationError(ValueError):
    pass


def _load_adapter():
    path = Path(__file__).with_name('fsm_task_adapter.py')
    spec = importlib.util.spec_from_file_location('ebs_invoice_fsm_adapter', path)
    if spec is None or spec.loader is None:
        raise MigrationError('Invoice Options adapter is unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_registry():
    doc = json.loads(Path(__file__).with_name('ebs_options_mapping.json').read_text())
    if doc.get('schemaVersion') != 'fscr-ebs-payables-options-mapping-v1':
        raise MigrationError('Unsupported EBS mapping registry')
    return doc['fields']


def parse_source(data):
    if not isinstance(data, bytes) or not data or len(data) > MAX_XML_BYTES:
        raise MigrationError('Source XML must contain 1 through 10485760 bytes')
    upper = data.upper()
    if b'\x00' in data or b'<!DOCTYPE' in upper or b'<!ENTITY' in upper:
        raise MigrationError('DTD, entities and NUL-containing encodings are unsupported')
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise MigrationError('Source XML is malformed') from exc
    if root.tag != 'PayablesOptionAM':
        raise MigrationError('Expected PayablesOptionAM XML root')
    wrappers = list(root)
    if len(wrappers) != 1 or wrappers[0].tag != 'SystemParametersVO':
        raise MigrationError('Expected one SystemParametersVO wrapper')
    rows = []
    for node in wrappers[0]:
        if node.tag != 'SystemParametersVO' or any(list(child) for child in node):
            raise MigrationError('Expected flat SystemParametersVO records')
        names = [child.tag for child in node]
        if len(set(names)) != len(names):
            raise MigrationError('Duplicate XML fields require correction')
        rows.append({child.tag: child.text or '' for child in node})
    if not rows or len(rows) > 10000:
        raise MigrationError('Source must contain 1 through 10000 records')
    return rows


def mapped_values(source, registry):
    """Map supplied writable values; blanks are omissions, never implicit clears."""
    return {
        rule['target']: value for field, value in source.items()
        if (rule := registry.get(field, {})).get('disposition') in
        {'direct', 'reference', 'carry_forward_unused'} and value.strip()
    }


def _nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def assess(data, context, baseline_rows=None, adapter=None, entity=None):
    """Return traceable proposed designs; existing adapters own final validation.

    Context contains user-approved crosswalks, never target validation receipts.
    No partial-batch design is emitted if any source record is blocked.
    """
    if not isinstance(context, dict):
        raise MigrationError('Context must be an object')
    for key in ('organizationMappings', 'blankOrganizationDecisions', 'referenceMappings',
                'accountMappings', 'paymentTimingDecisions'):
        if key in context and not isinstance(context[key], dict):
            raise MigrationError(f'{key} must be an object')
    if any(not isinstance(v, dict) for v in context.get('referenceMappings', {}).values()):
        raise MigrationError('Reference crosswalks must be objects')
    source_rows, registry = parse_source(data), load_registry()
    adapter = adapter or _load_adapter()
    if entity is None:
        contract = adapter._load_contract(Path(__file__).resolve().parents[1] / 'e2e-adapter.json')
        entity = contract['package']['entities'][0]
    if baseline_rows is not None and (not isinstance(baseline_rows, list) or
            any(not isinstance(row, dict) for row in baseline_rows)):
        raise MigrationError('Baseline rows must be an array of objects')
    records, operations = [], []
    for index, source in enumerate(source_rows, 1):
        rid = f'EBS-{index:04d}'
        errors, changes = [], []
        def error(code, message):
            errors.append({'code': code, 'message': message})
        unknown = sorted(set(source) - set(registry))
        if unknown:
            error('UNKNOWN_SOURCE_FIELDS', 'Unclassified source fields: ' + ', '.join(unknown))
        dispositions = {key: {**registry.get(key, {'disposition': 'unknown'}), 'sourceValue': value}
                        for key, value in source.items()}
        ou = source.get('OrgName', '')
        if ou.strip():
            org = context.get('organizationMappings', {}).get(ou)
        else:
            org = context.get('blankOrganizationDecisions', {}).get(rid)
            if not isinstance(org, dict) or not _nonblank(org.get('decisionId')):
                error('BU_DECISION_REQUIRED', 'The source operating unit is blank. Which target business unit should this record use?')
        if not isinstance(org, dict):
            org = {}
        bu, ledger = org.get('BuName'), org.get('SOBName')
        if not _nonblank(bu):
            error('BU_MAPPING_REQUIRED', 'Choose the target business unit for this source operating unit.')
            bu = None
        if not _nonblank(ledger):
            error('LEDGER_MAPPING_REQUIRED', 'Provide the primary ledger for this target business unit.')
        matches = [r for r in (baseline_rows or []) if r.get('BuName') == bu] if _nonblank(bu) else []
        if len(matches) > 1:
            error('AMBIGUOUS_BASELINE', 'More than one current setup record matches this business unit. Review the matches before continuing.')
        before = matches[0] if len(matches) == 1 else {}
        if before.get('SOBName') and before['SOBName'] != ledger:
            error('LEDGER_MISMATCH', 'The selected ledger differs from the current primary ledger for this business unit. Select the correct business unit and ledger.')
        values = mapped_values(source, registry)
        if _nonblank(ledger):
            values['SOBName'] = ledger
        for target, crosswalk in context.get('referenceMappings', {}).items():
            if target in values:
                mapped = crosswalk.get(values[target], values[target])
                if not _nonblank(mapped):
                    error('REFERENCE_MAPPING_INVALID', f'{target}: mapped name must be nonblank.')
                else:
                    values[target] = mapped
        if _nonblank(org.get('EnterpriseId')):
            if before.get('EnterpriseId') and before['EnterpriseId'] != org['EnterpriseId']:
                error('ENTERPRISE_MISMATCH', 'The selected enterprise differs from the current enterprise for this business unit.')
            else:
                values['EnterpriseId'] = org['EnterpriseId']
        # The target ledger owns base currency. Never reassign it from EBS.
        currency = before.get('BaseCurrencyCode') or org.get('BaseCurrencyCode')
        if currency:
            if values.get('BaseCurrencyCode') != currency:
                changes.append({'field': 'BaseCurrencyCode', 'sourceValue': source.get('BaseCurrencyCode', ''),
                                'targetValue': currency, 'reason': 'target ledger context'})
            values['BaseCurrencyCode'] = currency
        else:
            values.pop('BaseCurrencyCode', None)
        account = source.get('InterestCodeCombinationConcat', '')
        if account.strip():
            segments = context.get('accountMappings', {}).get(account)
            if not isinstance(segments, list) or not 1 <= len(segments) <= 30 or any(
                    not isinstance(v, str) or '\n' in v or '\r' in v for v in segments) or not any(segments):
                error('ACCOUNT_MAPPING_REQUIRED', 'Provide the target Interest Expense Account with its segments in the correct order, preserving leading zeros and empty positions.')
            else:
                values['InterestSegments'] = '\n'.join(segments + [''] * (30-len(segments))) + '\n'
        timing = {key: source.get(key, '') for key in TIMING_FIELDS}
        if any(value.strip() for value in timing.values()):
            decision = context.get('paymentTimingDecisions', {}).get(rid, {})
            if (not isinstance(decision, dict) or decision.get('sourceValues') != timing or
                    decision.get('targetBuName') != bu or decision.get('targetLedgerName') != ledger or
                    decision.get('value') not in TIMING_CHOICES or not _nonblank(decision.get('decisionId'))):
                conflict = timing['WhenToAccountPmt'] == 'CLEARING ONLY' and timing['ReconAccountingFlag'] == 'N'
                error('PAYMENT_TIMING_DECISION_REQUIRED',
                      ('Conflicting EBS payment-accounting settings. ' if conflict else '') +
                      'Review the three EBS payment-accounting settings and choose whether to account at payment issue, payment clearing, or both.')
            else:
                values['WhenToAccountPmt'] = decision['value']
        action = 'update' if before else 'create'
        allowed = set(entity['updateFields' if before else 'createFields'])
        for field in values:
            if field not in allowed:
                error('UNSUPPORTED_TARGET_FIELD', f'{field} is not supported for the requested operation.')
        for field, value in values.items():
            try:
                adapter._validate_field_value(entity, field, value, rid)
            except adapter.AdapterError as exc:
                error('TARGET_FIELD_VALIDATION', str(exc))
        try:
            adapter._validate_invoice_ui_values(entity, values, rid)
        except adapter.AdapterError as exc:
            error('TARGET_FIELD_VALIDATION', str(exc))
        # Excluded fields never enter values or reference-resolution requests.
        handoffs = {kind: {field: {'value': source[field], 'target': registry[field].get('target')}
                           for field in source if registry.get(field, {}).get('disposition') == kind}
                    for kind in ('common_options', 'tax_options', 'expenses_policy')}
        record = {'id': rid, 'sourceOrgName': ou, 'sourceLedgerName': source.get('SetOfBooksName', ''),
                  'targetBuName': bu, 'status': 'BLOCKED' if errors else 'ASSESSED',
                  'errors': errors, 'fieldDispositions': dispositions, 'handoffs': handoffs,
                  'transformations': changes, 'proposedValues': values}
        records.append(record)
        if not errors and baseline_rows is not None:
            operations.append({'id': rid, 'action': action, 'entity': entity['name'],
                               'targetKey': {'BuName': bu}, 'values': values,
                               'preserveOtherValues': True, 'preserveUnspecifiedRows': True})
    collisions = Counter(r['targetBuName'] for r in records if _nonblank(r['targetBuName']))
    for record in records:
        if collisions[record['targetBuName']] > 1:
            record['errors'].append({'code': 'TARGET_BU_COLLISION',
                'message': 'Multiple source records map to this business unit. Which record should be used, or should the records use different business units?'})
            record['status'] = 'BLOCKED'
    blocked = any(r['errors'] for r in records)
    fields = sorted({key for row in source_rows for key in row})
    return {'schemaVersion': 'fscr-ebs-payables-options-assessment-v1',
            'sourceSha256': hashlib.sha256(data).hexdigest(), 'sourceSystem': 'EBS',
            'sourceRecordCount': len(records), 'sourceFieldCount': len(fields),
            'fieldCounts': dict(Counter(registry.get(f, {}).get('disposition', 'unknown') for f in fields)),
            'status': 'BLOCKED' if blocked else ('PENDING_BASELINE' if baseline_rows is None else 'READY_FOR_TARGET_VALIDATION'),
            'records': records,
            'handoffDesign': None if blocked or baseline_rows is None else {'operations': operations},
            'taskCode': 'AP_MANAGE_INVOICE_OPTIONS', 'packageOwner': 'Manage Invoice Options',
            'notices': {'commonOptions': COMMON_NOTICE, 'taxOptions': TAX_NOTICE,
                        'expenses': 'Review Methods of Applying Advances through the Expenses cash-advance policy; this step does not configure it.'},
            'remainingValidation': 'Use the existing fresh-export BU/ledger, reference, account, shared Invoice/Payment field, normalize/build/validate and immutable Data Loader approval workflow. This assessment is not an import-ready package or proof of saved state.'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--context', required=True, type=Path)
    p.add_argument('--baseline', type=Path)
    p.add_argument('--output', type=Path)
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args(argv)
    try:
        if args.source.stat().st_size > MAX_XML_BYTES:
            raise MigrationError('Source XML exceeds size limit')
        adapter = _load_adapter()
        contract = adapter._load_contract(Path(__file__).resolve().parents[1] / 'e2e-adapter.json')
        entity = contract['package']['entities'][0]
        baseline = None if args.baseline is None else adapter._read_package(args.baseline, contract).rows[entity['name']]
        result = assess(args.source.read_bytes(), json.loads(args.context.read_text()), baseline, adapter, entity)
        text = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
        if args.dry_run:
            print(text, end='')
        elif args.output:
            inputs = [args.source, args.context] + ([args.baseline] if args.baseline else [])
            if args.output.resolve() in {path.resolve() for path in inputs}:
                raise MigrationError('Output must be distinct from inputs')
            with args.output.open('x', encoding='utf-8') as stream:
                stream.write(text)
            print(json.dumps({'status': result['status'], 'output': str(args.output)}))
        else:
            raise MigrationError('Use --dry-run or a new --output path')
        return 2 if result['status'] in {'BLOCKED', 'PENDING_BASELINE'} else 0
    except (OSError, ValueError) as exc:
        print(json.dumps({'status': 'BLOCKED', 'failureClass': 'input_validation', 'message': str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
