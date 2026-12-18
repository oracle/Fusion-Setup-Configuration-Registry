"""Identify Python for replaying an observed Create setup export. No auth or network."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import setup_source as source


def matching_interpreter(argv, expected_digest, candidates):
    """Keep the interpreter spelling in the digest while holding every argument fixed."""
    for candidate in dict.fromkeys(map(str, candidates)):
        if not Path(candidate).is_absolute():
            continue
        digest = hashlib.sha256(source.canonical([candidate, *argv[1:]])).hexdigest()
        if digest == expected_digest:
            return candidate
    raise source.SourceError(
        'None of the supplied Python executables matches the observed export. '
        'Supply the exact sys.executable path recorded when the export observer ran.'
    )


def select_python(repo, project, properties, environment, baseline, receipt, candidates):
    repo, project, properties = source.project_context(repo, project, properties, environment)
    baseline = source.baseline_check(repo, project, baseline, environment)
    receipt = source.safe(receipt)
    source.require(receipt.is_relative_to(project / 'artifacts'), 'Export observation must belong to the selected project.')
    observed = source.strict_json(receipt.read_bytes())
    source.require(
        observed.get('schemaVersion') == 'card-mapping-setup-export-observation-v1'
        and observed.get('outcome') == 'completion-observed'
        and observed.get('projectId') == project.name
        and observed.get('taskCode') == source.TASK
        and observed.get('environment') == environment
        and observed.get('artifact') == {'path': str(baseline), 'sha256': source.sha(baseline)},
        'Select the exact completed Create baseline and its export observation.',
    )
    selection = source.strict_json(source.checked_ref(project, observed['workflowSelection']).read_bytes())
    source.require(
        selection.get('approved') is True
        and selection.get('invocationSha256') == observed['invocationSha256']
        and selection.get('outputDirectory') == str(baseline.parent),
        'The approved export selection does not match the observation.',
    )
    argv = source.export_argv(
        repo=repo, project=project, properties=properties, output_directory=baseline.parent,
        wait_seconds=selection['waitSeconds'], poll_interval=selection['pollInterval'],
    )
    match = matching_interpreter(argv, observed['invocationSha256'], candidates)
    source.require(
        Path(match).is_file() and os.access(match, os.X_OK),
        'The Python executable recorded by the observer is unavailable.',
    )
    return match


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'project', 'properties', 'baseline', 'receipt'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument(
        '--candidate-python', type=Path, action='append', default=[],
        help='An available Python executable to compare with the export invocation. Repeat for multiple runtimes.',
    )
    args = parser.parse_args()
    try:
        matched = select_python(
            args.repo, args.project, args.properties, args.environment, args.baseline, args.receipt,
            [sys.executable, *args.candidate_python],
        )
    except source.SourceError as exc:
        print(json.dumps({'status': 'blocked', 'message': str(exc)}))
        return 2
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print(json.dumps({'status': 'blocked', 'message': 'The export observation or selection is unreadable or invalid.'}))
        return 2
    print(json.dumps({'status': 'invocation_matched', 'pythonExecutable': matched}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
