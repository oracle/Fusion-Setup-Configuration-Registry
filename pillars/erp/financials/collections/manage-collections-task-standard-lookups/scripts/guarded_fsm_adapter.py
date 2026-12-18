#!/usr/bin/env python3
"""Run this task's offline adapter with fixed identity and project outputs."""
from __future__ import annotations

import argparse
import importlib.util
import os
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[6]
TASK = Path(__file__).resolve().parents[1]
TASK_CODE = 'IEX_MANAGE_COLLECTIONS_TASK_STANDARD_LOOKUPS'
OUTPUT_FIELDS = frozenset({'report', 'output', 'blueprint_output', 'preview_output', 'requirements_output'})
INPUT_FIELDS = frozenset({'package', 'template', 'baseline', 'request', 'design', 'blueprint',
                          'requirements', 'before', 'current', 'forward_blueprint', 'candidate', 'export', 'prerequisites'})


class GuardError(ValueError):
    pass


def regular_input(value):
    raw = Path(value).absolute()
    if '..' in raw.parts or raw.resolve(strict=True) != raw:
        raise GuardError('Source must have a canonical path without linked components.')
    info = raw.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise GuardError('Source must be a single-link regular file.')
    return raw


def fixed_module(name, path):
    path = regular_input(path)
    if not path.is_relative_to(ROOT):
        raise GuardError('Provider must belong to the selected installation.')
    existing = sys.modules.get(name)
    if existing is not None:
        if (Path(getattr(existing, '__file__', '')).resolve() != path or
                Path(getattr(getattr(existing, '__spec__', None), 'origin', '')).resolve() != path):
            raise GuardError('Provider has a foreign cached origin.')
        return existing
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GuardError('Provider is unavailable.')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def project_root(project_id):
    if (not re.fullmatch(r'[a-z0-9][a-z0-9-]*', project_id) or project_id == '_template'):
        raise GuardError('Select one existing implementation project.')
    project = ROOT / 'project' / project_id
    if project.resolve(strict=True) != project or not (project / 'state/project-state.json').is_file():
        raise GuardError('Select one existing canonical implementation project.')
    return project


def run(runtime, paths, project, argv):
    paths._require_dedicated_process()
    options = runtime.parse_args(argv)
    contract = regular_input(options.contract)
    if contract != TASK / 'e2e-adapter.json':
        raise GuardError('Use only this task\'s fixed descriptor.')
    inputs = {'contract': contract}
    for field in INPUT_FIELDS:
        value = getattr(options, field, None)
        if value is not None:
            inputs[field] = regular_input(value)
    selected = {}
    for field in OUTPUT_FIELDS:
        value = getattr(options, field, None)
        if value is None:
            continue
        path = Path(value).absolute()
        if '..' in path.parts or not path.is_relative_to(project / 'artifacts'):
            raise GuardError('Offline outputs must belong to the selected project artifacts.')
        paths._component(path.name, 'Output filename')
        if path.exists() or path.is_symlink():
            raise GuardError('Output exists; select a fresh destination.')
        selected[field] = path
    if not selected:
        return runtime.main(argv)
    parents = {path.parent for path in selected.values()}
    names = [path.name for path in selected.values()]
    if len(parents) != 1 or len(names) != len(set(names)):
        raise GuardError('Select distinct outputs within one project artifact directory.')
    parent = parents.pop()
    # This task uses the delivered fixed-provider pinned-directory integration.
    directory = paths._StandardLookupsDestination(ROOT, parent)
    original = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    rewritten = list(argv)
    # Freeze canonical source paths before entering the pinned output directory.
    # These are the same checked files, not a second source read or transformation.
    for field, path in inputs.items():
        flag = '--' + field.replace('_', '-')
        if flag in rewritten:
            rewritten[rewritten.index(flag) + 1] = str(path)
        else:
            for index, value in enumerate(rewritten):
                if value.startswith(flag + '='):
                    rewritten[index] = flag + '=' + str(path)
                    break
    try:
        directory.verify_visible()
        for field, path in selected.items():
            flag = '--' + field.replace('_', '-')
            if flag not in rewritten:
                raise GuardError('Use native separated output-option arguments.')
            rewritten[rewritten.index(flag) + 1] = path.name
        os.fchdir(directory.run_fd)
        result = runtime.main(rewritten)
    finally:
        os.fchdir(original)
        os.close(original)
        try:
            contents = os.listdir(directory.run_fd)
            if contents:
                directory.published = True
            directory.verify_visible()
            if set(contents) - set(names):
                raise GuardError('The offline runtime produced an unexpected output.')
            for name in contents:
                info = os.stat(name, dir_fd=directory.run_fd, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise GuardError('An offline output is not a single regular file.')
            print('Offline evidence directory: ' + str(directory.path), file=sys.stderr)
        finally:
            directory.close()
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--project-id', required=True)
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    options = parser.parse_args(argv)
    args = options.arguments
    if args[:1] == ['--']:
        args = args[1:]
    if os.environ.get('FDOS_ROOT') and Path(os.environ['FDOS_ROOT']).resolve() != ROOT:
        raise GuardError('FDOS_ROOT selects another installation.')
    project = project_root(options.project_id)
    runtime = fixed_module('_standard_lookup_fsm_runtime', TASK / 'scripts/fsm_task_adapter.py')
    paths = fixed_module('_standard_lookup_fsm_paths', TASK / 'scripts/guarded_task_export.py')
    return run(runtime, paths, project, args)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception:
        print('Task-owned offline boundary failed; no external operation was attempted.', file=sys.stderr)
        raise SystemExit(2)
