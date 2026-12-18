"""Read-only, ten-result contact search through the shared Fusion REST client."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[5]
ENDPOINT = '/hcmRestApi/resources/11.13.18.05/workersLov'
PAGE_SIZE = 10
FIELDS = 'PersonId,PersonNumber,DisplayName,WorkEmailAddress'


def search_query(text, offset=0):
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Enter a contact search string.')
    text = text.strip()
    if len(text) > 250 or any(ord(c) < 32 for c in text):
        raise ValueError('Enter up to 250 printable characters.')
    if type(offset) is not int or offset < 0:
        raise ValueError('Page offset must be a nonnegative integer.')
    # ADF finder literals preserve commas, semicolons and equals signs inside
    # quotes. Escape backslashes and embedded quotes before URL encoding by
    # the shared client; never concatenate raw text as finder variables.
    literal = '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'
    finder = ('findByWord;FilterAttributes=DisplayName PersonNumber WorkEmailAddress,'
              'PrimaryAssignmentOnly=true,SearchTerms=' + literal)
    return {'finder': finder, 'fields': FIELDS, 'onlyData': 'true',
            'limit': PAGE_SIZE, 'offset': offset}


def page(body, text, offset=0):
    search_query(text, offset)
    if not isinstance(body, dict) or not isinstance(body.get('items'), list):
        raise ValueError('Contact lookup returned an unreadable page; no selection.')
    items = body['items']
    if (type(body.get('hasMore')) is not bool or len(items) > PAGE_SIZE
            or type(body.get('offset')) is not int or body['offset'] != offset
            or (body['hasMore'] and not items)):
        raise ValueError('Contact lookup returned invalid pagination; no selection.')
    options, seen = [], set()
    for item in items:
        if (not isinstance(item, dict) or not item.get('PersonId')
                or not isinstance(item.get('DisplayName'), str) or not item['DisplayName'].strip()):
            raise ValueError('Contact lookup returned an incomplete identity; no selection.')
        pid = str(item['PersonId'])
        if pid in seen:
            continue
        seen.add(pid)
        number = str(item.get('PersonNumber') or '')
        email = str(item.get('WorkEmailAddress') or '')
        options.append({'value': pid, 'label': item['DisplayName'],
                        'detail': ' · '.join(x for x in (number, email) if x) or pid})
    return {'query': text.strip(), 'offset': offset, 'pageSize': PAGE_SIZE,
            'hasMore': body['hasMore'],
            'nextOffset': offset + len(items) if body['hasMore'] else None,
            'options': options, 'observedAt': datetime.now(timezone.utc).isoformat(),
            'selectionRequired': True}


def search(text, *, properties, target, environment, token_cache=None, offset=0, run=subprocess.run):
    query = search_query(text, offset)
    sys.path.insert(0, str(ROOT/'core/fusion-api/rest-api-client/scripts'))
    import rest_client_common as shared
    props = learning_security.checked_properties(shared.read_properties(Path(properties)))
    if (props.get('restBaseUrl', '').rstrip('/') != target.rstrip('/')
            or props.get('environment') != environment):
        raise ValueError('Contact search target differs from the selected environment.')
    shared.build_url(props, ENDPOINT, query)
    working = ROOT/'.artifact-work/contact-search'
    working.mkdir(parents=True, exist_ok=True)
    dest = working/(uuid4().hex+'.json')
    try:
        command = [sys.executable, str(Path(__file__).with_name('learning_resource_read.py')),
                   ENDPOINT, '--properties', str(properties), '--header', 'REST-Framework-Version=9',
                   '--timeout', '30', '--output', str(dest)]
        if token_cache:
            command.extend(['--token-cache', str(token_cache)])
        for key, value in query.items():
            command.extend(['--query', key+'='+str(value)])
        try:
            response = run(command, cwd=ROOT, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            raise ValueError('Contact search timed out; no complete result.') from None
        if response.returncode:
            raise ValueError('Contact search failed. Verify Fusion login, access and connectivity; do not treat this as no matches.')
        result = page(json.loads(dest.read_text(encoding='utf-8-sig')), text, offset)
    finally:
        dest.unlink(missing_ok=True)
    return {**result, 'target': target.rstrip('/'), 'environment': environment}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--search', required=True)
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--properties', type=Path, required=True)
    parser.add_argument('--target', required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--token-cache', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        result = search(args.search, properties=args.properties, target=args.target,
                        environment=args.environment, token_cache=args.token_cache, offset=args.offset)
        content = json.dumps(result, ensure_ascii=False, indent=2)+'\n'
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(content, encoding='utf-8')
        print(content, end='')
    except (ValueError, OSError) as exc:
        parser.exit(1, str(exc)+'\n')


if __name__ == '__main__':
    main()
