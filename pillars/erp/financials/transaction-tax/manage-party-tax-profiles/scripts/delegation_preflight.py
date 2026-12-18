#!/usr/bin/env python3
"""Offline preconditions for this PTP task's declared central handoffs.

Does not import central providers, authenticate, build a generic launcher or
execute the handoff. The caller must preserve the checked paths/runtime.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

import fsm_task_adapter as adapter

TASK_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = TASK_ROOT.parents[4]
TASK_CODE = 'ORA_ZX_MANAGE_PARTY_TAX_PROFILES'
HELPERS = {
    'fsm-export': 'shared/setup-export/task-level-export/scripts/export_setup_task_csv.py',
    'rest-read': 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py',
    'third-party-sample': 'core/data-loader/scripts/generate_sample_dat.py',
    'loader-import': 'core/data-loader/scripts/upload_and_initiate.py',
    'loader-status': 'core/data-loader/scripts/get_data_load_info.py',
}
OVERRIDES = ('PYTHONPATH', 'PYTHONHOME', 'PYTHONSTARTUP', 'NODE_OPTIONS', 'NODE_PATH',
             'DATA_LOADER_ARTIFACT_NODE', 'DATA_LOADER_ARTIFACT_NODE_MODULES')


def directory(path: Path, *, private=False) -> Path:
    path = adapter._absolute_path(path)
    # Reuse the task's no-follow descriptor walk; this sentinel is never created.
    with adapter._file_parent(path / '.ptp-preflight-sentinel', create=False) as (fd, _):
        info = os.fstat(fd)
        if private and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077):
            raise adapter.AdapterError('PTP run/cache parent must be private to the current OS user.')
    return path


def new_output(path: Path, workspace: Path) -> Path:
    path = adapter._absolute_path(path)
    if path == workspace or not path.is_relative_to(workspace):
        raise adapter.AdapterError('PTP delegated output must be within the selected workspace.')
    directory(path.parent, private=True)
    if os.path.lexists(path):
        raise adapter.AdapterError('PTP delegated output already exists; select a fresh run destination.')
    return path


def trusted_helper(operation: str, expected_sha256: str) -> dict:
    if not re.fullmatch(r'[a-fA-F0-9]{64}', expected_sha256):
        raise adapter.AdapterError('A reviewed SHA-256 is required for the selected public PTP helper.')
    path = REPO_ROOT / HELPERS[operation]
    with adapter._file_parent(path, create=False) as (fd, name):
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o022:
            raise adapter.AdapterError('Selected PTP helper must be a regular, non-linked, protected source file.')
    raw = adapter._read_bytes(path)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256.lower():
        raise adapter.AdapterError('Selected PTP helper differs from the independently reviewed SHA-256.')
    return {'path': HELPERS[operation], 'sha256': digest}


def runtime_preflight(workspace: Path, project_id: str) -> dict:
    if not (sys.flags.ignore_environment and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise adapter.AdapterError('Start PTP preflight with the approved Python interpreter and -E -S -B.')
    if any(os.environ.get(name) for name in OVERRIDES):
        raise adapter.AdapterError('Remove caller Python/Node runtime overrides before the PTP handoff.')
    configured = os.environ.get('FDOS_ROOT')
    if configured and directory(Path(configured)) != REPO_ROOT:
        raise adapter.AdapterError('FDOS_ROOT differs from the reviewed PTP checkout.')
    if os.environ.get('FDOS_PROJECT_ID') not in (None, '', project_id):
        raise adapter.AdapterError('FDOS_PROJECT_ID differs from the selected PTP project.')
    if not sys.pycache_prefix:
        raise adapter.AdapterError('Use -X pycache_prefix=<fresh-private-cache-directory> for PTP preflight.')
    cache = directory(Path(sys.pycache_prefix), private=True)
    if not cache.is_relative_to(workspace) or cache == workspace or any(cache.iterdir()):
        raise adapter.AdapterError('PTP Python cache prefix must be an empty private directory inside the workspace.')
    return {'ignoreEnvironment': True, 'siteDisabled': True, 'bytecodeWritesDisabled': True,
            'emptyBytecodePrefix': str(cache), 'checkout': str(REPO_ROOT),
            'transitiveImportsVerified': False}


def preflight(args) -> dict:
    workspace = directory(args.workspace_root)
    project_id = workspace.name
    if not re.fullmatch(r'[A-Za-z0-9_-]+', project_id) or project_id == '_template':
        raise adapter.AdapterError('Select an implementation project, not a template or ambiguous project ID.')
    # The caller supplies the environment from the active workflow; no credential
    # properties or token contents are read by this offline helper.
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', args.environment):
        raise adapter.AdapterError('An explicit selected environment label is required.')
    runtime = runtime_preflight(workspace, project_id)
    helper = trusted_helper(args.operation, args.expected_helper_sha256)
    inputs = [adapter._absolute_path(p) for p in args.input]
    input_evidence = []
    for path in inputs:
        if (path.suffix.lower() == '.properties' or path.name.lower() in
                {'credentials.json', '.env', 'token.json'} or
                re.search(r'(?:_token|token[-_]cache)\.', path.name, re.IGNORECASE)):
            raise adapter.AdapterError('Credential properties and token caches are not PTP preflight source evidence.')
        raw = adapter._read_bytes(path)
        input_evidence.append({'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest()})
    files = [new_output(p, workspace) for p in args.output_file]
    folders = [new_output(p, workspace) for p in args.output_directory]
    report = new_output(args.report, workspace)
    if args.operation == 'rest-read':
        if len(files) != 1 or folders:
            raise adapter.AdapterError('PTP REST-read preflight requires exactly one saved-response file.')
    elif args.operation in {'fsm-export', 'third-party-sample', 'loader-status'}:
        if len(folders) != 1 or files:
            raise adapter.AdapterError('This PTP handoff requires exactly one explicit output directory.')
    elif files or folders:
        raise adapter.AdapterError('PTP loader import uses the central interactive session, not output-file approval handoffs.')
    if args.operation == 'loader-import' and len(inputs) < 2:
        raise adapter.AdapterError('PTP loader preflight requires the candidate and selected task-context inputs.')
    if args.operation == 'fsm-export' and not folders[0].is_relative_to(workspace / 'exports'):
        raise adapter.AdapterError('PTP FSM exports must remain in the selected project exports directory.')
    destinations = files + folders + [report]
    for index, path in enumerate(destinations):
        if any(path == other or path.is_relative_to(other) or other.is_relative_to(path)
               for other in destinations[:index]):
            raise adapter.AdapterError('PTP output/report paths must be distinct and must not contain one another.')
        if any(path == source or source.is_relative_to(path) for source in inputs):
            raise adapter.AdapterError('PTP outputs must preserve all selected source evidence.')
    result = {'schemaVersion': 1, 'taskCode': TASK_CODE, 'status': 'LOCAL_PREFLIGHT_PASS',
              'operation': args.operation, 'declaredEnvironment': args.environment,
              'workspaceRoot': str(workspace), 'projectId': project_id, 'helper': helper,
              'runtime': runtime, 'inputs': input_evidence,
              'outputFiles': list(map(str, files)), 'outputDirectories': list(map(str, folders)),
              'executionAuthorized': False, 'authenticationVerified': False,
              'providerWritesConfined': False,
              'limitations': ['Checks declared paths and selected helper source only.',
                             'Caller must bind the actual command, all implicit outputs and transitive helpers.',
                             'A protected quiescent checkout/workspace is required; this is not a sandbox.',
                             'Repeat after input/helper/path/runtime changes and immediately before handoff.']}
    result['bindingSha256'] = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
    # All checks finish before the sole write. Reuse exclusive, no-follow task I/O.
    with adapter.output_boundary(workspace):
        adapter._write_json(report, result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--operation', choices=HELPERS, required=True)
    parser.add_argument('--workspace-root', type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--expected-helper-sha256', required=True)
    parser.add_argument('--input', type=Path, action='append', default=[])
    parser.add_argument('--output-file', type=Path, action='append', default=[])
    parser.add_argument('--output-directory', type=Path, action='append', default=[])
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = preflight(args)
    except (adapter.AdapterError, OSError, ValueError):
        # No raw input, properties, credential values or exception payloads.
        print(json.dumps({'status': 'FAIL', 'failureClass': 'input_validation',
                          'message': 'PTP delegation preflight failed; check launch, selected paths and reviewed helper hash.'}), file=sys.stderr)
        return 2
    print(json.dumps({'status': result['status'], 'bindingSha256': result['bindingSha256'],
                      'report': str(args.report), 'executionAuthorized': False}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
