"""Compile source-backed worksheet contracts by headers, without running VBA."""
import re
from .models import ContractError, COMPILER_VERSION, TemplateContract

KNOWN_TYPES = {'String', 'BigDecimal', 'Long', 'Integer', 'Boolean', 'Double', 'Date', 'XMLGregorianCalendar'}


def enum_tokens(raw):
    return tuple(x.strip() for x in raw.split(',') if x.strip())


def block_configuration_headings(cells, title, participant_row_offset=3):
    """Distinguish stage headings from identically named block participants."""
    return sorted(int(key[1:]) for key, value in cells.items()
                  if re.fullmatch(r'B\d+', key) and value == title
                  and cells.get('B' + str(int(key[1:]) + participant_row_offset - 1)) == 'Level 1')


def headers(cells, sheet, required):
    found = {}
    for coordinate, value in cells.items():
        if re.fullmatch(r'[A-Z]+1', coordinate) and value:
            name = value.strip()
            if name in found:
                raise ContractError('DUPLICATE_METADATA_HEADER', name, sheet + '!' + coordinate)
            found[name] = coordinate[:-1]
    for name in required:
        if name not in found:
            raise ContractError('METADATA_HEADER_MISSING', name, sheet)
    return found


def compile_metadata(sheets, template_sha256):
    def cells(name):
        if name not in sheets:
            raise ContractError('METADATA_SHEET_MISSING', name)
        return sheets[name]['cells']

    f, a, ac = cells('Facts Metadata'), cells('Attributes Metadata'), cells('Actions Metadata')
    fh = headers(f, 'Facts Metadata', ('Fact Display Name', 'Fact Name', 'Attribute Range'))
    ah = headers(a, 'Attributes Metadata', ('Attribute Display Name', 'Attribute Type', 'Currency Conversion Allowed? (Yes/No)'))
    ch = headers(ac, 'Actions Metadata', ('Sheet Name', 'Display Name', 'Action Alias', 'Required', 'Hide', 'Value Type', 'Value List', 'Row', 'Column'))
    def at(table, mapping, header, row):
        return table.get(mapping.get(header, '?') + str(row), '')
    def rows(table, col):
        return sorted(int(k[len(col):]) for k in table if re.fullmatch(re.escape(col) + r'\d+', k) and int(k[len(col):]) > 1)

    facts, attrs, actions, by_sheet, ambiguous = {}, {}, {}, {}, []
    for row in rows(f, fh['Fact Display Name']):
        fact = at(f, fh, 'Fact Display Name', row)
        if not fact:
            continue
        code = at(f, fh, 'Fact Name', row)
        if fact in facts or not code:
            raise ContractError('FACT_IDENTITY_CONFLICT', fact, 'Facts Metadata!' + str(row))
        span = re.fullmatch(r"(?:'?)Attributes Metadata'?!(?:\$?)([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)", at(f, fh, 'Attribute Range', row))
        if not span or span[1] != ah['Attribute Display Name'] or span[3] != span[1]:
            raise ContractError('ATTRIBUTE_RANGE_INVALID', fact, 'Facts Metadata!' + str(row))
        facts[fact] = {'code': code, 'source': 'Facts Metadata!' + fh['Fact Display Name'] + str(row),
                       'initialUsage': {key: at(f, fh, key, row) for key in fh if 'Fact Used?' in key},
                       'aggregate': at(f, fh, 'Aggregate Function?', row),
                       'numericFunctions': at(f, fh, 'Numeric Function?', row)}
        for n in range(int(span[2]), int(span[4]) + 1):
            name = at(a, ah, 'Attribute Display Name', n)
            if not name or name == '+':
                continue
            label, typ = fact + '.' + name, at(a, ah, 'Attribute Type', n)
            if label in attrs:
                ambiguous.append(label)
            helper = fact == 'Advanced Configuration' or name.startswith('Rule Evaluation Currency') or bool(re.fullmatch(r'[*\s]+', name))
            attrs[label] = {
                'type': typ or None, 'typeStatus': 'known' if typ in KNOWN_TYPES else 'not_applicable' if helper and not typ else 'unknown',
                'category': 'technical' if helper else 'attribute',
                'source': 'Attributes Metadata!' + ah['Attribute Display Name'] + str(n),
                'typeSource': 'Attributes Metadata!' + ah['Attribute Type'] + str(n),
                'currency_conversion_allowed': at(a, ah, 'Currency Conversion Allowed? (Yes/No)', n) == 'Yes',
                'currencyConversionSource': 'Attributes Metadata!' + ah['Currency Conversion Allowed? (Yes/No)'] + str(n),
                'initialUsage': {k: at(a, ah, k, n) for k in ah if 'Attribute Usage' in k},
                'functions': {k: at(a, ah, k, n) for k in ah if k.endswith('Function?') or k.endswith('Functions?')},
            }
    for row in rows(ac, ch['Display Name']):
        display, alias = at(ac, ch, 'Display Name', row), at(ac, ch, 'Action Alias', row)
        if not display or not alias:
            continue
        raw = at(ac, ch, 'Value List', row)
        criteria = at(ac, ch, 'Enable Criteria', row)
        record = {'alias': alias, 'displayName': display, 'rawValues': raw, 'values': ','.join(enum_tokens(raw)),
                  'rawEnableCriteria': criteria, 'enable_criteria': ','.join(enum_tokens(criteria)),
                  'source': 'Actions Metadata!' + ch['Action Alias'] + str(row)}
        for field, header in (('required', 'Required'), ('hidden', 'Hide'), ('valueType', 'Value Type'), ('column', 'Column'), ('row', 'Row')):
            record[field] = at(ac, ch, header, row)
        if not record['column'].isdigit() or not 1 <= int(record['column']) <= 16384:
            raise ContractError('ACTION_COLUMN_INVALID', display, record['source'])
        # Retain the legacy label map only for existing callers; worksheet records are authoritative.
        actions[display] = {k: record[k] for k in ('alias', 'values', 'enable_criteria', 'source')}
        for sheet in enum_tokens(at(ac, ch, 'Sheet Name', row)):
            by_sheet.setdefault(sheet, []).append(dict(record))
    w = cells('Workflow Configuration')
    wh = headers(w, 'Workflow Configuration', ('Workflow Property', 'Value', 'Stage Key', 'Worksheet Name'))
    features = {at(w, wh, 'Workflow Property', n): at(w, wh, 'Value', n) for n in rows(w, wh['Workflow Property']) if at(w, wh, 'Workflow Property', n)}
    stages, allowed = {}, {}
    for row in rows(w, wh['Stage Key']):
        key, sheet = at(w, wh, 'Stage Key', row), at(w, wh, 'Worksheet Name', row)
        if not key:
            continue
        if not sheet or sheet in stages or sheet not in sheets or sheet not in by_sheet:
            raise ContractError('STAGE_IDENTITY_CONFLICT', sheet, 'Workflow Configuration!' + str(row))
        stages[sheet] = key
        allowed[sheet] = list(enum_tokens(at(w, wh, 'Facts Allowed', row))) if 'Facts Allowed' in wh else None
    codes = {}
    for key, value in cells('Configuration').items():
        if re.fullmatch(r'B\d+', key) and '.' in value and 'C' + key[1:] in cells('Configuration'):
            codes[value] = cells('Configuration')['C' + key[1:]]
    version = cells('SRCTemplateVersionDetails')
    layouts = {}
    block_cells = sheets.get('Rule Blocks Configuration', {}).get('cells', {})
    for sheet in stages:
        records = by_sheet[sheet]
        known = (cells(sheet).get('B4', '').strip() in ('*Rule Description', '*Description')
                 and {r['row'] for r in records} == {'5'})
        layouts[sheet] = {'status': 'known' if known else 'unknown', 'profile': 'src-rule-table-v1' if known else None,
                          'descriptionColumn': 2, 'blockColumn': 1, 'factRow': 5, 'attributeRow': 6,
                          'firstRuleRow': 7, 'conditionStartColumn': max(int(r['column']) for r in records) + 1,
                          'source': sheet + '!B4', 'actionSources': [r['source'] for r in records]}
        if features.get('Add Blocks Feature Enabled') == 'true':
            title = sheet[:-6] if sheet.endswith(' Rules') else sheet
            headings = block_configuration_headings(block_cells, title)
            block_known = len(headings) == 1
            layouts[sheet]['blockConfiguration'] = {
                'status': 'known' if block_known else 'unknown', 'sheetName': 'Rule Blocks Configuration',
                'heading': title, 'source': 'Rule Blocks Configuration!B' + str(headings[0]) if block_known else None,
                'participantRowOffset': 3, 'firstColumn': 2, 'columnStride': 2, 'maximumLevels': 10}
    data = sheets.get('Data Sets', {}).get('cells', {})
    varying = [k for k, v in data.items() if re.fullmatch(r'[A-Z]+4', k) and v == 'Varying attribute']
    data_known = (data.get('B4') == '*Set Name' and data.get('C4') == 'Approval Group /Supervisory Level/Job Level Range/ User / Role'
                  and varying in (['D4'], ['E4']) and (varying == ['D4'] or data.get('D4') == 'Start Approver'))
    data_layout = {'status': 'known' if data_known else 'unknown', 'profile': 'src-dataset-table-v1' if data_known else None,
                   'source': 'Data Sets!B4', 'nameColumn': 2, 'recipientColumn': 3, 'firstDataRow': 7,
                   'conditionStartColumn': 5 if varying == ['E4'] else 4,
                   'startingApproverColumn': 4 if varying == ['E4'] else None,
                   'attributeHeaderOffset': -2, 'operatorRowOffset': -1}
    return {'compilerVersion': COMPILER_VERSION,
            'workflowName': features.get('Workflow Code', w.get('B2')),
            'templateVersion': version['B1'], 'workflowType': version['B2'], 'templateSha256': template_sha256,
            'facts': facts, 'attributes': attrs, 'actions': actions, 'actionsBySheet': by_sheet,
            'stages': stages, 'factsAllowedBySheet': allowed, 'layoutBySheet': layouts,
            'datasetLayout': data_layout, 'features': features,
            'template_code_bindings': codes, 'ambiguous_labels': ambiguous}


def compile_contract(sheets, template_sha256):
    return TemplateContract.from_metadata(compile_metadata(sheets, template_sha256))
