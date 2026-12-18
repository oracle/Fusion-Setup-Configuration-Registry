"""Read literal per-row Business Units against their own retained contexts.

All owned models and formula graphs are checked before any batch is returned.
Private single-BU copies reuse the ordinary horizontal intake without changing
physical row numbers. Cached formula results never establish business values.
"""
from copy import deepcopy
from datetime import datetime
import hashlib
import io
import json
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_horizontal import read_horizontal_workbook
from assignment_horizontal_workbook import build_horizontal_bytes
from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_multi_bu_reader import (TEMPLATE, _ADDRESS, _cells, _controls,
    _formula, _integer, _open, _specs, _unique_object)
from assignment_multi_bu_workbook import MODEL_CHUNK_SIZE, MAX_MODEL_BYTES, MAX_LITERAL_CELLS
from assignment_semantics import AssignmentError
from assignment_shared_bu_reader import TAG, _literal, _text
from assignment_spreadsheet import _check_archive


FIRST_ROW = 3
LAST_ROW = 502
_FAMILY_ORDER = {family: index for index, (family, _) in enumerate(UI_SECTIONS)}


def _names(book):
    result = {}
    for node in book.findall(TAG('definedNames') + '/' + TAG('definedName')):
        name = node.get('name', '')
        if name.startswith(('AR_', 'AV', 'MB', 'RB')):
            if name in result or node.get('localSheetId') is not None:
                raise AssignmentError('Row Business Unit owned names must be unique workbook-level references.')
            result[name] = _formula(node.text)
    return result


def _models(cells, strings, builder):
    get = lambda address: _literal(cells.get(address), strings)
    if get('A1') != builder.ROW_BU_MARKER or get('H1') != MODEL_CHUNK_SIZE:
        raise AssignmentError('Unsupported row Business Unit retained-model contract.')
    generated_at = _text(get('B1'), 'generation time')
    generated = datetime.fromisoformat(generated_at.replace('Z', '+00:00'))
    if generated.utcoffset() is None:
        raise AssignmentError('Row Business Unit generation time requires a timezone.')
    count = _integer(get('F1'), 1, 10000, 'Business Unit count')
    models, names, identifiers = [], set(), set()
    expected_start, total_bytes = count + 5, 0
    for index in range(1, count + 1):
        manifest = str(index + 2)
        if get('A' + manifest) != index:
            raise AssignmentError('Row Business Unit manifest order is incomplete or ambiguous.')
        name = _text(get('B' + manifest), 'manifest name', business_name=True)
        identifier = get('C' + manifest)
        if (not isinstance(identifier, str) or not re.fullmatch(r'[1-9][0-9]*', identifier)
                or name in names or identifier in identifiers):
            raise AssignmentError('Row Business Unit manifest requires unique exact names and positive IDs.')
        names.add(name)
        identifiers.add(identifier)
        first = _integer(get('D' + manifest), expected_start, expected_start, 'model block start')
        height = _integer(get('E' + manifest), 1, 1048576 - first + 1, 'model block height')
        chunks = _integer(get('F' + manifest), 1, height, 'model chunk count')
        fragments = []
        for chunk in range(chunks):
            position = str(first + chunk)
            if get('A' + position) != index or get('B' + position) != chunk + 1:
                raise AssignmentError('Row Business Unit model chunks are incomplete or out of order.')
            text = get('C' + position)
            if not isinstance(text, str) or not 1 <= len(text.encode('utf-16-le')) // 2 <= MODEL_CHUNK_SIZE:
                raise AssignmentError('Row Business Unit model fragments must be bounded literal text.')
            fragments.append(text)
        raw = ''.join(fragments)
        total_bytes += len(raw.encode('utf-8'))
        if total_bytes > MAX_MODEL_BYTES:
            raise AssignmentError('Row Business Unit retained models exceed their bounded input size.')

        def invalid_constant(value):
            raise AssignmentError('Retained model JSON contains an invalid numeric constant.')

        model = json.loads(raw, object_pairs_hook=_unique_object, parse_constant=invalid_constant)
        if (not isinstance(model, dict) or model.get('business_unit') != name
                or str(model.get('business_unit_id')) != identifier):
            raise AssignmentError('Row Business Unit model differs from its manifest identity.')
        models.append(model)
        expected_start = first + height + 1
    return models, generated_at, generated


def _present(cell):
    """Detect data without interpreting numeric dates or Excel error values."""
    return (cell.find(TAG('f')) is not None
            or any(node.text not in (None, '') for node in cell.findall('.//' + TAG('t')))
            or any(node.text not in (None, '') for node in cell.findall(TAG('v'))))


def _partition(main, strings, available, business_unit):
    cells = _cells(main)
    populated = {int(_ADDRESS.fullmatch(address)[2]) for address, cell in cells.items() if _present(cell)}
    partitions, row_units = {}, {}
    for row in range(FIRST_ROW, LAST_ROW + 1):
        if row not in populated:
            continue
        try:
            unit = _literal(cells.get('B' + str(row)), strings)
        except AssignmentError as exc:
            raise AssignmentError(f'{UI_SHEET}!B{row}: Business Unit must be literal exact text.') from exc
        if unit in (None, ''):
            unit = None
        elif not isinstance(unit, str) or unit not in available:
            raise AssignmentError(f'{UI_SHEET}!B{row}: select an exact Business Unit with a retained prepared context.')
        elif business_unit is not None and unit != business_unit:
            raise AssignmentError(f'{UI_SHEET}!B{row}: Business Unit differs from the current request; no rows were filtered.')
        row_units[row] = unit
        partitions.setdefault(unit, set()).add(row)
    return partitions, row_units


def _input_address(address):
    match = _ADDRESS.fullmatch(address)
    return (FIRST_ROW <= int(match[2]) <= LAST_ROW
            and (len(match[1]) == 1 and match[1] <= 'N'))


def _materialize(actual, model, keep_rows):
    """Keep actual input meaning and visibility in an owned one-BU copy."""
    archive, _, _, _, trees, strings = actual
    raw = build_horizontal_bytes(TEMPLATE.read_bytes(), model=model)
    single = _open(raw)
    try:
        target_archive, _, _, target_parts, target_trees, _ = single
        main = deepcopy(trees[UI_SHEET])
        data = main.find(TAG('sheetData'))
        for row in data:
            number = int(row.get('r'))
            if FIRST_ROW <= number <= LAST_ROW and number not in keep_rows:
                for cell in row:
                    cell[:] = []
                    cell.attrib.pop('t', None)
        # Header ownership was already proved against the new generator.
        # Normalize only its labels/merges for the unchanged horizontal reader.
        target_main = target_trees[UI_SHEET]
        for row in list(data):
            if int(row.get('r')) in (1, 2):
                data.remove(row)
        for row in reversed(list(target_main.find(TAG('sheetData')))[:2]):
            data.insert(0, deepcopy(row))
        for tag in ('mergeCells', 'dataValidations', 'conditionalFormatting'):
            for node in list(main):
                if node.tag == TAG(tag):
                    main.remove(node)
            for node in target_main.findall(TAG(tag)):
                after = {'hyperlinks', 'printOptions', 'pageMargins', 'pageSetup',
                         'headerFooter', 'rowBreaks', 'colBreaks', 'customProperties',
                         'cellWatches', 'ignoredErrors', 'smartTags', 'drawing',
                         'legacyDrawing', 'legacyDrawingHF', 'picture', 'oleObjects',
                         'controls', 'webPublishItems', 'tableParts', 'extLst'}
                if tag == 'mergeCells':
                    after.update(('phoneticPr', 'conditionalFormatting', 'dataValidations'))
                elif tag == 'conditionalFormatting':
                    after.add('dataValidations')
                position = next((index for index, child in enumerate(main)
                    if child.tag.rsplit('}', 1)[-1] in after), len(main))
                main.insert(position, deepcopy(node))
        # A native Excel Save can add shared strings and date styles. Convert
        # only shared-string storage, preserving exact literal text and dates.
        for cell in _cells(main).values():
            if cell.get('t') == 's':
                value = _literal(cell, strings)
                cell[:] = []
                cell.set('t', 'inlineStr')
                text = ET.SubElement(ET.SubElement(cell, TAG('is')), TAG('t'))
                text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                text.text = value
        changed = {}
        if 'xl/styles.xml' in archive.namelist():
            styles = ET.fromstring(archive.read('xl/styles.xml'))
            xfs = styles.find(TAG('cellXfs'))
            general = next((index for index, node in enumerate([] if xfs is None else xfs)
                            if node.get('numFmtId', '0') == '0'), None)
            if general is None:
                raise AssignmentError('Customer workbook must retain a General numeric style for its owned contexts.')
            changed['xl/styles.xml'] = archive.read('xl/styles.xml')
            for sheet in ('ReferenceData', 'ValidationData'):
                for cell in target_trees[sheet].iter(TAG('c')):
                    cell.set('s', str(general))
                changed[target_parts[sheet]] = ET.tostring(target_trees[sheet]).replace(b'\r', b'&#13;')
        changed[target_parts[UI_SHEET]] = ET.tostring(main).replace(b'\r', b'&#13;')
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as target:
            for info in target_archive.infolist():
                target.writestr(info, changed.get(info.filename, target_archive.read(info.filename)))
        return output.getvalue()
    finally:
        single[0].close()


def _combine(results, models, row_units, data, generated_at, retained_hash, headers):
    digest = hashlib.sha256(data).hexdigest()
    model_by_unit = {model['business_unit']: model for model in models}
    order = lambda item: (item['source_row'], _FAMILY_ORDER.get(item.get('family'), -1))
    records, questions, evidence, source_cells, validations = [], [], [], deepcopy(headers), {}
    for partition, result in results:
        rows = [row for row in result['source_evidence'] if row['family'] is not None]
        if len(rows) != len(result['changes']):
            raise AssignmentError('Row Business Unit input evidence does not match its mapped records.')
        for number, (row, change) in enumerate(zip(rows, result['changes']), 1):
            records.append((order(row), partition, number, change))
        questions.extend((partition, question) for question in result['questions'])
        evidence.extend(result['source_evidence'])
        for row in result['spreadsheet_source']['cells']:
            if row['source_row'] in row_units:
                source_cells[row['source_row']] = row
        if partition is not None:
            validations[partition] = deepcopy(result['spreadsheet_source']['workbook_validation'])
            validations[partition]['sha256'] = digest
            validations[partition]['input_first_row'] = FIRST_ROW
            validations[partition]['formula_contract'] = 'FSCR_ROW_BU_VALIDATION_V1'
    records.sort(key=lambda item: item[0])
    indexes = {(partition, old): index for index, (_, partition, old, _) in enumerate(records, 1)}
    mapped_questions = []
    for partition, original in questions:
        question = deepcopy(original)
        if question.get('record') is not None:
            previous = question['record']
            question['record'] = indexes[partition, previous]
            question['question'] = re.sub(r'^Assignment [0-9]+:',
                'Assignment ' + str(question['record']) + ':', question['question'])
        if 'affected_records' in question:
            question['affected_records'] = [indexes[partition, old] for old in question['affected_records']]
        if question['field'] == 'BuName':
            question['coordinate'] = 'B' + str(question['source_row'])
        elif question['field'] == 'Operation':
            question['coordinate'] = 'A' + str(question['source_row'])
        mapped_questions.append(question)
    units = list(dict.fromkeys(unit for unit in row_units.values() if unit is not None))
    reference_contexts = {}
    for unit in units:
        model = model_by_unit[unit]
        reference_contexts[unit] = {key: deepcopy(model[key]) for key in
            ('environment', 'business_unit', 'business_unit_id', 'request_id',
             'choices_captured_at', 'history_captured_at', 'provenance')}
        reference_contexts[unit]['families'] = {family: {
            'names': deepcopy(model['tabs'][family]['names']),
            'edit_names': deepcopy(model['tabs'][family].get('edit_names', list(dict.fromkeys(
                row['RuleName'] for row in model['validation_context']['history']
                if row['RuleSetType'] == family))))}
            for family, _ in UI_SECTIONS}
    source = {'sha256': digest, 'sheet': UI_SHEET, 'header_row': 2, 'last_row': LAST_ROW,
        'table_columns': 14, 'context_fields': {}, 'cells': [source_cells[key] for key in sorted(source_cells)],
        'unselected_sheets_imported': False,
        'workbook_validation': {'sha256': digest, 'sheet': 'ValidationData',
            'formula_contract': 'FSCR_ROW_BU_VALIDATION_V1',
            'input_first_row': FIRST_ROW, 'input_last_row': LAST_ROW,
            'formula_caches_used': False, 'business_unit_evidence': validations},
        'row_business_units': {str(row): unit for row, unit in row_units.items()},
        'multi_business_unit': {'sheet': 'MultiBUData', 'model_count': len(models),
            'generated_at': generated_at, 'retained_model_sha256': retained_hash,
            'selection_mode': 'per_row', 'catalog_authenticated_by_reader': False,
            'formula_caches_used': False, 'fresh_preimport_checks_required': True}}
    return {'changes': [item[3] for item in records],
        'questions': sorted(mapped_questions, key=lambda q: (q['source_row'], q.get('coordinate', ''))),
        'source_evidence': sorted(evidence, key=order), 'source_only_headers': [],
        'spreadsheet_source': source, 'spreadsheet_sources': [source],
        'business_units': units, 'available_business_units': list(model_by_unit),
        'reference_contexts': reference_contexts,
        'validation_contexts': {unit: deepcopy(model_by_unit[unit]['validation_context']) for unit in units},
        'workbook_stage': 'assignment_entry', 'rule_context_prepared': True,
        'all_or_nothing_validation': not bool(mapped_questions),
        'fresh_preimport_required': True, 'fresh_preimport_checks_required': True, 'import_ready': False}


def read_row_bu_workbook(data, *, business_unit=None):
    """Read the owned per-row-BU format, or return None for a legacy layout.

    ``business_unit`` is an optional exact scope assertion. It never supplies a
    missing value, filters another BU, or changes a customer's literal row.
    """
    import assignment_row_bu_workbook as builder
    actual = expected = None
    try:
        _check_archive(data, max_expanded_bytes=64_000_000)
        actual = _open(data)
        _, book, entries, parts, trees, strings = actual
        names = _names(book)
        if 'MultiBUData' not in parts:
            if any(name.startswith('RB') for name in names):
                raise AssignmentError('Row Business Unit names require their retained context sheet.')
            return None
        stored = _cells(trees['MultiBUData'])
        marker = _literal(stored.get('A1'), strings)
        if marker != builder.ROW_BU_MARKER:
            if any(name.startswith('RB') for name in names):
                raise AssignmentError('Unsupported row Business Unit retained-model marker.')
            return None
        if [(entry.get('name'), entry.get('state', 'visible')) for entry in entries] != [
                (UI_SHEET, 'visible'), ('ReferenceData', 'veryHidden'),
                ('ValidationData', 'veryHidden'), ('MultiBUData', 'veryHidden')]:
            raise AssignmentError('Row Business Unit input requires one visible sheet and three veryHidden owned sheets.')
        if len(stored) > MAX_LITERAL_CELLS:
            raise AssignmentError('Row Business Unit retained data exceeds its bounded cell count.')
        _specs(stored, strings)
        models, generated_at, generated = _models(stored, strings, builder)
        expected_raw = builder.build_row_bu_bytes(TEMPLATE.read_bytes(), prepared_models=models,
            generated_at=generated_at, now=generated)
        _check_archive(expected_raw, max_expanded_bytes=64_000_000)
        expected = _open(expected_raw)
        _, expected_book, _, _, expected_trees, expected_strings = expected
        if names != _names(expected_book):
            raise AssignmentError('Row Business Unit owned named ranges were changed; regenerate the workbook.')
        for sheet in ('MultiBUData', 'ReferenceData', 'ValidationData'):
            if _specs(_cells(trees[sheet]), strings) != _specs(_cells(expected_trees[sheet]), expected_strings):
                raise AssignmentError('Row Business Unit retained models or validation graph changed; regenerate the workbook.')
        main = _cells(trees[UI_SHEET])
        if _specs(main, strings, formulas_only=True):
            address = next(address for address, cell in main.items() if cell.find(TAG('f')) is not None)
            raise AssignmentError(f'{UI_SHEET}!{address}: customer input must be literal; formulas are unsupported.')
        outside = {address: cell for address, cell in main.items() if not _input_address(address)}
        expected_outside = {address: cell for address, cell in _cells(expected_trees[UI_SHEET]).items()
                            if not _input_address(address)}
        if _specs(outside, strings) != _specs(expected_outside, expected_strings):
            raise AssignmentError('Retain the exact row Business Unit headers and bounded input rows 3 through 502.')
        actual_merges = [node.get('ref') for node in trees[UI_SHEET].findall(TAG('mergeCells') + '/' + TAG('mergeCell'))]
        expected_merges = [node.get('ref') for node in expected_trees[UI_SHEET].findall(TAG('mergeCells') + '/' + TAG('mergeCell'))]
        if len(actual_merges) != len(set(actual_merges)) or set(actual_merges) != set(expected_merges):
            raise AssignmentError('Retain the exact row Business Unit header merges.')
        if _controls(trees[UI_SHEET]) != _controls(expected_trees[UI_SHEET]):
            raise AssignmentError('Row Business Unit dependent controls changed; regenerate the workbook.')
        headers = {row: {'source_row': row, 'cells': [
            {'coordinate': address, 'data_type': 's', 'value': _literal(cell, strings)}
            for address, cell in main.items()
            if int(_ADDRESS.fullmatch(address)[2]) == row and _present(cell)]}
            for row in (1, 2)}
        if business_unit is not None and (not isinstance(business_unit, str)
                or business_unit not in {model['business_unit'] for model in models}):
            raise AssignmentError('The current request must name an exact retained Business Unit.')
        partitions, row_units = _partition(trees[UI_SHEET], strings,
            {model['business_unit'] for model in models}, business_unit)
        model_by_unit = {model['business_unit']: model for model in models}
        results = []
        # Even a blank workbook must retain visible headings/input columns.
        for unit, keep_rows in (partitions or {None: set()}).items():
            private = _materialize(actual, model_by_unit.get(unit), keep_rows)
            try:
                result = read_horizontal_workbook(private, business_unit=unit or '')
            except AssignmentError as exc:
                if str(exc).startswith(UI_SHEET + '!'):
                    raise
                rows = ', '.join(str(row) for row in sorted(keep_rows))
                raise AssignmentError(f'Business Unit {unit!r}, {UI_SHEET} rows {rows}: {exc}') from exc
            if result is None:
                raise AssignmentError('Row Business Unit private intake did not retain the supported assignment layout.')
            results.append((unit, result))
        return _combine(results, models, row_units, data, generated_at,
                        _literal(stored.get('G1'), strings), headers)
    except AssignmentError:
        raise
    except (zipfile.BadZipFile, OSError, RuntimeError, ValueError, TypeError, KeyError,
            StopIteration, RecursionError, ET.ParseError) as exc:
        raise AssignmentError('Row Business Unit workbook context or structure is invalid; no batch was mapped.') from exc
    finally:
        for opened in (actual, expected):
            if opened is not None:
                opened[0].close()
