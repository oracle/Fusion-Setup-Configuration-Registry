#!/usr/bin/env python3
"""Review an existing formula export offline; never rewrite codes or call Fusion."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile, BadZipFile

TASK_ROOT = Path(__file__).resolve().parents[1]
TAX_ROOT = TASK_ROOT.parent
sys.path.insert(0, str(TAX_ROOT))
from path_containment import read_bytes, require_single_workspace, validate_setup_archive, write_bytes_no_replace

TASK = 'manage-tax-formulas'
TASK_CODE = 'ORA_ZX_MANAGE_TAX_FORMULAS'
HEADER = 'ZX_TAX_FORMULA.csv'
DETAIL = 'ORA_ZX_TAX_FORMULA_DET.csv'
TRANSLATION = 'ZX_TAX_FORMULA_TRANSLATION.csv'
PRIMARY = (HEADER, DETAIL, TRANSLATION)
KEYS = ('EffectiveFrom', 'FormulaCode', 'TaxRegimeCode', 'EnabledFlag',
        'ContentOwnerPartyTypeCode', 'ContentOwnerPartyNumber')
SPECIAL_ADJUSTMENT_FLAGS = (
    'CashDiscountApplFlag', 'VolumeDiscountApplFlag', 'TradingDiscountApplFlag',
    'TransportChargeApplFlag', 'TransferChargeApplFlag',
    'InsuranceChargeApplFlag', 'OtherChargeApplFlag')


def invalid_special_adjustment_flags(row: dict) -> list[str]:
    """Return required native flags lacking explicit Y/N; never default a row.

    Native import rejected blank flags for an ordinary special-adjustment
    taxable-basis create. Do not extend that evidence to other basis/W scopes.
    Updates in this scope must preserve their selected baseline values.
    """
    if (row.get('RegimeTypeFlag') == 'I'
            and row.get('FormulaTypeCode') == 'TAXABLE_BASIS'
            and row.get('TaxableBasisTypeCode') == 'LINE_AMOUNT_WITH_ADJUSTMENT'):
        return [field for field in SPECIAL_ADJUSTMENT_FLAGS
                if row.get(field) not in ('Y', 'N')]
    return []


def parse_archive(content: bytes) -> tuple[dict, dict, ET.Element]:
    validate_setup_archive(content)
    with ZipFile(io.BytesIO(content)) as z:
        names = z.namelist()
        if any('/' in name for name in names):
            raise ValueError('Only flat native task members are supported')
        if 'ASM_SETUP_CSV_METADATA.xml' not in names:
            raise ValueError('Missing native setup metadata')
        root = ET.fromstring(z.read('ASM_SETUP_CSV_METADATA.xml').decode('utf-8-sig'))
        if root.findtext('.//ObjectShortName') != TASK_CODE:
            raise ValueError('Native metadata does not identify Manage Tax Formulas')
        headers, records = {}, {}
        for name in names:
            if not name.endswith('.csv'):
                continue
            rows = list(csv.reader(io.StringIO(z.read(name).decode('utf-8-sig'), newline='')))
            if not rows or not rows[0] or len(set(rows[0])) != len(rows[0]):
                raise ValueError('Empty or duplicate CSV header')
            if any(len(row) != len(rows[0]) for row in rows[1:]):
                raise ValueError('Unequal CSV row width')
            headers[name] = rows[0]
            records[name] = [dict(zip(rows[0], row)) for row in rows[1:]]
        return headers, records, root


def review(template: bytes, source: bytes, contract: dict, lookups: dict) -> dict:
    th, tr, tm = parse_archive(template)
    sh, sr, sm = parse_archive(source)
    expected = {x['file']: x['column_count'] for x in contract['objects'] + contract['related_templates']}
    if set(th) != set(expected) or any(len(th[n]) != c for n, c in expected.items()):
        raise ValueError('Current template inventory differs from the reviewed contract')
    if any(tr.values()):
        raise ValueError('Template contains populated business rows')
    if th != sh:
        raise ValueError('Source member inventory or CSV headers differ from current template')
    for obj in contract['objects']:
        if th[obj['file']] != [x['name'] for x in obj['columns']]:
            raise ValueError('Primary headers differ from the reviewed contract')
    # A metadata-complete data export is required; a template alone is not a baseline.
    if sm.findtext('.//ProcessStatus') != 'COMPLETED':
        raise ValueError('Source export has not completed')
    def metadata_types(root):
        return {x.findtext('BusinessObjectShortName'): dict(zip(
            x.findtext('XmlAttributeList', '').split(','),
            x.findtext('XmlAttributeTypeList', '').split(',')))
            for x in root.iter('MigrationProcessBusinessObjectCSVMetadataVORow')}
    ttypes, stypes = metadata_types(tm), metadata_types(sm)
    if ttypes != stypes:
        raise ValueError('Template and data XML field types differ')
    for obj in contract['objects']:
        for col in obj['columns']:
            parent = col['name'].startswith('ZX_TAX_FORMULA.')
            owner = HEADER[:-4] if parent else obj['file'][:-4]
            field = col['name'].removeprefix('ZX_TAX_FORMULA.')
            if ttypes.get(owner, {}).get(field) != col['xml_type']:
                raise ValueError('Primary XML field type differs from the reviewed contract')
    codes = {k: {x['LookupCode'] for x in v if x.get('EnabledFlag') == 'Y'}
             for k, v in lookups['lookups'].items()}
    findings, blocked, deferred = [], set(), set()
    heads = sr[HEADER]
    index = {}
    def finding(file, row, field, code, disposition, parent=None):
        findings.append({'member': file, 'csv_record_number': row, 'field': field,
                         'code': code, 'disposition': disposition})
        if disposition == 'blocked' and parent is not None:
            blocked.add(parent)
    for n, row in enumerate(heads, 2):
        key = tuple(row[k] for k in KEYS)
        if key in index:
            raise ValueError('Ambiguous six-column parent identity')
        index[key] = n
        kind = row['FormulaTypeCode']
        regime = row['RegimeTypeFlag']
        if regime == 'W':
            deferred.add(n)
            continue
        if regime != 'I':
            finding(HEADER, n, 'RegimeTypeFlag', regime, 'blocked', n)
        for field, lookup in [('FormulaTypeCode', 'ZX_FORMULA_TYPES'), ('RecordTypeCode', 'ZX_RECORD_TYPE')]:
            if row[field] not in codes[lookup]:
                finding(HEADER, n, field, row[field], 'blocked', n)
        if kind == 'TAXABLE_BASIS' and row['TaxableBasisTypeCode'] not in codes['ZX_TAXABLE_BASIS_TYPES']:
            finding(HEADER, n, 'TaxableBasisTypeCode', row['TaxableBasisTypeCode'], 'blocked', n)
    for member in (DETAIL, TRANSLATION):
        for n, row in enumerate(sr[member], 2):
            key = tuple(row['ZX_TAX_FORMULA.' + k] for k in KEYS)
            if key not in index:
                raise ValueError('Orphan formula child')
            parent = index[key]
            if member != DETAIL:
                continue
            for field, lookup in [('CompoundingTypeCode', 'ZX_COMPOUNDING_TYPES'), ('RecordTypeCode', 'ZX_RECORD_TYPE')]:
                if row[field] not in codes[lookup]:
                    finding(member, n, field, row[field], 'deferred_withholding' if parent in deferred else 'blocked', parent)
    # Live native import revalidates calculation formulas even for a header-only
    # provenance update; an exported legacy row without details is not exempt.
    code_blocked = set(blocked)
    for n, row in enumerate(heads, 2):
        for field in invalid_special_adjustment_flags(row):
            finding(HEADER, n, field, 'MANDATORY_IMPORT_FLAG_Y_N', 'blocked', n)
    detail_parents = {tuple(row['ZX_TAX_FORMULA.' + k] for k in KEYS) for row in sr[DETAIL]}
    for n, row in enumerate(heads, 2):
        if (n not in deferred and row['FormulaTypeCode'] == 'TAX_CALCULATION'
                and tuple(row[k] for k in KEYS) not in detail_parents):
            finding(HEADER, n, 'TaxFormulaDetail', 'ZX_FORMULA_COMPND_DET', 'blocked', n)
        if (n not in deferred and tuple(row[k] for k in KEYS) in detail_parents
                and not row['TaxRegimeCode']):
            finding(HEADER, n, 'TaxRegimeCode', 'ZX_FORMULA_TAX_REGIME_REQUIRED', 'blocked', n)
    ordinary = set(range(2, len(heads) + 2)) - deferred
    return {'status': 'review_complete', 'task_code': TASK_CODE,
            'source_sha256': hashlib.sha256(source).hexdigest(),
            'template_sha256': hashlib.sha256(template).hexdigest(),
            'row_counts': {n: len(v) for n, v in sr.items()},
            'ordinary_formula_rows': len(ordinary),
            'ordinary_code_clean_rows': len(ordinary - code_blocked),
            'ordinary_locally_eligible_rows': len(ordinary - blocked),
            'ordinary_blocked_rows': sorted(blocked),
            'withholding_deferred_rows': sorted(deferred),
            'withholding_categories': dict(Counter(heads[n - 2]['FormulaTypeCode'] for n in deferred)),
            'findings': findings,
            'related_data_present': [n for n, v in sr.items() if n not in PRIMARY and v],
            'rewritten_values': 0, 'fusion_calls': 0,
            'readiness': 'Source classification only; not importer certification or an import approval',
            'lookup_caveat': 'Snapshot evidence; refresh active dates, target and lookup membership through the declared workflow before import.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', required=True, type=Path)
    parser.add_argument('--data', required=True, type=Path)
    parser.add_argument('--output-report', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Review in memory; never persist a report')
    args = parser.parse_args()
    try:
        require_single_workspace([args.template, args.data, args.output_report], TASK)
        report = review(read_bytes(args.template, TASK, label='Formula template'),
                        read_bytes(args.data, TASK, label='Formula data export'),
                        json.loads((TASK_ROOT / 'references/template-contract.json').read_text()),
                        json.loads((TASK_ROOT / 'references/lookup-codes.json').read_text()))
        if args.output_report and not args.dry_run:
            write_bytes_no_replace(args.output_report, (json.dumps(report, indent=2) + '\n').encode(), TASK, label='Formula review')
        print(json.dumps({k: report[k] for k in ('status', 'ordinary_formula_rows', 'ordinary_code_clean_rows', 'ordinary_locally_eligible_rows', 'ordinary_blocked_rows', 'withholding_categories', 'rewritten_values', 'fusion_calls')}, indent=2))
        return 0
    except (ValueError, OSError, KeyError, ET.ParseError, BadZipFile) as exc:
        print(f'Formula export review blocked: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
