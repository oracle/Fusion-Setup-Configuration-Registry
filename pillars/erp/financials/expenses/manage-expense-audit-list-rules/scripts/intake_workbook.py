"""Offline customer workbook intake. No network, import, or approval authority."""
from __future__ import annotations
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import io
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
import xml.etree.ElementTree as ET
from workbook_io import read_input_bytes, validate_new_outputs

ROOT = Path(__file__).resolve().parents[1]
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def catalog():
    return json.loads((ROOT/'references/intake-fields.json').read_text())


def column(index):
    result = ''
    while index:
        index, remainder = divmod(index-1, 26)
        result = chr(65+remainder)+result
    return result


def load_references(path, environment):
    if not path:
        return None
    data = json.loads(read_input_bytes(path))
    try:
        captured_at = data['captured_at']
        if not isinstance(captured_at, str):
            raise ValueError('captured_at must be text.')
        captured = datetime.fromisoformat(captured_at.replace('Z', '+00:00'))
        age = (datetime.now(timezone.utc)-captured).total_seconds()
    except (KeyError, TypeError, ValueError):
        raise ValueError('Currency references require a timezone-aware captured_at.')
    if (data.get('task_code') != catalog()['task_code'] or not environment
            or data.get('environment') != environment or data.get('complete') is not True
            or not 0 <= age <= 3600
            or data.get('currency_filters') != {'currency_flag':'Y','enabled_flag':'Y'}):
        raise ValueError('References must match task/environment, be complete, use monetary/enabled filters and be captured within one hour.')
    rows = data.get('currencies')
    if not isinstance(rows, list) or not rows or len(rows) >= 5000:
        raise ValueError('Currency reference coverage is missing or unresolved.')
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get('code'), str)
                or not row['code'] or row['code'] != row['code'].strip()
                or row['code'] in seen or not isinstance(row.get('name'), str)
                or not row['name'] or not row.get('evidence')
                or row.get('currency_flag') != 'Y' or row.get('enabled_flag') != 'Y'):
            raise ValueError('Currency rows require unique exact codes, names, evidence and monetary/enabled Y/Y.')
        seen.add(row['code'])
    return data


def _read(path, issues):
    with zipfile.ZipFile(io.BytesIO(read_input_bytes(path))) as z:
        items = z.infolist()
        if len(items) > 300 or len({i.filename for i in items}) != len(items) or sum(i.file_size for i in items) > 20_000_000:
            raise ValueError('Workbook exceeds the archive limit or contains duplicate members.')
        for item in items:
            name = item.filename
            if name.startswith('/') or '..' in PurePosixPath(name).parts or '\\' in name:
                raise ValueError('Unsafe workbook archive path.')
            if any(v in name.lower() for v in ('vbaproject','externallink','embeddings/','connections.xml','querytables/')):
                raise ValueError('Macros, embedded objects and external connections are unsupported.')
            if name.endswith('.rels') and any(r.get('TargetMode') == 'External' for r in ET.fromstring(z.read(name))):
                raise ValueError('External workbook relationships are unsupported.')
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        props = wb.find('m:workbookPr', NS)
        date1904 = props is not None and props.get('date1904') in ('1','true')
        rels = {r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            strings = [''.join(s.itertext()) for s in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', NS)]
        sheets = {}
        for spec in wb.findall('m:sheets/m:sheet', NS):
            name = spec.get('name')
            if name in sheets:
                raise ValueError('Duplicate worksheet name.')
            target = rels[spec.get('{'+REL+'}id')]
            member = target.lstrip('/') if target.startswith('/') else 'xl/'+target
            if '..' in PurePosixPath(member).parts or not member.startswith('xl/worksheets/'):
                raise ValueError('Unsafe worksheet target.')
            cells = {}
            for cell in ET.fromstring(z.read(member)).findall('.//m:sheetData/m:row/m:c', NS):
                address = cell.get('r','')
                if not re.fullmatch('[A-Z]+[1-9][0-9]*', address) or address in cells:
                    raise ValueError('Invalid or duplicate worksheet cell.')
                if cell.find('m:f', NS) is not None or cell.get('t') in ('e','b'):
                    issues.append({'cell':name+'!'+address,'message':'Use literal business values, not formulas, errors or Boolean cells.'})
                raw = cell.findtext('m:v', default='', namespaces=NS)
                if cell.get('t') == 's':
                    value = strings[int(raw)]
                elif cell.get('t') == 'inlineStr':
                    value = ''.join(cell.find('m:is', NS).itertext())
                else:
                    value = raw
                cells[address] = (value, cell.get('t','n'))
            sheets[name] = cells
        return sheets, date1904


def normalize(field, value, cell_type, date1904, refs, workbook_ui=False):
    value = str(value)
    if (value != value.strip() or any(ord(c) < 32 for c in value)):
        raise ValueError('Remove surrounding whitespace and control characters. Identity is not silently normalized.')
    kind = field['kind']
    if kind == 'operation':
        if value.lower() not in ('create','edit','update'):
            raise ValueError('Choose Create or Edit.')
        return 'update' if value.lower()=='edit' else value.lower()
    if kind == 'choice':
        choices = {'Yes':'Y','No':'N','Y':'Y','N':'N'}
        if value not in choices:
            raise ValueError('Choose Yes or No.')
        return choices[value]
    if kind == 'positive':
        try:
            number = Decimal(value)
            if not number.is_finite() or number <= 0:
                raise InvalidOperation
        except InvalidOperation:
            raise ValueError('Enter a finite number greater than zero.')
        if workbook_ui and field.get('workbook_integer') and number != number.to_integral_value():
            raise ValueError('Enter a whole number greater than zero for days or counts.')
    if kind == 'date':
        if cell_type == 'd':
            # Native OOXML dates can be exported as ISO midnight timestamps.
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T00:00:00(?:\.0+)?(?:Z|\+00:00)?)?',value):
                raise ValueError('Enter a valid date without a time component.')
            return datetime.strptime(value[:10],'%Y-%m-%d').date().isoformat()
        if cell_type == 'n':
            number = Decimal(value)
            if not number.is_finite() or number != number.to_integral_value() or not 0 <= number <= 2957000 or (not date1904 and number == 60):
                raise ValueError('Enter a valid date without a time component.')
            days = int(number)
            base = datetime(1904,1,1) if date1904 else datetime(1899,12,31)
            if not date1904 and days > 60:
                days -= 1
            return (base+timedelta(days=days)).date().isoformat()
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('Enter a real Excel date or an exact yyyy-mm-dd date.')
        return datetime.strptime(value,'%Y-%m-%d').date().isoformat()
    if kind == 'currency':
        if refs is None:
            raise ValueError('Currency needs fresh same-environment references; unavailable evidence is not a verified currency.')
        matches = [r for r in refs['currencies'] if value in (r['code'],r['code']+' - '+r['name'])]
        if len(matches) != 1:
            raise ValueError('Choose exactly one verified currency code or code - name value.')
        return matches[0]['code']
    return value


def parse_workbook(path, reference_catalog=None, environment=None):
    spec = catalog(); issues = []; rows = []; operations = []; prerequisites = []
    result = {'task_code':spec['task_code'],'status':'invalid','rows':[],'operations':[],'issues':issues}
    try:
        refs = load_references(reference_catalog, environment)
        sheets, date1904 = _read(path, issues)
        if list(sheets) != [s['name'] for s in spec['sheets']]:
            raise ValueError('Use the rules-only workbook with its single Audit List Rules sheet. Business Unit assignments are outside this skill scope.')
        for section in spec['sheets']:
            name = section['name']; cells = sheets[name]; fields = section['fields']; seen = set()
            by_key = {f['key']:f for f in fields}
            legacy = [by_key[key] for key in section.get('legacy_field_order',by_key)]
            groups = section.get('header_groups',[])
            grouped_keys = {key for group in groups for key in group['fields']}
            def heading_row(field, layout):
                return layout['header_row']-1 if layout.get('grouped') and field['key'] not in grouped_keys else layout['header_row']
            def matches_headers(order, layout):
                if not all(cells.get(column(i)+str(heading_row(field,layout)),('',None))[0] in
                           [field['workbook_label'],*field.get('legacy_workbook_labels',[])]
                           for i,field in enumerate(order,1)):
                    return False
                if layout.get('grouped'):
                    positions = {field['key']:column(i) for i,field in enumerate(order,1)}
                    for group in groups:
                        if cells.get(positions[group['fields'][0]]+str(layout['header_row']-1),('',None))[0] != group['label']:
                            return False
                return True
            layouts = [dict({key:spec[key] for key in ('header_row','first_data_row','last_data_row')},grouped=bool(groups)),
                       *spec.get('legacy_layouts',[])]
            matches = []
            for layout in layouts:
                for order in ([by_key[key] for key in section.get('workbook_fields',by_key)], fields, legacy):
                    if matches_headers(order,layout):
                        candidate = (layout,order)
                        if candidate not in matches:
                            matches.append(candidate)
            if len(matches) != 1:
                raise ValueError('Keep the original workbook headings, including Currency and Amount under the monthly amount heading; do not repeat headings inside the input rows.')
            layout, fields = matches[0]
            header_row = layout['header_row']
            inferred = not any(f['kind']=='choice' for f in fields)
            helper = {'X6':'Yes','X7':'No'}
            currency_helpers = {r['code']+' - '+r['name'] for r in (refs or {}).get('currencies',[])}
            helper_seen = {'X':set(),'Y':set()}
            for i, field in enumerate(fields,1):
                address = column(i)+str(heading_row(field,layout))
                if cells.get(address, ('',None))[0] not in [field['workbook_label'],*field.get('legacy_workbook_labels',[])]:
                    issues.append({'cell':name+'!'+address,'message':'Expected header '+field['workbook_label']})
            for address,(value,_) in cells.items():
                if not value:
                    continue
                match = re.fullmatch(r'([A-Z]+)([0-9]+)',address); n = 0
                for char in match[1]:
                    n = n*26+ord(char)-64
                row = int(match[2])
                if n >= 24 and address in helper and value == helper[address]:
                    continue
                # A refreshed environment can reorder choices. Hidden list cells
                # are not business input; validate membership, not old positions.
                domain = (currency_helpers if match[1]=='X' else {r['code'] for r in (refs or {}).get('currencies',[])}) if match[1] in ('X','Y') and 16<=row<=5014 else set()
                if value in domain and value not in helper_seen[match[1]]:
                    helper_seen[match[1]].add(value)
                    continue
                if (n > len(fields) or row > layout['last_data_row']) and row >= header_row:
                    issues.append({'cell':name+'!'+address,'message':'Unsupported input outside the 500-row table or altered helper values.'})
            for row in range(layout['first_data_row'],layout['last_data_row']+1):
                values = [cells.get(column(i)+str(row),('',None)) for i in range(1,len(fields)+1)]
                if not any(v[0] for v in values):
                    continue
                record = {'entity':section['entity'],'source_row':row,'source_sheet':name}; locations = {}
                for i,(field,(value,typ)) in enumerate(zip(fields,values),1):
                    key = field['key']; address = name+'!'+column(i)+str(row); locations[key] = address
                    if value == '':
                        if field['required']:
                            issues.append({'cell':address,'message':field['workbook_label']+' is required.'})
                        continue
                    try:
                        record[key] = normalize(field,value,typ,date1904,refs,workbook_ui=inferred)
                    except (ValueError,InvalidOperation,OverflowError) as exc:
                        issues.append({'cell':address,'message':str(exc)})
                keys = ['Name']
                identity = tuple(record.get(k) for k in keys)
                if identity in seen:
                    issues.append({'cell':locations['Name'],'message':'Duplicate exact identity in this sheet.'})
                seen.add(identity)
                if len(keys) == 1:
                    for dep in spec['dependencies']:
                        if inferred:
                            supplied = [key for key in dep['fields'] if key in record]
                            if supplied:
                                record[dep['flag']] = 'Y'
                                locations[dep['flag']] = locations[supplied[0]]
                            elif record.get('operation') == 'create':
                                record[dep['flag']] = 'N'
                        flag = record.get(dep['flag'])
                        if not inferred and record.get('operation') == 'create' and flag is None:
                            issues.append({'cell':locations[dep['flag']],'message':'Choose Yes or No explicitly for a new rule.'})
                        for key in dep['fields']:
                            if key in record and flag != 'Y':
                                issues.append({'cell':locations[key],'message':'Select Yes in the controlling criterion before entering this value. Saved inactive values are preserved.'})
                            if flag == 'Y' and key in dep['required_when_yes'] and key not in record and (not inferred or record.get('operation') == 'create'):
                                issues.append({'cell':locations[key],'message':'Enter all fields for this criterion when creating a rule.' if inferred else 'Required when the controlling criterion is Yes.'})
                    if record.get('MonthlyTotalCurrencyCode') and refs:
                        currency = next(r for r in refs['currencies'] if r['code'] == record['MonthlyTotalCurrencyCode'])
                        receipt = {'entity':section['entity'],'field':'MonthlyTotalCurrencyCode','resolver':'RES-CURRENCY','status':'verified','value':currency['code'],'evidence':currency['evidence']}
                        if receipt not in prerequisites:
                            prerequisites.append(receipt)
                editable = [f['key'] for f in section['fields'] if f['key'] not in keys+['operation']]
                vals = {k:record[k] for k in editable if k in record}
                if record.get('operation') == 'update' and not vals:
                    issues.append({'cell':locations['operation'],'message':'An update needs an explicit change; blank cells preserve existing values.'})
                operations.append({'id':f'WB-{len(operations)+1:03d}','action':record.get('operation'),'entity':section['entity'],'targetKey':{k:record[k] for k in keys if k in record},'values':vals,'preserveOtherValues':True,'preserveUnspecifiedRows':True})
                record['source_cells'] = locations; rows.append(record)
        if issues:
            result['rejected_row_count'] = len(rows)
        else:
            result.update(status='parsed' if rows else 'empty',rows=rows,operations=operations,prerequisites=prerequisites)
            result['design'] = {'task':{'name':'Manage Expense Audit List Rules','code':spec['task_code']},'operations':operations,'prerequisites':prerequisites}
    except (ValueError,KeyError,IndexError,TypeError,zipfile.BadZipFile,ET.ParseError,OSError) as exc:
        issues.append({'cell':'workbook','message':str(exc)})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path); parser.add_argument('--output',type=Path)
    parser.add_argument('--design-output',type=Path); parser.add_argument('--references',type=Path); parser.add_argument('--environment')
    args = parser.parse_args()
    result = parse_workbook(args.workbook,args.references,args.environment)
    outputs = [p for p in (args.output,args.design_output) if p]
    inputs = [p for p in (args.workbook,args.references) if p]
    validate_new_outputs(outputs, inputs)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x') as f:
            json.dump(result,f,indent=2); f.write('\n')
    if args.design_output and result['status'] == 'parsed':
        args.design_output.parent.mkdir(parents=True,exist_ok=True)
        with args.design_output.open('x') as f:
            json.dump(result['design'],f,indent=2); f.write('\n')
    print(json.dumps(result,indent=2))
    return 2 if result['status'] == 'invalid' else 0


if __name__ == '__main__':
    raise SystemExit(main())
