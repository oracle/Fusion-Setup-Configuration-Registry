"""Export selected current resources and diff an edited workbook against a trusted baseline.

The uploaded workbook supplies proposed values, never original values or approval.
All tenant updates still use the existing bulk coordinator and maintenance gates.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from uuid import uuid4

import bulk_update_intake as intake

require = intake.require
FIELDS = {
    'supplier': (('name', 'Name', 'trainingSupplierTitle'),
                 ('description', 'Description', 'trainingSupplierDescription'),
                 ('contact', 'Contact Person Number', 'contactPersonId'),
                 ('status', 'Status', 'trainingSupplierStatus')),
    'classroom': (('title', 'Title', 'classroomTitle'),
                  ('description', 'Description', 'classroomDescription'),
                  ('capacity', 'Capacity', 'classroomCapacity'),
                  ('contact', 'Contact Person Number', 'contactPersonId'),
                  ('supplier', 'Training Supplier Number', 'trainingSupplierId'),
                  ('status', 'Status', 'classroomStatus')),
    'instructor': (('supplier', 'Training Supplier Number', 'trainingSupplierId'),
                   ('status', 'Status', 'instructorStatus')),
}
SHEETS = {'supplier': 'Training Suppliers', 'classroom': 'Classrooms', 'instructor': 'Instructors'}
STATUSES = {'ORA_ACTIVE': 'Active', 'ORA_INACTIVE': 'Inactive'}


def fields(resource, cells=None):
    return tuple(f for f in FIELDS[resource] if cells is None or f[0] in cells)


def headers(resource, cells=None):
    return ('Row Reference', 'Resource Number', *(label for _, label, _ in fields(resource, cells)))


def cell(value):
    return '' if value is None else str(value)


def validate_baseline(baseline):
    require(type(baseline.get('schemaVersion')) is int and baseline['schemaVersion'] == 1 and baseline.get('kind') == 'learning-resource-edit-template',
            'Use the trusted baseline retained when this template was exported')
    require(isinstance(baseline.get('templateId'), str) and baseline['templateId'], 'Missing template identity')
    require(baseline.get('rows'), 'No selected existing resources')
    seen, targets = set(), set()
    for row in baseline['rows']:
        resource = row['resource']
        require(resource in FIELDS and row['rowId'] not in seen, 'Duplicate or invalid baseline row')
        seen.add(row['rowId'])
        key = resource, row['target']['number']
        require(key not in targets, 'Duplicate baseline target')
        targets.add(key)
        expected = {f for f, _, _ in FIELDS[resource]}
        require(set(row['cells']) == expected or
                (resource == 'supplier' and set(row['cells']) == expected - {'status'}), 'Incomplete baseline cells')
    for resource in FIELDS:
        shapes = {tuple(sorted(r['cells'])) for r in baseline['rows'] if r['resource'] == resource}
        require(len(shapes) <= 1, 'Refresh mixed legacy/current workbook baselines before editing')
    return baseline


def workbook_data(baseline):
    validate_baseline(baseline)
    sheets = []
    for resource in FIELDS:
        rows = [r for r in baseline['rows'] if r['resource'] == resource]
        if rows:
            sheets.append({'name': SHEETS[resource], 'rows': [list(headers(resource, rows[0]['cells'])), *[
                [r['rowId'], r['target']['number'], *(r['cells'][f] for f, _, _ in fields(resource, rows[0]['cells']))]
                for r in rows]]})
    sheets.append({'name': 'Instructions', 'rows': [
        ['Template ID', baseline['templateId']],
        ['Environment', baseline['environment']],
        ['Exported at (UTC)', baseline['capturedAt']],
        ['Edit values', 'Edit the populated value cells directly. Leave unchanged values as they are.'],
        ['Keep identity', 'Keep Row Reference and Resource Number unchanged. Rows may be sorted. Do not add or remove rows.'],
        ['Upload and review', 'Upload the edited workbook. The skill identifies each changed row and field for your review and approval.'],
        ['References', 'Use exact person numbers and training supplier numbers. Each replacement is resolved and validated before approval.'],
        ['Restrictions', 'Clears and capacity reductions remain blocked. Inactivation requires live capability/dependency checks, an impact warning and approval.'],
        ['Literal values', 'Use text or whole-number capacity values. Formulas are not accepted.'],
        ['Unchanged records', 'Unchanged rows are reported and are not submitted. This workbook does not authorize any update.'],
    ]})
    return {'sheets': sheets}


def compare(baseline, sheets):
    """Pure comparison; baseline must come from retained export state, not the upload."""
    validate_baseline(baseline)
    expected_sheets = {SHEETS[r['resource']] for r in baseline['rows']} | {'Instructions'}
    require(set(sheets) == expected_sheets, 'Workbook sheets changed; use the exported template')
    instruction = sheets['Instructions']
    require(instruction and list(instruction[0]) == ['Template ID', baseline['templateId']],
            'This workbook does not match the retained export baseline')
    by_id = {r['rowId']: r for r in baseline['rows']}
    seen, changed, normalized, unchanged = set(), [], [], []
    for resource, name in SHEETS.items():
        if name not in sheets:
            continue
        rows = sheets[name]
        original_cells = next(r['cells'] for r in baseline['rows'] if r['resource'] == resource)
        expected_headers = headers(resource, original_cells)
        require(rows and tuple(rows[0]) == expected_headers, name + ': headers changed')
        for excel_row, source in enumerate(rows[1:], start=2):
            if not any(cell(v).strip() for v in source):
                continue
            require(len(source) <= len(expected_headers), name + ': unexpected extra columns')
            values = list(source) + [''] * (len(expected_headers) - len(source))
            row_id, number = map(cell, values[:2])
            require(row_id in by_id and row_id not in seen, name + ': unknown or duplicate Row Reference')
            original = by_id[row_id]
            require(original['resource'] == resource and number == original['target']['number'],
                    name + ': resource identity changed; select resources through the workflow')
            seen.add(row_id)
            changes = {}
            for (field, label, _), raw in zip(fields(resource, original['cells']), values[2:]):
                before, after = cell(original['cells'][field]), cell(raw)
                if before == after:
                    continue
                require(after.strip(), f'{name} row {excel_row}, {label}: clearing is not supported')
                if field == 'capacity':
                    require(re.fullmatch(r'[0-9]+', after), f'{name} row {excel_row}: Capacity must be a whole number')
                    value = int(after)
                    require(before.isdigit() and value >= int(before), f'{name} row {excel_row}: capacity reduction or unknown prior capacity is blocked')
                    if value == int(before):
                        continue
                elif field == 'status':
                    require(after in STATUSES.values(), f'{name} row {excel_row}: use Active or Inactive')
                    value = next(code for code, meaning in STATUSES.items() if meaning == after)
                else:
                    require(after == after.strip(), f'{name} row {excel_row}, {label}: remove leading/trailing whitespace')
                    value = after
                changes[field] = {'action': 'replace', 'value': value}
                changed.append({'rowId': row_id, 'resource': resource, 'number': number, 'sheet': name,
                                'excelRow': excel_row, 'field': label, 'before': before, 'after': after})
            normalized.append({'rowId': row_id, 'resource': resource, 'target': original['target'], 'changes': changes})
            if not changes:
                unchanged.append(row_id)
    require(seen == set(by_id), 'Rows were removed from the workbook; retain every exported row')
    # Preserve original submission order even when a user sorts the spreadsheet.
    indexed = {r['rowId']: r for r in normalized}
    request = intake.normalize({'schemaVersion': 1, 'rows': [indexed[r['rowId']] for r in baseline['rows']]})
    return {'request': request, 'review': {'templateId': baseline['templateId'], 'environment': baseline['environment'],
            'status': 'changes_detected' if changed else 'no_changes', 'changedRowCount': len(seen) - len(unchanged),
            'changedFieldCount': len(changed), 'unchangedRowIds': unchanged, 'changes': changed, 'approved': False}}


def parse_upload(baseline, path):
    import learning_resource_workbook as w
    intake.require_literal_workbook(path)
    book = w._read_workbook(Path(path))
    require(len(book.sheetnames) == len(set(book.sheetnames)), 'Duplicate workbook sheets')
    return compare(baseline, {name: book.sheet(name).rows for name in book.sheetnames})


def assert_current(baseline, row, current, context):
    for key in ('project', 'environment', 'target', 'principal'):
        require(baseline[key] == context[key], 'Workbook baseline environment, project or user mismatch')
    matches = [r for r in baseline['rows'] if r['rowId'] == row['rowId'] and r['resource'] == row['resource']
               and r['target'] == row['target']]
    require(len(matches) == 1 and current == matches[0]['snapshot'],
            'Resource changed since template export; refresh the template and reconcile edits before approval')


def export_baseline(coordinator, evidence):
    import bulk_resource_update as bulk
    require(set(evidence) == {r['rowId'] for r in coordinator.state['rows']}, 'Supply current foundations for every selected resource')
    baseline = {k: coordinator.state[k] for k in ('project', 'environment', 'target', 'principal')}
    baseline.update(schemaVersion=1, kind='learning-resource-edit-template', templateId=str(uuid4()),
                    capturedAt=datetime.now(timezone.utc).isoformat(), rows=[])
    for row in coordinator.state['rows']:
        require(not row.get('initializationFailed'), 'Resolve selection failures before exporting')
        flow = coordinator.flow(row)
        flow.binding()
        fields = evidence[row['rowId']]
        args = [Path(fields[k]) for k in ('context', 'assessment', 'evidenceRoot')]
        if row['resource'] == 'supplier':
            args.append(Path(fields['delivery']))
        flow.foundations(*args)
        snapshot = flow.services.snapshot(row['number'], row['id'])
        cells = {}
        for field, _, attribute in FIELDS[row['resource']]:
            value = snapshot['values'][attribute]
            if value is not None and field == 'supplier':
                value = bulk.instructor.Services(flow.state, flow.directory).resolve_supplier(str(value))['trainingSupplierNumber']
            elif value is not None and field == 'contact':
                value = bulk.supplier.Services(flow.state, flow.directory).resolve_contact(str(value))['PersonNumber']
            elif field == 'status':
                require(value in STATUSES, 'Unrecognized current resource status')
                value = STATUSES[value]
            cells[field] = cell(value)
        require(flow.services.snapshot(row['number'], row['id']) == snapshot, 'Resource changed during export; refresh selection')
        baseline['rows'].append({'rowId': row['rowId'], 'resource': row['resource'],
            'target': {'number': row['number'], 'id': row['id']}, 'snapshot': snapshot, 'cells': cells})
    return validate_baseline(baseline)


def write_template(baseline, output, baseline_path, preview_directory=None):
    import learning_resource_template as templates
    templates._select_bundled_writer_runtime()
    output, baseline_path = Path(output), Path(baseline_path)
    require(not output.exists() and not baseline_path.exists() and output != baseline_path, 'Choose new workbook and retained-baseline paths')
    node_root = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    node = Path(os.environ.get('DATA_LOADER_ARTIFACT_NODE', node_root / 'bin' / ('node.exe' if os.name == 'nt' else 'node')))
    output.parent.mkdir(parents=True, exist_ok=True)
    baseline_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='learning-edit-template-') as directory:
        payload, candidate = Path(directory) / 'source.xlsx', Path(directory) / 'template.xlsx'
        templates.workbook_io._write_workbook([
            templates.workbook_io._Sheet(sheet['name'], 'visible', tuple(tuple(None if value == '' else value for value in row) for row in sheet['rows']))
            for sheet in workbook_data(baseline)['sheets']], payload)
        command = [str(node), str(Path(__file__).with_name('bulk_update_snapshot.cjs')), str(payload), str(candidate)]
        if preview_directory:
            command.append(str(Path(preview_directory).resolve()))
        result = subprocess.run(command,
            env={**os.environ, 'NODE_PATH': os.environ.get('DATA_LOADER_ARTIFACT_NODE_MODULES', str(node_root / 'node_modules')),
                 'LEARNING_SPREADSHEET_PYTHON': sys.executable}, capture_output=True, check=False)
        require(result.returncode == 0 and candidate.is_file(), 'Populated workbook generation failed')
        require(parse_upload(baseline, candidate)['review']['status'] == 'no_changes', 'Generated workbook does not match captured values')
        baseline_path.write_text(json.dumps(baseline, indent=2), encoding='utf-8')
        try:
            with output.open('xb') as stream:
                stream.write(candidate.read_bytes())
        except BaseException:
            baseline_path.unlink(missing_ok=True)
            raise
    return str(output.resolve())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    export = commands.add_parser('export')
    export.add_argument('--run-dir', type=Path, required=True)
    export.add_argument('--evidence', type=Path, required=True)
    export.add_argument('--output', type=Path, required=True)
    export.add_argument('--baseline', type=Path, required=True)
    export.add_argument('--preview-directory', type=Path)
    diff = commands.add_parser('diff', help='Offline comparison only; never executes or approves updates')
    diff.add_argument('--input', type=Path, required=True)
    diff.add_argument('--baseline', type=Path, required=True, help='Trusted retained export baseline, never supplied by an uploaded workbook')
    diff.add_argument('--output-dir', type=Path, required=True)
    args = p.parse_args(argv)
    import bulk_resource_update as bulk
    try:
        if args.command == 'export':
            with bulk.shared.exclusive(args.run_dir):
                coordinator = bulk.Coordinator(args.run_dir)
                baseline = export_baseline(coordinator, bulk.shared.read(args.evidence))
                result = {'workbook': write_template(baseline, args.output, args.baseline, args.preview_directory), 'rows': len(baseline['rows'])}
                coordinator.record_activity('export-workbook')
        else:
            result = parse_upload(bulk.shared.read(args.baseline), args.input)
            require(not args.output_dir.exists(), 'Choose a new comparison output directory')
            args.output_dir.mkdir(parents=True)
            for key in ('request', 'review'):
                bulk.shared.write(args.output_dir / (key + '.json'), result[key])
            result = result['review']
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError, bulk.shared.loader.DataLoadError) as error:
        print(json.dumps({'status': 'blocked', 'message': str(error) if isinstance(error, ValueError) else 'Export or comparison failed; inspect private diagnostics', 'approved': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
