#!/usr/bin/env python3
"""Compare attributed direct UI observations with a native formula candidate.

Offline only: no HTTP, browser control, export, upload or import operations.
The observer, rather than this comparison, supplies the evidence of a live read.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_formula_export import parse_archive, HEADER, DETAIL, KEYS, TASK
from path_containment import read_bytes, require_single_workspace, write_bytes_no_replace


def origin(value: str) -> str:
    parsed = urlsplit(value)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username
            or parsed.password or parsed.path not in ('', '/')
            or parsed.query or parsed.fragment):
        raise ValueError('A credential-free HTTPS origin is required')
    return value.rstrip('/')


def flag(value: str) -> bool:
    if value not in ('Y', 'N'):
        raise ValueError('Expected flag must be an explicit Y or N')
    return value == 'Y'


def calendar_date(value):
    if value in (None, ''):
        return None
    return date.fromisoformat(str(value).replace('/', '-')).isoformat()


def compare(headers: list[dict], details: list[dict], observed: dict,
            expected_origin: str, verification_scope: str = 'business_setup',
            include_options: bool = False) -> dict:
    if verification_scope not in ('business_setup', 'selected_stored_values'):
        raise ValueError('Unknown verification scope')
    if observed.get('method') != 'assisted_ui':
        raise ValueError('This adapter requires attributed assisted_ui observations')
    if origin(observed.get('origin', '')) != origin(expected_origin):
        raise ValueError('Observed origin differs from the selected target')
    if not observed.get('performer') or not observed.get('ui_route'):
        raise ValueError('Observation performer and UI route are required')
    records = observed.get('records')
    if not isinstance(records, list) or not all(isinstance(x, dict) for x in records):
        raise ValueError('Observations require a records array')
    if not headers or len({x['FormulaCode'] for x in headers}) != len(headers):
        raise ValueError('Expected formula codes must be nonempty and unique')
    key = lambda row, prefix='': tuple(row[prefix + k] for k in KEYS)
    parent_keys = {key(x) for x in headers}
    if any(key(x, 'ZX_TAX_FORMULA.') not in parent_keys for x in details):
        raise ValueError('Expected candidate has an orphan compounding row')
    results = []
    for expected in headers:
        if expected.get('RegimeTypeFlag') != 'I':
            raise ValueError('This direct comparison covers ordinary formulas only')
        if expected.get('ContentOwnerPartyTypeCode') != 'GCO':
            raise ValueError('Non-GCO direct owner mapping needs a confirmed contract')
        code = expected['FormulaCode']
        selected = [x for x in records if x.get('formula_code') == code]
        checks = []

        def assertion(field, want, actual_row, actual_key=None, kind='text'):
            actual_key = actual_key or field
            if actual_key not in actual_row:
                checks.append({'field': field, 'status': 'unverified',
                               'expected': want, 'reason': 'Field was not observed'})
                return
            actual = actual_row[actual_key]
            try:
                normalized = calendar_date(actual) if kind == 'date' else actual
            except (TypeError, ValueError):
                normalized = actual
                valid_type = False
            else:
                valid_type = (type(actual) is bool if kind == 'flag' else
                              actual is None or isinstance(actual, str))
            checks.append({'field': field,
                           'status': 'verified' if valid_type and normalized == want else 'mismatch',
                           'expected': want, 'observed': actual})

        if len(selected) != 1:
            results.append({'formula_code': code, 'status': 'unverified',
                            'reason': 'Exact observed code is missing or ambiguous',
                            'observed_matches': len(selected), 'assertions': []})
            continue
        actual = selected[0]
        try:
            timestamp = datetime.fromisoformat(actual['observed_at'].replace('Z', '+00:00'))
            if timestamp.tzinfo is None:
                raise ValueError('Missing timezone')
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError('Each observation needs an attributed timezone-aware time') from exc
        if not actual.get('evidence_lines'):
            raise ValueError('Each observation needs field evidence')
        assertions = {
            'formula_name': expected['FormulaName'],
            'formula_type': expected['FormulaTypeCode'],
            'configuration_owner': 'Global configuration owner',
            'tax_regime': expected['TaxRegimeCode'] or None,
            'tax': expected['Tax'] or None,
        }
        if expected['FormulaTypeCode'] == 'TAXABLE_BASIS':
            assertions['basis_type'] = expected['TaxableBasisTypeCode']
        for field, want in assertions.items():
            assertion(field, want, actual)
        assertion('enabled', flag(expected['EnabledFlag']), actual, kind='flag')
        assertion('effective_from', calendar_date(expected['EffectiveFrom']), actual, kind='date')
        assertion('effective_to', calendar_date(expected['EffectiveTo']), actual, kind='date')
        expected_children = [x for x in details if key(x, 'ZX_TAX_FORMULA.') == key(expected)]
        children = actual.get('compounding')
        if actual.get('compounding_complete') is not True or not isinstance(children, list):
            checks.append({'field': 'compounding', 'status': 'unverified',
                           'reason': 'Complete compounding region was not observed'})
        else:
            checks.append({'field': 'compounding.row_count',
                           'status': 'verified' if len(children) == len(expected_children) else 'mismatch',
                           'expected': len(expected_children), 'observed': len(children)})
            if not all(isinstance(x, dict) for x in children):
                raise ValueError('Observed compounding rows must be objects')
            for index, child in enumerate(expected_children):
                matches = [x for x in children if
                           x.get('tax_regime') == child['CompoundingTaxRegimeCode']
                           and x.get('tax') == child['CompoundingTax']]
                if len(matches) != 1:
                    checks.append({'field': f'compounding[{index}].reference',
                                   'status': 'mismatch', 'expected_matches': 1,
                                   'observed_matches': len(matches)})
                    continue
                row = matches[0]
                # Ordinary Prior Tax uses the referenced prior tax amount as
                # its basis; ADD is not an independent UI business control.
                # This narrow applicability rule never asserts a stored value.
                prior_tax_business_control = (
                    verification_scope == 'business_setup'
                    and expected['FormulaTypeCode'] == actual.get('formula_type') == 'TAXABLE_BASIS'
                    and expected.get('TaxableBasisTypeCode') == actual.get('basis_type') == 'PRIOR_TAX'
                    and len(expected_children) == 1
                    and child['CompoundingTypeCode'] == 'ADD'
                    and 'operation' not in row
                    and actual.get('compounding_operation_control_exposed') is False
                    and bool(actual.get('compounding_operation_control_evidence'))
                )
                for field, want, kind in (
                    ('tax_regime', child['CompoundingTaxRegimeCode'], 'text'),
                    ('tax', child['CompoundingTax'], 'text'),
                    ('operation', child['CompoundingTypeCode'], 'text'),
                    ('enforce', flag(child['EnforceCompoundingFlag']), 'flag'),
                ):
                    if field == 'operation' and prior_tax_business_control:
                        checks.append({
                            'field': f'compounding[{index}].operation',
                            'status': 'not_applicable',
                            'candidate_value': want,
                            'stored_value_status': 'not_observed',
                            'reason': 'No independent Compounding Rule business control for the evidenced ordinary single-tax PRIOR_TAX basis. Raw storage is outside business_setup verification.',
                            'applicability_ref': 'references/direct-verification.md#compounding-rule-applicability',
                            'control_evidence': actual['compounding_operation_control_evidence'],
                        })
                        continue
                    assertion(f'compounding[{index}].{field}', want, row, field, kind)
        if include_options:
            # Compare only explicit native values. Blank optional cells do not
            # become false/zero, and missing visible controls do not prove N.
            options = actual.get('options', {})
            if not isinstance(options, dict):
                raise ValueError('Observed options must be an object')
            modifier = expected.get('BaseRateModifier')
            if modifier not in (None, ''):
                supplied = actual.get('base_rate_modifier')
                try:
                    want = Decimal(str(modifier))
                    got = Decimal(str(supplied))
                    valid = (not isinstance(supplied, bool) and want.is_finite()
                             and got.is_finite() and want == got)
                except (InvalidOperation, ValueError):
                    valid = False
                checks.append({'field': 'BaseRateModifier', 'expected': modifier,
                               'observed': supplied,
                               'status': ('unverified' if 'base_rate_modifier' not in actual
                                          else 'verified' if valid else 'mismatch')})
            for field in ('CashDiscountApplFlag', 'VolumeDiscountApplFlag',
                          'TradingDiscountApplFlag', 'TransportChargeApplFlag',
                          'TransferChargeApplFlag', 'InsuranceChargeApplFlag',
                          'OtherChargeApplFlag', 'PackingChargeApplFlag',
                          'ApplyUnitPrcThrshldFlag', 'ApplyTxbsValAddFlag'):
                if expected.get(field) not in (None, ''):
                    assertion(field, flag(expected[field]), options, field, 'flag')
        counts = Counter(x['status'] for x in checks)
        status = ('mismatch' if counts['mismatch'] else
                  'partially_verified' if counts['unverified'] else 'verified')
        results.append({'formula_code': code, 'status': status,
                        'observed_at': actual['observed_at'], 'assertions': checks})
    counts = Counter(x['status'] for x in results)
    return {
        'status': 'verified' if counts['verified'] == len(headers) else 'incomplete',
        'verification_scope': verification_scope,
        'include_options': include_options,
        'method': 'assisted_ui', 'origin': origin(expected_origin),
        'performer': observed['performer'], 'ui_route': observed['ui_route'],
        'formula_count': len(headers), 'verified_count': counts['verified'],
        'partial_count': counts['partially_verified'],
        'mismatch_count': counts['mismatch'], 'formulas': results,
        'evidence_limit': 'Attributed live UI observations; this offline comparison does not authenticate their truth.',
        'not_in_scope': ['unobserved internal IDs/provenance', 'uninspected translations',
                         'transaction calculation behavior'] + ([] if include_options else ['uninspected options']) + (
                             ['unobserved raw CompoundingTypeCode where the business control is not applicable']
                             if verification_scope == 'business_setup' else []),
        'fusion_calls': 0, 'exports_created': 0,
        'compared_at': datetime.now(timezone.utc).isoformat(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--expected', required=True, type=Path)
    ap.add_argument('--observations', required=True, type=Path)
    ap.add_argument('--expected-origin', required=True)
    ap.add_argument('--request-id')
    ap.add_argument('--verification-scope', choices=('business_setup', 'selected_stored_values'),
                    default='business_setup',
                    help='Applicable business controls (default), or strict readback of every selected comparison field, including raw operation codes')
    ap.add_argument('--include-options', action='store_true',
                    help='Also require saved modifier and every explicitly populated mapped option; missing controls remain unverified')
    ap.add_argument('--output-report', type=Path)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    try:
        require_single_workspace([args.expected, args.observations, args.output_report], TASK)
        content = read_bytes(args.expected, TASK, label='Expected formula candidate')
        _, rows, _ = parse_archive(content)
        observations = json.loads(read_bytes(args.observations, TASK, label='Direct observations'))
        report = compare(rows[HEADER], rows[DETAIL], observations, args.expected_origin,
                         args.verification_scope, args.include_options)
        report['expected_sha256'] = hashlib.sha256(content).hexdigest()
        if args.request_id:
            if not args.request_id.isdigit() or int(args.request_id) < 1:
                raise ValueError('Request ID must be a positive integer')
            report['request_id'] = args.request_id
        if args.output_report and not args.dry_run:
            write_bytes_no_replace(args.output_report, (json.dumps(report, indent=2) + '\n').encode(),
                                   TASK, label='Direct formula verification')
        print(json.dumps({k: report[k] for k in ('status', 'formula_count', 'verified_count',
                                               'partial_count', 'mismatch_count', 'exports_created')}, indent=2))
        return 0 if report['status'] == 'verified' else 2
    except (OSError, ValueError, KeyError) as exc:
        print(f'Direct verification blocked: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
