"""Packaged Learning update directory, upload and prerequisite orchestration.

No command submits a load. Use bulk_resource_update.prepare --interactive-session
and its existing exact-proposal approval after these commands pass.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import bulk_resource_update as bulk
import bulk_update_snapshot as snapshot
import resource_update_foundations as foundations

require = bulk.intake.require


def resources(values):
    require(values and len(values) == len(set(values)) and set(values) <= set(bulk.MODULES),
            'Select distinct supported resource types')
    return values


def private_path(path, root, project, *, new=False):
    original = Path(path).absolute()
    require(not any(p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction())
                    for p in (original, *original.parents) if p != Path(p.anchor)),
            'Private paths cannot use symlinks or junctions')
    path, root, project = Path(path).resolve(), Path(root).resolve(), Path(project).resolve()
    require(root != Path(root.anchor) and not root.is_relative_to(bulk.shared.ROOT.resolve())
            and not root.is_relative_to(project) and path != root and path.is_relative_to(root)
            and not path.is_relative_to(project) and not path.is_relative_to(bulk.shared.ROOT.resolve()),
            'Use an explicit private root outside the source repository/project')
    require(not any(p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction())
                    for p in (path, *path.parents) if p != Path(p.anchor)), 'Private paths cannot use symlinks or junctions')
    if new:
        require(not path.exists(), 'Choose a new output path; retain existing run state')
    return path


def bounded_collection(service, path):
    # Use the existing bounded collection implementation for every declared resource.
    return bulk.instructor.Services.collection(service, path, {}, include_links=True, strict_paging=True)


def export_directory(state, selected, directory, *, service_factory=None, readiness=None, writer=None):
    resources(selected)
    service_factory = service_factory or (lambda resource: bulk.MODULES[resource].Services(state, directory))
    readiness = readiness or foundations.discover_prerequisites
    writer = writer or snapshot.write_template
    directory = Path(directory)
    require(not directory.exists(), 'Choose a new directory export run')
    directory.mkdir(parents=True)
    baseline = {k: state[k] for k in ('project', 'environment', 'target', 'principal')}
    baseline['properties'] = state['properties']
    baseline.update(schemaVersion=1, kind='learning-resource-edit-template', templateId=str(uuid4()),
                    capturedAt=datetime.now(timezone.utc).isoformat(), rows=[])
    for short in selected:
        resource = bulk.RESOURCE_NAMES[short]
        readiness(state, resource, 'directory-' + short, directory / 'readiness' / short, discovery=True)
        service = service_factory(short)
        service.check_principal(state['principal'])
        path = bulk.supplier.materials.API + resource
        rows = bounded_collection(service, path)
        identities = {(str(r[short + 'Id' if short != 'supplier' else 'trainingSupplierId']),
                       r[short + 'Number' if short != 'supplier' else 'trainingSupplierNumber']) for r in rows}
        require(len(identities) == len(rows) and len({i[0] for i in identities}) == len(rows)
                and len({i[1] for i in identities}) == len(rows), 'Duplicate or conflicting directory identities')
        require(rows, 'No accessible records returned for ' + snapshot.SHEETS[short])
        records = []
        for identifier, number in sorted(identities, key=lambda i: i[1]):
            original = next(r for r in rows if r.get(short + 'Number' if short != 'supplier' else 'trainingSupplierNumber') == number)
            captured = service.snapshot(number, identifier)
            cells = {}
            for field, _, attribute in snapshot.FIELDS[short]:
                value = captured['values'][attribute]
                if value is not None and field in {'supplier', 'contact'}:
                    key = 'trainingSupplierNumber' if field == 'supplier' else 'contactPersonNumber'
                    require(str(value) == str(original.get(attribute)) and original.get(key),
                            'Current reference number unavailable or changed; never show an unread value as blank')
                    value = original[key]
                elif field == 'status':
                    require(value in snapshot.STATUSES, 'Unknown resource status')
                    value = snapshot.STATUSES[value]
                cells[field] = snapshot.cell(value)
            records.append({'rowId': short[0].upper() + str(len(records) + 1).zfill(5), 'resource': short,
                            'target': {'number': number, 'id': identifier}, 'snapshot': captured, 'cells': cells})
        current = bounded_collection(service, path)
        index = {str(r[short + 'Id' if short != 'supplier' else 'trainingSupplierId']): r for r in current}
        require(len(index) == len(current) == len(rows) and set(index) == {i[0] for i in identities},
                'Directory membership changed during export; refresh')
        for record in records:
            fresh = index[record['target']['id']]
            require(all(k in fresh and fresh[k] == v for k, v in record['snapshot']['values'].items()),
                    'Resource values changed during export; refresh and reconcile')
            # Instructor snapshots also retain DFF business values; compare them independently.
            if 'dff' in record['snapshot']:
                require(service.snapshot(record['target']['number'], record['target']['id']) == record['snapshot'],
                        'Instructor or DFF values changed during export; refresh')
        baseline['rows'].extend(records)
    output, retained = directory / 'Learning_Resources_Update.xlsx', directory / 'trusted-baseline.json'
    writer(baseline, output, retained)
    result = {'status': 'exported', 'workbook': str(output), 'baseline': str(retained),
              'rows': len(baseline['rows']), 'resources': selected, 'approved': False,
              'executionReadiness': 'Fresh per-changed-row validation required after upload'}
    bulk.shared.write(directory / 'export-result.json', result)
    return result


def initialize_upload(run_dir, private_root, baseline_path, upload, *, initializer=None):
    baseline = snapshot.validate_baseline(bulk.shared.read(baseline_path))
    run_dir = private_path(run_dir, private_root, baseline['project'], new=True)
    private_path(baseline_path, private_root, baseline['project'])
    private_path(upload, private_root, baseline['project'])
    result = snapshot.parse_upload(baseline, upload)
    if result['review']['changedRowCount'] == 0:
        return {'status': 'no_changes', 'review': result['review'], 'approved': False}
    require(baseline.get('properties'), 'Directory baseline is missing the bound properties path')
    # Keep comparison files outside the run, whose initializer requires a new directory.
    comparison = run_dir.with_name(run_dir.name + '-comparison')
    require(not comparison.exists(), 'Choose a new comparison directory')
    comparison.mkdir()
    for key in ('request', 'review'):
        bulk.shared.write(comparison / (key + '.json'), result[key])
    args = SimpleNamespace(run_dir=run_dir, private_runtime_root=Path(private_root),
        project=Path(baseline['project']), properties=Path(baseline['properties']) if 'properties' in baseline else None,
        environment=baseline['environment'], target=baseline['target'], principal=baseline['principal'],
        request=comparison / 'request.json', workbook_baseline=Path(baseline_path))
    require(args.properties is not None, 'Directory baseline is missing the bound properties path')
    initialized = (initializer or bulk.initialize)(args)
    return {**initialized, 'comparisonReview': str(comparison / 'review.json'),
            'normalizedRequest': str(comparison / 'request.json'), 'approved': False}


def collect_run(run_dir, output, *, collector=None):
    coordinator = bulk.Coordinator(run_dir)
    private_path(output, Path(run_dir).parent, coordinator.state['project'], new=True)
    output = Path(output)
    output.mkdir(parents=True)
    evidence, deliveries = {}, []
    for row in coordinator.state['rows']:
        if row['status'] == 'no_change':
            continue
        require(row['status'] == 'pending' and not row.get('initializationFailed'),
                'Collect only fresh, unsubmitted changed rows; retain uncertain work for reconciliation')
        flow = coordinator.flow(row)
        folder = output / row['rowId']
        evidence[row['rowId']] = (collector or foundations.collect)(flow, bulk.RESOURCE_NAMES[row['resource']], row['rowId'], folder)
        if row['resource'] == 'supplier':
            template = folder / 'Learning_Training_Supplier_Update.xlsx'
            bulk.supplier.intake.generate(template)
            deliveries.append({'rowId': row['rowId'], 'template': str(template)})
    bulk.shared.write(output / 'evidence.json', evidence)
    return {'status': 'awaiting_template_delivery' if deliveries else 'foundations_collected',
            'evidence': str(output / 'evidence.json'), 'requiredDeliveries': deliveries, 'approved': False}


def record_delivery(evidence_path, row_id, template, message_ref):
    require(isinstance(message_ref, str) and message_ref.strip(), 'Supply the actual displayed template message/link reference')
    evidence_path, template = Path(evidence_path), Path(template).resolve()
    evidence = bulk.shared.read(evidence_path)
    require(row_id in evidence, 'Unknown changed row')
    fields = evidence[row_id]
    root = Path(fields['evidenceRoot']).resolve()
    require(template.is_file() and template.is_relative_to(root), 'Use the generated template inside this row evidence root')
    context, assessment = bulk.shared.read(fields['context']), bulk.shared.read(fields['assessment'])
    require({r['resourceType'] for r in context['rows']} == {'learningTrainingSuppliers'}, 'Template receipt is supplier-only')
    receipt = {k: context[k] for k in ('schemaVersion', 'runId', 'target', 'requestFingerprint')}
    receipt.update(resourceType='learningTrainingSuppliers', contextFingerprint=foundations.foundation.fingerprint(context),
        assessmentFingerprint=foundations.foundation.fingerprint(assessment), presented=True, messageRef=message_ref,
        presentedAt=foundations.now(), evidenceRefs=[{'path': template.relative_to(root).as_posix(),
        'sha256': hashlib.sha256(template.read_bytes()).hexdigest()}])
    require(foundations.gate.check(context, assessment, root, 'learningTrainingSuppliers', delivery=receipt)['status'] == 'passed',
            'Template receipt or prerequisite binding failed')
    path = root / 'delivery.json'
    bulk.shared.write(path, receipt)
    fields['delivery'] = str(path)
    bulk.shared.write(evidence_path, evidence)
    return {'status': 'delivery_recorded', 'rowId': row_id, 'approved': False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='Print the selected operation without reads, files or loads')
    commands = parser.add_subparsers(dest='command', required=True)
    export = commands.add_parser('export-directory', help='GET-only list-all update workbook')
    export.add_argument('--resource', action='append', required=True, choices=tuple(bulk.MODULES))
    for name in ('project', 'properties', 'private-runtime-root', 'output-dir'):
        export.add_argument('--' + name, type=Path, required=True)
    for name in ('environment', 'target', 'principal'):
        export.add_argument('--' + name, required=True)
    upload = commands.add_parser('initialize-upload')
    for name in ('run-dir', 'private-runtime-root', 'baseline', 'input'):
        upload.add_argument('--' + name, type=Path, required=True)
    collect = commands.add_parser('collect-foundations')
    collect.add_argument('--run-dir', type=Path, required=True)
    collect.add_argument('--output-dir', type=Path, required=True)
    delivery = commands.add_parser('record-template-delivery')
    delivery.add_argument('--evidence', type=Path, required=True)
    delivery.add_argument('--row', required=True)
    delivery.add_argument('--template', type=Path, required=True)
    delivery.add_argument('--message-ref', required=True)
    args = parser.parse_args(argv)
    try:
        if args.dry_run:
            result = {'operation': args.command, 'dryRun': True, 'externalCalls': 0, 'approved': False}
        elif args.command == 'export-directory':
            directory = private_path(args.output_dir, args.private_runtime_root, args.project, new=True)
            require(bulk.shared.require_project_runbook(args.project.resolve())['serverUrl'] == args.target.rstrip('/'),
                    'Run Book environment mismatch')
            state = {k: getattr(args, k) for k in ('environment', 'target', 'principal')}
            state['target'] = state['target'].rstrip('/')
            state.update(project=str(args.project.resolve()), properties=str(args.properties.resolve()), tokenCache='auto')
            result = export_directory(state, args.resource, directory)
        elif args.command == 'initialize-upload':
            result = initialize_upload(args.run_dir, args.private_runtime_root, args.baseline, args.input)
        elif args.command == 'collect-foundations':
            result = collect_run(args.run_dir, args.output_dir)
        else:
            result = record_delivery(args.evidence, args.row, args.template, args.message_ref)
        print(json.dumps(result, indent=2))
        return 1 if result.get('counts', {}).get('blocked') else 0
    except (ValueError, OSError, KeyError, TypeError, bulk.shared.loader.DataLoadError) as error:
        print(json.dumps({'status': 'blocked', 'operation': args.command, 'approved': False,
            'message': str(error) if isinstance(error, ValueError) else 'Provider or local artifact operation failed',
            'automaticRetry': False, 'nextAction': 'Inspect private evidence; resolve the failed prerequisite before continuing'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
