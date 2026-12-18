"""Explicit intake maps for consultant Community workbooks (headers at row 5).

Input cells are data, not instructions. Unsupported populated rows remain errors;
annotations are disclosed. This module performs no lookup, upload or approval.
"""
import re
import community_workbook as X

SCHEMA = {
    'Categories': ['Category key *', 'Category title *', 'Summary', 'Visibility'],
    'Topics': ['Category key *', 'Topic key *', 'Topic title *', 'Summary', 'Visibility', 'Allow member contributions'],
    'Topic members': ['Topic key *', 'Member type *', 'Selection method *', 'Selection value *'],
    'Topic learning': ['Topic key *', 'Existing learning item number †', 'Existing learning item title †', 'Learning type (optional)'],
}


OFFICIAL_SCHEMA = {
    'Official communities': ['Community key *', 'Title *', 'Summary', 'Visibility', 'Allow member contributions'],
    'Community members': ['Community key *', 'Member type *', 'Selection method *', 'Selection value *'],
    'Community learning': ['Community key *', 'Existing item number †', 'Existing item title †', 'Learning type (optional)'],
}


def header_key(value):
    return ' '.join(value.replace('*', '').replace('†', '').split()).casefold()


def columns(cells, headers):
    """Allow reordered known headings, never guess or drop named columns."""
    expected = {header_key(h): h for h in headers}
    found = {}
    for address, value in cells.items():
        if not value or re.search(r'\d+$', address)[0] != '5':
            continue
        key = header_key(value)
        if key not in expected or key in found:
            return None
        found[key] = re.match(r'[A-Z]+', address)[0]
    return [found[header_key(h)] for h in headers] if set(found) == set(expected) else None


def parse(sheets, digest):
    official = 'Official communities' in sheets
    schema = OFFICIAL_SCHEMA if official else SCHEMA
    parent_sheet = 'Official communities' if official else 'Topics'
    member_sheet = 'Community members' if official else 'Topic members'
    learning_sheet = 'Community learning' if official else 'Topic learning'
    prefix, kind = ('OC-', 'Official') if official else ('TOP-', 'Topic')
    records = {name: [] for name in X.HEADERS}
    errors, notes, dependencies = [], [], []
    def fail(sheet, row, message):
        errors.append({'source': {'sheet': sheet, 'row': row}, 'failure_class': 'input_validation', 'message': message})
    def emit(sheet, row, dest, values):
        records[dest].append({'source': {'sheet': sheet, 'row': row},
                             'values': dict(zip(X.HEADERS[dest], values))})
    categories, topics = set(), set()
    for sheet, headers in schema.items():
        cells = sheets[sheet]
        mapped = columns(cells, headers)
        if mapped is None:
            fail(sheet, 5, 'Missing, duplicate or unknown headings require an explicit column mapping.'); continue
        rows = sorted({int(re.search(r'\d+$', a)[0]) for a,v in cells.items() if v and int(re.search(r'\d+$', a)[0]) > 5})
        populated = 0
        for row in rows:
            values = [cells.get(col+str(row), '') for col in mapped]
            extra = [a for a,v in cells.items() if v and int(re.search(r'\d+$', a)[0]) == row and
                     re.match(r'[A-Z]+', a)[0] not in mapped]
            if extra:
                if sheet == member_sheet and all(a == 'E'+str(row) and cells[a].strip().upper() in ('PASS','FAIL') for a in extra):
                    notes.append({'sheet': sheet, 'row': row, 'annotation_cells': extra, 'action': 'test annotation, not execution input'})
                else:
                    fail(sheet,row,'Unmapped populated cells require an explicit column mapping.'); continue
            if not any(values): continue
            if sheet == learning_sheet and values == ['† Enter an existing learning item number, an exact title, or both.', '', '', '']:
                notes.append({'sheet': sheet, 'row': row, 'action': 'template guidance, not execution input'}); continue
            populated += 1
            if sheet == 'Categories':
                key, title, summary, visibility = values
                if not re.fullmatch(r'[A-Za-z0-9_-]{1,76}', key):
                    fail(sheet,row,'A Category key using 1–76 letters, numbers, underscores or hyphens is required.'); continue
                if key in categories: fail(sheet, row, 'Duplicate Category key.'); continue
                categories.add(key)
                emit(sheet,row,'Communities',['CAT-'+key,'Create','Category','','',title,summary,visibility,'','',''])
            elif sheet == parent_sheet:
                category, key, title, summary, visibility, contributions = ([''] + values) if official else values
                if not re.fullmatch(r'[A-Za-z0-9_-]{1,76}', key):
                    fail(sheet,row,'A Community key using 1–76 letters, numbers, underscores or hyphens is required.'); continue
                if key in topics: fail(sheet,row,'Duplicate Community key.'); continue
                topics.add(key)
                emit(sheet,row,'Communities',[prefix+key,'Create',kind,'','',title,summary,visibility,contributions,'',''])
                if category:
                    if category not in categories: fail(sheet,row,'Category key does not identify a supplied Category.'); continue
                    dependencies.append({'unit_id': 'hierarchy-'+str(row), 'kind': 'dependent_association',
                        'task': X.TASKS['Category'], 'depends_on': ['community-CAT-'+category, 'community-TOP-'+key],
                        'sources': [{'sheet': sheet, 'row': row}],
                        'request': {'row_id': 'hierarchy-'+str(row), 'operation': 'add',
                                    'target_task': X.TASKS['Topic'], 'add_by': 'number'}})
            elif sheet == member_sheet:
                key, role, method, value = values
                if not method.strip() and not value.strip():
                    notes.append({'sheet': sheet, 'row': row, 'action':
                        'Skipped optional membership row: no selection method or person/group supplied; no membership requested.'})
                    continue
                if not method.strip() or not value.strip():
                    fail(sheet,row,'Complete both selection method and person/group, or leave both blank to omit membership.'); continue
                if key not in topics: fail(sheet,row,'Community key does not identify a supplied parent.'); continue
                methods = {'Person Number':'Person Number', 'Email':'Email', 'Username':'Username',
                           'Full Name':'Full Name', 'Person ID':'Person ID'}
                if method == 'Person':
                    # The consultant form explicitly permits names, person numbers and emails.
                    method = 'Email' if '@' in value else 'Person Number' if value.isdecimal() else 'Full Name'
                if method.lower() == 'user group':
                    emit(sheet,row,'Member Groups',['GROUP-'+str(row),'Add',prefix+key,'','','',
                                                    'Name',value,role,'',''])
                    records['Member Groups'][-1]['source']['group_reference_mode'] = 'name_or_number'
                    notes.append({'sheet': sheet, 'row': row, 'action':
                        'Existing User Group reference retained for exact name-or-number resolution. Blank evaluation defaults to Continuous; omitted withdrawal defaults to Yes. Explicit choices are preserved.'})
                    continue
                if method not in methods:
                    fail(sheet,row,'Selection method '+method+' requires a separately supported group/file/criteria workflow; individual additions support Full Name, Person Number, Email, Username or Person ID.'); continue
                emit(sheet,row,'Members',['MEM-'+str(row),'Add',prefix+key,'','','',method,value,role])
            else:
                key, number, title, kind = values
                if key not in topics: fail(sheet,row,'Community key does not identify a supplied parent.'); continue
                if number and title and ',' in number:
                    fail(sheet,row,'Use one number with its matching title, or a list of numbers with a blank title.'); continue
                kind = kind or 'Learning Item'
                emit(sheet,row,'Content Links',['LEARN-'+str(row),'Add',prefix+key,'','','',kind,
                                               'Number' if number else 'Name',number or title,'',''])
                if number and title:
                    records['Content Links'][-1]['source']['expected_content_title'] = title
        if populated > 100: fail(sheet,5,'Split requests exceeding 100 populated rows per input sheet.')
    return {'version': 4 if records.get('Member Groups') else 3, 'workbook_sha256': digest, 'records': records, 'errors': errors,
            'notes': notes, 'dependent_units': dependencies,
            'input_format': 'consultant_official_v1' if official else 'consultant_category_topic_v1'}
