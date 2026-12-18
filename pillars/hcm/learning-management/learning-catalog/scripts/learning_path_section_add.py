"""Existing-path section additions: assessed access and exact captured rows."""
from catalog_access import fingerprint
from learning_path_section_delete import all_items_operator


def applies(request):
    return (request.get('task') == 'manage-learning-paths'
            and request.get('operation') == 'create_section'
            and request.get('execution_route') == 'data_loader')


def assessable(request, evidence, loader, now=None):
    return (applies(request) and loader.get('status') == 'assessed'
            and loader.get('grantsVerified') is False
            and all_items_operator(request, evidence, now))


def validate_capture(request, records, resolved):
    """Compare with task-prepared sparse rows, then enforce addition-only shape."""
    try:
        expected = request['inputs']['loader_rows']
        path = request['inputs']['learning_path']['learningItemNumber']
        if (request.get('object_key') != path or not isinstance(records, list) or len(records) != 1
                or fingerprint(records) != request.get('capture_fingerprint')
                or set(expected) != {'activitySections', 'activities'}):
            return False
        sections = records[0]['sections']
        if len({s['discriminator'] for s in sections}) != len(sections) or len(sections) not in (2, 3) or {s['discriminator'] for s in sections} not in (set(expected), {'learningPaths', *expected}):
            return False
        root = next((s for s in sections if s['discriminator'] == 'learningPaths'), None)
        if root is not None and (root['headers'] != ['learningItemNumber'] or root['rows'] != []):
            return False
        for name, rows in expected.items():
            captured = next(s for s in sections if s['discriminator'] == name)
            if (not rows or len(captured['headers']) != len(set(captured['headers']))
                    or set(captured['headers']) != set().union(*(r.keys() for r in rows))
                    or any(len(r) != len(captured['headers']) for r in captured['rows'])
                    or [dict(zip(captured['headers'], r)) for r in captured['rows']] != rows):
                return False
        if len(expected['activitySections']) != 1:
            return False
        section = expected['activitySections'][0]
        key = section.get('PathSectionImportKey')
        if section.get('learningItemNumber') != path or not key or section.get('activitySectionTitle') != request['inputs']['section']['activitySectionTitle']:
            return False
        for row in [section] + expected['activities']:
            if (row.get('RestAction') != 'POST' or row.get('learningItemNumber', path) != path
                    or row.get('PathSectionImportKey') != key
                    or any(k in row for k in ('learningItemId', 'activitySectionId', 'activitySectionNumber', 'activityId', 'activityNumber'))):
                return False
        ids = [str(r['elearnId']) for r in expected['activities']]
        return len(ids) == len(set(ids)) and set(ids) == {str(r['learningItemId']) for r in resolved}
    except (KeyError, TypeError, ValueError, StopIteration):
        return False
