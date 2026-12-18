"""Bounded, offline Community XLSX intake. Never executes formulas or Fusion calls."""
from datetime import date
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
import zipfile
import community_learning_target as targets
from xml.etree import ElementTree as ET

VERSION = 'FSCR Communities v4'
V3_VERSION = 'FSCR Communities v3'
V2_VERSION = 'FSCR Communities v2'
LEGACY_VERSION = 'FSCR Communities v1'
HEADERS = {
    'Communities': ['Community Ref', 'Action', 'Community Type', 'Find Existing By',
                    'Existing Community', 'Name / New Name', 'Description', 'Visibility',
                    'Allow Member Contributions'],
    'Content Links': ['Link Ref', 'Action', 'Parent Community Ref', 'Parent Community Type',
                      'Find Parent By', 'Existing Parent', 'Content Type', 'Find Content By',
                      'Existing Content'],
}
LEGACY_HEADERS = {name: list(headers) for name, headers in HEADERS.items()}
DATE_COLUMNS = {'Feature Start Date': 'featured_start', 'Feature End Date': 'featured_end'}
V2_HEADERS = {name: headers + list(DATE_COLUMNS) for name, headers in HEADERS.items()}
HEADERS = {**V2_HEADERS, 'Members': ['Member Ref', 'Action', 'Parent Community Ref',
    'Parent Community Type', 'Find Parent By', 'Existing Parent', 'Find Person By', 'Person', 'Role']}
V3_HEADERS = {name: list(headers) for name, headers in HEADERS.items()}
HEADERS = {**V3_HEADERS, 'Member Groups': ['Group Link Ref', 'Action', 'Parent Community Ref',
    'Parent Community Type', 'Find Parent By', 'Existing Parent', 'Find User Group By',
    'User Group', 'Role', 'Evaluation', 'Remove Members Who Leave Group']}
CONTENT_TASKS = {'Learning Item': 'discover-learning-item', 'Course': 'manage-courses', 'Self-paced Learning': 'manage-self-paced-learning',
                 'Learning Path': 'manage-learning-paths', 'Specialization': 'manage-learning-paths',
                 'Topic': 'manage-topics', 'Official Community': 'manage-official-communities',
                 'Self-service Community': 'self-service-community'}
VERSIONS = {LEGACY_VERSION: (1, LEGACY_HEADERS), V2_VERSION: (2, V2_HEADERS),
            V3_VERSION: (3, V3_HEADERS), VERSION: (4, HEADERS)}

TASKS = {'Official': 'manage-official-communities', 'Topic': 'manage-topics', 'Category': 'manage-categories'}
NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


class IntakeError(ValueError):
    """Safe diagnostic containing coordinates, never cell values."""


def require(condition, message):
    if not condition:
        raise IntakeError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def group_evaluation_choice(intake, evaluation=None, withdraw=None):
    """Fill omitted settings, preserving explicit cells and the Manager snapshot flow."""
    require(evaluation in (None, 'Once', 'Continuous'), 'Choose Once or Continuous.')
    require(withdraw is None or evaluation == 'Continuous' and withdraw in ('Yes', 'No'),
            'A withdrawal choice applies only with Continuous evaluation.')
    from community_intake_defaults import workbook
    return workbook(intake, evaluation, withdraw)


def read(path):
    from community_workbook_storage import private_path
    path = private_path(path)
    require(path.suffix.lower() == '.xlsx' and not path.is_symlink(), 'Select a regular XLSX file.')
    with path.open('rb') as stream:
        data = stream.read(10 * 1024 * 1024 + 1)
    require(len(data) <= 10 * 1024 * 1024, 'Workbook exceeds the 10 MiB intake limit.')
    return _parse(data)


def _parse(data):
    require(len(data) <= 10 * 1024 * 1024, 'Workbook exceeds the 10 MiB intake limit.')
    try:
        sheets = _read(data)
        if 'Categories' in sheets or 'Official communities' in sheets:
            from community_business_workbook import parse
            return parse(sheets, hashlib.sha256(data).hexdigest())
    except IntakeError:
        raise
    except (ValueError, KeyError, IndexError, ET.ParseError, zipfile.BadZipFile, RuntimeError) as exc:
        raise IntakeError('Invalid XLSX structure; use the Community template.') from exc
    version = sheets['Start Here'].get('A1')
    require(version in VERSIONS, 'Unsupported template version in Start Here!A1.')
    number, schema = VERSIONS[version]
    require(set(sheets) == {*schema, 'Start Here', 'Examples'}, 'Keep the sheets for this template version.')
    records = {}
    for name, headers in schema.items():
        cells = sheets[name]
        require([cells.get(chr(65+i)+'1', '') for i in range(len(headers))] == headers,
                name + ': keep the original headers for this template version in order.')
        allowed = {chr(65+i) for i in range(len(headers))}
        require(all(not value or re.match(r'[A-Z]+', address)[0] in allowed for address, value in cells.items()), name + ': unexpected populated column for template version.')
        rows = sorted({int(re.search(r'\d+$', address)[0]) for address, value in cells.items() if value})
        records[name] = []
        for row in rows:
            if row == 1:
                continue
            values = [cells.get(chr(65+i)+str(row), '') for i in range(len(headers))]
            if any(values):
                records[name].append({'source': {'sheet': name, 'row': row,
                    'cells': {h: f'{name}!{chr(65+i)}{row}' for i, h in enumerate(headers)}},
                    'values': dict(zip(headers, values))})
        require(len(records[name]) <= 100, name + ': split workbooks exceeding 100 populated rows.')
    return {'version': number, 'workbook_sha256': hashlib.sha256(data).hexdigest(), 'records': records}


def _read(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        parts = archive.infolist()
        names = [p.filename for p in parts]
        require(len(parts) <= 128 and len(set(names)) == len(names)
                and sum(p.file_size for p in parts) <= 50*1024*1024
                and all(p.file_size <= 10*1024*1024 and not p.flag_bits & 1 for p in parts),
                'Workbook archive is encrypted, duplicated or exceeds resource limits.')
        for name in names:
            require(not name.startswith('/') and '..' not in name.split('/') and '\\' not in name,
                    'Unsafe workbook archive path.')
            require(not any(x in name.lower() for x in ('vbaproject', 'externallinks', 'embeddings', 'activex')),
                    'Macros, external links and embedded objects are unsupported.')
        def xml(name):
            raw = archive.read(name)
            require(b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(), 'XML entities are unsupported.')
            return ET.fromstring(raw)
        for name in names:
            if name.endswith(('.xml', '.rels')):
                root = xml(name)
                require(not any(e.get('TargetMode') == 'External' for e in root.iter()), 'External relationships are unsupported.')
        rels = {r.get('Id'): r for r in xml('xl/_rels/workbook.xml.rels')}
        shared = []
        if 'xl/sharedStrings.xml' in names:
            shared = [''.join(t.text or '' for t in e.findall('.//x:t', NS)) for e in xml('xl/sharedStrings.xml')]
        business = {'Start here', 'Categories', 'Topics', 'Topic members', 'Topic learning'}
        official = {'Start here', 'Official communities', 'Community members', 'Community learning'}
        result, used, count = {}, set(), 0
        for sheet in xml('xl/workbook.xml').findall('x:sheets/x:sheet', NS):
            title = sheet.get('name')
            require(title in {*HEADERS, 'Start Here', 'Examples', *business, *official} and title not in result, 'Unexpected or duplicate worksheet.')
            require(sheet.get('state', 'visible') == 'visible', title + ': unhide worksheets.')
            rel = rels[sheet.get('{'+REL+'}id')]
            require(rel.get('Type', '').endswith('/worksheet'), 'Invalid worksheet relationship.')
            target = rel.get('Target', '')
            part = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            require(part.startswith('xl/') and part not in used, 'Invalid or shared worksheet part.')
            used.add(part)
            root = xml(part)
            input_sheet = title in HEADERS or title in (business | official) - {'Start here'}
            first_input_row = 1 if title in HEADERS else 5
            if input_sheet:
                merges = root.findall('x:mergeCells/x:mergeCell', NS)
                require(all(re.fullmatch(r'[A-Z]+[1-9][0-9]*:[A-Z]+[1-9][0-9]*', e.get('ref', ''))
                            and max(int(n) for n in re.findall(r'\d+', e.get('ref', ''))) < first_input_row
                            for e in merges), title + ': unmerge input cells.')
                require(not any(e.get('hidden') in ('1', 'true') for e in root.findall('x:cols/x:col', NS)), title + ': unhide input columns.')
            cells = {}
            for row in root.findall('x:sheetData/x:row', NS):
                require(not input_sheet or row.get('hidden') not in ('1', 'true'), title + ': unhide input rows.')
                for cell in row.findall('x:c', NS):
                    address = cell.get('r', '')
                    match = re.fullmatch(r'([A-Z]{1,2})([1-9][0-9]{0,3})', address)
                    count += 1
                    require(match and int(match[2]) <= 1001 and count <= 20000, 'Worksheet exceeds bounded cell limits.')
                    require(address not in cells, title + ': duplicate cell coordinates.')
                    require(cell.find('x:f', NS) is None, title+'!'+address+': replace formulas with literal text.')
                    kind = cell.get('t', 'n')
                    require(kind != 'e', title+'!'+address+': correct the error cell.')
                    value = cell.findtext('x:v', '', NS)
                    if kind == 's':
                        require(value.isdecimal() and int(value) < len(shared), 'Invalid shared string.')
                        value = shared[int(value)]
                    elif kind == 'inlineStr':
                        value = ''.join(e.text or '' for e in cell.findall('x:is//x:t', NS))
                    require(title == 'Start here' or not value or kind in ('s', 'inlineStr', 'str'), title+'!'+address+': store input as text, including numbers.')
                    require(len(value) <= 32767, title+'!'+address+': cell too long.')
                    if title in HEADERS:
                        require(not value or match[1] in 'ABCDEFGHIJK' and len(match[1]) == 1, title+': unexpected populated column.')
                    cells[address] = value
            result[title] = cells
        require({'Start Here', 'Communities', 'Content Links', 'Examples'} <= set(result) or set(result) in (business, official), 'Keep the Community template sheets.')
        return result


def plan(intake):
    """Produce execution units and provenance; no import keys or live identities invented."""
    intake = group_evaluation_choice(intake)
    units, parents, errors, links, selectors = [], {}, [], set(), set()
    creates = set()
    def fail(record, message):
        errors.append({'source': record['source'], 'failure_class': 'input_validation', 'message': message})
    for record in intake['records']['Communities']:
        v = record['values']; ref = v['Community Ref']; where = record['source']
        try:
            require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', ref) and ref not in parents, 'Enter a unique Community Ref using letters, numbers, underscores or hyphens.')
            require(v['Action'] in ('Create', 'Update') and v['Community Type'] in TASKS, 'Choose a supported action and Community type.')
            task = TASKS[v['Community Type']]
            require(v['Visibility'] in ('', 'Open', 'Closed', 'Secret'), 'Choose Open, Closed or Secret visibility.')
            require(v['Allow Member Contributions'] in ('', 'Yes', 'No'), 'Contributions must be Yes, No or blank.')
            require(v['Community Type'] != 'Category' or not v['Allow Member Contributions'], 'Category contributions must be blank.')
            inputs = {key: v[column] for column, key in [('Name / New Name', 'title'), ('Description', 'summary'), ('Visibility', 'visibility')] if v[column]}
            if v['Allow Member Contributions']:
                inputs['member_contributions'] = v['Allow Member Contributions'] == 'Yes'
            inputs.update(feature_dates(v))
            if v['Action'] == 'Create' and 'featured_end' in inputs:
                require('featured_start' in inputs, 'Feature End Date requires Feature Start Date on Create.')
            selector = {}
            if v['Action'] == 'Create':
                require(v['Name / New Name'].strip() and not v['Find Existing By'] and not v['Existing Community'], 'Create requires a name and blank existing selectors.')
                key = (task, v['Name / New Name'])
                require(key not in creates, 'Consolidate duplicate creation names for the same Community type.')
                creates.add(key)
            else:
                selector = selection(v['Find Existing By'], v['Existing Community'])
                require(inputs, 'Update needs at least one changed field; blanks preserve values.')
                key = (task, json.dumps(selector, sort_keys=True))
                require(key not in selectors, 'Consolidate updates targeting the same Community.')
                selectors.add(key)
            row = {'row_id': ref, 'operation': v['Action'].lower(), 'inputs': inputs, 'selector': selector}
            unit = {'unit_id': 'community-'+ref, 'kind': 'parent', 'task': task, 'request': {'rows': [row]}, 'sources': [where], 'depends_on': []}
            parents[ref] = unit; units.append(unit)
        except IntakeError as exc:
            fail(record, str(exc))
    seen = set()
    expanded = []
    for record in intake['records']['Content Links']:
        try:
            expanded.extend(expand_content(record))
        except IntakeError as exc:
            fail(record, str(exc))
    if len(expanded) > 100:
        fail({'source': {'sheet': 'Content Links'}}, 'Split requests exceeding 100 expanded content links.')
        expanded = []
    for record in expanded:
        v = record['values']; ref = v['Link Ref']; where = record['source']
        try:
            require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', ref) and ref not in links, 'Enter a unique Link Ref using letters, numbers, underscores or hyphens.')
            links.add(ref)
            require(v['Action'] in (('Add', 'Remove', 'Feature') if intake['version'] >= 2 else ('Add', 'Remove')), 'Choose an action supported by this template version; use v2 for Feature.')
            dates = feature_dates(v)
            require(v['Action'] != 'Feature' or dates, 'Feature requires at least one date; blanks preserve existing values.')
            parent = parents.get(v['Parent Community Ref'])
            if v['Parent Community Ref']:
                require(parent is not None, 'Parent Community Ref must reference a valid Communities row.')
                require(not any(v[k] for k in ('Parent Community Type', 'Find Parent By', 'Existing Parent')), 'Use a parent reference OR direct parent fields, not both.')
                task = parent['task']; selector = parent['request']['rows'][0]['selector'] if parent['kind'] == 'parent' else {}
                parent_key = ('ref', v['Parent Community Ref'])
            else:
                require(v['Parent Community Type'] in TASKS, 'Choose the existing parent Community type.')
                task = TASKS[v['Parent Community Type']]; selector = selection(v['Find Parent By'], v['Existing Parent'])
                parent_key = (task, json.dumps(selector, sort_keys=True))
            content = v['Content Type']
            require(content in CONTENT_TASKS and (CONTENT_TASKS[content] in targets.CHILDREN[task]
                    or content == 'Learning Item' and task != TASKS['Category']),
                    'Category accepts Topic/Official; Topic accepts learning items and Official/Self-service Communities; Official accepts learning items.')
            target = selection(v['Find Content By'], v['Existing Content'])
            key = (parent_key, v['Content Type'], json.dumps(target, sort_keys=True))
            require(key not in seen, 'Duplicate or conflicting content link; consolidate Add/Remove/Feature rows.')
            seen.add(key)
            row = {'row_id': ref, 'operation': v['Action'].lower(), 'target_task': CONTENT_TASKS[content], 'target': target, 'disposition': 'include', **dates}
            creating = parent and (parent['kind'] == 'combined' or parent['request']['rows'][0]['operation'] == 'create')
            if creating:
                require(v['Action'] == 'Add', 'New Communities support Add only; Feature needs an existing association.')
                parent_inputs = parent['request']['parent']['inputs'] if parent['kind'] == 'combined' else parent['request']['rows'][0]['inputs']
                require(not dates.get('featured_end') or dates.get('featured_start'), 'New association featured end requires start.')
                require(ref != v['Parent Community Ref'], 'Link Ref must differ from its parent Community Ref.')
                if parent['kind'] == 'parent':
                    original = parent['request']['rows'][0]
                    parent.update(kind='combined', request={'task': task, 'parent': {'row_id': original['row_id'], 'number_mode': 'fusion_generated', 'inputs': original['inputs']}, 'rows': []})
                parent['request']['rows'].append(row); parent['sources'].append(where)
            else:
                require(v['Action'] == 'Feature' or not dates, 'Existing-parent Add/Remove dates are unsupported; use Feature after adding.')
                # V3 additions use the qualified distinct parent/child number
                # mapping. Combined creates and legacy workbook routes retain
                # their existing contracts; the owner still checks live metadata.
                if intake['version'] >= 3 and v['Action'] == 'Add':
                    row['add_by'] = 'number'
                units.append({'unit_id': 'link-'+ref, 'kind': 'association', 'task': task,
                    'request': {'task': task, 'parent': selector, 'rows': [row]}, 'sources': [where],
                    'depends_on': [parent['unit_id']] if parent else []})
        except IntakeError as exc:
            fail(record, str(exc))
    # Route only after collecting every child: mixed dates are order independent.
    for unit in units:
        if unit['kind'] != 'combined':
            continue
        request = unit['request']; parent = request['parent']
        dated = lambda row: any(row.get(k) for k in ('featured_start', 'featured_end'))
        if dated(parent['inputs']) or any(dated(row) or row['target_task'] == 'discover-learning-item' for row in request['rows']):
            unit['pending_children'] = [
                {'row': row, 'source': source}
                for row, source in zip(request['rows'], unit['sources'][1:])]
            unit.update(kind='parent', stage='create_parent', request={'rows': [{
                'row_id': parent['row_id'], 'operation': 'create',
                'selector': {}, 'inputs': parent['inputs']}]})
    member_refs = set()
    for record in intake['records'].get('Members', []):
        v = record['values']; where = record['source']
        try:
            import community_membership_input as M
            ref = v['Member Ref']
            require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', ref) and ref not in member_refs,
                    'Enter a unique Member Ref.')
            member_refs.add(ref)
            require(v['Action'] == 'Add', 'Members sheet supports individual additions only.')
            parent = parents.get(v['Parent Community Ref'])
            if v['Parent Community Ref']:
                require(parent is not None, 'Parent Community Ref must reference a valid Communities row.')
                require(not any(v[k] for k in ('Parent Community Type', 'Find Parent By', 'Existing Parent')),
                        'Use a parent reference OR direct parent fields.')
                task = parent['task']; selector = {}
            else:
                require(v['Parent Community Type'] in TASKS, 'Choose the parent Community type.')
                task = TASKS[v['Parent Community Type']]
                selector = selection(v['Find Parent By'], v['Existing Parent'])
            require(v['Find Person By'] in M.KINDS, 'Choose a supported individual person selector; groups require a separate workflow.')
            try:
                person = M.reference({'kind': M.KINDS[v['Find Person By']], 'value': v['Person']})
                role = M.role(v['Role'])
            except ValueError as exc:
                raise IntakeError(str(exc)) from exc
            row = {'row_id': ref, 'person': person, 'role': role}
            units.append({'unit_id': 'member-'+ref, 'kind': 'membership', 'task': task,
                'request': {'parent': selector, 'rows': [row]}, 'sources': [where],
                'depends_on': [parent['unit_id']] if parent else []})
        except IntakeError as exc:
            fail(record, str(exc))
    group_refs, group_keys = set(), set()
    for record in intake['records'].get('Member Groups', []):
        v = record['values']; where = record['source']
        try:
            import community_group_membership_contract as G
            ref = v['Group Link Ref']
            require(intake['version'] >= 4, 'Use the v4 Member Groups sheet for group additions.')
            require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', ref) and ref not in group_refs,
                    'Enter a unique Group Link Ref.')
            group_refs.add(ref)
            require(v['Action'] == 'Add', 'Member Groups supports existing-group additions only.')
            parent = parents.get(v['Parent Community Ref'])
            if v['Parent Community Ref']:
                require(parent is not None, 'Parent Community Ref must reference a valid Communities row.')
                require(not any(v[k] for k in ('Parent Community Type', 'Find Parent By', 'Existing Parent')),
                        'Use a parent reference OR direct parent fields.')
                task = parent['task']; selector = {}; parent_key = ('ref', v['Parent Community Ref'])
            else:
                require(v['Parent Community Type'] in TASKS, 'Choose the parent Community type.')
                task = TASKS[v['Parent Community Type']]
                selector = selection(v['Find Parent By'], v['Existing Parent'])
                parent_key = (task, json.dumps(selector, sort_keys=True))
            require(v['Find User Group By'] in ('Name', 'Number'), 'Choose Name or Number for the existing User Group.')
            manager_expansion = v['Role'] == 'Manager'
            if manager_expansion:
                require(v['Evaluation'] == 'Once' and not v['Remove Members Who Leave Group'],
                        'Group Managers support one-time individual expansion only: choose Once and leave withdrawal blank.')
            try:
                intent = {'group': G.group_reference({'kind': v['Find User Group By'].lower(), 'value': v['User Group']}),
                          'role': v['Role'], 'evaluation': v['Evaluation'], 'withdraw': v['Remove Members Who Leave Group']}
                if not manager_expansion:
                    intent = G.normalize(intent)
            except ValueError as exc:
                raise IntakeError(str(exc)) from exc
            if manager_expansion:
                intent.update(role='Manager', mode='one_time_individual_expansion')
            key = (parent_key, intent['group']['kind'], intent['group']['value'], intent['role'])
            require(key not in group_keys, 'Duplicate or conflicting User Group request; consolidate the rows.')
            group_keys.add(key)
            units.append({'unit_id': 'group-'+ref, 'kind': 'manager_group_expansion' if manager_expansion else 'group_membership', 'task': task,
                'request': {'parent': selector, 'intent': intent}, 'sources': [where],
                'depends_on': [parent['unit_id']] if parent else []})
        except IntakeError as exc:
            fail(record, str(exc))
    errors.extend(deepcopy(intake.get('errors', [])))
    units.extend(deepcopy(intake.get('dependent_units', [])))
    notes = deepcopy(intake.get('notes', []))
    # A consultant workbook requests the business result, not a nested POST.
    # Keep qualified combined Course/Path and Category-to-Topic routes unchanged.
    # New-parent child permissions require a verified, persisted parent on the
    # current backend; reuse the existing dependency/session continuation.
    if intake.get('input_format') == 'consultant_official_v1' or any(
            u['kind'] == 'combined' and any(r['target_task'] in targets.STAGED_TARGETS for r in u['request']['rows'])
            for u in units):
        children = []
        for unit in units:
            if unit['kind'] != 'combined':
                continue  # Featuring/discovery already have their staged route.
            request = unit['request']; parent = request['parent']
            if intake.get('input_format') != 'consultant_official_v1' and not any(
                    r['target_task'] in targets.STAGED_TARGETS for r in request['rows']):
                continue
            for row, source in zip(request['rows'], unit['sources'][1:]):
                children.append({'unit_id': 'link-'+row['row_id'], 'kind': 'dependent_content',
                    'task': unit['task'], 'request': deepcopy(row), 'sources': [deepcopy(source)],
                    'depends_on': [unit['unit_id']]})
            unit.update(kind='parent', sources=unit['sources'][:1], request={'rows': [{
                'row_id': parent['row_id'], 'operation': 'create', 'selector': {},
                'inputs': parent['inputs']}]})
            notes.append({**unit['sources'][0], 'action':
                'Create and verify the Community first, then batch its child associations and members. '
                'One workbook is retained; each Data Loader batch has its own approval.'})
        units.extend(children)
    result = {'version': intake['version'], 'workbook_sha256': intake['workbook_sha256'], 'status': 'blocked' if errors else 'planned',
              'units': units, 'errors': errors, 'input_notes': notes, 'write_eligible': False, 'approval': None}
    if not units and not errors:
        result['status'] = 'empty'
    result['fingerprint'] = digest(result)
    return result


def expand_content(record):
    """Only numeric/reference lists are split; names containing commas stay whole."""
    value = record['values']
    raw = value['Existing Content']
    if value['Find Content By'] != 'Number' or ',' not in raw:
        return [record]
    parts = [part.strip() for part in raw.split(',')]
    require(len(parts) <= 100 and all(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', p) for p in parts),
            'Content numbers must be a nonempty comma-separated list of exact numbers.')
    require(len(set(parts)) == len(parts), 'Duplicate content numbers in the same cell; consolidate the list.')
    ref = value['Link Ref']
    require(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', ref), 'Enter a valid Link Ref before expanding content.')
    output = []
    for index, part in enumerate(parts, 1):
        row = deepcopy(record)
        row['values'].update({'Link Ref': ref[:60]+'__'+digest(ref)[:8]+'_'+str(index), 'Existing Content': part})
        row['source'].update(list_position=index, original_ref=ref)
        output.append(row)
    return output


def selection(mode, value):
    require(mode in ('Name', 'Number') and value.strip() and value == value.strip()
            and not any(ord(c) < 32 for c in value), 'Choose Name or Number and enter an exact, nonblank value without surrounding whitespace.')
    return {'title' if mode == 'Name' else 'number': value}


def intact(value):
    require(value.get('fingerprint') == digest({k: v for k, v in value.items() if k != 'fingerprint'}), 'Intake artifact changed; rebuild it.')


def feature_dates(values):
    result = {}
    for column, key in DATE_COLUMNS.items():
        value = values.get(column, '')
        if value == '':
            continue
        require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value),
                column + ': use YYYY-MM-DD text; clearing is unsupported.')
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise IntakeError(column + ': enter a valid calendar date.') from exc
        result[key] = value
    require(not all(k in result for k in ('featured_start', 'featured_end')) or
            result['featured_start'] <= result['featured_end'], 'Feature Start Date cannot follow Feature End Date.')
    return result
