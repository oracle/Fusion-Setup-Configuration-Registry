"""Offline Application Tax Options semantics. No network or database access.

Evidence: SRC-ATO-EO-JAVA (sequence, precision/MAU, classification),
SRC-ATO-HIER-LOV (UI exclusions and duplicate filtering).
This does not claim complete seeded-code membership or reference existence.
"""
from decimal import Decimal, InvalidOperation
import argparse
import json
from pathlib import Path

HIERARCHY_FIELDS = tuple(f'DefOptionHier{i}Code' for i in range(1, 8))
APPLICATION_LOOKUPS = {'200': 'ZX_AP_DEFAULT_HIERARCHY', '10016': 'ZX_AP_DEFAULT_HIERARCHY',
                       '222': 'ZX_AR_DEFAULT_HIERARCHY', '201': 'ZX_PO_DEFAULT_HIERARCHY',
                       '10035': 'ZX_PA_DEFAULT_HIERARCHY'}

def hierarchy_lookup(application_id):
    """Application ID must come from verified resolution, not a guessed CSV code."""
    key = str(application_id)
    if key not in APPLICATION_LOOKUPS:
        raise ValueError('Application is outside the reviewed UI hierarchy mapping')
    return APPLICATION_LOOKUPS[key]

def validate_effective_row(row, changed_fields):
    """Validate the effective create row; caller supplies its explicit/defaulted fields."""
    touched = set(changed_fields)
    order = [str(row.get(f, '') or '') for f in HIERARCHY_FIELDS]
    if touched.intersection(HIERARCHY_FIELDS):
        populated = [i for i, v in enumerate(order) if v]
        if populated and any(not v for v in order[:max(populated) + 1]):
            raise ValueError('ZX_DEF_ORDER_SKIP: fill each preceding defaulting order')
        nonblank = [v for v in order if v]
        if len(nonblank) != len(set(nonblank)):
            raise ValueError('Repeated defaulting source is excluded by the UI LOV design')
        if set(nonblank) & {'REVENUE_ACCOUNT', 'NATURAL_ACCOUNT'}:
            raise ValueError('Defaulting source is excluded by LookUpHier2VVO')
    if touched.intersection((*HIERARCHY_FIELDS, 'TaxClassificationCode')):
        relevant = set(order[:6]) & {'FINANCIAL_OPTIONS', 'SYSTEM_OPTIONS'}
        classification = str(row.get('TaxClassificationCode', '') or '')
        if relevant and not classification:
            raise ValueError('ZX_REQUIRED_VALUE: classification required by defaulting hierarchy')
        # Known short names only. Expenses resolution must not be guessed.
        application = str(row.get('ApplicationShortName', ''))
        if classification and application in {'AP', 'PO', 'AR', 'PJB'}:
            applicable = 'FINANCIAL_OPTIONS' if application in {'AP', 'PO'} else 'SYSTEM_OPTIONS'
            if applicable not in order[:6]:
                raise ValueError('Requested TaxClassificationCode would be cleared by validateEntity; resolve intent before packaging')
    if touched.intersection({'TaxPrecision', 'TaxMinimumAccountableUnit'}):
        raw_precision = row.get('TaxPrecision', '')
        raw_mau = row.get('TaxMinimumAccountableUnit', '')
        if raw_precision not in ('', None):
            if isinstance(raw_precision, bool):
                raise ValueError('TaxPrecision must be an integer')
            p = str(raw_precision)
            if not p.lstrip('-').isdigit() or abs(int(p)) > 9:
                raise ValueError('TaxPrecision must satisfy the EO one-digit integer precision')
            precision = int(p)
            if raw_mau not in ('', None):
                try:
                    mau = Decimal(str(raw_mau))
                except InvalidOperation as exc:
                    raise ValueError('TaxMinimumAccountableUnit must be a decimal') from exc
                if not mau.is_finite():
                    raise ValueError('TaxMinimumAccountableUnit must be finite')
                minimum = Decimal(10) ** -precision
                # Java BigDecimal.toString keeps decimal scale and uses uppercase E.
                representation = str(mau)
                if mau < minimum or (mau < 1 and len(representation) > precision + 2):
                    raise ValueError('ZX_MIN_ACCOUNT_UNIT_INVALID: MAU conflicts with precision')
    return {'status': 'PASS', 'scope': 'reviewed deterministic semantics; not target reference validation'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('row', type=Path, help='JSON effective create row after applying explicit values and defaults')
    parser.add_argument('--field', action='append', default=[], help='Explicit/defaulted create field; repeat as needed')
    args = parser.parse_args()
    row = json.loads(args.row.read_text())
    try:
        print(json.dumps(validate_effective_row(row, args.field or set(row))))
        return 0
    except ValueError as exc:
        print(json.dumps({'status': 'FAIL', 'error': str(exc)}))
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
