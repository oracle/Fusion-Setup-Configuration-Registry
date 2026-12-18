#!/usr/bin/env python3
"""Repository-bound instructor intake; no authentication or Fusion writes."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import instructor_business_template as templates
import prerequisite_gate as gate
import foundation_assessment as foundation
from instructor_validation import normalize_request, identifier

VILT_FIELDS = templates.INSTRUCTOR_VILT_INPUT_KEYS


def _decision(value):
    if value is None or value == '':
        return 'pending'
    if not isinstance(value, str) or value.strip().casefold() not in {'yes', 'no'}:
        raise ValueError('VILT and meeting-template choices must be Yes, No or blank')
    return value.strip().casefold()


def _business_text(value, maximum):
    if value is None or value == '':
        return None
    if (not isinstance(value, str) or not value.strip() or len(value.strip()) > maximum
            or any(ord(c) < 32 or c == '|' for c in value)):
        raise ValueError('Invalid VILT business input')
    return value.strip()


def normalize_business_intake(rows):
    """Keep unresolved VILT answers separate from the unchanged root contract."""
    root_rows, vilt_rows = [], []
    for index, row in enumerate(rows, 1):
        values = row['values']
        if set(values) - ({'person', 'trainingSupplier', 'set'} | VILT_FIELDS):
            raise ValueError('Unsupported instructor business field')
        root_rows.append({'values': {k: v for k, v in values.items() if k not in VILT_FIELDS}})
        decision = _decision(values.get('addViltAccount'))
        meeting = _decision(values.get('requestMeetingTemplate'))
        entry = {'row_id': 'row' + str(index), 'decision': decision,
                 'providerSearch': _business_text(values.get('viltProvider'), 240),
                 'accountSearch': _business_text(values.get('viltIntegrationAccount'), 240),
                 'instructorProviderUserName': _business_text(values.get('viltUsername'), 100),
                 'instructorProviderAccountStatus': None, 'meetingTemplateDecision': meeting}
        status = _business_text(values.get('viltStatus'), 32)
        if status is not None:
            if status.casefold() not in {'active', 'ora_active'}:
                raise ValueError('Supported create association status is Active; leave blank for chat follow-up')
            entry['instructorProviderAccountStatus'] = 'ORA_ACTIVE'
        supplied = any(entry[k] for k in ('providerSearch', 'accountSearch',
                       'instructorProviderUserName', 'instructorProviderAccountStatus'))
        if decision == 'no' and (supplied or meeting == 'yes'):
            raise ValueError('VILT No conflicts with supplied account details or a requested meeting template')
        entry['missingInputs'] = (['decision'] if decision == 'pending' else
            [k for k in ('providerSearch', 'accountSearch', 'instructorProviderUserName',
                         'instructorProviderAccountStatus') if entry[k] is None] if decision == 'yes' else [])
        vilt_rows.append(entry)
    return {'schemaVersion': '1.0', 'kind': 'instructor-business-intake',
            'creationRequest': normalize_business_rows(root_rows), 'viltIntake': vilt_rows,
            'executionAuthorized': False}


def bind_selected_sets(request, row_set_ids, configuration, environment):
    """Populate internal setId from explicit skill choices, never spreadsheet cells.

    Proposal construction still rechecks current configuration and accessible Sets.
    This local binding is not permission, metadata qualification or load approval.
    """
    import learning_resource_sets as resource_sets
    result = normalize_request(copy.deepcopy(request))
    if (not isinstance(row_set_ids, dict) or configuration.get('status') != 'configuration_validated'
            or configuration.get('origin') != environment.get('origin')
            or configuration.get('environment') != environment.get('environment')):
        raise ValueError('Set selection requires current target-bound configuration')
    if any({'set', 'setId'} & row.keys() for row in result['rows']):
        raise ValueError('Bind the selected Set once; do not combine workbook or prior Set values')
    mode = configuration.get('setFiltering')
    if mode == 'disabled':
        if row_set_ids:
            raise ValueError('Set filtering is disabled; do not supply a Set')
        return result
    if mode != 'enabled' or configuration.get('setLoaderAttribute') != 'setId':
        raise ValueError('Verify the enabled Set loader mapping')
    if set(row_set_ids) != {row['row_id'] for row in result['rows']}:
        raise ValueError('Explicitly select an accessible Set for every instructor row')
    choices = configuration['accessibleSets']
    resource_sets.require_accessible_sets(choices)
    for row in result['rows']:
        selected = resource_sets.selected_set(choices, identifier(row_set_ids[row['row_id']]))
        row['setId'] = str(selected['SetId'])
    return result


def normalize_business_rows(rows):
    """One adapter for parsed Excel and retained chat values. Resolve references later."""
    result = []
    for index, row in enumerate(rows, 1):
        values = row['values']
        if set(values) - {'person', 'trainingSupplier', 'set'}:
            raise ValueError('Unsupported instructor business field; do not silently drop inputs')
        person = values.get('person')
        # Unqualified names require explicit candidate selection; digits may be person numbers.
        person = person if isinstance(person, dict) else {'kind': 'partial_name', 'value': person}
        item = {'row_id': 'row' + str(index), 'provenance': 'user_supplied', 'person': person}
        if values.get('set') is not None and values['set'] != '':
            selected = values['set']
            if isinstance(selected, str):
                selected = selected.strip()
                selected = {'kind': 'set_id' if selected.isascii() and selected.isdigit() else 'name_or_code',
                            'value': selected}
            item['set'] = selected
        supplier = values.get('trainingSupplier')
        if supplier is not None and supplier != '':
            item['trainingSupplier'] = supplier if isinstance(supplier, dict) else {'kind': 'full_name', 'value': supplier}
        result.append(item)
    return normalize_request({'operation': 'create', 'rows': result})


def prepare_intake(args):
    started = time.monotonic()
    prerequisite = gate.from_args(args, 'learningInstructors')
    context = foundation.load_json(args.context)
    assessment = foundation.load_json(args.assessment)
    evaluated = foundation.evaluate(context, assessment, args.evidence_root)
    rows = {row['rowId'] for row in context['rows']
            if row['resourceType'] == 'learningInstructors'}
    decisions = [item for item in evaluated['setFilteringDecisions']
                 if rows.intersection(item['rowIds'])]
    enabled = {item['enabled'] for item in decisions}
    covered = set().union(*(set(item['rowIds']) for item in decisions))
    if not rows or len(enabled) != 1 or None in enabled or not rows <= covered:
        raise ValueError('Refresh the complete instructor Set assessment before template generation')
    set_filtering = enabled.pop()
    conditional_fields = getattr(args, 'conditional_fields', None)
    # Reuse only this exact request, assessment, schema and profile. The gate above
    # rechecks evidence integrity, target identity and the one-hour freshness limit.
    binding = {name: hashlib.sha256(Path(path).read_bytes()).hexdigest() for name, path in {
        'context': args.context, 'assessment': args.assessment,
        'schema': args.schema_evidence, 'profile': templates.PROFILE_PATH}.items()}
    binding['implementation'] = hashlib.sha256(Path(templates.__file__).read_bytes()).hexdigest()
    binding['intakeImplementation'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    binding['conditionalFields'] = (hashlib.sha256(Path(conditional_fields).read_bytes()).hexdigest()
                                    if conditional_fields else None)
    output = Path(args.output_dir).resolve()
    cache = output / 'instructor-intake-packet.json'
    if cache.is_file():
        try:
            packet = json.loads(cache.read_text(encoding='utf-8'))
            workbook = Path(packet['template']['outputPath']).resolve()
            if (packet['binding'] == binding and workbook.parent == output
                    and hashlib.sha256(workbook.read_bytes()).hexdigest() == packet['workbookSha256']):
                packet['reused'] = True
                packet['elapsedSeconds'] = round(time.monotonic() - started, 3)
                return packet
        except (OSError, ValueError, KeyError, TypeError):
            pass  # Regenerate a missing, edited or incompatible intake artifact.
    template = templates.generate_template('instructor', output,
                                            schema_evidence=Path(args.schema_evidence),
                                            conditional_fields=Path(conditional_fields) if conditional_fields else None,
                                            set_filtering=set_filtering)
    packet = {'schemaVersion': '1.0', 'binding': binding, 'prerequisites': prerequisite,
              'template': template, 'reused': False, 'executionAuthorized': False,
              'workbookSha256': hashlib.sha256(Path(template['outputPath']).read_bytes()).hexdigest(),
              'message': 'Use the linked Excel template or answer in chat. Select the Set in the skill; populate its internal loader value after selection. Optional VILT columns are separate workflow input, not root attributes. Retain supplied values and ask only for missing choices.',
              'setSelection': {'mode': 'skill_selection', 'enabled': set_filtering,
                               'workbookColumnIncluded': False, 'internalAttribute': 'setId' if set_filtering else None},
              'viltAccountDecision': 'pending',
              'viltAccountQuestion': {
                  'title': 'Would you like to create a VILT account association for this instructor?',
                  'options': ['Yes, add a VILT account', 'No, continue without VILT'],
                  'selectionOrder': ['configuredProvider', 'configuredAccount'],
                  'executionSupported': False,
                  'executionRoute': 'instructor_vilt.py',
                  'executionPrerequisite': 'verified_deployed_learningVirtualClassrooms_child_BO',
                  'note': 'VILT is optional. Retain the answer separately from root loader values. For Yes use instructor_vilt.py to select a configured provider then an account under it. Verify the deployed child BO before root creation. After root readback, creation-handoff binds the retained person, supplier and VILT intent to the real instructor; the child still needs its own Core preview and approval. Never recreate a successful root when the child remains pending. This intake packet alone does not establish execution support.'},
              'optionalDecision': 'pending', 'elapsedSeconds': round(time.monotonic() - started, 3)}
    cache.write_text(json.dumps(packet, indent=2) + '\n', encoding='utf-8')
    return packet


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    prepare = commands.add_parser('prepare-intake')
    gate.add_arguments(prepare)
    prepare.add_argument('--schema-evidence', required=True)
    prepare.add_argument('--conditional-fields', type=Path,
                         help='Current discovered Set/DFF fields; never inferred from a prior tenant')
    prepare.add_argument('--output-dir', required=True)
    normalize = commands.add_parser('normalize')
    normalize.add_argument('--input', type=Path, required=True)
    normalize.add_argument('--format', choices=['chat', 'excel'], required=True)
    normalize.add_argument('--conditional-fields', type=Path,
                           help='Use the same current conditional-field evidence as template generation')
    bind = commands.add_parser('bind-set-selection')
    bind.add_argument('--input', type=Path, required=True, help='Normalized root request or business-intake packet')
    bind.add_argument('--configuration', type=Path, required=True)
    bind.add_argument('--row-set-ids', type=Path, required=True, help='Explicit skill selections keyed by row_id')
    bind.add_argument('--expected-origin', required=True)
    bind.add_argument('--expected-environment', required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'prepare-intake':
            result = prepare_intake(args)
        elif args.command == 'bind-set-selection':
            value = foundation.load_json(args.input)
            packet = value.get('kind') == 'instructor-business-intake'
            request = value['creationRequest'] if packet else value
            bound = bind_selected_sets(request, foundation.load_json(args.row_set_ids),
                foundation.load_json(args.configuration),
                {'origin': args.expected_origin, 'environment': args.expected_environment})
            result = {**value, 'creationRequest': bound} if packet else bound
        else:
            parsed = templates.parse_template('instructor', args.input, conditional_fields=args.conditional_fields) if args.format == 'excel' else foundation.load_json(args.input)
            result = normalize_business_intake(parsed['rows'])
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError):
        print(json.dumps({'status': 'blocked', 'message': 'Invalid, incomplete or stale intake/evidence; correct inputs before continuing.', 'executionAuthorized': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
