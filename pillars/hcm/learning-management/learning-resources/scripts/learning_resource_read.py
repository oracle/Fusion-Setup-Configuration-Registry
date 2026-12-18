"""GET-only Learning lookup CLI using core profiles and the local transport adapter."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
import json
from pathlib import Path

import learning_resources_transport as transport
from rest_client_common import build_url


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', choices=(
        '/hcmRestApi/resources/11.13.18.05/workersLov',
        '/hcmRestApi/resources/11.13.18.05/learningClassrooms/describe'))
    parser.add_argument('--properties', type=Path, default=transport.ROOT / 'core/auth/fusionEnv.properties')
    parser.add_argument('--token-cache', default='auto')
    parser.add_argument('--query', action='append', default=[])
    parser.add_argument('--header', action='append', default=[])
    parser.add_argument('--timeout', type=int, default=30)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.header not in ([], ['REST-Framework-Version=9']) or not 1 <= args.timeout <= 120:
        parser.error('Use the declared framework header and a timeout from 1 to 120 seconds')
    try:
        query = dict(item.split('=', 1) for item in args.query)
        config = learning_security.checked_config(transport.metadata.read_config(args.properties, token_cache=args.token_cache, open_browser=False))
        url = build_url(config['auth'].properties, args.path, query)
        body = transport.request_bytes(url, config['auth'], stage='learning-resource-read', timeout=args.timeout)
        value = transport.decode_json(body, 'learning-resource-read')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
        return 0
    except (ValueError, OSError, transport.metadata.DataLoadError):
        parser.exit(1, 'Learning resource lookup failed; verify the selected environment, login and access.\n')


if __name__ == '__main__':
    raise SystemExit(main())
