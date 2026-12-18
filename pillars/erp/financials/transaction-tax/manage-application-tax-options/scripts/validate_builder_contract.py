#!/usr/bin/env python3
"""Validate the explicit ATO task profile using the installed builder's public CLIs.

Offline only. This prints a result; it creates no report or candidate artifact.
The chosen builder installation is a host/developer input, never a CSV value.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

TASK_ROOT = Path(__file__).resolve().parents[1]
PROFILE = TASK_ROOT / 'references/builder-contract/profile.json'
TASK_CODE = 'ZX_MANAGE_APPLICATION_TAX_OPTIONS'
TOOLS = {'adapter': 'validate_fsm_task_adapter.py', 'catalog': 'validate_fsm_test_catalog.py'}


def regular_child(root, relative):
    path = root / relative
    cursor = root
    for part in Path(relative).parts:
        if part in {'.', '..'}:
            raise ValueError('Contract paths must remain within their declared root')
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError('Contract/tool path must not contain symbolic links')
    if not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError('Contract/tool must be a regular contained file')
    return path


def checked_schemas(builder):
    profile_path = regular_child(TASK_ROOT, PROFILE.relative_to(TASK_ROOT))
    profile = json.loads(profile_path.read_text(encoding='utf-8'))
    if not isinstance(profile, dict) or profile.get('profileVersion') != 1 or profile.get('taskCode') != TASK_CODE:
        raise ValueError('Unsupported or mismatched task builder profile')
    result = {}
    for kind in TOOLS:
        record = profile['schemas'][kind]
        upstream = regular_child(builder, record['upstreamSchema'])
        local = regular_child(TASK_ROOT, record['schema'])
        if hashlib.sha256(upstream.read_bytes()).hexdigest() != record['upstreamSha256']:
            raise ValueError('Installed base schema changed; review and regenerate the task profile')
        if hashlib.sha256(local.read_bytes()).hexdigest() != record['sha256']:
            raise ValueError('Task schema differs from its recorded profile')
        expected = copy.deepcopy(json.loads(upstream.read_text(encoding='utf-8')))
        if 'classification' in expected['required']:
            expected['required'].remove('classification')
        del expected['properties']['classification']
        expected['$id'], expected['title'] = record['id'], record['title']
        if json.loads(local.read_text(encoding='utf-8')) != expected:
            raise ValueError('Task profile changes constraints beyond the generated root metadata')
        result[kind] = local
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--builder-root', type=Path, required=True)
    parser.add_argument('--adapter', type=Path, default=TASK_ROOT / 'e2e-adapter.json')
    parser.add_argument('--catalog', type=Path, default=TASK_ROOT / 'e2e-test-catalog.json')
    parser.add_argument('--probe-runtime', action='store_true')
    args = parser.parse_args(argv)
    try:
        builder = args.builder_root.expanduser().resolve(strict=True)
        schemas = checked_schemas(builder)
        for artifact in (args.adapter, args.catalog):
            document = json.loads(artifact.read_text(encoding='utf-8'))
            if (not isinstance(document, dict) or not isinstance(document.get('task'), dict)
                    or document['task'].get('code') != TASK_CODE):
                raise ValueError('Artifacts must belong to this exact Application Tax Options task')
        env = os.environ.copy()
        for name in ('PYTHONPATH', 'PYTHONHOME', 'PYTHONSTARTUP'):
            env.pop(name, None)
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        results = {}
        for kind, tool in TOOLS.items():
            script = regular_child(builder, Path('scripts') / tool)
            artifact = args.adapter if kind == 'adapter' else args.catalog
            cmd = [sys.executable, '-E', '-s', '-B', str(script), str(artifact),
                   '--schema', str(schemas[kind])]
            if kind == 'adapter':
                cmd += ['--task-root', str(TASK_ROOT)]
                if args.probe_runtime:
                    cmd.append('--probe-runtime')
            else:
                cmd += ['--adapter', str(args.adapter)]
            child = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
            try:
                result = json.loads(child.stdout)
            except ValueError:
                raise ValueError('Installed builder validator did not return a valid JSON result') from None
            if child.returncode not in (0, 1):
                raise ValueError('Installed builder validator failed to execute')
            result['exitCode'] = child.returncode
            results[kind] = result
        valid = all(r.get('valid') is True and r['exitCode'] == 0 for r in results.values())
        print(json.dumps({'status': 'PASS' if valid else 'BLOCKED', 'valid': valid,
                          'profileId': 'application-tax-options-builder-contract-v1',
                          'validationMode': 'explicit_task_owned_schema',
                          'defaultSchemaCompatibilityClaimed': False,
                          'allOtherBaseConstraintsPreserved': True,
                          'results': results}, indent=2))
        return 0 if valid else 1
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print(json.dumps({'status': 'BLOCKED', 'valid': False,
                          'reason': 'Builder profile/tool validation failed; inspect the selected installation and task contract'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
