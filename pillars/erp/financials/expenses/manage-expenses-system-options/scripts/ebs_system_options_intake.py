"""Reassess source-bound EBS decisions and plan cells for the owning workbook.

Local only. Called by the task's from-ebs command; stdout is captured by that
command, never used as an import artifact. No Fusion calls or guessed mappings.
"""
import argparse
import base64
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import secrets
import sys

SKILL = Path(__file__).resolve().parents[1]


def load_expenses_helper(name):
    path = SKILL.parent / 'scripts' / (name + '.py')
    if not path.is_file() or path.resolve(strict=True) != path:
        raise ValueError('EBS helper must be a regular file in the Expenses scripts directory')
    spec = spec_from_file_location(name, path)
    if spec is None or spec.loader is None or spec.origin != str(path):
        raise ValueError('Cannot resolve the Expenses EBS helper')
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


intake = load_expenses_helper('ebs_profile_intake')
artifacts = load_expenses_helper('ebs_artifacts')

MAX_PUBLICATION_BYTES = 32 * 1024 * 1024


def preview_names():
    catalog = json.loads((SKILL / 'references/intake-fields.json').read_text())
    return [section['sheet'] for section in catalog['sections']] + ['Field Guide']


def destinations(output, report_path, ready):
    result = [Path(output).absolute(), Path(report_path).absolute()]
    if ready:
        result += [Path(str(result[0]) + '.' + name.replace(' ', '-') + '.png') for name in preview_names()]
        result.append(Path(str(result[0]) + '.inspect.ndjson'))
    intake.require(len(set(result)) == len(result), 'Workbook, previews and report require distinct output paths')
    return result


def publication_files(report, output, report_path, payload):
    """Bind in-memory rendered bytes to the freshly reassessed source plan."""
    intake.require(isinstance(payload, dict) and set(payload) == {'plan', 'workbook', 'previews', 'inspection'},
                   'Unsupported EBS publication envelope')
    intake.require(payload['plan'] == report, 'EBS source or decisions changed during rendering; prepare again')
    ready = report['status'] == 'ready_for_task_intake'
    intake.require(isinstance(payload['previews'], dict) and
                   set(payload['previews']) == (set(preview_names()) if ready else set()),
                   'Publication requires the exact workbook preview set')
    files = {}
    if ready:
        intake.require(isinstance(payload['workbook'], str) and
                       all(isinstance(value, str) for value in payload['previews'].values()),
                       'Rendered workbook and previews must be encoded bytes')
        content = base64.b64decode(payload['workbook'], validate=True)
        intake.require(content.startswith(b'PK\x03\x04'), 'Rendered workbook is not an XLSX archive')
        files[Path(output).absolute()] = content
        for name in preview_names():
            image = base64.b64decode(payload['previews'][name], validate=True)
            intake.require(image.startswith(b'\x89PNG\r\n\x1a\n'), 'Rendered preview is not a PNG')
            files[Path(str(Path(output).absolute()) + '.' + name.replace(' ', '-') + '.png')] = image
        if payload['inspection'] is not None:
            intake.require(isinstance(payload['inspection'], str), 'Inspection sidecar must be encoded bytes')
            inspection = base64.b64decode(payload['inspection'], validate=True)
            for line in inspection.decode('utf-8').splitlines():
                intake.require(isinstance(json.loads(line), dict), 'Inspection sidecar must contain JSON objects')
            files[Path(str(Path(output).absolute()) + '.inspect.ndjson')] = inspection
        report = {**report, 'source_workbook': str(Path(output).absolute()),
                  'source_workbook_sha256': intake.digest(content)}
    else:
        intake.require(payload['workbook'] is None and payload['inspection'] is None, 'Unready intake cannot publish workbook artifacts')
    files[Path(report_path).absolute()] = (json.dumps(report, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    return files


def publish_files(files, project):
    """Pin every parent before publishing; never write through an absolute name."""
    for destination in files:
        artifacts.validate_artifact_path(destination, project, repository_root=intake.REPO)
    with ExitStack() as stack:
        directories = {parent: stack.enter_context(artifacts.artifact_directory(
            parent, project, repository_root=intake.REPO)) for parent in dict.fromkeys(p.parent for p in files)}
        staging = {}
        for directory in directories.values():
            name = '.system-options-' + secrets.token_hex(16)
            os.mkdir(name, 0o700, dir_fd=directory)
            stack.callback(os.rmdir, name, dir_fd=directory)
            stage = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            stack.callback(os.close, stage)
            staging[directory] = stage
        staged = []
        for index, (destination, content) in enumerate(files.items()):
            directory = directories[destination.parent]
            stage = staging[directory]
            name = str(index)
            artifacts.publish_bytes(stage, name, content)
            stack.callback(os.unlink, name, dir_fd=stage)
            staged.append((stage, name, directory, destination.name))
        # The report is published last. On a link conflict, leave completed
        # public files in place and discard only the private staging files.
        for stage, name, directory, destination in staged:
            os.link(name, destination, src_dir_fd=stage, dst_dir_fd=directory, follow_symlinks=False)


def prepare(raw, environment, decisions):
    report = intake.assess(raw, environment, decisions)
    catalog = json.loads((SKILL / 'references/intake-fields.json').read_text())
    report['workbook_cells'] = []
    if report['status'] != 'ready_for_task_intake':
        return report
    row_numbers = {}
    for item in report['task_inputs']:
        intake.require(item['task_code'] == catalog['source_export']['task_code'],
                       'Input contains another task; route it separately before workbook generation')
        matches = [(section, i, field) for section in catalog['sections']
                   for i, field in enumerate(section['fields'], 2)
                   if field['source'] == 'EXM_SETUP_OPTION' and field['code'] == item['OptionCode']
                   and field['mapping'] == 'confirmed']
        intake.require(len(matches) == 1, 'Require exactly one confirmed workbook field')
        section, column, field = matches[0]
        if field['kind'] == 'yes_no':
            labels = {'Y': 'Yes', 'N': 'No'}
            intake.require(item['ValueCode'] in labels, 'Unknown boolean value')
            label = labels[item['ValueCode']]
        elif field['kind'] == 'enum':
            labels = [c['label'] for c in field['choices'] if c['code'] == item['ValueCode']]
            intake.require(len(labels) == 1, 'Require a unique confirmed dropdown value')
            label = labels[0]
        else:
            raise ValueError('This EBS adapter supports confirmed option dropdowns only')
        key = (section['sheet'], item['BuName'])
        if key not in row_numbers:
            row_numbers[key] = 5 + sum(k[0] == key[0] for k in row_numbers)
        intake.require(row_numbers[key] <= 504, 'Workbook capacity exceeded')
        report['workbook_cells'].append({'sheet': section['sheet'], 'row': row_numbers[key],
            'column': column, 'business_unit': item['BuName'], 'value': label,
            'field_key': field['key'], 'source_record_ids': item['source_record_ids']})
    report['field_catalog_sha256'] = intake.digest((SKILL / 'references/intake-fields.json').read_bytes())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--decisions', type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--project-root', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--publish', action='store_true', help='Publish source-bound workbook/preview bytes from stdin; no Fusion calls')
    parser.add_argument('--publication-bytes', type=int, help='Exact bounded byte length of the publication frame')
    args = parser.parse_args()
    stage = 'system_options_ebs_intake'
    try:
        report = prepare(args.input.read_bytes(), args.environment, json.loads(args.decisions.read_text()))
        if args.output or args.report:
            intake.require(args.project_root and args.output and args.report, 'Both outputs and project root are required')
            for output in destinations(args.output, args.report, report['status'] == 'ready_for_task_intake'):
                artifacts.validate_artifact_path(output, args.project_root.absolute(), repository_root=intake.REPO)
        if args.publish:
            intake.require(args.project_root and args.output and args.report, 'Publication requires project root and both outputs')
            intake.require(args.publication_bytes is not None and 0 < args.publication_bytes <= MAX_PUBLICATION_BYTES,
                           'EBS publication requires a bounded byte length')
            raw = sys.stdin.buffer.read(args.publication_bytes)
            intake.require(len(raw) == args.publication_bytes, 'EBS publication frame is incomplete')
            files = publication_files(report, args.output, args.report, json.loads(raw))
            stage = 'artifact_persistence'
            publish_files(files, args.project_root.absolute())
            print(json.dumps({'status': 'published', 'artifact_count': len(files)}))
        else:
            print(json.dumps(report))
        return 0
    except (ValueError, OSError, UnicodeError, KeyboardInterrupt) as error:
        if isinstance(error, KeyboardInterrupt) and stage != 'artifact_persistence':
            raise
        failure = intake.failure(error, stage)
        if stage == 'artifact_persistence' and isinstance(error, (OSError, KeyboardInterrupt)):
            failure['failure_class'] = 'artifact_persistence'
            failure['message'] = 'Publication failed. Retry with new output paths. Completed files may remain from this attempt.'
        print(json.dumps(failure))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
