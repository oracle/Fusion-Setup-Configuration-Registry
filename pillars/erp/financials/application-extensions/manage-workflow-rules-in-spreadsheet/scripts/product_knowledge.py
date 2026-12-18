#!/usr/bin/env python3
"""Index product-owned SRC dictionaries without fuzzy matching or live lookups."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def index(root):
    root = Path(root)
    attributes, sources = [], []
    for path in sorted(root.rglob('*.md')):
        text = path.read_text(encoding='utf-8')
        source = str(path.relative_to(root))
        sources.append({'path': source, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        obj = re.search(r'SRC object code: `([^`]+)`', text)
        fact = re.search(r'SRC workflow fact alias: `([^`]+)`', text)
        if not obj:
            continue
        header = None
        for number, line in enumerate(text.splitlines(), 1):
            if not line.startswith('|'):
                continue
            row = [c.strip() for c in line.strip('|').split('|')]
            if row[0] == 'Policy display name':
                header = row
                continue
            if header and 'SRC spreadsheet display name (exact)' in header:
                required = ('Unambiguous synonyms', 'SRC spreadsheet display name (exact)',
                            'Registered SRC attribute display name', 'SRC attribute code',
                            'Type', 'Description and value handling', 'Workflows')
                if len(row) != len(header) or any(key not in header for key in required):
                    continue
                record = dict(zip(header, row))
                code = record['SRC attribute code'].strip('`')
                if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', code):
                    continue
                synonyms = record['Unambiguous synonyms']
                attributes.append({'policyName': row[0],
                                   'synonyms': [] if synonyms == '—' else synonyms.split('; '),
                                   'factAlias': fact[1] if fact else None,
                                   'displayName': record['SRC spreadsheet display name (exact)'],
                                   'registeredDisplayName': record['Registered SRC attribute display name'],
                                   'objectCode': obj[1], 'attributeCode': code,
                                   'type': record['Type'],
                                   'description': record['Description and value handling'],
                                   'workflows': record['Workflows'],
                                   'nerCandidate': record.get('NER candidate'),
                                   'nerHandling': record.get('NER handling'),
                                   'source': source, 'line': number})
                continue
            if not fact:
                continue
            if len(row) != 5 or not re.fullmatch(r'`[A-Za-z][A-Za-z0-9_]*`', row[3]):
                continue
            attributes.append({'policyName': row[0], 'synonyms': [] if row[1] == '—' else row[1].split('; '),
                               'factAlias': fact[1], 'displayName': row[2], 'objectCode': obj[1],
                               'attributeCode': row[3].strip('`'), 'description': row[4],
                               'source': source, 'line': number})
    restrictions = []
    path = root / 'runtime-restrictions.md'
    if path.is_symlink():
        raise ValueError('Runtime restriction source must not use symlinks')
    if path.exists():
        expected = ['Attribute code', 'Status', 'Operations', 'Reason', 'Evidence']
        header, seen = False, set()
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if not line.startswith('|'):
                continue
            row = [c.strip() for c in line.strip().strip('|').split('|')]
            if not header:
                if row != expected:
                    raise ValueError('Invalid runtime restriction table header')
                header = True
                continue
            if all(re.fullmatch(r':?-+:?', c) for c in row):
                continue
            if len(row) != len(expected) or any(not cell for cell in row):
                raise ValueError('Invalid runtime restriction row')
            code, status, operations, reason, evidence = row
            ops = [x.strip() for x in operations.split(',')]
            source = root / evidence
            if (code in seen or code not in {a['objectCode'] + '.' + a['attributeCode'] for a in attributes}
                    or status not in {'blocked', 'unresolved'} or not set(ops) <= {'nativePreparation', 'deployment'}
                    or source.is_symlink() or not source.resolve().is_relative_to(root.resolve()) or not source.is_file()):
                raise ValueError('Unknown, duplicate or unsafe runtime restriction')
            seen.add(code)
            restrictions.append({'code': code, 'status': status, 'operations': ops, 'reason': reason,
                                 'evidence': evidence, 'source': 'runtime-restrictions.md', 'line': number})
        if not header or not restrictions:
            raise ValueError('Empty runtime restriction table')
    if not attributes:
        raise ValueError('No product attribute dictionaries found')
    return {'schemaVersion': 1, 'attributes': attributes, 'sources': sources, 'runtimeRestrictions': restrictions}


def resolve(catalog, object_code, term):
    matches = [a for a in catalog['attributes'] if a['objectCode'] == object_code
               and term in [a['policyName'], a['displayName'], a['attributeCode'], *a['synonyms']]]
    if len(matches) != 1:
        raise ValueError('Attribute binding is unresolved or ambiguous within the selected object')
    return matches[0]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--object')
    p.add_argument('--term')
    a = p.parse_args()
    catalog = index(a.root)
    print(json.dumps(resolve(catalog, a.object, a.term) if a.term else catalog, indent=2))
