"""Verify owned multi-BU data, then read the literal selected BU context.

Cached formula results never supply choices, assignment history or identity.
Workbook evidence remains unauthenticated and requires fresh pre-import checks.
"""
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_inline_bu_reader import read_inline_bu_workbook
from assignment_inline_bu_workbook import build_inline_bu_bytes
from assignment_layout import UI_SHEET
from assignment_semantics import AssignmentError
from assignment_shared_bu_reader import NS, REL, TAG, _literal, _member, _text
from assignment_spreadsheet import _check_archive, _check_runtime


TEMPLATE = Path(__file__).resolve().parents[1]/'assets/expense-rule-assignments.xlsx'
_ADDRESS = re.compile(r'([A-Z]{1,3})([1-9][0-9]*)\Z')
_QUOTED = re.compile(r'("(?:[^"]|"")*")')
_SHARED_RANGE = re.compile(r'(\$?[A-Z]{1,2}\$?[1-9][0-9]*)(?::(\$?[A-Z]{1,2}\$?[1-9][0-9]*))?\Z')


def _formula(text):
    if not isinstance(text,str) or not text:
        raise AssignmentError('Multi-BU validation requires exact owned scalar formulas.')
    # Excel may remove optional quotes around simple worksheet names, but
    # text literals and names containing spaces must retain their exact text.
    parts = _QUOTED.split(text)
    for index in range(0,len(parts),2):
        for sheet in ('ReferenceData','ValidationData','MultiBUData'):
            parts[index] = parts[index].replace("'"+sheet+"'!",sheet+'!')
    return ''.join(parts)


def _cells(tree):
    result,seen_rows = {},set()
    data = tree.find(TAG('sheetData'))
    if data is None:
        raise AssignmentError('Multi-BU workbook is missing worksheet data.')
    for row in data:
        number = row.get('r','')
        if (row.tag != TAG('row') or not number.isdecimal() or not 1 <= int(number) <= 1048576
                or number in seen_rows):
            raise AssignmentError('Multi-BU worksheet rows are invalid or duplicated.')
        seen_rows.add(number)
        for cell in row:
            address = cell.get('r','')
            match = _ADDRESS.fullmatch(address)
            if (cell.tag != TAG('c') or match is None or match[2] != number or address in result
                    or len(match[1]) > 2 or (len(match[1]) == 2 and match[1] > 'CB')):
                raise AssignmentError('Multi-BU worksheet cells exceed their owned bounds or are duplicated.')
            result[address] = cell
    return result


def _point(address):
    match = _ADDRESS.fullmatch(address.replace('$',''))
    if match is None:
        raise AssignmentError('Shared formula range is not a bounded worksheet reference.')
    column = 0
    for letter in match[1]:column = column*26+ord(letter)-64
    row = int(match[2])
    if not 1 <= column <= 80 or not 1 <= row <= 1048576:
        raise AssignmentError('Shared formula range exceeds owned worksheet bounds.')
    return column,row


def _expand_formulas(cells):
    """Normalize native Excel storage only; the caller still proves ownership.

    Shared ranges may have unused blank tails after a native save. Translate
    only actual formula followers, never create cells from a declared range.
    """
    groups = {}
    for address,cell in cells.items():
        formulas = cell.findall(TAG('f'))
        if not formulas:continue
        if (len(formulas) != 1 or len(cell.findall(TAG('v'))) > 1
                or any(child.tag not in (TAG('f'),TAG('v')) for child in cell)):
            raise AssignmentError('Multi-BU workbook permits only owned scalar or shared formulas.')
        formula = formulas[0]
        if formula.get('ca') not in (None,'0','1','false','true'):
            raise AssignmentError('Formula calculation flags must be legal Boolean values.')
        kind = formula.get('t','normal')
        if kind == 'normal':
            if set(formula.attrib)-{'t','ca'} or not isinstance(formula.text,str) or not formula.text:
                raise AssignmentError('Multi-BU scalar formula storage is invalid.')
            formula.attrib.clear()
        elif kind == 'shared':
            index = formula.get('si','')
            if (set(formula.attrib)-{'t','si','ref','ca'} or not re.fullmatch(r'0|[1-9][0-9]*',index)
                    or int(index)>4294967295):
                raise AssignmentError('Shared formula group attributes are invalid.')
            group = groups.setdefault(index,{'anchor':None,'members':[]})
            group['members'].append((address,formula))
            if formula.get('ref') is not None:
                if group['anchor'] is not None or not isinstance(formula.text,str) or not formula.text:
                    raise AssignmentError('Shared formula groups require exactly one text anchor.')
                match = _SHARED_RANGE.fullmatch(formula.get('ref'))
                if match is None:
                    raise AssignmentError('Shared formula range is invalid.')
                low,high = _point(match[1]),_point(match[2] or match[1])
                if (low[0]>high[0] or low[1]>high[1]
                        or (high[0]-low[0]+1)*(high[1]-low[1]+1)>1000000):
                    raise AssignmentError('Shared formula range exceeds its bounded contract.')
                group['anchor']=(address,formula.text,low,high)
            elif formula.text not in (None,''):
                raise AssignmentError('Shared formula followers must not carry alternate formula text.')
        else:
            raise AssignmentError('Array, data-table and unknown formula types cannot be imported.')
    if groups:
        _check_runtime()
        from openpyxl.formula.translate import Translator
        for group in groups.values():
            if group['anchor'] is None:
                raise AssignmentError('Shared formula follower has no owned anchor.')
            origin,text,low,high = group['anchor']
            try:
                translator=Translator('='+text,origin=origin)
            except Exception as exc:
                raise AssignmentError('Shared formula anchor cannot be normalized without evaluation.') from exc
            for address,formula in group['members']:
                point = _point(address)
                if not low[0]<=point[0]<=high[0] or not low[1]<=point[1]<=high[1]:
                    raise AssignmentError('Shared formula cell is outside its anchor range.')
                try:
                    translated = translator.translate_formula(address)
                except Exception as exc:
                    raise AssignmentError('Shared formula cannot be normalized without evaluation.') from exc
                if not isinstance(translated,str) or not translated.startswith('='):
                    raise AssignmentError('Shared formula expansion did not produce a scalar expression.')
                formula.attrib.clear()
                formula.text=translated[1:]


def _specs(cells,strings,*,formulas_only=False):
    _expand_formulas(cells)
    result = {}
    for address,cell in cells.items():
        formulas = cell.findall(TAG('f'))
        if formulas:
            if (len(formulas) != 1 or formulas[0].attrib
                    or any(child.tag not in (TAG('f'),TAG('v')) for child in cell)):
                raise AssignmentError('Multi-BU workbook permits only exact owned scalar formulas.')
            result[address] = ('f',_formula(formulas[0].text))
        elif not formulas_only:
            value = _literal(cell,strings)
            if value not in (None,''):
                result[address] = ('s' if isinstance(value,str) else 'n',value)
    return result


def _operation_header(main,strings):
    """Accept the owned Operation header and its earlier private variant."""
    cells = _cells(main)
    merges = main.find(TAG('mergeCells'))
    if merges is None:
        raise AssignmentError('Retain the owned Operation and assignment heading merges.')
    references=[node.get('ref') for node in merges]
    common={'A1:C1','D1:H1','C3:E3','F3:H3','I3:K3','L3:N3'}
    label = _literal(cells.get('A3'),strings)
    new = label=='Operation *' and set(references)==common|{'A3:B4'}
    old = label=='Assignment' and set(references)==common|{'A3:B3'}
    if len(references)!=7 or not (new or old):
        raise AssignmentError('Retain the exact owned Operation header layout.')
    a4,b3,b4=(_literal(cells.get(address),strings) for address in ('A4','B3','B4'))
    if (b3 not in (None,'') or b4 not in (None,'','Business Unit *')
            or (new and a4 not in (None,'')) or (old and a4!='Operation *')):
        raise AssignmentError('The Operation header contains unsupported extra input.')
    originals={}
    for address,cell in cells.items():
        if _ADDRESS.fullmatch(address)[2] in ('3','4'):
            value=_literal(cell,strings)
            if value not in (None,''):
                originals[address]=value
    if new:
        next(node for node in merges if node.get('ref')=='A3:B4').set('ref','A3:B3')
    data=main.find(TAG('sheetData'))
    for address,value in (('A3','Assignment'),('A4','Operation *'),('B4','Business Unit *')):
        row=next(node for node in data if node.get('r')==address[1:])
        cell=cells.get(address)
        if cell is None:
            cell=ET.SubElement(row,TAG('c'),r=address)
        cell[:]=[];cell.set('t','inlineStr')
        ET.SubElement(ET.SubElement(cell,TAG('is')),TAG('t')).text=value
        row[:]=sorted(row,key=lambda node:(len(_ADDRESS.fullmatch(node.get('r'))[1]),
                                          _ADDRESS.fullmatch(node.get('r'))[1]))
    return ('operation' if new else 'legacy_assignment'),originals


def _names(book):
    result = {}
    for node in book.findall(TAG('definedNames')+'/'+TAG('definedName')):
        name = node.get('name','')
        if name.startswith(('AR_','AV','MB')):
            if name in result or node.get('localSheetId') is not None:
                raise AssignmentError('Multi-BU owned names must be unique workbook-level references.')
            result[name] = _formula(node.text)
    return result


def _controls(tree):
    result = []
    for node in tree.findall(TAG('dataValidations')+'/'+TAG('dataValidation')):
        result.append(('validation',node.get('sqref'),node.get('type'),node.get('operator'),
                       tuple((child.tag,_formula(child.text[1:] if child.text and child.text.startswith('=') else child.text)) for child in node
                             if child.tag in (TAG('formula1'),TAG('formula2')))))
    for block in tree.findall(TAG('conditionalFormatting')):
        for rule in block:
            result.append(('highlight',block.get('sqref'),rule.get('type'),rule.get('operator'),
                           tuple(_formula(child.text) for child in rule.findall(TAG('formula')))))
    return sorted(result,key=repr)


def _open(data):
    archive = zipfile.ZipFile(io.BytesIO(data))
    try:
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        rels = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        by_id = {node.get('Id'):node for node in rels}
        if len(by_id) != len(rels):
            raise AssignmentError('Multi-BU workbook relationships are duplicated.')
        entries = book.findall(TAG('sheets')+'/'+TAG('sheet'))
        if any(entry.get('name')=='MultiBUData' for entry in entries):
            properties=book.findall(TAG('workbookPr'))
            if (len(properties)>1 or any(node.get('date1904') not in (None,'0','false')
                                         for node in properties)):
                raise AssignmentError('Multi-BU workbook requires the 1900 date system; regenerate the customer template.')
        parts = {}
        for entry in entries:
            relationship = by_id[entry.get('{'+REL+'}id')]
            if relationship.get('Type') != REL+'/worksheet':
                raise AssignmentError('Multi-BU worksheet relationship has the wrong type.')
            if entry.get('name') in parts:
                raise AssignmentError('Multi-BU worksheet names are duplicated.')
            parts[entry.get('name')] = _member(relationship,archive.namelist())
        if len(set(parts.values())) != len(parts):
            raise AssignmentError('Multi-BU worksheet targets must be distinct.')
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            table = ET.fromstring(archive.read('xl/sharedStrings.xml'))
            strings = [''.join(text.text or '' for text in item.iter(TAG('t'))) for item in table]
        trees = {name:ET.fromstring(archive.read(part)) for name,part in parts.items()}
        return archive,book,entries,parts,trees,strings
    except Exception:
        archive.close()
        raise


def _integer(value,minimum,maximum,label):
    if type(value) is not int or not minimum <= value <= maximum:
        raise AssignmentError('Invalid multi-BU '+label+'.')
    return value


def _unique_object(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise AssignmentError('Multi-BU retained model contains duplicate JSON fields.')
        result[key] = value
    return result


def read_multi_bu_workbook(data, *, business_unit=None):
    """Read a verified structural bundle, or return None for legacy layouts."""
    from assignment_multi_bu_workbook import (MULTI_BU_MARKER,MULTI_BU_SHEET,MODEL_CHUNK_SIZE,
                                             MAX_MODEL_BYTES,MAX_LITERAL_CELLS,build_multi_bu_bytes)
    actual = expected = materialized = None
    try:
        _check_archive(data,max_expanded_bytes=64_000_000)
        actual = _open(data)
        archive,book,entries,parts,trees,strings = actual
        if MULTI_BU_SHEET not in parts:
            if 'MB_BU_INDEX' in _names(book):
                raise AssignmentError('Multi-BU owned names require their retained context sheet.')
            return None
        states = [(entry.get('name'),entry.get('state','visible')) for entry in entries]
        if states != [(UI_SHEET,'visible'),('ReferenceData','veryHidden'),
                      ('ValidationData','veryHidden'),(MULTI_BU_SHEET,'veryHidden')]:
            raise AssignmentError('Multi-BU customer input requires one visible sheet and three veryHidden owned data sheets.')
        cells = _cells(trees[MULTI_BU_SHEET])
        if len(cells) > MAX_LITERAL_CELLS+1:
            raise AssignmentError('Multi-BU retained data exceeds its bounded cell count.')
        literals = _specs(cells,strings)
        if sum(kind != 'f' for kind,value in literals.values()) > MAX_LITERAL_CELLS:
            raise AssignmentError('Multi-BU retained data exceeds its bounded contract.')
        get = lambda address:_literal(cells.get(address),strings)
        if get('A1') != MULTI_BU_MARKER or get('H1') != MODEL_CHUNK_SIZE:
            raise AssignmentError('Unsupported multi-BU retained-model contract.')
        generated_at = _text(get('B1'),'generation time')
        generated = datetime.fromisoformat(generated_at.replace('Z','+00:00'))
        if generated.utcoffset() is None:
            raise AssignmentError('Multi-BU generation time requires a timezone.')
        count = _integer(get('F1'),1,10000,'Business Unit count')
        models,names,identifiers = [],set(),set()
        expected_start,total_bytes = count+5,0
        for index in range(1,count+1):
            row = index+2
            if get('A'+str(row)) != index:
                raise AssignmentError('Multi-BU manifest order is incomplete or ambiguous.')
            name = _text(get('B'+str(row)),'manifest name',business_name=True)
            identifier = get('C'+str(row))
            if (not isinstance(identifier,str) or not re.fullmatch(r'[1-9][0-9]*',identifier)
                    or name in names or identifier in identifiers):
                raise AssignmentError('Multi-BU manifest requires unique exact names and positive IDs.')
            names.add(name); identifiers.add(identifier)
            first = _integer(get('D'+str(row)),expected_start,expected_start,'model block start')
            height = _integer(get('E'+str(row)),1,1048576-first+1,'model block height')
            chunks = _integer(get('F'+str(row)),1,height,'model chunk count')
            fragments = []
            for chunk in range(chunks):
                position = str(first+chunk)
                if get('A'+position) != index or get('B'+position) != chunk+1:
                    raise AssignmentError('Multi-BU model chunks are incomplete or out of order.')
                text = get('C'+position)
                if not isinstance(text,str) or not 1 <= len(text.encode('utf-16-le'))//2 <= MODEL_CHUNK_SIZE:
                    raise AssignmentError('Multi-BU model fragments must be bounded literal text.')
                fragments.append(text)
            raw = ''.join(fragments)
            total_bytes += len(raw.encode('utf-8'))
            if total_bytes > MAX_MODEL_BYTES:
                raise AssignmentError('Multi-BU retained models exceed the bounded input size.')
            def invalid_constant(value):
                raise AssignmentError('Multi-BU retained JSON contains an invalid numeric constant.')
            model = json.loads(raw,object_pairs_hook=_unique_object,parse_constant=invalid_constant)
            if not isinstance(model,dict) or model.get('business_unit') != name or str(model.get('business_unit_id')) != identifier:
                raise AssignmentError('Multi-BU retained model differs from its manifest identity.')
            models.append(model)
            expected_start = first+height+1
        selected = _literal(_cells(trees[UI_SHEET]).get('D1'),strings)
        if selected in (None,''):
            selected = None
        if selected is not None and (not isinstance(selected,str) or selected not in names):
            raise AssignmentError('Select an exact Business Unit with a retained prepared context.')
        if business_unit is not None and selected is not None and business_unit != selected:
            raise AssignmentError('Selected Business Unit differs from the current request.')
        # Regeneration checks every context, including unselected ones, at the
        # retained generation clock. Delayed customer intake stays readable.
        expected_raw = build_multi_bu_bytes(TEMPLATE.read_bytes(),prepared_models=models,
            generated_at=generated_at,now=generated,selected_business_unit=selected)
        _check_archive(expected_raw,max_expanded_bytes=64_000_000)
        expected = _open(expected_raw)
        _,expected_book,_,_,expected_trees,expected_strings = expected
        if _names(book) != _names(expected_book):
            raise AssignmentError('Multi-BU owned named ranges were changed; regenerate the workbook.')
        for sheet in (MULTI_BU_SHEET,'ReferenceData','ValidationData'):
            if _specs(_cells(trees[sheet]),strings) != _specs(_cells(expected_trees[sheet]),expected_strings):
                raise AssignmentError('Multi-BU retained models, active references or validation formulas were changed; regenerate the workbook.')
        actual_formulas = _specs(_cells(trees[UI_SHEET]),strings,formulas_only=True)
        expected_formulas = _specs(_cells(expected_trees[UI_SHEET]),expected_strings,formulas_only=True)
        if actual_formulas != expected_formulas:
            changed = next(address for address in sorted(set(actual_formulas)|set(expected_formulas))
                           if actual_formulas.get(address) != expected_formulas.get(address))
            raise AssignmentError(UI_SHEET+'!'+changed+': only the exact owned Business Unit links may be formulas.')
        if _controls(trees[UI_SHEET]) != _controls(expected_trees[UI_SHEET]):
            raise AssignmentError('Multi-BU dependent controls were changed; regenerate the workbook.')
        chosen = next((model for model in models if model['business_unit'] == selected),None)
        catalog = {'environment':get('C1'),'captured_at':generated_at,
                   'source':'retained_multi_bu_context',
                   'records':[{'BusinessUnitName':model['business_unit'],
                               'BusinessUnitId':str(model['business_unit_id'])} for model in models]}
        single = build_inline_bu_bytes(TEMPLATE.read_bytes(),catalog=catalog,prepared_model=chosen,
            selected_business_unit=selected,now=generated)
        materialized = _open(single)
        single_archive,_,_,single_parts,single_trees,_ = materialized
        main = trees[UI_SHEET]
        header_variant,original_headers = _operation_header(main,strings)
        # Customer Excel saves may add shared strings and date styles. Keep
        # their literal input meaning when combining separately built parts.
        for cell in _cells(main).values():
            if cell.get('t') == 's' and cell.find(TAG('f')) is None:
                value = _literal(cell,strings)
                cell[:] = []
                cell.set('t','inlineStr')
                text = ET.SubElement(ET.SubElement(cell,TAG('is')),TAG('t'))
                text.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                text.text = value
        changed = {}
        if 'xl/styles.xml' in archive.namelist():
            styles = ET.fromstring(archive.read('xl/styles.xml'))
            xfs = styles.find(TAG('cellXfs'))
            general = next((index for index,node in enumerate([] if xfs is None else xfs)
                            if node.get('numFmtId','0') == '0'),None)
            if general is None:
                raise AssignmentError('Customer workbook must retain a General numeric style for its owned context.')
            changed['xl/styles.xml'] = archive.read('xl/styles.xml')
            for sheet in ('ReferenceData','ValidationData'):
                for cell in single_trees[sheet].iter(TAG('c')):
                    cell.set('s',str(general))
                changed[single_parts[sheet]] = ET.tostring(single_trees[sheet]).replace(b'\r',b'&#13;')
        # Retain customer cells, row visibility, header merges and columns.
        # Only already-verified dynamic controls become the chosen context's
        # equivalent ordinary controls in this private intake copy.
        for tag in ('dataValidations','conditionalFormatting'):
            for node in list(main):
                if node.tag == TAG(tag):
                    main.remove(node)
        original_children = list(single_trees[UI_SHEET])
        for node in original_children:
            if node.tag in (TAG('dataValidations'),TAG('conditionalFormatting')):
                position = next((i for i,child in enumerate(main) if child.tag.rsplit('}',1)[-1] in
                    {'hyperlinks','printOptions','pageMargins','pageSetup','headerFooter','drawing'}),len(main))
                main.insert(position,node)
        output = io.BytesIO()
        with zipfile.ZipFile(output,'w') as target:
            for info in single_archive.infolist():
                content = changed.get(info.filename,single_archive.read(info.filename))
                if info.filename == single_parts[UI_SHEET]:
                    content = ET.tostring(main).replace(b'\r',b'&#13;')
                target.writestr(info,content)
        result = read_inline_bu_workbook(output.getvalue(),business_unit=business_unit)
        original_sha256 = hashlib.sha256(data).hexdigest()
        source = result['spreadsheet_source']
        source['sha256'] = original_sha256
        source['business_unit_selection']['sha256'] = original_sha256
        source['business_unit_selection']['formula_contract'] = MULTI_BU_MARKER
        source['workbook_validation']['sha256'] = original_sha256
        for row in source['cells']:
            if row['source_row'] in (3,4):
                row['cells']=[{'coordinate':address,'data_type':'s' if isinstance(value,str) else 'n','value':value}
                              for address,value in original_headers.items()
                              if int(_ADDRESS.fullmatch(address)[2])==row['source_row']]
        source['operation_header']={'coordinate':'A3','variant':header_variant,
                                    'merged_range':'A3:B4' if header_variant=='operation' else 'A3:B3'}
        source['multi_business_unit'] = {'sheet':MULTI_BU_SHEET,'model_count':count,
            'generated_at':generated_at,'selected_business_unit':selected,
            'retained_model_sha256':get('G1'),'catalog_authenticated_by_reader':False,
            'formula_caches_used':False,'fresh_preimport_checks_required':True}
        result['fresh_preimport_checks_required'] = True
        result['import_ready'] = False
        return result
    except AssignmentError:
        raise
    except (zipfile.BadZipFile,OSError,RuntimeError,ValueError,TypeError,KeyError,
            StopIteration,RecursionError,ET.ParseError) as exc:
        raise AssignmentError('Multi-BU workbook context or structure is invalid; no assignments were mapped.') from exc
    finally:
        for opened in (actual,expected,materialized):
            if opened is not None:
                opened[0].close()
