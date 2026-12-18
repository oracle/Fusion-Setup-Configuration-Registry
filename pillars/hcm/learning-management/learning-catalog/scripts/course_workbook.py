"""Private Course business-input XLSX staging; Core owns execution serialization."""
from pathlib import Path

from community_create_handoff import shared
import course_capture as capture
import course_write_preflight as write

storage = shared('course_private_workbook_storage', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_workbook_storage.py')


def stage(request, evidence, schema, *, directory=None, now=None):
    """Use a live owner schema; never turn an unverified mapping into a source."""
    sections = capture.registration(evidence['foundations']['course_source_sections'], schema)
    capture.require(sections == evidence['foundations'].get('course_source_sections'),
                    'Workbook and current registration evidence differ')
    value = write.checker_input(request, evidence['foundations'], now)
    result = write.checker.validate_contract(value, captured=True)
    capture.require(result['status'] == write.checker.ELIGIBLE, 'Resolve Course business fields first')
    records = {name: (tuple(section['headers']), None)
               for name, section in sections['sections'].items()}
    for name, rows in ((capture.ROOT, value['rows']), (capture.CHILD, value.get('activityRows', []))):
        if not rows:
            continue
        headers = tuple(rows[0]['payload'])
        capture.require(all(set(r['payload']) == set(headers) for r in rows), 'Incompatible row columns')
        records[name] = (headers, [tuple(r['payload'][h] for h in headers) for r in rows])
    writer = shared('course_workbook_writer', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_workbook.py')
    # Core's sample writer accepts a list of rows for each populated component.
    root = storage.create_directory(prefix='fscr-course-input-', directory=directory)
    path = root / 'learningCourses.xlsx'
    try:
        writer.write_sample_workbook(schema, records, path)
        storage.secure_file(path)
        return path
    except BaseException:
        storage.remove_directory(root)
        raise


def discard(path):
    path = Path(path)
    if (path.name != 'learningCourses.xlsx' or not path.parent.name.startswith('fscr-course-input-')
            or path.is_symlink() or path.parent.is_symlink()):
        raise ValueError('CRS-STAGING: only private adapter-owned input may be discarded')
    storage.validate_directory(path.parent)
    try:
        storage.validate_file(path)
    except FileNotFoundError:
        pass
    if any(child != path for child in path.parent.iterdir()):
        raise ValueError('CRS-STAGING: unexpected files in the staged workbook directory')
    path.unlink(missing_ok=True)
    path.parent.rmdir()


def stage_batch(members, schema, *, directory=None, now=None):
    """Stage every requested Course together; Core still owns DAT/ZIP creation."""
    import course_create_batch as batch
    for member in members:
        registered = member['evidence']['foundations']['course_source_sections']
        capture.require(capture.registration(registered, schema) == registered,
                        'Batch workbook and each current registration must agree')
    records = {name:(tuple(headers),[tuple(r) for r in rows] or None)
               for name,headers,rows in batch.layout(members, now)}
    writer = shared('course_workbook_writer', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_workbook.py')
    root = storage.create_directory(prefix='fscr-course-input-', directory=directory)
    path = root / 'learningCourses.xlsx'
    try:
        writer.write_sample_workbook(schema, records, path)
        storage.secure_file(path)
        return path
    except BaseException:
        storage.remove_directory(root)
        raise
