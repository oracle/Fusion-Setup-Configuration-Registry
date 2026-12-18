"""Render the offline Learning Resources editor and normalize its business draft.

This adapter never authenticates, resolves references, or submits a loader job.
"""
import argparse
import copy
import json
import re
from pathlib import Path

from learning_resource_template import (AREA, TemplateError, load_profiles,
    load_conditional_fields, effective_fields, _required, _convert_value)
from related_materials import material


def catalog(conditional=None):
    profiles = copy.deepcopy(load_profiles())
    if conditional:
        raw = json.loads(Path(conditional).read_text(encoding='utf-8-sig'))
        matches = [p for p in profiles.values() if p['resource'] == raw.get('resource')]
        if len(matches) != 1:
            raise TemplateError('Unknown conditional resource')
        p = matches[0]
        p['fields'] = effective_fields(p, load_conditional_fields(Path(conditional), p['resource']))
    return profiles


def validate_draft(draft, profiles):
    if not isinstance(draft, dict) or draft.get('schemaVersion') != '1.0':
        raise TemplateError('Expected Learning Resources draft schemaVersion 1.0')
    if draft.get('operation', 'create') != 'create':
        raise TemplateError('This editor supports creation intake only')
    if draft.get('resourceType') not in profiles:
        raise TemplateError('Unknown resource type')
    rows = draft.get('rows')
    if not isinstance(rows, list) or not rows or len(rows) > 1000:
        raise TemplateError('Provide 1 to 1000 resource rows')
    context = draft.get('context', {})
    if not isinstance(context, dict) or any(not isinstance(v, str) for v in context.values()):
        raise TemplateError('Context must contain text values')
    fields = {f['key']: f for f in profiles[draft['resourceType']]['fields']}
    ids = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id'] or row['id'] in ids:
            raise TemplateError('Every row needs a distinct ID')
        ids.add(row['id'])
        values = row.get('values', {})
        if not isinstance(values, dict) or set(values) - set(fields):
            raise TemplateError('Unmapped fields must be retained separately and resolved before import')
        if any(not isinstance(v, (str, int)) or isinstance(v, bool) for v in values.values()):
            raise TemplateError('Business values must be text or whole numbers')
        materials = row.get('materials', [])
        if not isinstance(materials, list):
            raise TemplateError('Related Materials must be a per-row list')
        for supplied in materials:
            if (not isinstance(supplied, dict)
                    or set(supplied) - {'kind', 'value', 'visibility', 'title', 'description'}
                    or supplied.get('kind') not in {'file', 'url'}
                    or not isinstance(supplied.get('value'), str)
                    or not supplied['value'].strip()
                    or any(not isinstance(v, str) for v in supplied.values())):
                raise TemplateError('Retain each material as a file or URL with text details')
    return draft


def normalize(draft, profiles):
    validate_draft(draft, profiles)
    profile = profiles[draft['resourceType']]
    rows = []
    unresolved = []
    related = []
    for n, row in enumerate(draft['rows'], 2):
        values = {}
        for field in profile['fields']:
            raw = str(row.get('values', {}).get(field['key'], '')).strip()
            if not raw:
                if _required(field):
                    raise TemplateError(f'Row {n}: {field["label"]} is required')
                continue
            values[field['key']] = _convert_value(field, raw, n)
            if field['valueType'] == 'reference':
                unresolved.append({'rowId': row['id'], 'field': field['key'], 'value': raw,
                                   'resolver': field.get('resolver'), 'status': 'requires_live_validation'})
        rows.append({'rowNumber': n, 'values': values})
        if row.get('materials'):
            materials = []
            for supplied in row['materials']:
                checked = material(draft['resourceType'], supplied)
                # File bytes/hashes are bound again by the post-create preview.
                # Keep attachment inputs separate from Data Loader values.
                materials.append({k: checked[k] for k in supplied})
            related.append({'rowId': row['id'], 'rowNumber': n,
                            'materials': materials,
                            'status': 'pending_parent_readback_and_material_approval'})
    return {'schemaVersion': '1.0', 'artifactType': 'resource-intake-handoff', 'resource': profile['resource'],
            'worksheet': profile['worksheet'], 'rows': rows,
            'source': 'interactive-resource-intake', 'context': draft.get('context', {}),
            'optionalOffer': draft.get('optionalOffer', 'pending'),
            'relatedMaterials': related,
            'referenceValidation': unresolved, 'executionReady': False,
            'nextStep': 'Existing prerequisite, reference, XLSX and Data Loader workflow; no upload authorized'}


def render(output, draft=None, conditional=None):
    profiles = catalog(conditional)
    if draft:
        validate_draft(draft, profiles)
    source = (AREA/'assets/resource-intake-source.html').read_text(encoding='utf-8')
    encoded = {marker: json.dumps(value, ensure_ascii=False).replace('<', '\\u003c')
               .replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
               for marker, value in [('__PROFILES__', profiles), ('__DRAFT__', draft)]}
    if any(source.count(marker) != 1 for marker in encoded):
        raise TemplateError('Expected exactly one of each intake template slot')
    # Substitute only slots in the original template. Inserted user data is
    # never scanned again, even when it contains another reserved marker.
    source = re.sub(r'__PROFILES__|__DRAFT__', lambda match: encoded[match.group(0)], source)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(source, encoding='utf-8')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['render', 'normalize'])
    parser.add_argument('--input', type=Path)
    parser.add_argument('--conditional-fields', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        draft = json.loads(args.input.read_text(encoding='utf-8-sig')) if args.input else None
        if args.command == 'render':
            render(args.output, draft, args.conditional_fields)
        else:
            result = normalize(draft, catalog(args.conditional_fields))
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
        print(args.output)
    except (TemplateError, ValueError, OSError) as exc:
        parser.exit(1, str(exc)+'\n')


if __name__ == '__main__':
    main()
