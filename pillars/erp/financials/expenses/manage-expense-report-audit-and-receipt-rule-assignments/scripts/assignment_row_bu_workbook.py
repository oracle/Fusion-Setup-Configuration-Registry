"""One literal Business Unit per row with native dependent assignment controls."""
from datetime import datetime, timezone
import hashlib
import io
import zipfile
from xml.etree import ElementTree as ET

from assignment_excel_validation import INFINITY, MAX_HISTORY, column, history_serial
from assignment_grid_workbook import NS, REL, TAG, _dimension, _sort, _writer
from assignment_horizontal_workbook import build_horizontal_bytes, _controls
from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_multi_bu_workbook import (_data_tree, _models, _time, canonical_json,
                                         MULTI_BU_SHEET)
from assignment_shared_bu_workbook import CONTENT_NS, PACKAGE_REL, _worksheet_part


ROW_BU_MARKER = 'FSCR_ROW_BU_V1'
ROW_BU_VALIDATION_MARKER = 'FSCR_ROW_BU_VALIDATION_V1'
INPUT_SUFFIXES = ('S', 'E', 'A', 'M', 'I', 'D', 'K', 'O', 'T', 'U', 'V', 'B')
HISTORY_OFFSETS = {'HS': 12, 'HE': 13, 'HN': 14, 'HX': 15, 'HB': 16, 'HP': 18}
FIRST_ROW, LAST_ROW = 3, 502


def row_choice_reference(family, operation, bu_index):
    if family not in dict(UI_SECTIONS) or operation not in ('CREATE', 'EDIT'):
        raise ValueError('Select a supported assignment family and operation.')
    return ('INDIRECT(IF('+bu_index+'>0,"MB"&'+bu_index+'&"_'+family+'_'+operation+'","AR_EMPTY"))')


def name_validation_formula(family, row=FIRST_ROW):
    """Resolve a static MB name directly, avoiding Excel's dynamic-name hop."""
    if family not in dict(UI_SECTIONS):
        raise ValueError('Select a supported assignment family.')
    index = 'INDEX(RB_BU,ROW()-2)'
    op = '$A'+str(row)
    formula = ('INDIRECT(IF(AND('+index+'>0,OR(EXACT('+op+',"Create"),EXACT('+op+',"Edit"))),'
               '"MB"&'+index+'&"_'+family+'_"&IF(EXACT('+op+',"Create"),"CREATE","EDIT"),"AR_EMPTY"))')
    if len(formula) > 255:
        raise ValueError('Row Business Unit Name control exceeds native Excel formula capacity.')
    return formula


def _validation(models, common, generated_at):
    history = {family: [(number, row) for number, model in enumerate(models, 1)
                        for row in model['validation_context']['history'] if row['RuleSetType'] == family]
               for family, _ in UI_SECTIONS}
    if sum(map(len, history.values())) > MAX_HISTORY:
        raise ValueError('Complete combined Business Unit history exceeds 10000 rows; use smaller complete groups.')
    tree = ET.Element(TAG('worksheet'))
    ET.SubElement(tree, TAG('dimension'), ref='A1:CB501')
    data = ET.SubElement(tree, TAG('sheetData')); put = _writer(data)
    formulas = {}
    names = {'AV_MODE': "'ValidationData'!$B$1", 'AV_READY': "'ValidationData'!$C$1",
             'RB_BU': "'ValidationData'!$L$2:$L$501"}
    def formula(address, text):
        put(address, None); formulas[address] = text
    for address, value in (('A1', ROW_BU_VALIDATION_MARKER), ('B1', common[2]), ('C1', 1),
            ('D1', LAST_ROW), ('F1', hashlib.sha256(canonical_json(models).encode('utf-8')).hexdigest()),
            ('G1', generated_at), ('H1', common[0]), ('I1', common[1])):
        put(address, value)
    for index, (family, _) in enumerate(UI_SECTIONS):
        first = 1+index*20
        short = lambda suffix: 'AV'+str(index)+suffix
        for offset, suffix in enumerate(INPUT_SUFFIXES):
            col = column(first+offset)
            names[short(suffix)] = "'ValidationData'!$"+col+'$2:$'+col+'$501'
        names[short('P')] = "'ValidationData'!$"+column(first+17)+'$2:$'+column(first+17)+'$501'
        height = max(1, len(history[family]))
        for suffix, offset in HISTORY_OFFSETS.items():
            col = column(first+offset)
            names[short(suffix)] = "'ValidationData'!$"+col+'$2:$'+col+'$'+str(height+1)
        for hidden, (bu_index, entry) in enumerate(history[family], 2):
            for offset, value in ((12, history_serial(entry['EffectiveStartDate'])),
                    (13, history_serial(entry.get('EffectiveEndDate'))), (14, entry['RuleName']),
                    (16, bu_index), (18, hidden-1)):
                put(column(first+offset)+str(hidden), value)
        for hidden in range(2, height+2):
            hs, he, hb = (column(first+offset)+str(hidden) for offset in (12, 13, 16))
            matching = short('S')+','+hs+','+short('I')+',1,'+short('D')+',1,'+short('P')+',1,RB_BU,'+hb
            formula(column(first+15)+str(hidden),
                'IF(COUNT('+hs+')=0,0,IF(COUNTIFS('+matching+')=1,SUMIFS('+short('E')+','+matching+'),'
                'IF(COUNT('+he+')=0,'+str(INFINITY)+','+he+')))')
        for visible in range(FIRST_ROW, LAST_ROW+1):
            hidden = visible-1
            here = {suffix: column(first+offset)+str(hidden) for offset, suffix in enumerate(INPUT_SUFFIXES)}
            here['P'] = column(first+17)+str(hidden)
            ref = lambda col: "'"+UI_SHEET+"'!$"+col+str(visible)
            name_col, start_col, end_col = (column(3+index*3+n) for n in range(3))
            op, bu, name, start, end = map(ref, ('A', 'B', name_col, start_col, end_col))
            used = 'COUNTA('+ref(name_col)+':$'+end_col+str(visible)+')>0'
            numeric_start = ('IFERROR(IF(AND(COUNT('+start+')=1,'+start+'=INT('+start+'),'
                +start+'>=61,'+start+'<='+str(INFINITY)+'),'+start+',0),0)')
            bu_index = ('IF(ISTEXT('+bu+'),SUMPRODUCT(--EXACT('+bu+',AR_BUS),MB_BU_INDEX),0)'
                        if index == 0 else 'L'+str(hidden))
            active = ('IFERROR(IF(AND('+used+','+here['B']+'>0,OR(EXACT('+op+',"Create"),'
                      'EXACT('+op+',"Edit")),'+here['S']+'>0),1,0),0)')
            match_count = 'COUNTIFS('+short('HS')+','+here['S']+','+short('HB')+','+here['B']+')'
            match = ('IF('+here['A']+'=1,IF('+match_count+'=1,SUMIFS('+short('HP')+','+short('HS')+','
                     +here['S']+','+short('HB')+','+here['B']+'),0),0)')
            edit = ('IFERROR(IF(AND('+here['A']+'=1,EXACT('+op+',"Edit"),'+here['M']+'>0,EXACT('
                    +name+',INDEX('+short('HN')+',MAX(1,'+here['M']+')))),1,0),0)')
            original_end = 'INDEX('+short('HE')+',MAX(1,'+here['M']+'))'
            original_blank = 'COUNT('+original_end+')=0'
            effective_end = ('IFERROR(IF('+end+'<>"",N('+end+'),IF('+here['I']+'=1,IF('+original_blank+','
                             +str(INFINITY)+','+original_end+'),'+str(INFINITY)+')),'+str(INFINITY)+')')
            dates = ('IFERROR(IF(AND('+here['S']+'>0,OR('+end+'="",AND(COUNT('+end+')=1,'+end+'=INT('
                     +end+'),'+end+'>='+here['S']+','+end+'<='+str(INFINITY)+'))),1,0),0)')
            duplicate = ('IF('+here['A']+'=1,COUNTIFS('+short('S')+','+here['S']+','+short('A')+
                         ',1,RB_BU,'+here['B']+'),0)')
            overlap = ('IF(AND('+here['A']+'=1,'+here['D']+'=1,'+name+'<>""),COUNTIFS('+short('S')+',"<="&'
                +here['E']+','+short('E')+',">="&'+here['S']+','+short('A')+',1,'+short('D')+',1,RB_BU,'
                +here['B']+')-1+COUNTIFS('+short('HS')+',"<="&'+here['E']+','+short('HX')+',">="&'
                +here['S']+','+short('HB')+','+here['B']+')-IF('+here['I']+'=1,1,0),0)')
            classic = 'EXACT(AV_MODE,"classic_ui")'
            start_ui = 'OR(NOT('+classic+'),NOT(EXACT('+op+',"Create")),'+here['S']+'>=TODAY())'
            changed = 'AND('+end+'<>"",OR('+here['I']+'<>1,'+original_blank+','+end+'<>'+original_end+'))'
            lock = 'NOT(AND('+classic+','+here['I']+'=1,NOT('+original_blank+'),'+original_end+'<=TODAY(),'+changed+'))'
            audit_end = ('OR(NOT('+classic+'),NOT('+changed+'),'+end+'>=TODAY())' if family == 'AUDIT_RULE' else 'TRUE')
            identity = 'OR(AND(EXACT('+op+',"Create"),'+here['M']+'=0),AND(EXACT('+op+',"Edit"),'+here['I']+'=1))'
            selection = 'SUMPRODUCT(--EXACT('+name+','+row_choice_reference(family, 'CREATE', here['B'])+'))>0'
            rule_ok = 'OR(AND(EXACT('+op+',"Create"),'+selection+'),AND(EXACT('+op+',"Edit"),'+here['I']+'=1))'
            policy = 'IFERROR(IF(AND('+lock+','+audit_end+'),1,0),0)'
            semantic = 'AND('+identity+','+here['K']+'=1,'+here['O']+'=0,'+here['P']+')'
            valid = ('IFERROR(AND(AV_READY=1,'+here['A']+'=1,'+here['D']+'=1,ISTEXT('+name+'),'+name+'<>"",'
                     +rule_ok+','+start_ui+','+semantic+'),FALSE)')
            start_ok = ('IFERROR(AND('+here['S']+'>0,'+start_ui+',OR(AND(NOT(EXACT('+op+',"Edit")),'
                        +end+'=""),'+here['V']+')),FALSE)')
            end_ok = 'IFERROR(AND('+here['D']+'=1,'+here['V']+'),FALSE)'
            values = (numeric_start, effective_end, active, match, edit, dates, duplicate,
                      overlap, start_ok, end_ok, valid, bu_index)
            for suffix, text in zip(INPUT_SUFFIXES, values):
                formula(here[suffix], text)
            formula(here['P'], policy)
    by_address = {cell.get('r'): cell for row in data for cell in row}
    for address, text in formulas.items():
        ET.SubElement(by_address[address], TAG('f')).text = text
    _sort(data)
    last = max(int(''.join(c for c in address if c.isdigit())) for address in by_address)
    _dimension(tree, 'A1:CB'+str(last))
    return tree, names


def _row_controls(tree, mode):
    _controls(tree, LAST_ROW, validation_mode=mode)
    index = 'INDEX(RB_BU,ROW()-2)'
    for validation in tree.findall(TAG('dataValidations')+'/'+TAG('dataValidation')):
        ref = validation.get('sqref')
        if ref == 'B3:B502':
            validation.find(TAG('formula1')).text = 'AR_BUS'
            validation.set('error', 'Select a Business Unit from the list.')
        for number, (family, _) in enumerate(UI_SECTIONS):
            if ref == column(3+number*3)+'3:'+column(3+number*3)+'502':
                validation.find(TAG('formula1')).text = name_validation_formula(family)
    for formula in tree.findall(TAG('conditionalFormatting')+'/'+TAG('cfRule')+'/'+TAG('formula')):
        text = formula.text.replace('EXACT($B3,AR_BU)', index+'>0')
        for family, _ in UI_SECTIONS:
            for operation in ('CREATE', 'EDIT'):
                text = text.replace('AR_'+family+'_'+operation, row_choice_reference(family, operation, index))
        formula.text = text
    for number, _ in enumerate(UI_SECTIONS):
        col = column(3+number*3)
        block = next(node for node in tree.findall(TAG('conditionalFormatting'))
                     if node.get('sqref') == col+'3:'+col+'502')
        invalid = next(rule.find(TAG('formula')) for rule in block if rule.get('dxfId') == '0')
        invalid.text = ('IFERROR(AND($'+col+'3<>"",OR(NOT(ISTEXT($'+col+'3)),'+invalid.text+')),TRUE)')


def build_row_bu_bytes(template_raw, *, prepared_models, generated_at=None, now=None):
    """Preserve complete fresh models; every blank customer row selects its BU."""
    now = datetime.now(timezone.utc) if now is None else now
    if not isinstance(now, datetime) or now.utcoffset() is None:
        raise ValueError('Row Business Unit generation requires a timezone.')
    generated_at = now.isoformat() if generated_at is None else generated_at
    generated = _time(generated_at)
    if not 0 <= (now-generated).total_seconds() <= 60:
        raise ValueError('Retained generation time must match the current generation clock.')
    models, payloads, common = _models(prepared_models, generated)
    store, static_names = _data_tree(models, payloads, generated_at, common)
    store_data = store.find(TAG('sheetData')); put = _writer(store_data)
    put('A1', ROW_BU_MARKER)
    for row in store_data:
        row[:] = [cell for cell in row if cell.get('r') != 'I1']
    active, active_names = _validation(models, common, generated_at)
    base = build_horizontal_bytes(template_raw)
    with zipfile.ZipFile(io.BytesIO(base)) as archive:
        ui_part, ref_part, validation_part = (_worksheet_part(archive, name)
            for name in (UI_SHEET, 'ReferenceData', 'ValidationData'))
        ui = ET.fromstring(archive.read(ui_part)); data = ui.find(TAG('sheetData'))
        ui_cells = {cell.get('r'): cell for row in data for cell in row}
        style = ui_cells['A2'].get('s'); put = _writer(data)
        for address, text in (('A1', 'Operation *'), ('B1', 'Business Unit *'), ('A2', None), ('B2', None)):
            put(address, text)
        for address in ('A1', 'B1'):
            if style is not None: ui_cells[address].set('s', style)
        merges = ui.find(TAG('mergeCells')); merges[:] = []
        for ref in ('A1:A2', 'B1:B2', 'C1:E1', 'F1:H1', 'I1:K1', 'L1:N1'):
            ET.SubElement(merges, TAG('mergeCell'), ref=ref)
        merges.set('count', str(len(merges)))
        for node in ui.findall(TAG('cols')+'/'+TAG('col')):
            if node.get('min') == node.get('max') == '2':
                node.set('hidden', '0'); node.set('width', '28'); node.set('customWidth', '1')
        for view in ui.findall(TAG('sheetViews')+'/'+TAG('sheetView')):
            pane = view.find(TAG('pane'))
            if pane is not None:
                pane.set('activePane', 'bottomLeft'); pane.set('topLeftCell', 'C3')
            for selection in list(view.findall(TAG('selection'))): view.remove(selection)
            ET.SubElement(view, TAG('selection'), pane='bottomLeft', activeCell='B3', sqref='B3')
        _row_controls(ui, common[2])
        reference = ET.fromstring(archive.read(ref_part)); ref_data = reference.find(TAG('sheetData')); ref_data[:] = []
        put = _writer(ref_data)
        for index, model in enumerate(models, 1):
            for col, value in (('M', model['business_unit']), ('N', str(model['business_unit_id'])), ('O', index)):
                put(col+str(index), value)
        _sort(ref_data); _dimension(reference, 'A1:O'+str(max(1, len(models))))
        book = ET.fromstring(archive.read('xl/workbook.xml')); names = book.find(TAG('definedNames')); names[:] = []
        fixed = {'AR_EMPTY': "'ReferenceData'!$A$1", 'AR_BUS': "'ReferenceData'!$M$1:$M$"+str(len(models)),
                 'MB_BU_INDEX': "'ReferenceData'!$O$1:$O$"+str(len(models)), **static_names, **active_names}
        for name, text in fixed.items():
            ET.SubElement(names, TAG('definedName'), name=name).text = text
        sheets = book.find(TAG('sheets')); relations = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        number = 1
        while 'rId'+str(number) in {node.get('Id') for node in relations}: number += 1
        rid = 'rId'+str(number); number = 1
        while 'xl/worksheets/sheet'+str(number)+'.xml' in archive.namelist(): number += 1
        store_part = 'xl/worksheets/sheet'+str(number)+'.xml'
        ET.SubElement(sheets, TAG('sheet'), name=MULTI_BU_SHEET, state='veryHidden',
            sheetId=str(max(int(node.get('sheetId')) for node in sheets)+1), attrib={'{'+REL+'}id': rid})
        ET.SubElement(relations, '{'+PACKAGE_REL+'}Relationship', Id=rid, Type=REL+'/worksheet', Target=store_part[3:])
        content = ET.fromstring(archive.read('[Content_Types].xml'))
        ET.SubElement(content, '{'+CONTENT_NS+'}Override', PartName='/'+store_part,
            ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        changed = {ui_part: ui, ref_part: reference, validation_part: active, store_part: store,
                   'xl/workbook.xml': book, 'xl/_rels/workbook.xml.rels': relations, '[Content_Types].xml': content}
        serialized = {}
        try:
            for name, tree in changed.items():
                ET.register_namespace('', CONTENT_NS if name == '[Content_Types].xml' else
                    PACKAGE_REL if name.endswith('.rels') else NS)
                serialized[name] = ET.tostring(tree, encoding='utf-8', xml_declaration=True).replace(b'\r', b'&#13;')
        finally:
            ET.register_namespace('', NS)
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as target:
            for member in archive.infolist():
                target.writestr(member, serialized.pop(member.filename, archive.read(member.filename)))
            for name, payload in serialized.items(): target.writestr(name, payload)
    result = output.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as final:
        expanded = sum(member.file_size for member in final.infolist())
    if len(result) > 20_000_000 or expanded > 64_000_000:
        raise ValueError('Complete row Business Unit workbook exceeds archive capacity; use smaller complete groups.')
    return result
