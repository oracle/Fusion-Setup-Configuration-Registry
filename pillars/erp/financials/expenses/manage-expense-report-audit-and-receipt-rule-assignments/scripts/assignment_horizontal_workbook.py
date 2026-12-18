"""Populate side-by-side UI assignment groups, preserving the authored workbook."""
from copy import deepcopy
import io
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_horizontal import (HORIZONTAL_GROUPS, HORIZONTAL_HEADERS,
                                   HORIZONTAL_REFERENCE_SHEET)
from assignment_grid_workbook import (NS, REL, TAG, _dimension, _lookup_names,
                                      _serial, _sort, _writer,
                                      populate_reference_tree, update_defined_names)
from assignment_excel_validation import (VALIDATION_SHEET, populate_validation_tree,
                                          validation_defined_names)


def _name_list(family, row=3):
    create, edit = _lookup_names(family)
    return ('INDIRECT(IF(EXACT($B'+str(row)+',AR_BU),IF(EXACT($A'+str(row)+',"Create"),"'+
            create+'",IF(EXACT($A'+str(row)+',"Edit"),"'+edit+'","AR_EMPTY")),"AR_EMPTY"))')


def _date_checks(start, end):
    return (
        'IFERROR(AND(COUNT('+start+')=1,'+start+'=INT('+start+'),'+start+'>=61,'+start+
        '<=2958465,OR('+end+'="",AND(COUNT('+end+')=1,'+end+'>='+start+'))),FALSE)',
        'IFERROR(AND(COUNT('+end+')=1,'+end+'=INT('+end+'),'+end+'>=61,'+end+
        '<=2958465,COUNT('+start+')=1,'+start+'=INT('+start+'),'+start+'>=61,'+start+
        '<=2958465,'+end+'>='+start+'),FALSE)')


def date_error_message(field, family, mode='classic_ui'):
    """Use concise, fixed date guidance like the peer Expenses workbooks."""
    if mode not in ('classic_ui', 'fsm_migration'):
        raise ValueError('Date error guidance requires the declared validation mode.')
    if field == 'start':
        start_rule = ('Create starts today or later. ' if mode == 'classic_ui'
                      else 'Start cannot follow End Date. ')
        return ('Enter a whole Start Date (YYYY-MM-DD). '+start_rule+
                'Periods for the same Business Unit and rule type must not overlap; '
                'End Dates are inclusive. A blank Create End Date is open-ended.')
    if field != 'end':
        raise ValueError('Date error guidance requires start or end.')
    minimum = ('New or changed audit-selection End Dates must be today or later. '
               if family == 'AUDIT_RULE' and mode == 'classic_ui' else '')
    lock = ' Ended assignments are locked.' if mode == 'classic_ui' else ''
    return ('Enter a whole End Date on or after Start Date. '+minimum+
            'Periods must not overlap; End Dates are inclusive. '
            'Blank Edit preserves the saved End Date.'+lock)


def _controls(tree, last, invalid_dxf_id=0, missing_dxf_id=1, validation_mode='classic_ui'):
    for node in list(tree):
        if node.tag in {TAG('conditionalFormatting'), TAG('dataValidations')}:
            tree.remove(node)
    groups_used = 'COUNTA($C3:$N3)>0'
    operation_valid = 'OR(EXACT($A3,"Create"),EXACT($A3,"Edit"))'
    context_valid = 'AND('+operation_valid+',$B3<>"",EXACT($B3,AR_BU))'
    definitions = [
        ('A', 'list', '"Create,Edit"', 'Operation must be Create or Edit.'),
        ('B', 'list', 'AR_BU', 'Choose the Business Unit prepared for this workbook.'),
    ]
    invalid = [
        ('A', 'AND($A3<>"",NOT('+operation_valid+'))'),
        ('B', 'AND($B3<>"",NOT(EXACT($B3,AR_BU)))'),
    ]
    missing = [
        ('A', 'AND('+groups_used+',$A3="")'),
        ('B', 'AND('+groups_used+',$B3="")'),
    ]
    for index, group in enumerate(HORIZONTAL_GROUPS):
        name, start, end = [chr(64+group['first_column']+index) for index in range(3)]
        names = _name_list(group['family'])
        if len(names) > 255:
            raise ValueError('Name validation exceeds the supported Excel formula length.')
        start_check, end_check = _date_checks(start+'3', end+'3')
        definitions.extend([
            (name, 'list', names, 'Select Operation and Business Unit, then choose a Name for this rule assignment.'),
            (start, 'custom', 'OR('+start+'3="",AND('+start_check+',INDEX(AV'+str(index)+'T,ROW()-2)))',
             date_error_message('start', group['family'], validation_mode)),
            (end, 'custom', 'OR('+end+'3="",AND('+end_check+',INDEX(AV'+str(index)+'U,ROW()-2)))',
             date_error_message('end', group['family'], validation_mode)),
        ])
        group_used = 'COUNTA($'+name+'3:$'+end+'3)>0'
        value = lambda col: '$'+col+'3'
        helper = lambda suffix: 'INDEX(AV'+str(index)+suffix+',ROW()-2)'
        create, edit = _lookup_names(group['family'])
        member = ('OR(AND(EXACT($A3,"Create"),SUMPRODUCT(--EXACT('+value(name)+','+create+'))>0),'
                  'AND(EXACT($A3,"Edit"),SUMPRODUCT(--EXACT('+value(name)+','+edit+'))>0))')
        start_valid = ('IFERROR(AND(COUNT('+value(start)+')=1,'+value(start)+'=INT('+value(start)+'),'
                       +value(start)+'>=61,'+value(start)+'<=2958465),FALSE)')
        end_valid = ('IFERROR(AND(COUNT('+value(end)+')=1,'+value(end)+'=INT('+value(end)+'),'
                     +value(end)+'>=61,'+value(end)+'<=2958465),FALSE)')
        # Whole-group V (and its dependent T/U flags) deliberately does not
        # control the appearance of an otherwise valid field. Missing fields
        # and date/identity conflicts must not turn a selectable Name red.
        wrong_edit_name = ('AND(AV_READY=1,EXACT($A3,"Edit"),'+helper('S')+'>0,'
                           +helper('M')+'>0,'+helper('I')+'<>1)')
        semantic_ready = ('AND(AV_READY=1,'+context_valid+','+value(name)+'<>"",'+member+','
                          +start_valid+',NOT('+wrong_edit_name+'))')
        start_past = ('AND(EXACT(AV_MODE,"classic_ui"),EXACT($A3,"Create"),'
                      +start_valid+','+value(start)+'<TODAY())')
        start_conflict = ('AND('+semantic_ready+',OR(AND(EXACT($A3,"Create"),'+helper('M')+'>0),'
                          'AND(EXACT($A3,"Edit"),'+helper('M')+'=0),'+helper('K')+'>1,'
                          +helper('O')+'>0))')
        original_end = 'INDEX(AV'+str(index)+'HE,MAX(1,'+helper('M')+'))'
        ended_lock = ('AND(EXACT(AV_MODE,"classic_ui"),AV_READY=1,EXACT($A3,"Edit"),'
                      +helper('I')+'=1,COUNT('+original_end+')=1,'+original_end+'<=TODAY(),'
                      +value(end)+'<>'+original_end+')')
        end_past = ('AND(EXACT(AV_MODE,"classic_ui"),'+value(end)+'<TODAY(),'
                    'OR(EXACT($A3,"Create"),AND(AV_READY=1,EXACT($A3,"Edit"),'+helper('I')+'=1,'
                    'OR(COUNT('+original_end+')=0,'+value(end)+'<>'+original_end+'))))'
                    if group['family'] == 'AUDIT_RULE' else 'FALSE')
        invalid.extend([
            (name, 'AND('+value(name)+'<>"",'+context_valid+',OR(NOT('+member+'),'+wrong_edit_name+'))'),
            (start, 'AND('+value(start)+'<>"",OR(NOT('+start_valid+'),'+start_past+','+start_conflict+'))'),
            (end, 'AND('+value(end)+'<>"",OR(NOT('+end_valid+'),AND('+end_valid+',OR('
                  'AND('+start_valid+','+value(end)+'<'+value(start)+'),'+ended_lock+','+end_past+'))))'),
        ])
        missing.extend([
            (name, 'AND('+group_used+','+value(name)+'="")'),
            (start, 'AND('+group_used+','+value(start)+'="")'),
        ])
    validations = ET.Element(TAG('dataValidations'), count=str(len(definitions)))
    for column, kind, formula, message in definitions:
        if len(message) > 255:
            raise ValueError('Validation guidance exceeds the supported Excel alert length.')
        validation = ET.SubElement(validations, TAG('dataValidation'), type=kind,
            sqref=column+'3:'+column+str(last), allowBlank='0', showInputMessage='0',
            showErrorMessage='1', errorStyle='stop',
            errorTitle='Check assignment dates' if kind == 'custom' else 'Invalid value', error=message)
        ET.SubElement(validation, TAG('formula1')).text = formula
    highlights = {}
    classified = [(invalid_dxf_id, column, formula) for column, formula in invalid]
    classified += [(missing_dxf_id, column, formula) for column, formula in missing]
    for priority, (dxf_id, column, formula) in enumerate(classified, 1):
        if column not in highlights:
            highlights[column] = ET.Element(TAG('conditionalFormatting'), sqref=column+'3:'+column+str(last))
        rule = ET.SubElement(highlights[column], TAG('cfRule'), type='expression',
                             dxfId=str(dxf_id), priority=str(priority))
        ET.SubElement(rule, TAG('formula')).text = 'IFERROR('+formula+',TRUE)'
    after = {'hyperlinks','printOptions','pageMargins','pageSetup','headerFooter','rowBreaks',
             'colBreaks','customProperties','cellWatches','ignoredErrors','smartTags','drawing',
             'legacyDrawing','legacyDrawingHF','picture','oleObjects','controls','webPublishItems',
             'tableParts','extLst'}
    position = next((i for i, node in enumerate(tree)
                     if node.tag.rsplit('}',1)[-1] in after), len(tree))
    for node in [*highlights.values(), validations]:
        tree.insert(position, node)
        position += 1


def populate_horizontal_tree(tree, tabs, business_unit=None, *, validation_mode='classic_ui'):
    """Write one assignment per physical row without coupling family operations."""
    data = tree.find(TAG('sheetData'))
    originals = {int(row.get('r')): deepcopy(row) for row in data}
    if not {1, 2, 3, 4} <= set(originals):
        raise ValueError('The horizontal template is missing its styled header/input rows.')
    changes = [(group, row) for group in HORIZONTAL_GROUPS for row in tabs[group['family']]['rows']]
    capacity = max(500, len(changes))
    if capacity > 2000:
        raise ValueError('Split more than 500 assignments per family into reviewed batches.')
    last = capacity + 2
    data[:] = [deepcopy(originals[1]), deepcopy(originals[2])]
    for number in range(3, last+1):
        row = deepcopy(originals[3+(number-3)%2])
        row.set('r', str(number))
        for cell in row:
            cell.set('r', re.sub(r'[0-9]+$', str(number), cell.get('r')))
            for child in list(cell):
                cell.remove(child)
            cell.attrib.pop('t', None)
        data.append(row)
    put = _writer(data)
    for index, header in enumerate(HORIZONTAL_HEADERS, 1):
        put(chr(64+index)+'2', header)
    for number, (group, row) in enumerate(changes, 3):
        put('A'+str(number), row['operation'])
        put('B'+str(number), row['BuName'])
        values = (row['RuleName'], _serial(row['EffectiveStartDate']), _serial(row.get('EffectiveEndDate')))
        for index, value in enumerate(values, group['first_column']):
            put(chr(64+index)+str(number), value)
    _sort(data)
    _dimension(tree, 'A1:N'+str(last))
    _controls(tree, last, validation_mode=validation_mode)
    return tree


def build_horizontal_bytes(template_raw, model=None):
    """Return review-only bytes using a trusted asset, without external I/O."""
    tabs = ({family: {'names': [], 'edit_names': [], 'rows': []} for family, _ in UI_SECTIONS}
            if model is None else model['tabs'])
    unit = None if model is None else model['business_unit']
    context = None if model is None else model.get('validation_context')
    mode = 'classic_ui' if model is None else 'fsm_migration'
    validation_mode = mode if context is None else context['mode']
    ET.register_namespace('', NS)
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(template_raw)) as original:
        book = ET.fromstring(original.read('xl/workbook.xml'))
        sheets = book.findall(TAG('sheets')+'/'+TAG('sheet'))
        if [sheet.get('name') for sheet in sheets] != [UI_SHEET, HORIZONTAL_REFERENCE_SHEET, VALIDATION_SHEET]:
            raise ValueError('The horizontal template requires Rule Assignments, ReferenceData and ValidationData sheets.')
        sheets[0].set('state', 'visible')
        sheets[1].set('state', 'veryHidden')
        sheets[2].set('state', 'veryHidden')
        relationships = {node.get('Id'): node for node in ET.fromstring(original.read('xl/_rels/workbook.xml.rels'))}
        changed = {}
        for sheet, populate in zip(sheets[:2], (populate_horizontal_tree, populate_reference_tree)):
            relationship = relationships[sheet.get('{'+REL+'}id')]
            target = relationship.get('Target','')
            member = target.lstrip('/') if target.startswith('/') else 'xl/'+target
            if relationship.get('TargetMode') == 'External' or not re.fullmatch(r'xl/worksheets/sheet[0-9]+\.xml',member):
                raise ValueError('Unexpected original worksheet relationship.')
            if populate is populate_horizontal_tree:
                tree = populate(ET.fromstring(original.read(member)), tabs, unit,
                                validation_mode=validation_mode)
            else:
                tree = populate(ET.fromstring(original.read(member)), tabs, unit)
            changed[member] = ET.tostring(tree,encoding='utf-8',xml_declaration=True)
        last = max(500, sum(len(tab['rows']) for tab in tabs.values())) + 2
        validation = relationships[sheets[2].get('{'+REL+'}id')]
        target = validation.get('Target','')
        member = target.lstrip('/') if target.startswith('/') else 'xl/'+target
        if validation.get('TargetMode') == 'External' or not re.fullmatch(r'xl/worksheets/sheet[0-9]+\.xml',member):
            raise ValueError('Unexpected validation worksheet relationship.')
        tree = populate_validation_tree(ET.fromstring(original.read(member)),context=context,
                                        business_unit=unit,last_row=last,mode=mode)
        changed[member] = ET.tostring(tree,encoding='utf-8',xml_declaration=True)
        update_defined_names(book,tabs)
        names = book.find(TAG('definedNames'))
        for name, reference in validation_defined_names(context=context,business_unit=unit,last_row=last,mode=mode).items():
            ET.SubElement(names,TAG('definedName'),name=name).text = reference
        changed['xl/workbook.xml'] = ET.tostring(book,encoding='utf-8',xml_declaration=True)
        with zipfile.ZipFile(output,'w') as result:
            for info in original.infolist():
                result.writestr(info,changed.get(info.filename,original.read(info.filename)))
    raw = output.getvalue()
    with zipfile.ZipFile(io.BytesIO(raw)) as final:
        expanded = sum(info.file_size for info in final.infolist())
    if len(raw) > 20_000_000 or expanded > 64_000_000:
        raise ValueError('Owned workbook validation data exceeds its bounded archive limit; use smaller reviewed batches without truncating history.')
    return raw
