"""Read-only supplier selectors and bounded, validated collection pagination."""
import argparse
import json
from pathlib import Path
import re

API = '/hcmRestApi/resources/11.13.18.05/learningTrainingSuppliers'
DISPLAY_FIELDS = ('trainingSupplierId', 'trainingSupplierNumber',
                  'trainingSupplierTitle', 'trainingSupplierStatus')


def reference_query(value):
    """Prefer numeric IDs and recognizable resource numbers over title searches."""
    if not isinstance(value, str):
        raise ValueError('Supplier reference must be text')
    value = value.strip()
    kind = 'id' if value.isdigit() else 'number' if re.fullmatch(r'OLC[0-9]+', value) else 'name'
    return query(kind, value)


class DiscoveryUnverified(ValueError):
    pass


def query(kind, value=None):
    if kind == 'list':
        if value is not None:
            raise ValueError('Listing does not accept a search value')
        return {}  # An empty Keyword is a search for nothing, not a list-all request.
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Supply a nonblank supplier selector')
    value = value.strip()
    if any(c in value for c in ';,\r\n\x00'):
        raise ValueError('Supplier selector contains finder separators or controls')
    if kind == 'name':
        return {'finder': 'findByKeyword;Keyword=' + value}
    if kind == 'number':
        if not re.fullmatch(r'[A-Za-z0-9_-]+', value):
            raise ValueError('Invalid supplier resource number')
        return {'finder': 'findByTrainingSupplierNumber;trainingSupplierNumber=' + value}
    if kind == 'id' and re.fullmatch(r'[1-9][0-9]*', value):
        return {'finder': 'PrimaryKey;trainingSupplierId=' + value}
    raise ValueError('Unsupported supplier selector')


def read_pages(fetch, supplied_query, *, include_links=False, max_pages=20):
    """Do not convert failed, inconsistent or empty unfiltered reads to absence."""
    params = dict(supplied_query)
    if params.get('finder') == 'findByKeyword;Keyword=':
        raise ValueError('An empty keyword cannot list suppliers; use an unfiltered list')
    if 'offset' in params or 'limit' in params:
        raise ValueError('Supplier pagination is owned by this reader')
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError('Supplier page bound must be positive')
    rows, seen, offset = [], set(), 0
    for _ in range(max_pages):
        page_query = {**params, 'limit': '100', 'offset': str(offset)}
        if not include_links:
            page_query['onlyData'] = 'true'
        page = fetch(page_query)
        items = page.get('items')
        if (not isinstance(items, list) or type(page.get('hasMore')) is not bool
                or page.get('count') != len(items) or page.get('offset') != offset):
            raise DiscoveryUnverified('Supplier collection response is incomplete or inconsistent')
        for row in items:
            if (not isinstance(row, dict) or not all(row.get(k) for k in DISPLAY_FIELDS)
                    or str(row['trainingSupplierId']) in seen):
                raise DiscoveryUnverified('Supplier identity is missing or repeated across pages')
            seen.add(str(row['trainingSupplierId']))
        rows.extend(items)
        if not page['hasMore']:
            if not rows and not (params.get('finder') or params.get('q')):
                raise DiscoveryUnverified(
                    'Empty unfiltered supplier response is unverified; check a nonblank name '
                    'or exact resource number before concluding suppliers are unavailable')
            return rows
        if not items:
            raise DiscoveryUnverified('Supplier pagination did not advance')
        offset += len(items)
    raise DiscoveryUnverified('Supplier pagination bound reached; results are incomplete')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state', type=Path, required=True)
    selectors = parser.add_mutually_exclusive_group(required=True)
    selectors.add_argument('--list', action='store_true')
    selectors.add_argument('--name')
    selectors.add_argument('--number')
    selectors.add_argument('--id')
    parser.add_argument('--output', type=Path, required=True)
    import prerequisite_gate as gate
    gate.add_arguments(parser)
    parser.add_argument('--delivery', required=True)
    args = parser.parse_args(argv)
    kind = next(k for k in ('name', 'number', 'id') if getattr(args, k) is not None) if not args.list else 'list'
    search = query(kind, None if args.list else getattr(args, kind))
    gate.from_args(args, 'learningClassrooms', gate.foundation.load_json(args.delivery))
    import classroom_workflow as shared
    state = gate.foundation.load_json(args.state)
    context = gate.foundation.load_json(args.context)
    if state['target'] != context['target'] or state['runId'] != context['runId']:
        raise ValueError('Supplier lookup context changed')
    services = shared.CoreServices(state, args.output.parent)
    services.check_principal(state['principal'])
    rows = services.collection(API, search)
    result = {'status': 'complete', 'kind': kind, 'count': len(rows),
              'items': [{k: row[k] for k in DISPLAY_FIELDS} for row in rows]}
    args.output.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
