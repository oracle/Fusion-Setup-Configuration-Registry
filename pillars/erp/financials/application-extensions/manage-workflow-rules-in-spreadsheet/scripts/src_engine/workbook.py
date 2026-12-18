"""Independent saved-content checks using selected source action/layout metadata."""
from collections import Counter
import hashlib
import re
from xml.etree import ElementTree as ET
import src_contract as contract
from .validation import action_constraints
from .metadata import block_configuration_headings
from .fyi import informational, display_value


def coverage(document, metadata):
    """Describe saved-cell representations this verifier can compare exactly."""
    gaps = []
    if document['lists']:
        gaps.append('List sheet verification is outside adapter coverage')
    for stage in document['stageBlock'][0]['stages']:
        sheet = stage['sheetName']
        layout = metadata.get('layoutBySheet', {}).get(sheet)
        if layout is not None and layout.get('status') != 'known':
            gaps.append(sheet + ': native workbook layout is outside adapter coverage')
        if layout and layout.get('blockConfiguration', {}).get('status', 'known') != 'known':
            gaps.append(sheet + ': block configuration layout is outside adapter coverage')
        names = [b.get('blockName', '') for b in stage['ruleBlock']]
        if 'blockParticipant' in stage and stage['blockParticipant'] != '-'.join(names):
            gaps.append(sheet + ': participant graph verification requires serial block order')
        for block in stage['ruleBlock']:
            for rule in block['approvalRules']:
                gaps.extend(item['message'] for item in action_constraints(rule['action'], metadata, sheet))
                if rule.get('aggregateFunctionBlock'):
                    gaps.append(sheet + ': aggregate saved-cell verification is outside adapter coverage')
                if any(set(c) != {'label', 'value'} or c['value'].startswith('Lists.') for c in rule['conditions']):
                    gaps.append(sheet + ': advanced condition saved-cell verification is outside adapter coverage')
                aliases = {r['alias'] for r in contract.sheet_actions(metadata, sheet)}
                if not (rule['action'].keys() - ({'responseType'} if informational(rule['action']) else set())) <= aliases:
                    gaps.append(sheet + ': supplementary action fields have no saved-cell mapping')
    for dataset in document['datasets']:
        if metadata.get('datasetLayout', {}).get('status', 'known') != 'known':
            gaps.append('Dataset workbook layout is outside adapter coverage')
        if not set(dataset) <= {'datasetName', 'datasetRows', 'attributeOperatorMap'} or any(
                set(row['approver']) not in ({'approvalGroup'}, {'userName'}, {'levels'})
                or any(key in row for key in ('currency', 'conversionDate', 'conversionType'))
                for row in dataset['datasetRows']):
            gaps.append(dataset['datasetName'] + ': advanced dataset verification is outside adapter coverage')
    return list(dict.fromkeys(gaps))


def column(number):
    s = ''
    while number:
        number, digit = divmod(number - 1, 26)
        s = chr(65 + digit) + s
    return s


def column_number(label):
    result = 0
    for char in label:
        result = result * 26 + ord(char) - ord('A') + 1
    return result


def verify_cells(path, draft, metadata, sheets, parts):
    """Read all action families from pinned metadata, including inactive columns."""
    try:
        unsupported = coverage(draft, metadata)
    except ValueError as error:
        raise ValueError('Workbook readback mismatch: invalid expected action: ' + str(error)) from error
    if unsupported:
        raise ValueError('; '.join(unsupported))
    errors, checks = [], []
    def check(sheet, cell, actual, expected):
        checks.append({'sheet': sheet, 'cell': cell, 'passed': actual == expected})
        if actual != expected:
            errors.append(sheet + '!' + cell)
    styles = ET.fromstring(parts['xl/styles.xml'])
    fonts, xfs = styles.find('s:fonts', contract.NS), styles.find('s:cellXfs', contract.NS)
    book = ET.fromstring(parts['xl/workbook.xml'])
    rels = {e.get('Id'): e.get('Target') for e in ET.fromstring(parts['xl/_rels/workbook.xml.rels'])}
    paths = {e.get('name'): rels[e.get(contract.REL)] for e in book.find('s:sheets', contract.NS)}
    element_cache = {}
    def elements_for(name):
        if name not in element_cache:
            target = paths[name]
            member = target.lstrip('/') if target.startswith('/') else 'xl/' + target
            tree = ET.fromstring(parts[member])
            element_cache[name] = {e.get('r'): e for e in tree.findall('.//s:c', contract.NS)}
        return element_cache[name]

    def reject_formulas(name, first_row, first_column=2, stop_row=None):
        for coordinate, element in elements_for(name).items():
            match = re.fullmatch(r'([A-Z]+)(\d+)', coordinate)
            if (match and int(match[2]) >= first_row and column_number(match[1]) >= first_column
                    and (stop_row is None or int(match[2]) < stop_row)
                    and element.find('s:f', contract.NS) is not None):
                errors.append(name + '!' + coordinate + ': formula unsupported')

    blocks_enabled = metadata['features'].get('Add Blocks Feature Enabled') == 'true'
    for stage in draft['stageBlock'][0]['stages']:
        name = stage['sheetName']
        layout = metadata.get('layoutBySheet', {}).get(name, {})
        if layout and layout.get('status') != 'known':
            raise ValueError('Native workbook layout is outside adapter coverage')
        cells = sheets[name]['cells']
        elements = elements_for(name)
        records = contract.sheet_actions(metadata, name)
        action_columns = {column(int(r['column'])) for r in records}
        condition_start = layout.get('conditionStartColumn', max(int(r['column']) for r in records) + 1)
        first_rule_row = layout.get('firstRuleRow', 7)
        reject_formulas(name, first_rule_row, 1 if blocks_enabled else 2)
        fact_row, attribute_row = str(layout.get('factRow', 5)), str(layout.get('attributeRow', 6))
        last_column = max(column_number(re.match(r'[A-Z]+', k)[0]) for k in cells)
        rows = sorted({int(k.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ')) for k, value in cells.items()
                       if value and (m := re.fullmatch(r'([A-Z]+)(\d+)', k)) and int(m[2]) >= first_rule_row
                       and (column_number(m[1]) >= 2 or blocks_enabled and m[1] == 'A') and value != 'END'})
        expected = [(b, r) for b in stage['ruleBlock'] for r in b['approvalRules']]
        check(name, 'rule-count', len(rows), len(expected))
        labels, fact = {}, ''
        for c in range(condition_start, last_column + 1):
            col = column(c)
            fact = cells.get(col + fact_row) or fact
            if cells.get(col + attribute_row):
                labels[col] = fact + '.' + cells[col + attribute_row]
        active_block = ''
        for row, (block, rule) in zip(rows, expected):
            suffix = str(row)
            active_block = cells.get('A' + suffix) or active_block
            check(name, 'A' + suffix, active_block, block['blockName'].replace('_', ' ') if blocks_enabled else '')
            description = cells.get('B' + suffix, '')
            if name == 'Settings' and not description:
                description = 'Default Rule'
            check(name, 'B' + suffix, description, rule['ruleDescription'])
            routing = rule['action'].get('routing')
            for record in records:
                enabled = not record.get('enable_criteria') or routing in [v.strip() for v in record['enable_criteria'].split(',')]
                alias = record['alias']
                value = rule.get(alias, '') if alias == 'rulePriority' or alias in contract.VOTES else display_value(record, rule['action']) if enabled else ''
                coordinate = column(int(record['column'])) + suffix
                actual = cells.get(coordinate, '')
                check(name, coordinate, actual.lower() if alias == 'rulePriority' else actual, value)
            for c in range(2, last_column + 1):
                coordinate = column(c) + suffix
                if c >= condition_start and column(c) not in labels and cells.get(coordinate):
                    errors.append(name + '!' + coordinate + ': unlabeled condition')
            found = Counter((label, cells[col + suffix]) for col, label in labels.items() if cells.get(col + suffix))
            check(name, 'conditions-row-' + suffix, found, Counter((c['label'], c['value']) for c in rule['conditions']))
            element = elements.get('B' + suffix)
            style = int(element.get('s', '0')) if element is not None else 0
            color = fonts[int(xfs[style].get('fontId', '0'))].find('s:color', contract.NS)
            disabled = color is not None and color.get('indexed') == '55'
            check(name, 'enabled-row-' + suffix, 'False' if disabled else 'True', rule['ruleEnable'])
        if blocks_enabled:
            block_layout = layout.get('blockConfiguration', {})
            config_name = block_layout.get('sheetName', 'Rule Blocks Configuration')
            config = sheets[config_name]['cells']
            title = block_layout.get('heading', name[:-6] if name.endswith(' Rules') else name)
            starts = block_configuration_headings(config, title, block_layout.get('participantRowOffset', 3))
            check(name, 'configuration-heading-count', len(starts), 1)
            if len(starts) == 1:
                start = starts[0] + block_layout.get('participantRowOffset', 3)
                heading_rows = []
                for other in metadata['stages']:
                    other_layout = metadata.get('layoutBySheet', {}).get(other, {}).get('blockConfiguration', {})
                    other_title = other_layout.get('heading', other[:-6] if other.endswith(' Rules') else other)
                    heading_rows.extend(block_configuration_headings(
                        config, other_title, other_layout.get('participantRowOffset', 3)))
                end_rows = [int(k[1:]) for k, value in config.items()
                            if re.fullmatch(r'B\d+', k) and value == 'END']
                stop = min((row for row in heading_rows + end_rows if row > start), default=start + 1)
                reject_formulas(config_name, starts[0], stop_row=stop)
                first_col, stride = block_layout.get('firstColumn', 2), block_layout.get('columnStride', 2)
                last_col = first_col + stride * block_layout.get('maximumLevels', 10) - 1
                actual = {k: v for k, v in config.items() if v and (m := re.fullmatch(r'([A-Z]+)(\d+)', k))
                          and start <= int(m[2]) < stop and first_col <= column_number(m[1]) <= last_col}
                wanted = {column(first_col + i * stride) + str(start): b['blockName'].replace('_', ' ')
                          for i, b in enumerate(stage['ruleBlock'])}
                check(name, 'participants', actual, wanted)
    data = sheets.get('Data Sets', {}).get('cells', {})
    data_layout = metadata.get('datasetLayout', {})
    first_data_row = data_layout.get('firstDataRow', 7)
    recipient_col = column(data_layout.get('recipientColumn', 3))
    name_col = column(data_layout.get('nameColumn', 2))
    condition_col = data_layout.get('conditionStartColumn', 4)
    expected_data_cells = set()
    if 'Data Sets' in paths:
        reject_formulas('Data Sets', first_data_row + data_layout.get('attributeHeaderOffset', -2))
    for ds in draft['datasets']:
        starts = [int(k[len(name_col):]) for k, value in data.items() if re.fullmatch(name_col + r'\d+', k) and value == ds['datasetName']]
        check('Data Sets', 'dataset-heading-count', len(starts), 1)
        if len(starts) != 1:
            continue
        start = starts[0]
        expected_data_cells.add(name_col + str(start))
        header_row = start + data_layout.get('attributeHeaderOffset', -2)
        operator_row = start + data_layout.get('operatorRowOffset', -1)
        # Excel repeats the dataset column headings above the attribute row.
        heading_suffix = str(header_row - 1)
        name_heading = name_col + heading_suffix
        varying_heading = column(condition_col) + heading_suffix
        if data.get(name_heading) == '*Set Name' and data.get(varying_heading) == 'Varying attribute':
            expected_data_cells.update((name_heading, varying_heading))
            start_approver_col = data_layout.get('startingApproverColumn')
            if start_approver_col:
                start_approver_heading = column(start_approver_col) + heading_suffix
                if data.get(start_approver_heading) == 'Start Approver':
                    expected_data_cells.add(start_approver_heading)
        headers = {m[1]: v for k, v in data.items()
                   if (m := re.fullmatch(r'([A-Z]+)(\d+)', k)) and int(m[2]) == header_row
                   and column_number(m[1]) >= condition_col and '.' in v}
        counts = Counter(headers.values())
        for col, label in headers.items():
            if counts[label] > 1:
                errors.append('Data Sets!' + col + str(header_row) + ': duplicate dataset attribute')
        for offset, item in enumerate(ds['datasetRows']):
            row = str(start + offset)
            check('Data Sets', recipient_col + row, data.get(recipient_col + row, ''), next(iter(item['approver'].values())))
            expected_data_cells.add(recipient_col + row)
            actual = {label: data.get(col + row, '') for col, label in headers.items()}
            expected_data_cells.update(col + str(header_row) for col in headers)
            expected_data_cells.update(col + str(operator_row) for col in headers)
            expected_data_cells.update(col + row for col in headers)
            for col in headers:
                operator = data.get(col + str(operator_row), '')
                expected_operator = ds.get('attributeOperatorMap', {}).get(headers[col], '=')
                if operator != expected_operator and not (expected_operator == '=' and operator == ''):
                    errors.append('Data Sets!' + col + str(operator_row) + ': dataset operator mismatch')
            check('Data Sets', 'conditions-row-' + row, actual, {k: v for k, v in item.items() if k != 'approver'})
    for coordinate, value in data.items():
        match = re.fullmatch(r'([A-Z]+)(\d+)', coordinate)
        if (match and int(match[2]) >= first_data_row and column_number(match[1]) >= 2 and value.strip()
                and value not in {'END', 'Approval Group /Supervisory Level/Job Level Range/ User / Role'}
                and coordinate not in expected_data_cells):
            errors.append('Data Sets!' + coordinate + ': unexpected dataset content')
    populated = sum(1 for k, v in data.items() if re.fullmatch(r'C\d+', k) and int(k[1:]) >= 7 and v.strip()
                    and v != 'Approval Group /Supervisory Level/Job Level Range/ User / Role')
    check('Data Sets', 'outcome-row-count', populated, sum(len(ds['datasetRows']) for ds in draft['datasets']))
    if errors:
        raise ValueError('Workbook readback mismatch: ' + ', '.join(errors[:20]))
    return {'status': 'passed', 'scope': 'saved cells only', 'vbaIntegrityVerified': False,
            'deploymentReady': False, 'profile': 'src-template-contract-readback-v4',
            'workbookSha256': hashlib.sha256(path.getvalue()).hexdigest() if hasattr(path, 'getvalue') else contract.sha(path),
            'checks': checks, 'vbaSha256': hashlib.sha256(parts['xl/vbaProject.bin']).hexdigest()}
