#!/usr/bin/env python3
"""Resolve Fast Formula authoring context for Codex; never generate or load code."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

TYPE_PATH = '/hcmRestApi/resources/latest/fastFormulaTypesLOV'
TEMPLATE_PATH = '/hcmRestApi/redwood/11.13.18.05/fastFormulaAssistants/templates'


class ContextError(ValueError):
    def __init__(self, message, failure_class='input_validation'):
        super().__init__(message)
        self.failure_class = failure_class


def require(condition, message, failure_class='input_validation'):
    if not condition:
        raise ContextError(message, failure_class)


def text(value, field):
    require(isinstance(value, str) and bool(value.strip()), f'{field} must be nonempty text')
    return value


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False))


def rows(value):
    result = value if isinstance(value, list) else value.get('items') if isinstance(value, dict) else None
    require(isinstance(result, list) and all(isinstance(row, dict) for row in result),
            'Expected an array or an items collection', 'catalog_or_metadata_mismatch')
    return result


def requirements(value):
    require(isinstance(value, dict), 'Requirements must be a JSON object')
    text(value.get('message'), 'message')
    text(value.get('formula_type'), 'formula_type')
    if 'template_code' in value:
        text(value['template_code'], 'template_code')
    if 'editor_code' in value:
        require(isinstance(value['editor_code'], str), 'editor_code must be text')
    return value


def resolve_type(catalog, name):
    matches = [row for row in rows(catalog) if row.get('FormulaTypeName') == name]
    require(len(matches) == 1, 'Formula Type must match exactly one LOV row', 'catalog_or_metadata_mismatch')
    row = matches[0]
    require(isinstance(row.get('FormulaTypeId'), (int, str)) and not isinstance(row['FormulaTypeId'], bool)
            and str(row['FormulaTypeId']).isdigit(), 'LOV FormulaTypeId must be numeric',
            'catalog_or_metadata_mismatch')
    return row


def select_template(catalog, formula_type, code=None):
    candidates = [row for row in rows(catalog)
                  if row.get('active_flag') == 'Y' and row.get('systemprompt_flag') == 'N'
                  and row.get('formula_type_id') is not None
                  and str(row['formula_type_id']) == str(formula_type['FormulaTypeId'])
                  and row.get('formula_type_name') == formula_type['FormulaTypeName']]
    if code is not None:
        require(sum(row.get('template_code') == code for row in rows(catalog)) == 1,
                'template_code must identify one catalog row', 'catalog_or_metadata_mismatch')
        candidates = [row for row in candidates if row.get('template_code') == code]
    elif not candidates:
        return None
    require(len(candidates) == 1, 'Select exactly one active compatible template; supply template_code if ambiguous',
            'catalog_or_metadata_mismatch')
    selected = candidates[0]
    text(selected.get('template_code'), 'template.template_code')
    text(selected.get('code'), 'template.code')
    require(type(selected.get('object_version_number')) is int and selected['object_version_number'] > 0,
            'Template version must be a positive integer', 'catalog_or_metadata_mismatch')
    require(selected.get('rule') is None or isinstance(selected['rule'], str), 'Template rule must be text or null')
    return selected


def prepare(request, type_catalog, template_catalog, language, language_source, language_version):
    request = requirements(request)
    kind = resolve_type(type_catalog, request['formula_type'])
    template = select_template(template_catalog, kind, request.get('template_code'))
    text(language, 'language specification')
    text(language_source, 'language specification source')
    text(language_version, 'language specification version')
    return {
        'status': 'context_prepared',
        'generation_engine': 'current_codex_session',
        'requirements': request,
        'formula_type': {'id': kind['FormulaTypeId'], 'name': kind['FormulaTypeName']},
        'template': {'code': template['template_code'], 'source': template['code'],
                     'additional_rules': template.get('rule') or '',
                     'version': template['object_version_number'], 'sha256': fingerprint(template)} if template else None,
        'template_selection': {'status': 'selected' if template else 'not_available',
                               'required': False},
        'generation_mode': 'with_template' if template else 'language_specification_and_requirements',
        'warnings': [] if template else ['No active compatible template; author from language specification, resolved type contract and requirements.'],
        'language_specification': {'text': language, 'source': language_source,
                                   'version': language_version, 'sha256': digest(language)},
        'checks': {stage: 'not_run' for stage in ('generation', 'review', 'import', 'compilation', 'business_validation')},
    }


def service_language(catalog):
    """Language rows and starter templates come from the same service catalog."""
    prompts = [row for row in rows(catalog)
               if row.get('active_flag') == 'Y' and row.get('systemprompt_flag') == 'Y']
    require(bool(prompts), 'Template service returned no active language-specification rows',
            'catalog_or_metadata_mismatch')
    ids = []
    for row in prompts:
        text(row.get('code'), 'language row code')
        require(type(row.get('sort_order')) is int, 'Language row sort_order must be an integer',
                'catalog_or_metadata_mismatch')
        identity = row.get('template_id')
        require(isinstance(identity, (int, str)) and not isinstance(identity, bool) and str(identity).isdigit(),
                'Language row template_id must be numeric', 'catalog_or_metadata_mismatch')
        ids.append(int(identity))
    require(len(set(ids)) == len(ids), 'Duplicate language-specification rows', 'catalog_or_metadata_mismatch')
    prompts.sort(key=lambda row: (row['sort_order'], int(row['template_id'])))
    return '\n\n'.join(row['code'] for row in prompts), TEMPLATE_PATH, fingerprint(prompts)


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def repository():
    for parent in Path(__file__).resolve().parents:
        if (parent / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py').is_file():
            return parent
    raise ContextError('Cannot locate the shared REST client')


def fetch_collection(client, properties, endpoint, query, destination):
    """Core client owns OAuth and origin checks; no token is read here."""
    collected, offset, seen = [], 0, set()
    for page in range(1000):
        target = destination / f'page-{page:04d}.json'
        command = [sys.executable, str(client), endpoint, '--properties', str(properties),
                   '--method', 'GET', '--header', 'REST-Framework-Version=9',
                   '--timeout', '60', '--callback-timeout', '120', '--no-open-browser', '--output', str(target)]
        for key, value in {**query, 'limit': '500', 'offset': str(offset)}.items():
            command.extend(['--query', f'{key}={value}'])
        try:
            result = subprocess.run(command, capture_output=True, timeout=240, check=False)
        except subprocess.TimeoutExpired:
            raise ContextError('Core REST client timed out; reconcile authentication before retry', 'process_timeout') from None
        require(result.returncode == 0, 'Core REST client failed; diagnose through its selected workflow',
                'transport_or_environment')
        value = read_json(target)
        batch = rows(value)
        collected.extend(batch)
        if isinstance(value, list) or value.get('hasMore') is False:
            return collected
        require(type(value.get('hasMore')) is bool, 'Collection hasMore must be boolean', 'fusion_api_error')
        require(bool(batch), 'Empty page with hasMore=true', 'fusion_api_error')
        marker = fingerprint(batch)
        require(marker not in seen, 'Collection repeated a page; pagination did not advance', 'fusion_api_error')
        seen.add(marker)
        offset += len(batch)
    raise ContextError('Pagination exceeded 1000 pages', 'process_timeout')


def output_directory(project, output):
    project, output = project.resolve(), output.resolve()
    require((project / 'state/project-state.json').is_file(), 'Use an initialized project workspace')
    require(project.name != '_template', 'The template workspace is not an implementation project')
    require(output.is_relative_to(project / 'artifacts'), 'Output must be inside the selected project artifacts')
    require(not output.exists(), 'Output directory exists; choose a new version', 'artifact_persistence')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--requirements', type=Path, required=True, help='JSON with message, formula_type, optional template_code/editor_code')
    parser.add_argument('--live', action='store_true', required=True, help='Execute routed GET discovery through the core client')
    parser.add_argument('--properties', type=Path, help='Selected trusted FSCR environment profile')
    parser.add_argument('--environment', help='Selected environment alias recorded in evidence')
    parser.add_argument('--project-dir', type=Path)
    parser.add_argument('--output-dir', type=Path, help='New version directory inside project artifacts')
    parser.add_argument('--dry-run', action='store_true', help='Validate local inputs and show plan; no calls or files written')
    args = parser.parse_args()
    destination = None
    stage = 'input_validation'
    try:
        request = requirements(read_json(args.requirements))
        require(args.properties and args.properties.is_file() and args.environment
                and args.project_dir and args.output_dir,
                'Live discovery requires properties, environment, initialized project and new output directory')
        destination = output_directory(args.project_dir, args.output_dir)
        client = repository() / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'
        if args.dry_run:
            print(json.dumps({'status': 'planned', 'live_operation_executed': False,
                              'environment': args.environment,
                              'operations': [TYPE_PATH, TEMPLATE_PATH],
                              'generation_engine': 'current_codex_session'}, indent=2))
            return 0
        destination.mkdir(parents=True, exist_ok=False, mode=0o700)
        stage = 'catalog_resolution'
        for name in ('types', 'templates'):
            (destination / name).mkdir(mode=0o700)
        types = fetch_collection(client, args.properties, TYPE_PATH, {'onlyData': 'true'}, destination / 'types')
        kind = resolve_type(types, request['formula_type'])
        # Fetch the whole catalog: filtering by Formula Type would omit global language rows.
        templates = fetch_collection(client, args.properties, TEMPLATE_PATH, {}, destination / 'templates')
        bundle = prepare(request, types, templates, *service_language(templates))
        bundle.update({'environment': args.environment, 'live_operation_executed': args.live,
                       'prepared_at': datetime.now(timezone.utc).isoformat(),
                       'catalog_origin': 'live'})
        stage = 'artifact_persistence'
        with (destination / 'context.json').open('x', encoding='utf-8') as stream:
            json.dump(bundle, stream, indent=2, ensure_ascii=False)
        print(json.dumps({'status': 'context_prepared', 'context_file': str(destination / 'context.json')}))
        return 0
    except (ContextError, OSError, ValueError, TypeError):
        error = sys.exc_info()[1]
        diagnostic = {'status': 'blocked', 'stage': stage,
                      'failure_class': getattr(error, 'failure_class', 'artifact_persistence' if stage == 'artifact_persistence' else 'input_validation'),
                      'message': str(error) if isinstance(error, ContextError) else 'Unable to read, decode or persist context artifacts',
                      'environment': args.environment,
                      'next_action': 'Correct inputs or diagnose the selected core client; do not proceed to generation or load'}
        if destination and destination.is_dir() and not (destination / 'diagnostic.json').exists():
            try:
                with (destination / 'diagnostic.json').open('x', encoding='utf-8') as stream:
                    json.dump(diagnostic, stream, indent=2)
            except OSError:
                pass
        print(json.dumps(diagnostic), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
