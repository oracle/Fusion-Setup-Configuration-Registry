#!/usr/bin/env python3
"""Prepare a multi-parent native input after the task graph's independent checks."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile

import prepare_native_input as single


def build_batch(template, baseline, handoff, output, *, dry_run=False, rate_export=None):
    obj = json.loads(handoff.read_text(encoding='utf-8'))
    if not isinstance(obj, dict) or set(obj) != {'target', 'task_code', 'template_sha256', 'baseline_sha256', 'records'}:
        single.fail('batch handoff keys differ from the documented contract')
    records = obj['records']
    if not isinstance(records, list) or not records:
        single.fail('batch requires at least one parent')
    template_data, order = single.read_zip(template)
    headers = {n: single.csv_rows(template_data[n], n)[0] for n in single.REQUIRED}
    assembled = {n: [] for n in single.REQUIRED}
    seen = set()
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        for idx, item in enumerate(records):
            if not isinstance(item, dict) or set(item) not in (
                    {'record', 'classes', 'sets', 'taxes'},
                    {'record', 'classes', 'sets', 'taxes', 'rate_evidence'}):
                single.fail('each batch item requires record, classes, sets and taxes')
            record = item['record']
            if not isinstance(record, dict) or not isinstance(record.get('name'), str):
                single.fail('each batch parent requires a name')
            name = record['name']
            if name in seen:
                single.fail('duplicate parent name')
            seen.add(name)
            classes, sets, taxes = item['classes'], item['sets'], item['taxes']
            if not isinstance(classes, list) or not classes or not isinstance(sets, list) or not sets or not isinstance(taxes, list):
                single.fail('each parent needs at least one class and set and a tax list')
            child_handoff = {k: obj[k] for k in ('target', 'task_code', 'template_sha256', 'baseline_sha256')}
            child_handoff['record'] = record
            if 'rate_evidence' in item:
                child_handoff['rate_evidence'] = item['rate_evidence']
            temp_zip = Path(tmp) / f'{idx}.zip'
            single.build(template, baseline, child_handoff, temp_zip, rate_export=rate_export if record.get('cost_rate') == 'Y' else None)
            with zipfile.ZipFile(temp_zip) as z:
                assembled[single.PARENT].append(single.csv_rows(z.read(single.PARENT), single.PARENT)[1])
            class_keys, set_keys, tax_keys = set(), set(), set()
            for child in classes:
                if not isinstance(child, dict) or set(child) != {'parent_name', 'code', 'start', 'end'} or any(not isinstance(v, str) for v in child.values()):
                    single.fail('class requires parent_name, code, start and end strings')
                if child['parent_name'] != name:
                    single.fail('class parent mismatch')
                if not child['code'].strip():
                    single.fail('class code is blank')
                if child['code'] in class_keys:
                    single.fail('duplicate class')
                class_keys.add(child['code'])
                start = single.checked_date(child['start'], 'class start')
                end = single.checked_date(child['end'], 'class end', True)
                parent_start = single.checked_date(record['start'], 'parent start')
                parent_end = single.checked_date(record['end'], 'parent end', True)
                if parent_end and not end:
                    single.fail('class interval must be contained; supply a class end date when the parent has an end date')
                if start < parent_start or (end and end < start) or (parent_end and (not end or end > parent_end)):
                    single.fail('class interval must be contained within the parent interval')
                values = {single.KEY: name, 'SystemLinkageFunction': child['code'], 'StartDateActive': child['start'].replace('-', '/'), 'EndDateActive': child['end'].replace('-', '/')}
                assembled[single.LINK].append([values.get(k, '') for k in headers[single.LINK]])
            for child in sets:
                if not isinstance(child, dict) or set(child) != {'parent_name', 'code'} or any(not isinstance(v, str) for v in child.values()):
                    single.fail('set requires parent_name and code strings')
                if child['parent_name'] != name:
                    single.fail('set parent mismatch')
                if not child['code'].strip():
                    single.fail('set code is blank')
                if child['code'] in set_keys:
                    single.fail('duplicate set')
                set_keys.add(child['code'])
                values = {single.KEY: name, 'SetCode': child['code']}
                assembled[single.SET].append([values.get(k, '') for k in headers[single.SET]])
            if (record['class_code'], record['class_start'], record['class_end']) not in {(c['code'], c['start'], c['end']) for c in classes} or record['set_code'] not in set_keys:
                single.fail('parent handoff class and set must occur in their child collections')
            for child in taxes:
                if not isinstance(child, dict) or set(child) != {'parent_name', 'business_unit', 'tax_code'} or any(not isinstance(v, str) for v in child.values()):
                    single.fail('tax requires parent_name, business_unit and tax_code strings')
                key = (child['business_unit'], child['tax_code'])
                if child['parent_name'] != name:
                    single.fail('tax parent mismatch')
                if not all(v.strip() for v in key):
                    single.fail('tax business unit or code is blank')
                if key in tax_keys:
                    single.fail('duplicate tax pair')
                tax_keys.add(key)
                values = {single.KEY: name, 'Name': child['business_unit'], 'OutputTaxClassificationCode': child['tax_code']}
                assembled[single.BU].append([values.get(k, '') for k in headers[single.BU]])
    if output.exists() or output.is_symlink():
        raise FileExistsError('output already exists')
    payload = {single.META: template_data[single.META]}
    for name, header in headers.items():
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\r\n')
        writer.writerow(header)
        writer.writerows(assembled[name])
        payload[name] = stream.getvalue().encode('utf-8')
    if dry_run:
        return None
    return single.write_original_archive(order, payload, output)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ('project-root', 'template', 'baseline', 'handoff', 'output'):
        p.add_argument('--' + flag, required=True, type=Path)
    p.add_argument('--rate-export', type=Path)
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()
    try:
        supplied = [args.project_root, args.template, args.baseline, args.handoff, args.output.parent]
        if args.rate_export:
            supplied.append(args.rate_export)
        for path in supplied:
            current = path.absolute()
            while current != current.parent:
                if current.is_symlink():
                    single.fail('symlink paths are not supported')
                current = current.parent
        root = args.project_root.resolve(strict=True)
        if not (root / 'state/project-state.json').is_file():
            single.fail('project root must be initialized')
        template, baseline, handoff = [p.resolve(strict=True) for p in (args.template, args.baseline, args.handoff)]
        if not template.is_relative_to(root / 'exports') or not baseline.is_relative_to(root / 'exports') or not handoff.is_relative_to(root / 'artifacts'):
            single.fail('inputs must be in project exports or artifacts')
        rate_export = args.rate_export.resolve(strict=True) if args.rate_export else None
        if rate_export and not rate_export.is_relative_to(root / 'exports'):
            single.fail('rate export must be in project exports')
        parent = args.output.parent.resolve(strict=True)
        if not parent.is_relative_to(root / 'artifacts'):
            single.fail('output must be under project artifacts')
        digest = build_batch(template, baseline, handoff, parent / args.output.name, dry_run=args.dry_run, rate_export=rate_export)
        print(json.dumps({'status': 'dry_run_only' if args.dry_run else 'prepared_only', 'sha256': digest,
                          'notice': 'Tax eligibility is deferred to Fusion business validation; all graph, reference, approval and readback checks remain required.'}))
    except (ValueError, OSError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f'Preparation blocked: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
