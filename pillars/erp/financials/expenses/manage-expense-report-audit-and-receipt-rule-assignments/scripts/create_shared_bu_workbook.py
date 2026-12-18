"""Create the blank customer BU selector from governed, complete project captures."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import urlsplit

from assignment_shared_bu_workbook import build_shared_bu_bytes
from create_workbook import ROOT, artifact_paths


def read_json(path):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    with os.fdopen(fd, 'rb') as stream:
        metadata = os.fstat(stream.fileno())
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 20_000_000:
            raise ValueError('Capture inputs require regular files no larger than 20 MB.')
        raw = stream.read(20_000_001)
    if len(raw) > 20_000_000:
        raise ValueError('Capture input exceeds 20 MB.')
    return raw, json.loads(raw.decode('utf-8'))


def catalog_from_capture(capture, *, environment, request_id, pages):
    """Crosscheck capture claims with retained pages; workflow verifies their origin."""
    if (not isinstance(capture, dict) or capture.get('environment') != environment
            or capture.get('request_id') != request_id or capture.get('complete') is not True
            or capture.get('identity_verified') is not True):
        raise ValueError('Use the matching complete current-request Core BU discovery capture.')
    origin = urlsplit(capture.get('origin', ''))
    if (origin.scheme != 'https' or not origin.hostname or origin.username or origin.password
            or origin.path not in ('', '/') or origin.query or origin.fragment):
        raise ValueError('Capture requires the selected HTTPS Fusion origin.')
    refs = capture.get('raw_pages_sha256')
    if (not isinstance(refs, list) or not 1 <= len(refs) <= 100
            or len(pages) != len(refs) or type(capture.get('page_count')) is not int
            or capture['page_count'] != len(refs)):
        raise ValueError('Retain every Core discovery page without truncation.')
    records, offset, seen_paths = [], 0, set()
    for index, (reference, raw) in enumerate(zip(refs, pages)):
        if (not isinstance(reference, dict) or set(reference) != {'path', 'sha256'}
                or not isinstance(reference['path'], str)
                or not re.fullmatch(r'[A-Za-z0-9_-]+\.json', reference['path'])
                or reference['path'] in seen_paths
                or hashlib.sha256(raw).hexdigest() != reference['sha256']):
            raise ValueError('Discovery page paths and SHA-256 bindings must match.')
        seen_paths.add(reference['path'])
        page = json.loads(raw.decode('utf-8'))
        items = page.get('items')
        if (not isinstance(items, list) or not 1 <= len(items) <= 100
                or type(page.get('count')) is not int or page['count'] != len(items)
                or type(page.get('offset')) is not int or page['offset'] != offset
                or page.get('hasMore') is not (index < len(refs)-1)):
            raise ValueError('Discovery pagination is incomplete or inconsistent.')
        for item in items:
            if (not isinstance(item, dict) or type(item.get('ActiveFlag')) is not bool
                    or type(item.get('BusinessUnitId')) not in (int, str)
                    or not re.fullmatch(r'[1-9][0-9]*', str(item['BusinessUnitId']))
                    or not isinstance(item.get('BusinessUnitName'), str)
                    or not item['BusinessUnitName'].strip()):
                raise ValueError('Discovery Business Unit identity fields are invalid.')
            records.append({key: item[key] for key in ('BusinessUnitId', 'BusinessUnitName', 'ActiveFlag')})
        offset += len(items)
    if len({str(row['BusinessUnitId']) for row in records}) != len(records):
        raise ValueError('Duplicate Business Unit identifiers in discovery pages.')
    active = sorted((row for row in records if row['ActiveFlag']), key=lambda row: row['BusinessUnitName'])
    if (type(capture.get('record_count')) is not int or type(capture.get('active_count')) is not int
            or capture['record_count'] != len(records) or capture['active_count'] != len(active)
            or capture.get('business_units') != active):
        raise ValueError('Published active BU catalog differs from its retained discovery pages.')
    return {'environment': environment, 'captured_at': capture['captured_at'],
            'source': capture['origin'].rstrip('/')+'/fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV',
            'records': [{key: row[key] for key in ('BusinessUnitId', 'BusinessUnitName')} for row in active]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', required=True, type=Path)
    parser.add_argument('--prepared-model', type=Path)
    parser.add_argument('--selected-business-unit', help='Only an explicit current-request selection matching the prepared model.')
    parser.add_argument('--layout', choices=('inline','separate-tab'), default='inline',
                        help='Customer format uses one visible sheet; separate-tab retains the earlier layout.')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--request-id', required=True)
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        source, destination = artifact_paths(args.project_root, args.catalog, args.output)
        _, capture = read_json(source)
        pages = []
        for reference in capture.get('raw_pages_sha256', []):
            name = reference.get('path') if isinstance(reference, dict) else None
            if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9_-]+\.json', name):
                raise ValueError('Use project-local regular discovery page names.')
            page, _ = artifact_paths(args.project_root, source.parent/name, destination)
            pages.append(read_json(page)[0])
        catalog = catalog_from_capture(capture, environment=args.environment, request_id=args.request_id, pages=pages)
        model = None
        if args.prepared_model is not None:
            model_path, _ = artifact_paths(args.project_root, args.prepared_model, destination)
            model = read_json(model_path)[1]
            if model.get('request_id') != args.request_id:
                raise ValueError('Prepared model must belong to this exact current request.')
        from assignment_inline_bu_workbook import build_inline_bu_bytes
        builder = build_inline_bu_bytes if args.layout == 'inline' else build_shared_bu_bytes
        raw = builder((ROOT/'assets/expense-rule-assignments.xlsx').read_bytes(),
            catalog=catalog, prepared_model=model, selected_business_unit=args.selected_business_unit)
        if not args.dry_run:
            with destination.open('xb') as stream:
                stream.write(raw)
        print(json.dumps({'status': 'valid' if args.dry_run else 'created', 'output_written': not args.dry_run,
                          'business_units': len(catalog['records']), 'rule_context_prepared': model is not None,
                          'import_ready': False}))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print('Workbook generation failed: '+str(exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
