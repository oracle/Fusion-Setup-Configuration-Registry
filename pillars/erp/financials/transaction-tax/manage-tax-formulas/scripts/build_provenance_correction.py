#!/usr/bin/env python3
"""Prepare an explicitly approved local provenance correction; never submit it."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from review_formula_export import (TASK_ROOT, TASK, TASK_CODE, HEADER, DETAIL,
                                  TRANSLATION, KEYS, PRIMARY, parse_archive, review)
from path_containment import read_bytes, require_single_workspace, ensure_output_absent, write_bytes_no_replace


def build(template: bytes, source: bytes, approval: dict, contract: dict, lookups: dict) -> tuple[bytes, dict]:
    source_review = review(template, source, contract, lookups)
    expected = {'task_code':TASK_CODE, 'source_sha256':hashlib.sha256(source).hexdigest(),
                'scope':'local_candidate_only', 'field':'RecordTypeCode',
                'old_value':'USER_DEFIEND', 'new_value':'USER_DEFINED'}
    if any(approval.get(k) != v for k,v in expected.items()):
        raise ValueError('Local correction consent does not match the exact source, task, field and scope')
    numbers = approval.get('approved_csv_records')
    if (not isinstance(numbers,list) or not numbers or any(type(n) is not int for n in numbers)
            or len(numbers) != len(set(numbers))):
        raise ValueError('Consent must select unique CSV record numbers')
    eligible = {x['csv_record_number'] for x in source_review['findings']
                if x['member']==HEADER and x['field']=='RecordTypeCode'
                and x['code']=='USER_DEFIEND' and x['disposition']=='blocked'}
    if not set(numbers).issubset(eligible):
        raise ValueError('Consent includes records outside the reviewed ordinary provenance anomaly')
    th, _, _ = parse_archive(template)
    sh, rows, _ = parse_archive(source)
    selected = [dict(row) for n,row in enumerate(rows[HEADER],2) if n in numbers]
    selected_keys = {tuple(row[k] for k in KEYS) for row in selected}
    for row in selected:
        row['RecordTypeCode']='USER_DEFINED'
    output_rows = {HEADER:selected}
    for member in (DETAIL,TRANSLATION):
        output_rows[member]=[dict(row) for row in rows[member]
                             if tuple(row['ZX_TAX_FORMULA.'+k] for k in KEYS) in selected_keys]
    # Native inventory and metadata are preserved; unrelated rows are excluded
    # from this explicitly formula-only candidate, never deleted from Fusion.
    output=io.BytesIO()
    with ZipFile(io.BytesIO(source)) as original, ZipFile(output,'w',compression=ZIP_DEFLATED) as z:
        for item in original.infolist():
            if item.filename.endswith('.csv'):
                data=io.StringIO(newline='')
                writer=csv.DictWriter(data,fieldnames=sh[item.filename],lineterminator='\r\n')
                writer.writeheader()
                writer.writerows(output_rows.get(item.filename,[]))
                content=data.getvalue().encode('utf-8')
            else:
                content=original.read(item)
            z.writestr(item.filename,content)
    candidate=output.getvalue()
    checked=review(template,candidate,contract,lookups)
    if checked['findings'] or checked['related_data_present'] or checked['withholding_deferred_rows']:
        raise ValueError('Selected candidate has additional unresolved code or scope findings')
    # Prove that no other header cell or any linked child value changed.
    _, actual, _=parse_archive(candidate)
    for actual_row, original_row in zip(actual[HEADER], [row for n,row in enumerate(rows[HEADER],2) if n in numbers]):
        if {k for k in original_row if actual_row[k]!=original_row[k]} != {'RecordTypeCode'}:
            raise ValueError('Candidate changed an unapproved header field')
    for member in (DETAIL,TRANSLATION):
        if actual[member] != output_rows[member]:
            raise ValueError('Candidate changed a linked child')
    report={'status':'local_candidate_prepared','task_code':TASK_CODE,
            'source_sha256':expected['source_sha256'],
            'candidate_sha256':hashlib.sha256(candidate).hexdigest(),
            'approved_source_csv_records':sorted(numbers),
            'changes':[{'member':HEADER,'csv_record_number':n,'field':'RecordTypeCode',
                        'old_value':'USER_DEFIEND','new_value':'USER_DEFINED'} for n in sorted(numbers)],
            'candidate_rows':{k:len(v) for k,v in actual.items()},
            'other_header_changes':0,'child_value_changes':0,'related_rows':0,
            'original_export_modified':False,'fusion_writes':0,
            'readiness':'Structurally checked local candidate only; source metadata retained, not a new export receipt or evidence of importer acceptance. Governed preview and separate import approval required.'}
    return candidate,report


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template',required=True,type=Path)
    parser.add_argument('--data',required=True,type=Path)
    parser.add_argument('--approval-receipt',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--output-report',type=Path)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    try:
        require_single_workspace([args.template,args.data,args.approval_receipt,args.output,args.output_report],TASK)
        for dest in [args.output,args.output_report]:
            if dest:ensure_output_absent(dest,TASK,label='Local correction output')
        candidate,report=build(read_bytes(args.template,TASK,label='Formula template'),
                               read_bytes(args.data,TASK,label='Formula export'),
                               json.loads(read_bytes(args.approval_receipt,TASK,label='Local consent')),
                               json.loads((TASK_ROOT/'references/template-contract.json').read_text()),
                               json.loads((TASK_ROOT/'references/lookup-codes.json').read_text()))
        if not args.dry_run:
            write_bytes_no_replace(args.output,candidate,TASK,label='Local correction candidate')
            if args.output_report:
                write_bytes_no_replace(args.output_report,(json.dumps(report,indent=2)+'\n').encode(),TASK,label='Local correction report')
        print(json.dumps({'status':'dry_run_passed' if args.dry_run else report['status'],
                          'formula_rows':report['candidate_rows'][HEADER],
                          'approved_field_changes':len(report['changes']),
                          'other_header_changes':0,'child_value_changes':0,'fusion_writes':0},indent=2))
        return 0
    except (ValueError,OSError,KeyError) as exc:
        print(f'Local formula correction blocked: {exc}',file=sys.stderr)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
