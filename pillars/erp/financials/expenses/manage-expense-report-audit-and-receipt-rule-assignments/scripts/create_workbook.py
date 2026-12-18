"""Populate one FSM-aligned assignment sheet, preserving its native controls."""
import argparse
from copy import deepcopy
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
FAMILIES = ('AUDIT_RULE', 'AUDIT_LIST', 'EXPENSE_TYPE', 'RECEIPT')
TITLES = ('Audit Selection Rules', 'Audit List Rules', 'Template and Type Rules', 'Receipt and Notification Rules')
VALIDATION_ERRORS = {
    'A5:A504': 'Operation must be Create or Edit.',
    'B5:B504': 'Choose a current rule for Create or an existing assigned rule for Edit.',
    'C5:C504': 'Start Date must be a whole date on or after 1900-03-01 and no later than End Date.',
    'D5:D504': 'End Date must be a whole date on or after Start Date. Enter a valid Start Date first.',
}


def edit_names(tab):
    """Retain older prepared models; new models carry complete-history names."""
    return tab.get('edit_names', list(dict.fromkeys(row.get('RuleName') for row in tab['rows']
                                                  if isinstance(row, dict) and row.get('operation') == 'Edit')))


def apply_controls(tree, *, create_count, edit_count):
    """Preserve native styles while updating bounded input controls in schema order."""
    tag = lambda name: '{%s}%s' % (NS, name)
    create_range = '$H$1:$H$'+str(max(1, create_count))
    edit_range = '$I$1:$I$'+str(max(1, edit_count))
    start = 'IFERROR(AND(COUNT(C5)=1,C5=INT(C5),C5>=61,C5<=2958465,OR(D5="",AND(COUNT(D5)=1,D5>=C5))),FALSE)'
    end = 'IFERROR(AND(COUNT(D5)=1,D5=INT(D5),D5>=61,D5<=2958465,COUNT(C5)=1,C5=INT(C5),C5>=61,C5<=2958465,D5>=C5),FALSE)'
    formulas = {'B5:B504': 'IF($A5="Edit",'+edit_range+','+create_range+')',
                'C5:C504': 'OR(C5="",'+start+')', 'D5:D504': 'OR(D5="",'+end+')'}
    for validation in tree.findall(tag('dataValidations')+'/'+tag('dataValidation')):
        validation.set('showInputMessage', '0')
        validation.attrib.pop('prompt', None)
        validation.attrib.pop('promptTitle', None)
        validation.set('showErrorMessage', '1')
        validation.set('errorStyle', 'stop')
        validation.set('errorTitle', 'Invalid value')
        validation.set('error', VALIDATION_ERRORS[validation.get('sqref')])
        if validation.get('sqref') in formulas:
            validation.find(tag('formula1')).text = formulas[validation.get('sqref')]
    # Use the retained native error style; replace only this template's controls.
    previous = tree.findall(tag('conditionalFormatting'))
    style = previous[0].find(tag('cfRule')).get('dxfId') if previous else '0'
    for node in previous:
        tree.remove(node)
    literal = '"="&SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($B5,"~","~~"),"*","~*"),"?","~?")'
    invalid = {
        'A5:A504': 'AND(COUNTA($A5:$D5)>0,NOT(OR(EXACT($A5,"Create"),EXACT($A5,"Edit"))))',
        'B5:B504': 'AND(COUNTA($A5:$D5)>0,OR($B5="",IF($A5="Edit",COUNTIF('+edit_range+','+literal+')=0,COUNTIF('+create_range+','+literal+')=0)))',
        'C5:C504': 'AND(COUNTA($A5:$D5)>0,NOT('+start+'))',
        'D5:D504': 'AND(D5<>"",NOT('+end+'))',
    }
    # mergeCells precedes conditionalFormatting; dataValidations follows it.
    before = tree.find(tag('dataValidations'))
    index = list(tree).index(before)
    for priority, (cells, formula) in enumerate(invalid.items(), 1):
        node = ET.Element(tag('conditionalFormatting'), sqref=cells)
        rule = ET.SubElement(node, tag('cfRule'), type='expression', dxfId=style, priority=str(priority))
        ET.SubElement(rule, tag('formula')).text = 'IFERROR('+formula+',TRUE)'
        tree.insert(index, node)
        index += 1


def _time(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.utcoffset() is None:
        raise ValueError('Workbook evidence timestamps require a timezone.')
    return parsed


def _text(value, *, exact_rule_name=False):
    return (isinstance(value, str) and bool(value.strip())
            and (exact_rule_name or value == value.strip())
            and not re.search(r'[\x00-\x1f]', value))


def _serial(value):
    if value in (None, ''):
        return None
    if not isinstance(value, str):
        raise ValueError('Workbook dates require YYYY-MM-DD.')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value or parsed < date(1900, 3, 1):
        raise ValueError('Workbook dates must be on or after 1900-03-01; use direct intake for earlier dates.')
    return (parsed - date(1899, 12, 30)).days


def validate_model(model, *, environment, request_id, now=None):
    """Recheck the workflow-prepared model without certifying capture origin."""
    now = datetime.now(timezone.utc) if now is None else now
    if (not isinstance(model, dict) or model.get('schema_version') != '1.0'
            or model.get('environment') != environment or model.get('request_id') != request_id
            or not _text(environment) or not _text(request_id) or not _text(model.get('business_unit'))
            or not re.fullmatch(r'[1-9][0-9]*', str(model.get('business_unit_id')))
            or model.get('import_ready') is not False or set(model.get('tabs', {})) != set(FAMILIES)):
        raise ValueError('Use the matching current-request model from assignment_workbook.prepare_workbook_model.')
    checked, started = _time(model['checked_at']), _time(model['request_started_at'])
    if not started <= checked <= now or (now-checked).total_seconds() > 3600:
        raise ValueError('Refresh the current-request model before workbook generation.')
    for field in ('choices_captured_at', 'history_captured_at'):
        captured = _time(model[field])
        if not started <= captured <= checked or (now-captured).total_seconds() > 3600:
            raise ValueError('Refresh current-request rule choices and complete history.')
    provenance = model.get('provenance', {})
    for field in ('choices_ui_sha256', 'history_ui_sha256'):
        if not re.fullmatch(r'[a-f0-9]{64}', str(provenance.get(field))):
            raise ValueError('Missing UI evidence binding.')
    # Older prepared models carry no workbook inventory. They remain readable
    # as legacy/unverified inputs, never evidence of saved-history clearance.
    # New contexts must retain the exact complete, current-request inventory.
    context = model.get('validation_context')
    if 'validation_context' in model:
        from assignment_semantics import identity, validate_assignment
        expected_fields = {'schema_version', 'source', 'mode', 'complete', 'environment',
            'business_unit', 'business_unit_id', 'request_id', 'checked_at',
            'history_captured_at', 'history_ui_sha256', 'baseline_sha256',
            'history', 'history_sha256'}
        if (not isinstance(context, dict) or set(context) != expected_fields
                or context.get('schema_version') != '1.0'
                or context.get('source') != 'verified_assignment_history'
                or context.get('mode') not in ('classic_ui', 'fsm_migration')
                or context.get('complete') is not True
                or any(context.get(field) != model[field] for field in
                       ('environment', 'business_unit', 'request_id', 'checked_at'))
                or context.get('business_unit_id') != str(model['business_unit_id'])
                or context.get('history_captured_at') != model['history_captured_at']
                or context.get('history_ui_sha256') != provenance.get('history_ui_sha256')
                or context.get('baseline_sha256') != provenance.get('baseline_sha256')
                or not isinstance(context.get('baseline_sha256'), dict)
                or set(context['baseline_sha256']) != set(FAMILIES)
                or not isinstance(context.get('history'), list)
                or len(context['history']) > 10000):
            raise ValueError('Workbook validation history must match the verified current-request context.')
        fields = {'BuName', 'RuleSetType', 'RuleName', 'EffectiveStartDate', 'EffectiveEndDate'}
        seen = set()
        for row in context['history']:
            if (not isinstance(row, dict) or set(row) != fields
                    or row.get('BuName') != model['business_unit']
                    or row.get('RuleSetType') not in FAMILIES
                    or not _text(row.get('RuleName'), exact_rule_name=True)
                    or not isinstance(row.get('EffectiveStartDate'), str)
                    or not isinstance(row.get('EffectiveEndDate'), str)):
                raise ValueError('Workbook validation history contains an unsupported or foreign record.')
            validate_assignment(row)
            key = identity(row)
            if key in seen:
                raise ValueError('Workbook validation history contains ambiguous assignment identities.')
            seen.add(key)
        digest = hashlib.sha256(json.dumps(context['history'], sort_keys=True,
            separators=(',', ':'), ensure_ascii=False).encode('utf-8')).hexdigest()
        if context.get('history_sha256') != digest:
            raise ValueError('Workbook validation history content does not match its evidence binding.')
    empty = model.get('verified_empty_create_families', [])
    if (not isinstance(empty, list) or any(not isinstance(family, str) or family not in FAMILIES for family in empty)
            or len(set(empty)) != len(empty)
            or (empty and (not isinstance(context, dict) or context.get('complete') is not True))
            or set(empty) != {family for family in FAMILIES if model['tabs'][family].get('names') == []}):
        raise ValueError('Empty Create choices require exact complete verified-family evidence.')
    for family, title in zip(FAMILIES, TITLES):
        tab = model['tabs'][family]
        names, rows = tab.get('names'), tab.get('rows')
        if (tab.get('title') != title or not _text(tab.get('label'))
                or not isinstance(names, list) or not (0 if family in empty else 1) <= len(names) <= 5000
                or any(not _text(n, exact_rule_name=True) for n in names) or len(set(names)) != len(names)
                or not re.fullmatch(r'[a-f0-9]{64}', str(provenance.get('baseline_sha256', {}).get(family)))
                or not isinstance(rows, list) or len(rows) > 500):
            raise ValueError('Incomplete, oversized or ambiguous workbook choices or rows.')
        retained = edit_names(tab)
        if (not isinstance(retained, list) or len(retained) > 10000
                or any(not _text(n, exact_rule_name=True) for n in retained)
                or len(set(retained)) != len(retained)):
            raise ValueError('Incomplete, oversized or ambiguous existing-assignment names.')
        for row in rows:
            if (not isinstance(row, dict) or row.get('operation') not in ('Create', 'Edit')
                    or row.get('BuName') != model['business_unit'] or row.get('RuleSetType') != family
                    or not _text(row.get('RuleName'), exact_rule_name=True) or not row.get('EffectiveStartDate')
                    or set(row) - {'operation', 'BuName', 'RuleSetType', 'RuleName', 'EffectiveStartDate', 'EffectiveEndDate'}
                    or row['RuleName'] not in (names if row['operation'] == 'Create' else retained)):
                raise ValueError('Invalid workbook assignment row.')
            start, end = _serial(row['EffectiveStartDate']), _serial(row.get('EffectiveEndDate'))
            if end is not None and end < start:
                raise ValueError('End Date must be on or after Start Date.')
    return deepcopy(model)


def _put(data, address, value):
    tag = lambda name: '{%s}%s' % (NS, name)
    number = int(re.search(r'[0-9]+$', address).group())
    row = next((r for r in data if r.get('r') == str(number)), None)
    if row is None:
        row = ET.SubElement(data, tag('row'), r=str(number))
    cell = next((c for c in row if c.get('r') == address), None)
    if cell is None:
        cell = ET.SubElement(row, tag('c'), r=address)
    for child in list(cell):
        cell.remove(child)
    cell.attrib.pop('t', None)
    if value is None or value == '':
        return
    if type(value) is int:
        cell.set('t', 'n')
        ET.SubElement(cell, tag('v')).text = str(value)
    else:
        # Inline strings preserve even formula-looking names as literal data.
        cell.set('t', 'inlineStr')
        text = ET.SubElement(ET.SubElement(cell, tag('is')), tag('t'))
        text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        text.text = value


def _section_controls(section, *, create_count, edit_count, create_column, edit_column):
    """Reuse the reviewed date/name guards at one visible FSM section's rows."""
    tag = lambda name: '{%s}%s' % (NS, name)
    scratch = ET.Element(tag('worksheet'))
    validations = ET.SubElement(scratch, tag('dataValidations'))
    for cells in VALIDATION_ERRORS:
        validation = ET.SubElement(validations, tag('dataValidation'), sqref=cells,
                                   type='list' if cells[0] in 'AB' else 'custom', allowBlank='0')
        ET.SubElement(validation, tag('formula1')).text = '"Create,Edit"' if cells[0] == 'A' else 'FALSE'
    apply_controls(scratch, create_count=create_count, edit_count=edit_count)
    first, last = section['first_row'], section['last_row']
    for node in scratch:
        for element in node.iter():
            if element.get('sqref'):
                element.set('sqref', element.get('sqref').replace('504', str(last)).replace('5:', str(first)+':'))
            if element.tag in (tag('formula1'), tag('formula')) and element.text:
                text = re.sub(r'(?<![A-Z0-9_])(\$?[A-D])5\b', lambda m: m[1]+str(first), element.text)
                element.text = text.replace('$H$', '$'+create_column+'$').replace('$I$', '$'+edit_column+'$')
    for validation in validations:
        validation.set('error', validation.get('error').replace('Operation', 'Action'))
        if validation.get('sqref').startswith('B'):
            # No Name choices until Action and the prepared Business Unit match.
            create_range = '$'+create_column+'$1:$'+create_column+'$'+str(max(1,create_count))
            edit_range = '$'+edit_column+'$1:$'+edit_column+'$'+str(max(1,edit_count))
            validation.find(tag('formula1')).text = ('IF(EXACT($B$2,$Q$1),IF(EXACT($A'+str(first)+',"Edit"),'+edit_range+
                ',IF(EXACT($A'+str(first)+',"Create"),'+create_range+',$R$1:$R$1)),$R$1:$R$1)')
            validation.set('error', 'Select Action first, then choose a Name for the prepared Business Unit.')
    for cf in scratch.findall(tag('conditionalFormatting')):
        if cf.get('sqref').startswith('B'):
            formula = cf.find(tag('cfRule')+'/'+tag('formula'))
            formula.text = ('IFERROR(OR(AND(COUNTA($A'+str(first)+':$D'+str(first)+')>0,'
                'NOT(EXACT($B$2,$Q$1))),'+formula.text+'),TRUE)')
    return scratch.findall(tag('conditionalFormatting')), list(validations)


def _sheet_controls(tree, sections, tabs):
    """Install one BU selector and four family controls in SpreadsheetML order."""
    tag = lambda name: '{%s}%s' % (NS, name)
    for node in list(tree):
        if node.tag in {tag('mergeCells'),tag('conditionalFormatting'),tag('dataValidations')}:
            tree.remove(node)
    merges = ET.Element(tag('mergeCells'), count=str(len(sections)))
    validations = ET.Element(tag('dataValidations'))
    unit = ET.SubElement(validations, tag('dataValidation'), type='list', sqref='B2', allowBlank='0',
        showInputMessage='0', showErrorMessage='1', errorStyle='stop', errorTitle='Invalid Business Unit',
        error='Select the Business Unit prepared for this workbook. Its rule choices belong to that Business Unit.')
    ET.SubElement(unit, tag('formula1')).text = '$Q$1:$Q$1'
    counts = '+'.join('COUNTA($A$'+str(s['first_row'])+':$D$'+str(s['last_row'])+')' for s in sections)
    bu_cf = ET.Element(tag('conditionalFormatting'), sqref='B2')
    rule = ET.SubElement(bu_cf, tag('cfRule'), type='expression', dxfId='0', priority='1')
    ET.SubElement(rule, tag('formula')).text = ('IFERROR(OR(AND($B$2<>"",NOT(EXACT($B$2,$Q$1))),'
        'AND(('+counts+')>0,$B$2="")),TRUE)')
    highlights = [bu_cf]
    for index, section in enumerate(sections):
        ET.SubElement(merges, tag('mergeCell'), ref='A'+str(section['heading_row'])+':D'+str(section['heading_row']))
        tab = tabs[section['family']]
        cfs, dvs = _section_controls(section, create_count=len(tab['names']), edit_count=len(edit_names(tab)),
            create_column=chr(ord('H')+index*2), edit_column=chr(ord('I')+index*2))
        for cf in cfs:
            cf.find(tag('cfRule')).set('priority', str(len(highlights)+1))
            highlights.append(cf)
        validations.extend(dvs)
    validations.set('count', str(len(validations)))
    # These native features follow merged headings and precede page/print nodes.
    after = {'phoneticPr','hyperlinks','printOptions','pageMargins','pageSetup','headerFooter',
             'rowBreaks','colBreaks','customProperties','cellWatches','ignoredErrors','smartTags',
             'drawing','legacyDrawing','legacyDrawingHF','picture','oleObjects','controls',
             'webPublishItems','tableParts','extLst'}
    position = next((i for i,n in enumerate(tree) if n.tag.rsplit('}',1)[-1] in after),len(tree))
    for node in [merges,*highlights,validations]:
        tree.insert(position,node)
        position += 1


def _populate_ui_tree(tree, tabs, business_unit=None):
    from assignment_layout import section_layout
    tag = lambda name: '{%s}%s' % (NS, name)
    base = section_layout()
    sections = section_layout({family: tab['rows'] for family,tab in tabs.items()})
    data = tree.find(tag('sheetData'))
    originals = {int(row.get('r')):deepcopy(row) for row in data}
    data[:] = [deepcopy(row) for number,row in originals.items() if number <= 3]
    for baseline, section in zip(base,sections):
        sources = [(baseline['heading_row'],section['heading_row']), (baseline['header_row'],section['header_row'])]
        sources.extend((baseline['first_row']+(i%2),number)
                       for i,number in enumerate(range(section['first_row'],section['last_row']+1)))
        for source,number in sources:
            row = deepcopy(originals[source]);row.set('r',str(number))
            for cell in row:
                cell.set('r', re.sub(r'[0-9]+$',str(number),cell.get('r')))
                for child in list(cell):cell.remove(child)
                cell.attrib.pop('t',None)
            data.append(row)
        _put(data,'A'+str(section['heading_row']),section['title'])
        for col,value in zip('ABCD',('Action *','Name *','Start Date *','End Date')):
            _put(data,col+str(section['header_row']),value)
        tab = tabs[section['family']]
        for number,row in enumerate(tab['rows'],section['first_row']):
            values=(row['operation'],row['RuleName'],_serial(row['EffectiveStartDate']),_serial(row.get('EffectiveEndDate')))
            for col,value in zip('ABCD',values):_put(data,col+str(number),value)
    # Add backing choices only after visible rows exist. Long choice catalogs
    # otherwise create duplicate row numbers before a later section is appended.
    for index,section in enumerate(sections):
        tab = tabs[section['family']]
        for column,names in ((chr(ord('H')+index*2),tab['names']), (chr(ord('I')+index*2),edit_names(tab))):
            for number,name in enumerate(names,1):_put(data,column+str(number),name)
    _put(data,'B2',business_unit)
    _put(data,'Q1',business_unit)
    columns = tree.find(tag('cols'))
    for column in list(columns):
        if int(column.get('min')) >= 8:columns.remove(column)
    ET.SubElement(columns,tag('col'),min='8',max='18',hidden='1',width='13',customWidth='1')
    for row in data:
        row[:] = sorted(row,key=lambda c:(len(re.sub(r'[0-9]','',c.get('r'))),re.sub(r'[0-9]','',c.get('r'))))
    data[:] = sorted(data,key=lambda r:int(r.get('r')))
    height=max(sections[-1]['last_row'],*[len(t['names']) for t in tabs.values()],*[len(edit_names(t)) for t in tabs.values()])
    dimension = tree.find(tag('dimension'))
    if dimension is None:
        dimension = ET.Element(tag('dimension'))
        tree.insert(1 if len(tree) and tree[0].tag == tag('sheetPr') else 0,dimension)
    dimension.set('ref','A1:R'+str(height))
    _sheet_controls(tree,sections,tabs)
    return tree


def build_workbook(model, *, environment, request_id, now=None):
    """Return side-by-side UI assignment groups; project services own persistence."""
    from assignment_horizontal_workbook import build_horizontal_bytes
    model = validate_model(model, environment=environment, request_id=request_id, now=now)
    return build_horizontal_bytes((ROOT/'assets/expense-rule-assignments.xlsx').read_bytes(), model=model)


def artifact_paths(project_root, source, destination):
    """Keep CLI model/output files inside the explicitly selected project."""
    paths = [Path(p).absolute() for p in (project_root, source, destination)]
    for path in paths:
        if '..' in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
            raise ValueError('Use regular project paths without symlinks or traversal.')
    project, source, destination = [p.resolve() for p in paths]
    if (not (project/'state/project-state.json').is_file()
            or not source.is_relative_to(project) or not destination.is_relative_to(project)
            or source == destination or destination.exists()):
        raise ValueError('Select the active project, its model and a distinct new project output.')
    return source, destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--request-id', required=True)
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        source, destination = artifact_paths(args.project_root, args.input, args.output)
        fd = os.open(source, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
        with os.fdopen(fd, 'rb') as model_file:
            metadata = os.fstat(model_file.fileno())
            if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 20_000_000:
                raise ValueError('Workbook model must be a regular file no larger than 20 MB.')
            raw_model = model_file.read(20_000_001)
            if len(raw_model) > 20_000_000:
                raise ValueError('Workbook model exceeds 20 MB.')
        model = json.loads(raw_model.decode('utf-8'))
        validate_model(model, environment=args.environment, request_id=args.request_id)
        if args.dry_run:
            print(json.dumps({'status': 'valid', 'output_written': False, 'import_ready': False}))
            return 0
        raw = build_workbook(model, environment=args.environment, request_id=args.request_id)
        with destination.open('xb') as target:
            target.write(raw)
        print(json.dumps({'status': 'created', 'import_ready': False}))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print('Workbook generation failed: '+str(exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
