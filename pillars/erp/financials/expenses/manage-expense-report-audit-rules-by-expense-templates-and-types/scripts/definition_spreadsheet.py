"""Read definition tables as literal values; never evaluate spreadsheet code."""
from importlib import metadata, util
import io
import re
import posixpath
from pathlib import PurePosixPath
from xml.etree import ElementTree
import zipfile

from definition_intake import map_table
from definition_semantics import DefinitionError
import definition_workbook_layout as layout

SHEETS = {'Rule Sets': 'rule_sets', 'Criteria': 'rules'}
HEADERS = {'Rule Sets': ['Operation', 'Name', 'Business Unit', 'Description'],
           'Criteria': ['Operation', 'Rule Set Name', 'Business Unit', 'Expense Template',
                        'Expense Type', 'Currency', 'Amount', 'Cumulative Amount', 'Period']}


def _merged_input_guard(raw):
    """Excel hides covered merged cells; never import concealed input values."""
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    root=ElementTree.fromstring(raw);covered=set();all_merged=set();area=0
    for merge in root.iter(ns+'mergeCell'):
        match=re.fullmatch(r'([A-K])([1-9][0-9]*):([A-K])([1-9][0-9]*)',merge.get('ref',''))
        if not match:raise DefinitionError('Unsupported merged-cell range in the input workbook.')
        left,top,right,bottom=match.groups();top=int(top);bottom=int(bottom)
        if bottom>509 or bottom<top or right<left:raise DefinitionError('Invalid merged-cell range.')
        area+=(ord(right)-ord(left)+1)*(bottom-top+1)
        if area>10_000:raise DefinitionError('Workbook merged-cell ranges exceed intake limits.')
        cells={chr(c)+str(r) for c in range(ord(left),ord(right)+1) for r in range(top,bottom+1)}
        if cells & all_merged:raise DefinitionError('Overlapping merged cells cannot be imported.')
        all_merged.update(cells);covered.update(cells-{left+str(top)})
    for cell in root.iter(ns+'c'):
        if cell.get('r') in covered and (cell.find(ns+'v') is not None or cell.find(ns+'f') is not None or ''.join(cell.itertext()).strip()):
            raise DefinitionError('A covered merged cell contains concealed data; unmerge and review the affected rule.')


def _rows(sheet, width, limit):
    sheet.reset_dimensions()
    rows = []
    for number, cells in enumerate(sheet.iter_rows(), 1):
        if number > limit or len(cells) > width:
            raise DefinitionError('Definition tables allow 500 data rows and only their declared columns.')
        if any(c.data_type in ('f', 'e') for c in cells):
            raise DefinitionError(f'{sheet.title}, row {number}: formulas and error cells cannot be imported.')
        values = [c.value for c in cells]
        rows.append(values + [None] * (width-len(values)))
    return rows


def _combined(sheet):
    rows = _rows(sheet, len(layout.HEADERS), layout.LAST_ROW)
    groups = [layout.GROUPS['A1'], None, None, None, layout.GROUPS['E1']] + [None]*6
    if len(rows) < 2 or rows[0] not in (groups, [None]*len(layout.HEADERS)) or rows[1] not in (layout.HEADERS, layout.DISPLAY_HEADERS, layout.PREVIOUS_DISPLAY_HEADERS):
        raise DefinitionError('Audit Rules: group headings or headers differ from the workbook contract.')
    result = {'rule_sets': [], 'rules': [], 'questions': [], 'source_evidence': [],
              'import_ready': False, 'spreadsheet_layout': 'combined'}
    parents = {}
    for number, values in enumerate(rows[2:], layout.FIRST_ROW):
        if not any(v not in (None, '') for v in values):
            continue
        child = any(v not in (None, '') for v in values[4:])
        parent = values[0] not in (None, '') or values[3] not in (None, '') or not child
        for active, table, title, cells in (
                (parent, 'rule_sets', 'Rule Sets', values[:4]),
                (child, 'rules', 'Criteria', [values[4], values[1], values[2], *values[5:]])):
            if not active:
                continue
            mapped = map_table(HEADERS[title], [cells], table=table)
            row = mapped[table][0]
            if (table == 'rule_sets' and row.get('Name') and row.get('BuName')
                    and row.get('Operation') in ('Create', 'Edit')):
                key = (row['Name'], row['BuName'])
                normalized = {k: None if v == '' else v for k, v in row.items()}
                if key in parents and parents[key] != normalized:
                    raise DefinitionError(f'Row {number}: conflicting rule operations or descriptions for the same Name and Business Unit.')
                if key not in parents:
                    result[table].append(row)
                    parents[key] = normalized
            else:
                result[table].append(row)
            for question in mapped['questions']:
                result['questions'].append(dict(question, row=number, sheet=layout.SHEET,
                    group='Audit Rule' if table == 'rule_sets' else 'Expense Templates and Types',
                    question=question['question'].replace('Row 2:', f'Row {number}:')))
            for evidence in mapped['source_evidence']:
                result['source_evidence'].append(dict(evidence, row=number, sheet=layout.SHEET, table=table))
    return result


def _has_shared_rule_cells(raw):
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    rel='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        book=ElementTree.fromstring(archive.read('xl/workbook.xml'))
        selected=[s.get(rel) for s in book.iter(ns+'sheet') if s.get('name')==layout.SHEET]
        links=ElementTree.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        targets=[r.get('Target','') for r in links if r.get('Id') in selected]
        if len(selected)!=1 or len(targets)!=1:
            raise DefinitionError('Audit Rules worksheet relationship is ambiguous.')
        target=targets[0]
        target=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        if not target.startswith('xl/worksheets/') or target not in archive.namelist():
            raise DefinitionError('Audit Rules worksheet relationship is unsupported.')
        root=ElementTree.fromstring(archive.read(target))
        for merge in root.iter(ns+'mergeCell'):
            match=re.fullmatch(r'([A-D])([1-9][0-9]*):([A-D])([1-9][0-9]*)',merge.get('ref',''))
            if match and int(match[2])>=3 and int(match[4])>int(match[2]):return True
    return False


def _grouped(sheet, *, individual=False):
    rows = _rows(sheet, 10, layout.LAST_ROW)
    if (len(rows) < 2 or rows[0] not in ([None]*10,
            [layout.GROUPS['A1'],None,None,None,layout.GROUPS['E1']]+[None]*5)
            or rows[1] not in layout.GROUPED_HEADER_VARIANTS):
        raise DefinitionError('Audit Rules: group headings or headers differ from the workbook contract.')
    result = {'rule_sets': [], 'rules': [], 'questions': [], 'source_evidence': [],
              'import_ready': False, 'spreadsheet_layout': 'entries' if individual else 'grouped'}
    context = None
    context_row = None
    seen = set()
    parents = {}
    for number, values in enumerate(rows[2:], layout.FIRST_ROW):
        if all(v in (None,'') for v in values):
            continue
        anchor = individual or any(v not in (None,'') for v in values[:4])
        child = any(v not in (None,'') for v in values[4:])
        if anchor:
            context = values[:4]
            context_row = number
            key = tuple(context[1:3])
            if all(v not in (None,'') for v in key):
                if key in seen and not individual:
                    raise DefinitionError(f'Row {number}: list each audit rule once, followed by its criteria.')
                seen.add(key)
        # An orphan or incomplete new heading never borrows keys from a prior rule.
        parent = context if context is not None else [None]*4
        for active, table, title, cells in (
            (anchor and any(v not in (None,'') for v in values[:4]), 'rule_sets', 'Rule Sets', values[:4]),
            (child, 'rules', 'Criteria', [parent[0],parent[1],parent[2],*values[4:]])):
            if not active:
                continue
            mapped = map_table(HEADERS[title], [cells], table=table)
            if individual and table=='rule_sets' and all(values[i] not in (None,'') for i in (0,1,2)):
                key=(values[1],values[2]);parent_row=mapped[table][0]
                normalized={k:None if v=='' else v for k,v in parent_row.items()}
                if key in parents and parents[key]!=normalized:
                    raise DefinitionError(f'Row {number}: conflicting rule actions or descriptions for the same Name and Business Unit.')
                if key not in parents:result[table].extend(mapped[table])
                parents[key]=normalized
            else:
                result[table].extend(mapped[table])
            for q in mapped['questions']:
                result['questions'].append(dict(q,row=number,sheet=layout.SHEET,
                    group='Audit Rule' if table=='rule_sets' else 'Expense Templates and Types',
                    question=q['question'].replace('Row 2:',f'Row {number}:')))
            for item in mapped['source_evidence']:
                result['source_evidence'].append(dict(item,row=number,sheet=layout.SHEET,
                    table=table,rule_heading_row=context_row))
    return result


def _forms(sheets):
    from form_workbook import HEADERS as fields, LABELS, FIRST_ROW, LAST_ROW
    if len(sheets)>50:
        raise DefinitionError('Split more than 50 audit rule forms into reviewed batches.')
    result={'rule_sets':[],'rules':[],'questions':[],'source_evidence':[],
            'import_ready':False,'spreadsheet_layout':'rule-forms'}
    seen=set()
    for sheet in sheets:
        rows=_rows(sheet,6,LAST_ROW)
        def value(ref):
            column=ord(ref[0])-65;row=int(ref[1:])-1
            return rows[row][column] if row<len(rows) else None
        if any(value(ref)!=label for ref,label in LABELS.items()) or len(rows)<9 or rows[8]!=fields:
            raise DefinitionError(f'{sheet.title}: audit rule form labels or criteria headers differ from the workbook contract.')
        inputs={'B3','E3','B4','B5'}
        headers={f'{chr(65+c)}9' for c in range(6)}
        for r,row in enumerate(rows[:9],1):
            for col,cell in enumerate(row):
                ref=chr(65+col)+str(r)
                if ref not in inputs|set(LABELS)|headers and cell not in (None,''):
                    raise DefinitionError(f'{sheet.title}, {ref}: enter values only in the form input cells or criteria table.')
        parent=[value(ref) for ref in ('B3','B4','E3','B5')]
        criteria=rows[FIRST_ROW-1:]
        if all(v in (None,'') for v in parent) and not any(any(v not in (None,'') for v in row) for row in criteria):continue
        key=tuple(parent[1:3])
        if all(v not in (None,'') for v in key):
            if key in seen:raise DefinitionError('Use one form per exact audit rule Name and Business Unit.')
            seen.add(key)
        tables=[('rule_sets','Rule Sets',3,parent)]
        tables.extend(('rules','Criteria',r,[*parent[:3],*row])
                      for r,row in enumerate(criteria,FIRST_ROW) if any(v not in (None,'') for v in row))
        if len(result['rules'])+len(tables)-1>500:
            raise DefinitionError('Split more than 500 total criteria into reviewed batches.')
        for table,title,number,cells in tables:
            mapped=map_table(HEADERS[title],[cells],table=table,_allow_empty_row=True)
            result[table].extend(mapped[table])
            result['questions'].extend(dict(q,row=number,sheet=sheet.title,
                group='Audit Rule' if table=='rule_sets' else 'Expense Templates and Types',
                question=q['question'].replace('Row 2:',f'{sheet.title}, row {number}:')) for q in mapped['questions'])
            result['source_evidence'].extend(dict(e,row=number,sheet=sheet.title,table=table) for e in mapped['source_evidence'])
    if not result['rule_sets']:raise DefinitionError('No definition changes were supplied.')
    return result


def read_workbook(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 20_000_000:
        raise DefinitionError('Supply a nonempty XLSX of at most 20 MB.')
    try:
        reviewed = metadata.version('openpyxl') == '3.1.5' and metadata.version('et-xmlfile') == '2.0.0'
    except metadata.PackageNotFoundError as exc:
        raise DefinitionError('The reviewed XLSX runtime is unavailable; see requirements.txt.') from exc
    if not reviewed or util.find_spec('lxml') is not None:
        raise DefinitionError('Use the reviewed isolated XLSX runtime in requirements.txt, without lxml.')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.infolist()
            if (len(members) > 1000 or len({m.filename for m in members}) != len(members)
                    or sum(m.file_size for m in members) > 20_000_000):
                raise DefinitionError('XLSX has duplicate members or exceeds intake limits.')
            for member in members:
                name = member.filename.lower()
                if (PurePosixPath(name).is_absolute() or '..' in PurePosixPath(name).parts
                        or '\\' in name or member.flag_bits & 1 or 'vbaproject' in name
                        or name.startswith(('xl/externallinks/', 'xl/embeddings/', 'xl/macrosheets/', 'xl/dialogsheets/'))
                        or name == 'xl/connections.xml'):
                    raise DefinitionError('Unsupported XLSX path, encryption, macros, links or embedded content.')
                if name.endswith(('.xml', '.rels')):
                    raw_xml = archive.read(member)
                    xml = raw_xml.lower()
                    if b'\x00' in xml or b'<!doctype' in xml or b'<!entity' in xml:
                        raise DefinitionError('Unsupported XML encoding or entity declaration.')
                    if name.startswith('xl/worksheets/') and name.endswith('.xml'):
                        _merged_input_guard(raw_xml)
                    if name.endswith('.rels'):
                        relationships = ElementTree.fromstring(raw_xml)
                        if any(value.strip().casefold() == 'external'
                               for element in relationships.iter()
                               for key, value in element.attrib.items()
                               if key.rsplit('}', 1)[-1].casefold() == 'targetmode'):
                            raise DefinitionError('XLSX external relationships cannot be imported.')
        from openpyxl import load_workbook
        book = load_workbook(io.BytesIO(raw), read_only=True, data_only=False, keep_links=False)
        try:
            visible = {s.title for s in book if s.sheet_state == 'visible'}
            if visible and all(book[title]['A1'].value=='Audit Rule' and book[title]['A3'].value=='Operation *' for title in visible):
                return _forms([sheet for sheet in book if sheet.sheet_state=='visible'])
            if visible == {layout.SHEET}:
                sheet = book[layout.SHEET]
                header = [c.value for c in next(sheet.iter_rows(min_row=2,max_row=2))]
                result = (_grouped(sheet,individual=header==layout.GROUPED_HEADERS and not _has_shared_rule_cells(raw))
                          if header in layout.GROUPED_HEADER_VARIANTS else _combined(sheet))
                if not (result['rule_sets'] or result['rules']):
                    raise DefinitionError('No definition changes were supplied.')
                return result
            if visible != set(SHEETS):
                raise DefinitionError('Use the Audit Rules worksheet, or an unchanged legacy Rule Sets and Criteria workbook.')
            result = {'rule_sets': [], 'rules': [], 'questions': [], 'source_evidence': [], 'import_ready': False}
            for title, table in SHEETS.items():
                sheet = book[title]
                rows = _rows(sheet, len(HEADERS[title]), 501)
                if not rows or rows[0] != HEADERS[title]:
                    raise DefinitionError(f'{title}: headers differ from the definition workbook contract.')
                if any(any(v not in (None, '') for v in row) for row in rows[1:]):
                    mapped = map_table(rows[0], rows[1:], table=table)
                    result[table] = mapped[table]
                    result['questions'].extend(dict(q, sheet=title) for q in mapped['questions'])
                    result['source_evidence'].extend(dict(e, sheet=title) for e in mapped['source_evidence'])
            if not (result['rule_sets'] or result['rules']):
                raise DefinitionError('No definition changes were supplied.')
            return result
        finally:
            book.close()
    except DefinitionError:
        raise
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, zipfile.BadZipFile, SyntaxError, EOFError) as exc:
        raise DefinitionError('Unreadable definition XLSX; no rows were imported.') from exc
