"""Read-only classroom DFF discovery. Never authorizes a load or configuration change."""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PATH = '/hcmRestApi/resources/11.13.18.05/learningClassrooms/describe'


def assess(body):
    result = {'status': 'blocked', 'createReady': False}
    try:
        dff = body['Resources']['learningClassrooms']['children']['resourcesDFF']
        props = dff['properties']
        attrs = dff['attributes']
        if (props['FND_ACFF_ApplicationID'] != '10503'
                or props['FND_ACFF_Type'] != 'DFF'
                or 'WLF_5FRESOURCE_5FDFF' not in props['FND_ACFF_ModelID']):
            raise ValueError('Unexpected flexfield identity')
        if not isinstance(attrs, list) or not attrs:
            raise ValueError('Missing attributes')
        names = [a['name'] for a in attrs]
        if any(not isinstance(name, str) or not name for name in names):
            raise ValueError('Invalid attribute name')
        if len(set(names)) != len(names):
            raise ValueError('Duplicate attributes')
        fields = {a['name']: a for a in attrs}
        if fields['ResourceId'].get('hasDefaultValueExpression') is not True:
            raise ValueError('Parent identity default unverified')
        context = fields['__FLEX_Context']
        custom = [a for a in attrs if a['name'] not in {
            'ResourceId', 'ResourceType', '__FLEX_Context', '__FLEX_Context_DisplayValue'}]
        if str(len(custom)) != props['FlexMetaShownGlobalNum']:
            raise ValueError('Incomplete global segment metadata')
        for a in [context, *custom]:
            if a.get('mandatory') is not False:
                raise ValueError('Required or unknown DFF requiredness: ' + a['name'])
            if ('required' in a and a['required'] is not False
                    or 'nullable' in a and a['nullable'] is not True):
                raise ValueError('Conflicting requiredness: ' + a['name'])
            if a.get('hasDefaultValueExpression', False) is not False or any(
                    k in a for k in ('default', 'defaultValue', 'defaultValueExpression')):
                raise ValueError('DFF default needs validation: ' + a['name'])
        if any(a.get('properties', {}).get('FND_ACFF_IsGlobal') != 'true' for a in custom):
            raise ValueError('Context-specific segment needs validation')
        return {**result, 'status': 'optional_inputs', 'dffInputRequired': False,
                'scope': 'No supplied DFF values or selected context',
                'fields': [{'name': a['name'], 'label': a.get('title'),
                            'type': a.get('type'), 'properties': a.get('properties', {})}
                           for a in custom],
                'notice': 'Optional DFF inputs may be omitted. Supplied values need value-set and loader mapping validation. This is not load authorization.'}
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        return {**result, 'reason': str(exc)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    root = next(p for p in Path(__file__).resolve().parents if (p / 'core/auth').is_dir())
    args.output_dir.mkdir(parents=True, exist_ok=True)
    raw = args.output_dir.resolve() / 'classroom-describe.json'
    subprocess.run([sys.executable, str(Path(__file__).with_name('learning_resource_read.py')),
                    PATH, '--header', 'REST-Framework-Version=9', '--output', str(raw)],
                   cwd=root, check=True, timeout=120)
    body = json.loads(raw.read_text(encoding='utf-8'))
    result = assess(body)
    result.update(path=PATH, observedAt=datetime.now(timezone.utc).isoformat(),
                  evidence=str(raw), sha256=hashlib.sha256(raw.read_bytes()).hexdigest())
    (args.output_dir / 'classroom-dff-assessment.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'optional_inputs' else 1


if __name__ == '__main__':
    raise SystemExit(main())
