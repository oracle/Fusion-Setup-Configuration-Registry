#!/usr/bin/env python3
"""Preferences-only offline preparation in pinned, selected-project directories.

No Fusion calls or token handling. The task's existing FSM runtime owns design,
package validation and reconciliation; this adapter owns its output boundary.
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import hashlib
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[6]
OUTPUTS = frozenset({'report', 'output', 'blueprint_output', 'preview_output', 'requirements_output'})


def local_module(name, filename):
    path = Path(__file__).resolve().with_name(filename)
    if path.resolve(strict=True) != path or not path.is_relative_to(ROOT):
        raise ValueError('Preferences helper must have its fixed trusted origin.')
    cached = sys.modules.get(name)
    if cached is not None:
        if (Path(getattr(cached, '__file__', '')).resolve() != path
                or Path(getattr(getattr(cached, '__spec__', None), 'origin', '')).resolve() != path):
            raise ValueError('Preferences helper has an unexpected origin.')
        return cached
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ValueError('Preferences helper is unavailable.')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def run_adapter(runtime, argv, *, project_id, repository_root=ROOT):
    paths = local_module('preferences_offline_output_paths', 'loader_output_paths.py')
    # Suppress parser error echo; successful help stays available without I/O.
    try:
        with redirect_stderr(io.StringIO()):
            args = runtime.parse_args(argv)
    except SystemExit as error:
        if error.code == 0:
            raise
        raise ValueError('Invalid offline adapter arguments; use --help.') from None
    outputs = {name: value for name, value in vars(args).items()
               if name in OUTPUTS and isinstance(value, Path)}
    if args.command == 'determinism':
        parent = Path(repository_root) / 'project' / project_id / 'artifacts/pillars/erp/financials/collections/manage-collections-preferences/determinism'
        outputs.update(determinism_first=parent/'candidate-a.zip', determinism_second=parent/'candidate-b.zip')
    inputs = [value for name, value in vars(args).items()
              if name not in OUTPUTS and isinstance(value, Path)]
    with_output = paths.OfflineOutputs(repository_root, project_id, outputs, inputs)
    old_json, old_candidate = runtime._write_json, runtime._write_candidate
    old_determinism = runtime.determinism_check
    actual = {name: with_output.actual(name) for name in outputs}
    names_by_path = {path: name for name, path in actual.items()}

    def json_write(path, value, *, new_only=False):
        name = names_by_path[Path(path)]
        def writer(filename):
            old_json(filename, value, new_only=True)
            return filename
        return with_output.write_file(name, writer)

    def candidate_write(template, baseline, contract, rows, path):
        name = names_by_path[Path(path)]
        def writer(filename):
            old_candidate(template, baseline, contract, rows, filename)
            return filename
        return with_output.write_file(name, writer)

    def determinism_check(contract, template, baseline, blueprint, requirements):
        # Keep native build/validation and byte equality; replace only scratch placement.
        for name in ('determinism_first', 'determinism_second'):
            runtime.build_candidate(contract, template, baseline, blueprint, requirements, actual[name])
        hashes = [hashlib.sha256(actual[name].read_bytes()).hexdigest()
                  for name in ('determinism_first', 'determinism_second')]
        return {'schemaVersion': runtime.SCHEMA_VERSION,
                'status': 'PASS' if hashes[0] == hashes[1] else 'FAIL',
                'firstSha256': hashes[0], 'secondSha256': hashes[1],
                'identicalBytes': hashes[0] == hashes[1]}

    command = [args.command]
    for name, value in vars(args).items():
        if name == 'command' or value is None:
            continue
        value = actual.get(name, value)
        command.extend(['--' + name.replace('_', '-'), str(value).lower() if isinstance(value, bool) else str(value)])
    stdout, stderr = io.StringIO(), io.StringIO()
    try:
        runtime._write_json, runtime._write_candidate = json_write, candidate_write
        runtime.determinism_check = determinism_check
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = runtime.main(command)
        # Runtime output is already its public JSON. Expose only guarded saved paths.
        text = stdout.getvalue() or stderr.getvalue()
        try:
            result = json.loads(text)
            if not isinstance(result, dict):
                raise ValueError('Expected a structured runtime outcome')
        except ValueError:
            status = 2
            result = {'status': 'FAIL', 'failure_class': 'artifact_persistence',
                      'message': 'Offline preparation stopped; existing inputs and partial outputs were retained.'}
        saved = {name: str(path) for name, path in actual.items() if path.is_file()}
        result['guardedArtifactPaths'] = saved
        print(json.dumps(result, indent=2, sort_keys=True))
        return status
    finally:
        runtime._write_json, runtime._write_candidate = old_json, old_candidate
        runtime.determinism_check = old_determinism
        with_output.close()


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
        runtime = local_module('preferences_offline_runtime', 'fsm_task_adapter.py')
        return run_adapter(runtime, arguments, project_id=options.project_id)
    except SystemExit as error:
        if error.code == 0:
            return 0
        print('Invalid Preferences offline guard arguments; use --help.', file=sys.stderr)
        return 2
    except Exception:
        print('Preferences offline preparation stopped [artifact_persistence]; no retry was attempted.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
