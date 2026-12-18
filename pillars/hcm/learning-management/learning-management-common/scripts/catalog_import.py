#!/usr/bin/env python3
"""CAP/Community native-input launch and captured-intent comparison.

No payload generation, persistence, approval, or Fusion transport lives here.
A matching input is NOT authorization or a replacement for task business rules.
"""
from __future__ import annotations
import sys
from pathlib import Path
import learning_import

TASKS = {
    'manage-catalog-administration-profiles': 'CUSTOM_MANAGE_CATALOG_ADMINISTRATION_PROFILES',
    'manage-official-communities': 'CUSTOM_OFFICIAL_COMMUNITIES',
    'manage-topics': 'CUSTOM_TOPICS',
    'manage-categories': 'CUSTOM_CATEGORIES',
}


def require(value, message):
    if not value:
        raise ValueError(message)


def build_command(args):
    command = learning_import.build_command(args)
    from task_context import resolve_task_context
    task = resolve_task_context(args.task_context, args.task_name, args.sequence)
    slug = Path(task['skill_path']).parent.name
    expected = 'pillars/hcm/learning-management/learning-catalog/' + slug + '/SKILL.md'
    require(slug in TASKS and task['skill_path'] == expected
            and task['task_code'] == TASKS[slug], 'Select an exact CAP or Community task.')
    require(not args.waive_task_readiness,
            'CAP/Community session entry requires actual task-rule evaluation; readiness waivers are not enabled here.')
    return command


def canonical(sections):
    require(isinstance(sections, (list, tuple)) and bool(sections), 'Captured sections are required.')
    result = []
    for section in sections:
        require(isinstance(section, dict) and set(section) == {'discriminator', 'headers', 'rows'},
                'Use discriminator, headers and rows; unsupported directives must be reviewed separately.')
        discriminator, headers, rows = (section[k] for k in ('discriminator', 'headers', 'rows'))
        require(isinstance(discriminator, str) and bool(discriminator), 'Section discriminator required.')
        require(isinstance(headers, (list, tuple)) and bool(headers)
                and all(isinstance(h, str) and h for h in headers)
                and len(set(headers)) == len(headers), 'Unique exact headers required.')
        require(isinstance(rows, (list, tuple)) and bool(rows), 'Nonempty rows required.')
        require(all(isinstance(r, (list, tuple)) and len(r) == len(headers)
                    and all(isinstance(v, str) for v in r) for r in rows),
                'Rows must have matching width and string values.')
        result.append((discriminator, tuple(headers), tuple(tuple(r) for r in rows)))
    return tuple(result)


def native_sections(text):
    """Parse captured native DAT only; never reopen the source or decode archives."""
    require(isinstance(text, str), 'Binary/native archive member requires separate qualified validation.')
    sections = []
    for line in text.lstrip('\ufeff').splitlines():
        if not line.strip():
            continue
        cells = line.split('|')
        require(len(cells) >= 3, 'Malformed captured DAT row.')
        action, discriminator = cells[:2]
        if action == 'METADATA':
            sections.append({'discriminator': discriminator, 'headers': cells[2:], 'rows': []})
        else:
            require(action in {'MERGE', 'DELETE'} and bool(sections)
                    and sections[-1]['discriminator'] == discriminator,
                    'Only matching MERGE/DELETE rows are supported by this comparison.')
            if action == 'DELETE':
                headers = sections[-1]['headers']
                require('RestAction' in headers and len(cells[2:]) == len(headers)
                        and cells[2:][headers.index('RestAction')] == 'DELETE',
                        'DELETE directive requires an explicit matching RestAction=DELETE.')
            sections[-1]['rows'].append(cells[2:])
    return sections


def compare_captured(event, *, task_code, expected_sections):
    """Compare all captured rows with independently resolved business intent in memory.

    Does not produce ruleResults or approval. Identity, eligibility, privileges,
    metadata and every task resource must still be checked by the active workflow.
    """
    require(task_code in TASKS.values(), 'Unsupported catalog task.')
    require(isinstance(event, dict) and event.get('state') == 'awaiting_task_rules'
            and event.get('taskValidation', {}).get('taskCode') == task_code,
            'Use the current matching task-rules event.')
    sections, seen = [], set()
    for record in event.get('records', []):
        require(isinstance(record, dict) and isinstance(record.get('sections'), list), 'Malformed captured record.')
        if record['sections']:
            source = record.get('source')
            require(isinstance(source, str) and source and source not in seen, 'Duplicate or missing captured source.')
            seen.add(source)
            sections.extend(record['sections'])
    for record in event.get('nativeSources', []):
        require(isinstance(record, dict), 'Malformed native source.')
        # One native DAT per source is supported here. ZIPs may have multiple
        # members and require an explicit qualified archive evaluator.
        require('member' not in record and 'encoding' not in record, 'Archive/binary input comparison is not qualified.')
        source = record.get('source')
        require(isinstance(source, str) and source and source not in seen, 'Duplicate or missing captured source.')
        seen.add(source)
        sections.extend(native_sections(record.get('text')))
    actual = canonical(sections)
    require(actual == canonical(expected_sections),
            'Captured input differs from resolved business intent; cancel and prepare corrected input.')
    return {'status': 'intent_matched', 'section_count': len(actual),
            'row_count': sum(len(s[2]) for s in actual), 'authorization': 'not_assessed',
            'task_rules': 'evaluation_required', 'write_eligible': False}


def main(argv=None):
    parser = learning_import.parser()
    parser.description = __doc__
    args = parser.parse_args(argv)
    try:
        command = build_command(args)
    except (ValueError, OSError) as exc:
        print(f'Catalog import blocked: {exc}', file=sys.stderr)
        return 2
    # As in learning_import.main, keep argv and the live approval channel in
    # this process instead of crossing the Windows execv quoting boundary.
    if str(learning_import.LOADER.parent) not in sys.path:
        sys.path.insert(0, str(learning_import.LOADER.parent))
    import learning_data_loader
    return learning_data_loader.main(command[3:])


if __name__ == '__main__':
    raise SystemExit(main())
