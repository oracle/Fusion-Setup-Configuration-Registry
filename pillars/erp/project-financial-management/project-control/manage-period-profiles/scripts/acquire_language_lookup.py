#!/usr/bin/env python3
"""Acquire the complete target language catalog through the public core REST CLI (GET only)."""
import argparse
from artifact_io import write_private_bytes, read_private_bytes, read_private_text
from datetime import datetime, timezone
import json
from pathlib import Path
import os
import subprocess
import sys

from calendar_lookup import origin
from language_lookup import ENDPOINT, ACQUIRED_BY, checked_rows, LanguageLookupError
from qualify_export_evidence import inside

REPOSITORY = Path(__file__).resolve().parents[6]
CLIENT = REPOSITORY / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'
FIELDS = 'LanguageCode,Description,InstalledFlag,ActivationStatus'


def acquire(environment, directory, *, max_age=1800, runner=subprocess.run):
    origin(environment)
    if type(max_age) is not int or not 0 < max_age <= 1800:
        raise LanguageLookupError('LANGUAGE_LOOKUP_TIME_INVALID')
    captured = datetime.now(timezone.utc).isoformat()
    rows, offset = [], 0
    for page in range(100):
        command = [sys.executable, str(CLIENT), environment.rstrip('/') + ENDPOINT,
                   '--method', 'GET', '--header', 'REST-Framework-Version=9',
                   '--query', 'onlyData=true', '--query', 'fields=' + FIELDS,
                   '--query', 'limit=500', '--query', 'offset=' + str(offset)]
        try:
            result = runner(command, capture_output=True, text=True, timeout=180)
            if result.returncode:
                raise LanguageLookupError('LANGUAGE_LOOKUP_UNAVAILABLE')
            response = json.loads(result.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            raise LanguageLookupError('LANGUAGE_LOOKUP_UNAVAILABLE') from None
        if not isinstance(response, dict):
            raise LanguageLookupError('LANGUAGE_LOOKUP_INCOMPLETE')
        items = response.get('items')
        if (not isinstance(items, list) or type(response.get('hasMore')) is not bool
                or response.get('offset') != offset
                or type(response.get('count')) is not int or response['count'] != len(items)):
            raise LanguageLookupError('LANGUAGE_LOOKUP_INCOMPLETE')
        rows.extend(items)
        if not response['hasMore']:
            break
        if not items:
            raise LanguageLookupError('LANGUAGE_LOOKUP_INCOMPLETE')
        offset += len(items)
    else:
        raise LanguageLookupError('LANGUAGE_LOOKUP_INCOMPLETE')
    evidence = dict(endpoint=ENDPOINT, environment=environment,
                    acquiredBy=ACQUIRED_BY, capturedAt=captured,
                    maxAgeSeconds=max_age, complete=True, items=rows)
    checked_rows(evidence, environment)
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        project = args.project_root.absolute()
        if (project.parent.name != 'project' or project.name == '_template'
                or json.loads(read_private_text(inside(project/'state/project-state.json', project))).get('project_id') != project.name):
            raise LanguageLookupError('LANGUAGE_LOOKUP_PROJECT_INVALID')
        state = json.loads(read_private_text(inside(project/'state/project-state.json', project)))
        binding = state.get('runbook_control', {})
        if (binding.get('status') != 'active'
                or origin(binding.get('server_url', '')) != origin(args.environment)):
            raise LanguageLookupError('LANGUAGE_LOOKUP_TARGET_MISMATCH')
        output = inside(args.output, project/'artifacts')
        origin(args.environment)
        if output.exists() or not output.parent.is_dir():
            raise LanguageLookupError('LANGUAGE_LOOKUP_OUTPUT_CONFLICT')
        if args.dry_run:
            print(json.dumps(dict(status='planned', method='GET', endpoint=ENDPOINT,
                                  environment=args.environment, writes=False)))
            return 0
        evidence = acquire(args.environment, output.parent)
        write_private_bytes(output, (json.dumps(evidence, indent=2) + '\n').encode('utf-8'))
        print(json.dumps(dict(status='complete', output=str(output))))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps(dict(status='blocked', code=str(exc) if isinstance(exc, LanguageLookupError)
                              else 'LANGUAGE_LOOKUP_ARTIFACT_OR_INPUT_FAILURE')))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
