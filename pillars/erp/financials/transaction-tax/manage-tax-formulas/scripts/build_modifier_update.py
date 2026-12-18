#!/usr/bin/env python3
"""Prepare one explicit Line Amount modifier update offline; never submit it.

The caller supplies a complete current same-target baseline and verifies its
receipt/freshness. This builder preserves every other selected value. Import
acceptance and saved readback remain tests, not claims made by preparation.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import sys
from xml.etree.ElementTree import ParseError
from zipfile import ZipFile, ZIP_DEFLATED, BadZipFile

from review_formula_export import (TASK_ROOT, TASK, TASK_CODE, HEADER, DETAIL,
                                  TRANSLATION, KEYS, parse_archive, review)
from path_containment import read_bytes, require_single_workspace, ensure_output_absent, write_bytes_no_replace


def build(template: bytes, baseline: bytes, intent: dict, contract: dict, lookups: dict):
    required = {'task_code', 'baseline_sha256', 'selection', 'field', 'before', 'after', 'scope'}
    if (not isinstance(intent, dict) or set(intent) != required or intent['task_code'] != TASK_CODE
            or intent['baseline_sha256'] != hashlib.sha256(baseline).hexdigest()
            or intent['scope'] != 'local_candidate_only' or intent['field'] != 'BaseRateModifier'):
        raise ValueError('Update intent must bind the exact baseline, task, modifier and local scope')
    selection = intent['selection']
    if not isinstance(selection, dict) or set(selection) != set(KEYS):
        raise ValueError('Select the exact complete six-column header identity')
    after = intent['after']
    if not isinstance(after, str) or not after.strip():
        raise ValueError('An explicit nonblank numeric modifier is required; clearing is unsupported')
    try:
        number = Decimal(after)
    except InvalidOperation as exc:
        raise ValueError('Modifier must be a finite number') from exc
    if not number.is_finite():
        raise ValueError('Modifier must be a finite number')
    # Validate the complete source/template shape before selecting any rows.
    review(template, baseline, contract, lookups)
    headers, rows, metadata = parse_archive(baseline)
    if metadata.findtext('.//ProcessStatus') != 'COMPLETED':
        raise ValueError('A completed current baseline is required')
    matched = [row for row in rows[HEADER] if all(row[key] == selection[key] for key in KEYS)]
    if len(matched) != 1:
        raise ValueError('Update identity is absent or ambiguous')
    original = matched[0]
    if (original['RegimeTypeFlag'] != 'I' or original['FormulaTypeCode'] != 'TAXABLE_BASIS'
            or original['TaxableBasisTypeCode'] != 'LINE_AMOUNT'
            or original['ContentOwnerPartyTypeCode'] != 'GCO'
            or original['RecordTypeCode'] != 'USER_DEFINED'):
        raise ValueError('This mapping covers custom ordinary GCO Line Amount modifier updates only')
    if original['BaseRateModifier'] != intent['before']:
        raise ValueError('Current baseline modifier differs from the expected before value')
    if original['BaseRateModifier'] == after:
        raise ValueError('The proposed modifier is unchanged; this would not test an update')
    updated = dict(original, BaseRateModifier=after)
    selected = {HEADER: [updated]}
    for member in (DETAIL, TRANSLATION):
        selected[member] = [row for row in rows[member]
                            if all(row['ZX_TAX_FORMULA.' + key] == selection[key] for key in KEYS)]
    output = io.BytesIO()
    with ZipFile(io.BytesIO(baseline)) as source, ZipFile(output, 'w', ZIP_DEFLATED) as target:
        for member in source.infolist():
            content = source.read(member)
            if member.filename.endswith('.csv'):
                stream = io.StringIO(newline='')
                writer = csv.DictWriter(stream, fieldnames=headers[member.filename], lineterminator='\r\n')
                writer.writeheader()
                writer.writerows(selected.get(member.filename, []))
                content = stream.getvalue().encode('utf-8')
            target.writestr(member.filename, content)
    candidate = output.getvalue()
    reviewed = review(template, candidate, contract, lookups)
    if reviewed['findings'] or reviewed['withholding_deferred_rows'] or reviewed['related_data_present']:
        raise ValueError('Selected update has unresolved validation findings')
    _, actual, _ = parse_archive(candidate)
    changed = [key for key in original if original[key] != actual[HEADER][0][key]]
    if changed != ['BaseRateModifier']:
        raise ValueError('Update changed an unrequested header field')
    if any(actual[member] != selected[member] for member in (DETAIL, TRANSLATION)):
        raise ValueError('Update changed a selected child value')
    return candidate, {
        'status': 'local_update_candidate_prepared', 'task_code': TASK_CODE,
        'baseline_sha256': intent['baseline_sha256'],
        'candidate_sha256': hashlib.sha256(candidate).hexdigest(),
        'field': 'BaseRateModifier', 'before': intent['before'], 'after': after,
        'changed_header_fields': changed, 'child_value_changes': 0,
        'candidate_rows': {member: len(value) for member, value in actual.items()},
        'baseline_modified': False, 'fusion_writes': 0,
        'readiness': 'Offline preparation only. Confirm current baseline and dependency/access evidence, then obtain the separate Data Loader preview approval; verify native acceptance and saved result.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('template', 'baseline', 'intent', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--output-report', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        require_single_workspace([args.template, args.baseline, args.intent, args.output, args.output_report], TASK)
        for path in (args.output, args.output_report):
            if path:
                ensure_output_absent(path, TASK, label='Modifier update output')
        candidate, result = build(
            read_bytes(args.template, TASK, label='Current formula template'),
            read_bytes(args.baseline, TASK, label='Current formula baseline'),
            json.loads(read_bytes(args.intent, TASK, label='Modifier update intent')),
            json.loads((TASK_ROOT / 'references/template-contract.json').read_text()),
            json.loads((TASK_ROOT / 'references/lookup-codes.json').read_text()))
        if not args.dry_run:
            write_bytes_no_replace(args.output, candidate, TASK, label='Modifier update candidate')
            if args.output_report:
                write_bytes_no_replace(args.output_report, (json.dumps(result, indent=2) + '\n').encode(), TASK,
                                       label='Modifier update report')
        print(json.dumps({'status': 'dry_run_passed' if args.dry_run else result['status'],
                          'changed_header_fields': result['changed_header_fields'],
                          'child_value_changes': 0, 'fusion_writes': 0}))
        return 0
    except (ValueError, OSError, KeyError, ParseError, BadZipFile) as exc:
        print(f'Modifier update blocked: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
