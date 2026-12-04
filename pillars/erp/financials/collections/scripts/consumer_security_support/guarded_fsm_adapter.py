"""Contain the existing task runtime; no package/business engine is implemented here."""
from __future__ import annotations
import argparse
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import io
import json
import re
from pathlib import Path
from types import SimpleNamespace

OUTPUTS = frozenset({'report', 'output', 'blueprint_output', 'preview_output', 'requirements_output'})


def run_adapter(runtime, argv, *, project_id, repository_root=None):
    root = BINDING.root if repository_root is None else Path(repository_root)
    paths = load_component('loader_output_paths')
    try:
        with redirect_stderr(io.StringIO()):
            args = runtime.parse_args(argv)
    except SystemExit as error:
        if error.code == 0:
            raise
        raise ValueError('Invalid offline adapter arguments; use --help.') from None
    identities = {}
    for name, value in vars(args).items():
        if name not in OUTPUTS and isinstance(value, Path):
            canonical, identity = input_identity(value)
            identities[canonical] = (canonical, identity)
            setattr(args, name, canonical)
    if Path(args.contract) != BINDING.task_root / 'e2e-adapter.json':
        raise ValueError('The descriptor must belong to the selected task.')
    inputs = [value for name, value in vars(args).items()
              if name not in OUTPUTS and isinstance(value, Path)]
    def reference_inputs(value):
        if isinstance(value, dict):
            # Preserve the reference reader's denial/incomplete-evidence stop:
            # never open a denied receipt merely to preflight its filename.
            if ({'path', 'outcome'} <= value.keys() and value.get('outcome') == 'success'
                    and value.get('authorized') is True and value.get('complete') is True
                    and value.get('coverage') == 'all-visible-task-rows'):
                if not re.fullmatch(r'[0-9a-f]{64}', str(value.get('sha256', ''))):
                    raise ValueError('Reference receipts require a reviewed source fingerprint.')
                path = Path(value['path'])
                if not path.is_absolute():
                    raise ValueError('Reference receipts require canonical absolute source paths.')
                canonical, identity = input_identity(path)
                archive_paths(canonical)
                identities[canonical] = (canonical, identity)
            for child in value.values():
                reference_inputs(child)
        elif isinstance(value, list):
            for child in value:
                reference_inputs(child)
    for path in inputs:
        if path.suffix.lower() == '.zip':
            require_task_package(path)
        elif path.suffix.lower() == '.json':
            reference_inputs(json.loads(path.read_text(encoding='utf-8')))

    def unchanged():
        if any(input_identity(path) != identity for path, identity in identities.items()):
            raise ValueError('A selected input changed; prepare fresh evidence.')

    outputs = {name: value for name, value in vars(args).items()
               if name in OUTPUTS and isinstance(value, Path)}
    if args.command == 'determinism':
        outputs['determinism'] = (root / 'project' / project_id /
            'artifacts/pillars/erp/financials/collections' / BINDING.slug / 'determinism/scratch.anchor')
    plan = paths.OfflineOutputs(root, project_id, outputs, inputs)
    actual = {name: plan.actual(name) for name in outputs}
    by_path = {path: name for name, path in actual.items()}
    json_name = next(name for name in ('_write_new_json', '_create_json', '_write_json')
                     if hasattr(runtime, name))
    old_json, old_candidate = getattr(runtime, json_name), runtime._write_candidate
    old_determinism = runtime.determinism_check
    old_tempfile = runtime.tempfile
    scratch_active = False
    scratch_paths = {}

    def write_json(path, value, **kwargs):
        unchanged()
        name = by_path[Path(path)]
        def writer(filename):
            old_json(filename, value, **kwargs)
            return filename
        return plan.write_file(name, writer)

    def write_candidate(template, baseline, contract, rows, path):
        unchanged()
        if scratch_active:
            path = Path(path)
            directory = plan.directories['determinism'].path
            if path.parent != directory or path.name not in {'candidate-a.zip', 'candidate-b.zip'}:
                raise ValueError('Unexpected determinism artifact destination.')
            return old_candidate(template, baseline, contract, rows, Path(path.name))
        name = by_path[Path(path)]
        def writer(filename):
            old_candidate(template, baseline, contract, rows, filename)
            return filename
        return plan.write_file(name, writer)

    def determinism(*arguments):
        # Preserve the task's NO_OP and all native validation semantics. Only
        # supply a pinned project scratch directory instead of a system temp.
        nonlocal scratch_active
        unchanged()
        with plan.pinned('determinism') as directory:
            @contextmanager
            def scratch(*args, **kwargs):
                yield str(directory.path)
            runtime.tempfile = SimpleNamespace(TemporaryDirectory=scratch)
            scratch_active = True
            try:
                result = old_determinism(*arguments)
                for name in ('candidate-a.zip', 'candidate-b.zip'):
                    path = directory.path / name
                    if path.is_file():
                        scratch_paths[name] = str(path)
                return result
            finally:
                scratch_active = False
                runtime.tempfile = old_tempfile

    command = [args.command]
    for name, value in vars(args).items():
        if name == 'command' or value is None:
            continue
        value = actual.get(name, value)
        command.extend(['--' + name.replace('_', '-'), str(value).lower() if isinstance(value, bool) else str(value)])
    stdout, stderr = io.StringIO(), io.StringIO()
    try:
        setattr(runtime, json_name, write_json)
        runtime._write_candidate = write_candidate
        runtime.determinism_check = determinism
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = runtime.main(command)
        unchanged()
        try:
            result = json.loads(stdout.getvalue() or stderr.getvalue())
            if not isinstance(result, dict):
                raise ValueError()
        except ValueError:
            status = 2
            result = {'status': 'FAIL', 'failure_class': 'artifact_persistence',
                      'message': 'The runtime returned no structured outcome; retain partial artifacts.'}
        result['guardedArtifactPaths'] = {name: str(path) for name, path in actual.items() if path.is_file()}
        if scratch_paths:
            result['guardedDeterminismArtifacts'] = scratch_paths
        print(json.dumps(result, indent=2, sort_keys=True))
        return status
    finally:
        setattr(runtime, json_name, old_json)
        runtime._write_candidate = old_candidate
        runtime.determinism_check = old_determinism
        runtime.tempfile = old_tempfile
        plan.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--project-id', required=True)
    parser.add_argument('adapter_arguments', nargs=argparse.REMAINDER)
    try:
        with redirect_stderr(io.StringIO()):
            options = parser.parse_args(argv)
        arguments = options.adapter_arguments
        if arguments[:1] == ['--']:
            arguments = arguments[1:]
        return run_adapter(load_runtime(), arguments, project_id=options.project_id)
    except SystemExit as error:
        return 0 if error.code == 0 else 2
    except Exception:
        print('Collections offline preparation stopped [input_validation/artifact_persistence]; no retry was attempted.')
        return 2
