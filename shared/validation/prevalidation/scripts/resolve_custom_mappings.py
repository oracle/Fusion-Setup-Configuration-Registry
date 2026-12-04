#!/usr/bin/env python3
"""Resolve custom catalog scope locally; never guess or query Fusion identities."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_REGISTRY = Path(__file__).resolve().parents[1] / 'references/custom-live-mappings.json'
KINDS = {'offering', 'functional_area', 'feature', 'task'}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def identity(kind, row):
    return {'kind': kind, 'code': row.get('TaskCode' if kind == 'task' else 'FeatureCode'),
            'offering_code': row.get('OfferingCode', ''),
            'functional_area_code': row.get('FunctionalAreaCode', '')}


def key(entity):
    if not isinstance(entity, dict) or set(entity) != {'kind', 'code', 'offering_code', 'functional_area_code'}:
        raise ValueError('mapping identity requires kind, code, offering_code and functional_area_code')
    if entity['kind'] not in KINDS or not isinstance(entity['code'], str) or not entity['code'].strip():
        raise ValueError('invalid mapping kind or code')
    if any(not isinstance(entity[field], str) for field in ('offering_code', 'functional_area_code')):
        raise ValueError('mapping context must contain string codes')
    return tuple(entity[field] for field in ('kind', 'code', 'offering_code', 'functional_area_code'))


def inventory(catalog_root):
    """Include non-CUSTOM_ overrides and native tasks associated with custom scope."""
    root = Path(catalog_root)
    found = {}
    for kind, name in [('offering', 'Offerings_catalog.json'),
                       ('functional_area', 'Functional_areas_catalog.json'), ('task', 'setupTasksAll.json')]:
        effective = read(root / 'effective' / name)['items']
        custom_path = root / 'custom' / name
        custom = read(custom_path)['items'] if custom_path.exists() else []
        custom_codes = {identity(kind, row)['code'] for row in custom}
        for row in effective:
            row_kind = 'feature' if row.get('FeatureType') == 'FEATURE' else kind
            entity = identity(row_kind, row)
            if (entity['code'] in custom_codes or str(entity['code']).startswith('CUSTOM_')
                    or row.get('CustomCodeOverride') is True or row.get('isCustom') is True
                    or row.get('Classification') == 'CUSTOM'):
                found[key(entity)] = entity
        if kind == 'task':
            associations = root / 'custom/Existing_task_associations.json'
            if associations.exists():
                effective_codes = {row['TaskCode'] for row in effective}
                for row in read(associations)['items']:
                    if row['TaskCode'] in effective_codes:
                        entity = identity('task', row)
                        found[key(entity)] = entity
    hierarchy_path = root / 'effective/offering-functional-area-task-catalog.json'
    if hierarchy_path.exists():
        custom_offerings = {e['code'] for e in found.values() if e['kind'] == 'offering'}
        custom_areas = {e['code'] for e in found.values() if e['kind'] in {'functional_area', 'feature'}}
        custom_tasks = {e['code'] for e in found.values() if e['kind'] == 'task'}
        for offering_code, offering in read(hierarchy_path)['offerings'].items():
            custom_offering = offering_code in custom_offerings or offering.get('isCustom') is True
            for area_code, area in offering.get('functionalAreas', {}).items():
                custom_context = custom_offering or area_code in custom_areas or area.get('isCustom') is True
                if custom_context:
                    entity = dict(kind='functional_area', code=area_code,
                                  offering_code=offering_code, functional_area_code='')
                    found[key(entity)] = entity
                for task in area.get('tasks', []):
                    code = task['taskShortName']
                    if custom_context or code in custom_tasks or task.get('isCustom') is True:
                        entity = dict(kind='task', code=code, offering_code=offering_code,
                                      functional_area_code=area_code)
                        found[key(entity)] = entity
    return [found[k] for k in sorted(found)]


def validate_registry(registry):
    if not isinstance(registry, dict) or set(registry) != {'schema_version', 'owner', 'entries'}:
        raise ValueError('registry requires schema_version, owner and entries')
    if registry['schema_version'] != '1.0' or not isinstance(registry['owner'], str) or not registry['owner'].strip():
        raise ValueError('registry requires version 1.0 and an owner')
    if not isinstance(registry['entries'], list):
        raise ValueError('registry entries must be an array')
    for entry in registry['entries']:
        if not isinstance(entry, dict) or set(entry) != {'identity', 'mode', 'targets', 'owner', 'source', 'rationale'}:
            raise ValueError('invalid mapping entry fields')
        key(entry['identity'])
        if entry['mode'] not in {'mapped', 'organization_only', 'unresolved'}:
            raise ValueError('unsupported mapping mode')
        if any(not isinstance(entry[f], str) or not entry[f].strip() for f in ('owner', 'source', 'rationale')):
            raise ValueError('mapping needs owner, authoritative source and rationale')
        if not isinstance(entry['targets'], list) or bool(entry['targets']) != (entry['mode'] == 'mapped'):
            raise ValueError('only mapped entries require nonempty live targets')
        seen = set()
        for target in entry['targets']:
            if not isinstance(target, dict) or not target or set(target) - {'offering_code', 'functional_area_code', 'feature_code', 'task_code'}:
                raise ValueError('invalid live target')
            if any(not isinstance(v, str) or not v.strip() for v in target.values()):
                raise ValueError('live target codes must be nonempty strings')
            required = {'offering': 'offering_code', 'functional_area': 'functional_area_code',
                        'feature': 'feature_code', 'task': 'task_code'}[entry['identity']['kind']]
            if required not in target or 'offering_code' not in target:
                raise ValueError('live target must preserve offering and mapped entity context')
            signature = tuple(sorted(target.items()))
            if signature in seen:
                raise ValueError('duplicate live target')
            seen.add(signature)


def resolve(entities, registry):
    validate_registry(registry)
    indexed = {}
    for entry in registry['entries']:
        indexed.setdefault(key(entry['identity']), []).append(entry)
    results = []
    for entity in entities:
        matches = indexed.get(key(entity), [])
        result = {'fscr_identity': entity, 'live_targets': [], 'owner': registry['owner'],
                  'status': 'REVIEW NEEDED', 'mapping_status': 'missing',
                  'review_reason': 'framework_limitation',
                  'next_action': 'FSCR support must record an authoritative scoped mapping or organization-only rule.'}
        if len(matches) > 1:
            result['mapping_status'] = 'ambiguous'
            result['next_action'] = 'FSCR support must reconcile conflicting mapping entries before checking this scope.'
        elif matches:
            entry = matches[0]
            result.update(owner=entry['owner'], source=entry['source'], rationale=entry['rationale'],
                          mapping_status=entry['mode'])
            if entry['mode'] != 'unresolved':
                result.update(status='RESOLVED', live_targets=entry['targets'], review_reason=None,
                              next_action='Use declared live targets for supported reads only.' if entry['targets'] else
                              'Skip the direct native-identity check for this grouping; resolve its selected children separately.')
        results.append(result)
    return {'schema_version': '1.0', 'coverage_complete': all(r['status'] == 'RESOLVED' for r in results),
            'custom_identity_count': len(results), 'results': results}


def findings(resolution):
    """Report-ready required findings; a mapping decision never proves live readiness."""
    checks = []
    for row in resolution['results']:
        if row['status'] == 'RESOLVED':
            continue
        checks.append({
            'check_name': 'Custom scope mapping: ' + row['fscr_identity']['code'],
            'category': 'catalog_readiness', 'status': 'REVIEW NEEDED', 'required': True,
            'review_reason': 'framework_limitation',
            'implementation_message': 'The selected capability could not be mapped to its Fusion setup context.',
            'recommended_remediation': 'Ask FSCR support to resolve the selected custom scope, or explicitly override this finding with availability unverified.',
            'support_action': row['next_action'] + ' Owner: ' + row['owner'],
            'failure_classification': 'catalog_or_metadata_mismatch',
            'repository_evidence': [json.dumps(row, sort_keys=True)],
            'live_environment_evidence': [], 'artifact_references': [], 'external_identifiers': [],
            'notes': 'Framework mapping gap; not evidence of a disabled feature or missing registration.',
            'custom_mapping_identity': row['fscr_identity'],
        })
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog-root', type=Path, default=ROOT / 'knowledge/setup-task-catalog')
    parser.add_argument('--registry', type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument('--selection', type=Path, help='Optional JSON array of exact selected custom identities')
    parser.add_argument('--dry-run', action='store_true', help='Validate and resolve locally; no writes (the default)')
    args = parser.parse_args()
    try:
        entities = inventory(args.catalog_root)
        registry = read(args.registry)
        coverage = resolve(entities, registry)
        if args.selection:
            selected = read(args.selection)
            if not isinstance(selected, list):
                raise ValueError('selection must be an array of identities')
            available = {key(entity) for entity in entities}
            if any(key(entity) not in available for entity in selected):
                raise ValueError('selection contains an unknown custom identity')
            result = resolve(selected, registry)
            result['catalog_coverage_complete'] = coverage['coverage_complete']
        else:
            result = coverage
        result['checks'] = findings(result)
        print(json.dumps(result, indent=2))
        return 0 if result['coverage_complete'] else 2
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps({'status': 'failed', 'failure_class': 'input_validation', 'message': str(error)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
