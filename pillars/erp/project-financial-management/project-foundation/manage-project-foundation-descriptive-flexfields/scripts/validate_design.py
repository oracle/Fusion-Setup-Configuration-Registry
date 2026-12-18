#!/usr/bin/env python3
"""Offline Project Foundation DFF branch validation; no network, import or approval."""
from __future__ import annotations

import argparse
import csv
import io
import hashlib
import importlib.util
import zipfile
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import re
import sys

CODES = {'PJF_PROJECT_CLASS_CODE_DESC_FLEX', 'PJF_EXP_CATEGORIES_DESC_FLEX', 'PJF_TASK_STRUCTURE_DFF', 'PJF_COMP_DETAILS_DESC_FLEX', 'PJF_CLASS_CODES_DESC_FLEX', 'PJF_EXP_TYP_CLASS_LNKG_DESC_FLEX', 'PJF_EXP_TYPES_DESC_FLEX', 'PJF_IND_COST_CODE_DESC_FLEX', 'PJF_EVENT_TYPES_DESC_FLEX', 'PJF_PROJECTS_DESC_FLEX', 'PJF_COMP_RULE_SET_DESC_FLEX', 'PJF_CLASS_CATEGORIES_DESC_FLEX', 'PJF_NONLAB_RES_DESC_FLEX', 'PJF_RBS_HEADERS_DESC_FLEX'}
GLOBAL = 'Global Data Elements'
RESERVED = {GLOBAL, 'Context Data Element'}
GROUPS = {'context': 'contexts', 'global_segment': 'global_segments',
          'context_segment': 'context_segments', 'label': 'labels'}
TEXT = {'Name': 60, 'Description': 240, 'Prompt': 80, 'ShortPrompt': 80,
        'TerminologyHelpText': 80, 'InFieldHelpText': 160}
SEGMENT = set(TEXT) | {'SegmentIdentifier', 'ColumnName', 'SequenceNumber', 'EnabledFlag',
    'DisplayType', 'DisplayWidth', 'DisplayHeight', 'RequiredFlag', 'ReadOnlyFlag',
    'BIEnabledFlag', 'ValueSetCode', 'DefaultType', 'DefaultValue'}
ALLOWED = {'context': {'ContextIdentifier', 'Name', 'Description', 'InstructionHelpText', 'EnabledFlag'},
           'label': {'Name', 'Description', 'BIObjectName'},
           'global_segment': SEGMENT, 'context_segment': SEGMENT}
STABLE = {'context': {'ContextIdentifier'}, 'label': {'BIObjectName'},
          'global_segment': {'SegmentIdentifier', 'ColumnName', 'ValueSetCode'},
          'context_segment': {'SegmentIdentifier', 'ColumnName', 'ValueSetCode'}}
CTX_KEY = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode'


class DesignError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise DesignError(message)


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def integer(value, maximum):
    return not isinstance(value, bool) and bool(re.fullmatch(r'[0-9]+', str(value))) and 1 <= int(value) <= maximum


def key(kind, row):
    if kind == 'context':
        return row.get('ContextCode')
    if kind == 'label':
        return row.get('SegmentLabelCode')
    return (GLOBAL if kind == 'global_segment' else row.get('ContextCode'), row.get('SegmentCode'))


def active_value(value, as_of):
    require('StartDateActive' in value and 'EndDateActive' in value,
            'Independent value date fields are missing')
    start = date.fromisoformat(value['StartDateActive']) if value['StartDateActive'] else None
    end = date.fromisoformat(value['EndDateActive']) if value['EndDateActive'] else None
    require(not (start and end and start > end), 'Independent value dates are reversed')
    return value.get('EnabledFlag') == 'Y' and (not start or start <= as_of) and (not end or as_of <= end)


def segment_collisions(state, row, kind):
    context = row.get('ContextCode')
    identifier = row.get('SegmentIdentifier')
    peers = state['global_segments'] + state['context_segments'] + state['discriminator']
    for peer in peers:
        if peer is row:
            continue
        peer_context = peer.get('ContextCode', peer.get(CTX_KEY))
        cross_scope = kind == 'global_segment' or peer_context in {GLOBAL, 'Context Data Element', context}
        if cross_scope:
            require(peer.get('ColumnName') != row['ColumnName'], 'Observed column conflict, including disabled rows')
            require(peer.get('SegmentCode') != row['SegmentCode'], 'Segment code conflict')
            if identifier:
                require(str(peer.get('SegmentIdentifier') or '').casefold() != identifier.casefold(), 'Segment identifier conflict')
        if peer_context == context:
            for name in ['Name', 'Prompt', 'ShortPrompt']:
                require(str(peer.get(name, '')) != str(row.get(name, '')), name + ' collision in context')
            require(integer(peer.get('SequenceNumber'), 999) and integer(row.get('SequenceNumber'), 999),
                    'Invalid observed/proposed SequenceNumber in context')
            require(int(peer['SequenceNumber']) != int(row['SequenceNumber']),
                    'SequenceNumber collision in context')


def validate_design(request):
    """Validate observations/proposals, never authenticate supplied evidence."""
    if not isinstance(request, dict) or not isinstance(request.get('baseline'), dict):
        return {'status': 'blocked', 'issues': [{'failure_class': 'input_validation', 'message': 'Request and baseline must be objects'}], 'changes': [], 'configuration_submitted': False}
    state = deepcopy(request['baseline'])
    issues = []
    planned = []
    try:
        code = request.get('flexfield_code')
        require(str(request.get('application_id')) == '10037' and code in CODES, 'Unsupported Project Foundation parent')
        require(str(state.get('application_id')) == '10037' and state.get('flexfield_code') == code,
                'Baseline target identity mismatch')
        reg = request['registration']
        require(str(reg.get('application_id')) == '10037' and reg.get('flexfield_code') == code,
                'Registration target identity mismatch')
        require(reg.get('seeded_parent_protected_flag') == 'N', 'Missing/uneditable parent registration')
        cols = reg['registered_segment_columns']
        columns = {c['column_name']: c for c in cols}
        require(len(columns) == len(cols), 'Duplicate registered columns')
        require(reg['context_storage']['data_type'] == 'VARCHAR2' and
                integer(reg['context_storage']['length'], 80), 'Missing/incompatible context storage')
        for group in [*GROUPS.values(), 'discriminator']:
            require(isinstance(state.get(group), list), 'Missing baseline branch: ' + group)
        for row in state['context_segments']:
            if CTX_KEY in row:
                require('ContextCode' not in row or row['ContextCode'] == row[CTX_KEY], 'Conflicting context linkage')
                row['ContextCode'] = row[CTX_KEY]
        indices = {}
        for kind, group in GROUPS.items():
            indices[kind] = {key(kind, row): row for row in state[group]}
            require(len(indices[kind]) == len(state[group]), 'Ambiguous baseline keys: ' + group)
        sets = deepcopy(request.get('value_sets', []))
        require(isinstance(sets, list) and all(isinstance(v, dict) and nonblank(v.get('ValueSetCode')) for v in sets),
                'Missing exact value-set code or malformed definitions')
        for value_set in sets:
            if value_set.get('ValidationType') == 'INDEP':
                value_set['ValidationType'] = 'INDEPENDENT'
        value_sets = {v['ValueSetCode']: v for v in sets}
        require(len(value_sets) == len(sets), 'Ambiguous value-set definitions')
        changes = request['changes']
        require(isinstance(changes, list) and 0 < len(changes) <= 100, 'Supply 1 through 100 explicit changes')
        seen = set()
        for i, change in enumerate(changes):
            kind, op, supplied = change.get('kind'), change.get('operation'), change.get('fields')
            require(kind in GROUPS and op in {'create', 'update'}, 'Unsupported branch or operation; no deletion')
            require(isinstance(supplied, dict) and bool(supplied), 'Missing change fields')
            require(not (set(supplied) - ALLOWED[kind]), 'Unsupported fields: ' + ', '.join(sorted(set(supplied) - ALLOWED[kind])))
            require(all(v is not None and (not isinstance(v, str) or nonblank(v)) for v in supplied.values()),
                    'Blank/clear changes remain unsupported; omit unchanged fields')
            identity = {'ContextCode': change.get('code')} if kind == 'context' else (
                {'SegmentLabelCode': change.get('code')} if kind == 'label' else
                {'SegmentCode': change.get('code'), 'ContextCode': GLOBAL if kind == 'global_segment' else change.get('context_code')})
            require(nonblank(change.get('code')), 'Missing exact record code')
            k = key(kind, identity)
            require((kind, k) not in seen, 'Duplicate proposed identity')
            seen.add((kind, k))
            old = indices[kind].get(k)
            require((op == 'create' and old is None) or (op == 'update' and old is not None),
                    'Create already exists or update target is missing')
            if old is not None:
                require(old.get('ProtectedFlag') != 'Y' and old.get('SeededFlag') != 'Y', 'Protected/seeded row cannot be edited')
                require(all(name not in supplied or supplied[name] == old.get(name) for name in STABLE[kind]),
                        'Identity, identifier, storage or reference reassignment is unsupported')
            proposed = {**(old or {}), **identity, **supplied}
            if old is not None:
                state[GROUPS[kind]].remove(old)
            state[GROUPS[kind]].append(proposed)
            indices[kind][k] = proposed
            planned.append({'index': i, 'kind': kind, 'operation': op, 'row': proposed, 'delta': {**identity, **supplied}})
        # Validate final proposed state, so cross-record checks are independent of request order.
        for item in planned:
            row, kind = item['row'], item['kind']
            if kind == 'context':
                require(nonblank(row.get('ContextCode')) and row['ContextCode'] not in RESERVED and
                        row['ContextCode'] == row['ContextCode'].strip() and
                        len(row['ContextCode']) <= min(80, int(reg['context_storage']['length'])), 'Invalid context code/storage length')
                require(nonblank(row.get('Name')) and len(row['Name']) <= 80, 'Context Name is required, maximum 80')
                identifier = row.get('ContextIdentifier')
                require((item['operation'] == 'update' and not identifier) or
                        bool(re.fullmatch(r'[A-Za-z][A-Za-z0-9]{0,29}', identifier or '')), 'Invalid context identifier')
                require(row.get('EnabledFlag') in {'Y', 'N'}, 'Context EnabledFlag must be Y/N')
                for name, maximum in [('Description', 240), ('InstructionHelpText', 400)]:
                    require(name not in row or len(row[name] or '') <= maximum, name + ' too long')
                for peer in state['contexts']:
                    if peer is row:
                        continue
                    require(peer.get('Name') != row['Name'], 'Context Name collision')
                    require(str(peer.get('ContextIdentifier') or peer.get('ContextCode')).casefold() != str(identifier or row['ContextCode']).casefold(), 'Context identifier collision')
            elif kind == 'label':
                require(nonblank(row.get('SegmentLabelCode')) and len(row['SegmentLabelCode']) <= 30, 'Invalid label code')
                require(nonblank(row.get('Name')) and len(row['Name']) <= 60, 'Label Name is required, maximum 60')
                require(nonblank(row.get('BIObjectName')) and len(row['BIObjectName']) <= 128, 'Label BIObjectName is required, maximum 128')
                require(len(row.get('Description') or '') <= 240, 'Label Description too long')
                for peer in state['labels']:
                    if peer is not row:
                        require(peer.get('Name') != row['Name'] and peer.get('BIObjectName') != row['BIObjectName'], 'Label Name/BIObjectName collision')
            else:
                context = row.get('ContextCode')
                if kind == 'context_segment':
                    require(context not in RESERVED and context in indices['context'], 'Missing exact ordinary context')
                    require(indices['context'][context].get('ProtectedFlag') != 'Y', 'Protected context')
                    require(indices['context'][context].get('MultirowFlag') in {None, '', 'N'},
                            'Multirow context is outside the supported profile')
                    require(row.get('MultirowUniqueKeyFlag') in {None, '', 'N'},
                            'Multirow unique-key setting is outside the supported profile')
                require(nonblank(row.get('SegmentCode')) and len(row['SegmentCode']) <= 30 and row['SegmentCode'] != 'Context Segment', 'Invalid segment code')
                identifier = row.get('SegmentIdentifier')
                require((item['operation'] == 'update' and not identifier) or
                        bool(re.fullmatch(r'[A-Za-z][A-Za-z0-9]{0,29}', identifier or '')), 'Invalid segment identifier')
                for name, maximum in TEXT.items():
                    require(name not in row or len(row[name] or '') <= maximum, name + ' too long')
                for name in ['Name', 'Prompt', 'ShortPrompt']:
                    require(nonblank(row.get(name)), name + ' is required')
                if item['operation'] == 'update' and (set(item['delta']) - {'ContextCode', 'SegmentCode'}) <= set(TEXT):
                    require(row.get('ColumnName') in columns and row.get('ValueSetCode') in value_sets,
                            'Missing existing column/value-set reference for text-only update')
                    segment_collisions(state, row, kind)
                    item['validation_scope'] = 'changed_text_only; advanced existing settings preserved'
                    continue
                require(integer(row.get('SequenceNumber'), 999) and integer(row.get('DisplayWidth'), 999), 'Invalid sequence/width')
                for name in ['EnabledFlag', 'RequiredFlag', 'ReadOnlyFlag', 'BIEnabledFlag']:
                    require(row.get(name) in {'Y', 'N'}, name + ' must be Y/N')
                require(row['BIEnabledFlag'] == 'N', 'BI/reporting exposure remains separately held')
                column = columns.get(row.get('ColumnName'))
                require(column is not None and column.get('usage') == 'SEGMENT' and column.get('data_type') == 'VARCHAR2' and
                        integer(column.get('length'), 32767), 'Unregistered/incompatible character storage')
                vs = value_sets.get(row.get('ValueSetCode'))
                require(vs is not None, 'Missing exact value-set definition')
                require(vs.get('ValidationType') in {'FORMAT', 'INDEPENDENT'} and vs.get('ValueDataType') == 'VARCHAR2' and
                        vs.get('ValueSubtype') == 'TEXT', 'Unsupported validation or value-set type')
                require(integer(vs.get('MaximumLength'), int(column['length'])), 'Value set exceeds registered storage')
                require('MinimumValue' in vs and 'MaximumValue' in vs, 'Missing value-set bound metadata')
                require(vs.get('IndependentValueSetCode') in {None, ''}, 'Dependent value sets require separate qualification')
                require(vs.get('MinimumValue') in {None, ''} and vs.get('MaximumValue') in {None, ''}, 'Bounded value sets require separate qualification')
                require(vs.get('SecurityEnabledFlag') == 'N', 'Secured value-set behavior is outside this profile')
                for flag in ['UppercaseOnlyFlag', 'ZeroFillFlag']:
                    require(vs.get(flag) in {'Y', 'N'}, 'Missing value-set ' + flag)
                display = row.get('DisplayType')
                require(display in {'TEXT_BOX', 'TEXT_AREA', 'DROP_DOWN_LIST'}, 'Unsupported display type')
                require(display != 'TEXT_AREA' or integer(row.get('DisplayHeight'), 99), 'TEXT_AREA requires valid height')
                require(display != 'DROP_DOWN_LIST' or vs['ValidationType'] == 'INDEPENDENT', 'List requires independent value set')
                if vs['ValidationType'] == 'INDEPENDENT':
                    require(isinstance(vs.get('values'), list) and vs.get('values_has_more') is False, 'Independent values acquisition is incomplete')
                    value_codes = []
                    for value in vs['values']:
                        require(isinstance(value, dict) and nonblank(value.get('Value')) and
                                len(value['Value']) <= int(vs['MaximumLength']), 'Missing/incompatible independent Value')
                        require(value.get('EnabledFlag') in {'Y', 'N'}, 'Missing/invalid independent EnabledFlag')
                        # Check every returned row, including nondefault and inactive values.
                        active_value(value, date.min)
                        value_codes.append(value['Value'])
                    require(len(value_codes) == len(set(value_codes)), 'Independent values are ambiguous')
                default_type = row.get('DefaultType')
                default = row.get('DefaultValue')
                if nonblank(default_type or ''):
                    require(default_type == 'CONSTANT' and nonblank(default), 'Only explicit nonblank character CONSTANT defaults are supported')
                    require(len(default) <= int(vs['MaximumLength']), 'Default exceeds value-set maximum')
                    require(vs['UppercaseOnlyFlag'] != 'Y' or default == default.upper(), 'Default violates uppercase rule')
                    require(vs['ZeroFillFlag'] != 'Y' or (default.isascii() and default.isdigit() and len(default) == int(vs['MaximumLength'])), 'Default violates zero-fill rule')
                    if vs['ValidationType'] == 'INDEPENDENT':
                        as_of = date.fromisoformat(request['as_of'])
                        matches = [v for v in vs['values'] if v.get('Value') == default]
                        require(len(matches) == 1 and active_value(matches[0], as_of), 'Independent default is missing, ambiguous, disabled or inactive')
                else:
                    require(not nonblank(default or ''), 'DefaultValue requires CONSTANT DefaultType')
                require(not (row['RequiredFlag'] == 'Y' and row['ReadOnlyFlag'] == 'Y') or default_type == 'CONSTANT', 'Required read-only field needs a verified constant')
                segment_collisions(state, row, kind)
    except (DesignError, KeyError, TypeError, ValueError, AttributeError) as error:
        issues.append({'failure_class': 'input_validation', 'message': str(error)})
    return {'status': 'valid_for_local_preparation' if not issues else 'blocked',
            'issues': issues, 'changes': planned if not issues else [],
            'configuration_submitted': False, 'execution_approved': False,
            'available_columns_verified': False, 'registration_complete': False,
            'deployment_scope_verified': False,
            'limitations': ['Supplied observations must be bound to actual owning-workflow evidence.',
                            'Exported state does not include all protected/hidden/undeployed assignments.',
                            'Local validation does not establish native import or runtime acceptance.']}


ROOT_CSV = 'FND_APP_DESCRIPTIVE_FLEXFIELD.csv'
CONTEXT_CSV = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv'
GLOBAL_SEGMENT_CSV = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv'
CONTEXT_SEGMENT_CSV = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv'
ROOT_PREFIX = 'FND_APP_DESCRIPTIVE_FLEXFIELD.'
CONTEXT_REF = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode'
NATIVE_KEYS = {
    CONTEXT_CSV: ['ContextCode'],
    GLOBAL_SEGMENT_CSV: ['ContextCode', 'SegmentCode'],
    CONTEXT_SEGMENT_CSV: [CONTEXT_REF, 'SegmentCode'],
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv': ['SegmentLabelCode'],
}
SEGMENT_FLAGS = ('EnabledFlag', 'RequiredFlag', 'ReadOnlyFlag', 'BIEnabledFlag')
NATIVE_FLAGS = {
    CONTEXT_CSV: ('EnabledFlag',),
    GLOBAL_SEGMENT_CSV: SEGMENT_FLAGS,
    CONTEXT_SEGMENT_CSV: SEGMENT_FLAGS,
}


def validate_native_tables(tables, template_tables=None, baseline_tables=None):
    """Check captured candidate tables against bound template and baseline.

    In Task Hook evaluation validate the Core-prepared immutable ZIP before
    preview; bind the results to its digest and never reevaluate after approval.
    Each mapping contains member names and [header, row, ...]. The owner binds
    provenance; this local check does not authenticate caller-supplied tables.
    """
    issues = []
    try:
        require(isinstance(template_tables, dict) and isinstance(baseline_tables, dict),
                'Bound native template and verified baseline tables are required')
        require(set(tables) == set(template_tables), 'Missing or unexpected native member')
        parent = tables.get(ROOT_CSV)
        require(parent is not None and len(parent) == 2, 'Require one existing parent linkage row')
        require(set(parent[0]) == {'ApplicationId', 'DescriptiveFlexfieldCode', 'Name', 'Delimiter'},
                'Parent linkage requires keys and verified Name and Delimiter only')
        audit = {'CreationDate', 'CreatedBy', 'LastUpdateDate', 'LastUpdatedBy', 'LastUpdateLogin'}
        for name, rows in tables.items():
            require(rows and rows[0] and all(nonblank(h) for h in rows[0]) and
                    len(set(rows[0])) == len(rows[0]), name + ': invalid or duplicate headers')
            require(all(len(row) == len(rows[0]) for row in rows[1:]), name + ': row width mismatch')
            template = template_tables[name]
            require(len(template) == 1 and template[0] and
                    len(set(template[0])) == len(template[0]), name + ': invalid blank template')
            expected = [h for h in template[0] if h in rows[0]]
            require(rows[0] == expected,
                    'COLUMN_ORDER_MISMATCH: ' + name + ': expected ' + repr(expected) +
                    '; observed ' + repr(rows[0]))
            if len(rows) == 1:
                require(rows[0] == template[0], name + ': unused member must retain template headers')
                continue
            require(name == ROOT_CSV or name in NATIVE_KEYS, name + ': unsupported populated member')
            require(not audit.intersection(rows[0]), name + ': omit audit columns from populated members')
            for i, header in enumerate(rows[0]):
                if header not in NATIVE_FLAGS.get(name, ()):
                    require(any(nonblank(row[i]) for row in rows[1:]), name + ': omit unused blank column ' + header)
        def identity(row, prefix=''):
            app = row.get(prefix + 'ApplicationId', '')
            code = row.get(prefix + 'DescriptiveFlexfieldCode', '')
            require(isinstance(app, str) and re.fullmatch(r'[0-9]+', app) and nonblank(code),
                    'Missing or invalid parent identity')
            return str(int(app)), code

        row = dict(zip(parent[0], parent[1]))
        owner = identity(row)
        require(owner[0] == '10037' and owner[1] in CODES,
                'Parent linkage is outside the supported Project Foundation identity')
        require(nonblank(row['Name']) and len(row['Name']) <= 60 and
                row['Delimiter'] in {'-', '.', '|', ':', '+', '*', '^', '~', '!', '='},
                'Invalid required parent Name or Delimiter')
        baseline = baseline_tables[ROOT_CSV]
        matches = [dict(zip(baseline[0], cells)) for cells in baseline[1:]
                   if identity(dict(zip(baseline[0], cells))) == owner]
        require(len(matches) == 1 and all(row[k] == matches[0].get(k) for k in ('Name', 'Delimiter')),
                'Parent Name and Delimiter must match one verified baseline parent')
        contexts = set()
        for name, keys in NATIVE_KEYS.items():
            rows = tables.get(name, [])
            if len(rows) <= 1:
                continue
            parent_keys = ['DescriptiveFlexfieldCode', 'ApplicationId']
            # Compare mapped key order, rather than imposing the retained example order.
            root_order = [k for k in parent[0] if k in parent_keys]
            child_order = [h[len(ROOT_PREFIX):] for h in rows[0]
                           if h in {ROOT_PREFIX + k for k in parent_keys}]
            template_order = [h[len(ROOT_PREFIX):] for h in template_tables[name][0]
                              if h in {ROOT_PREFIX + k for k in parent_keys}]
            require(child_order == root_order == template_order and len(child_order) == 2,
                    'COLUMN_ORDER_MISMATCH: ' + ROOT_CSV + ' -> ' + name +
                    ': expected mapped keys ' + repr(root_order) + '; observed ' + repr(child_order))
            require(all(k in rows[0] for k in keys), name + ': missing native child keys')
            flags = NATIVE_FLAGS.get(name, ())
            existing_keys = set()
            if flags:
                baseline_header, *baseline_rows = baseline_tables[name]
                for cells in baseline_rows:
                    existing = dict(zip(baseline_header, cells))
                    if identity(existing, ROOT_PREFIX) == owner:
                        existing_keys.add(tuple(existing[k] for k in keys))
            seen = set()
            for number, cells in enumerate(rows[1:], 2):
                child = dict(zip(rows[0], cells))
                location = name + ' row ' + str(number)
                require(identity(child, ROOT_PREFIX) == owner, location + ': mismatched parent ancestor')
                key = tuple(child[k] for k in keys)
                require(all(nonblank(k) for k in key) and key not in seen,
                        location + ': missing or duplicate native child key')
                seen.add(key)
                for flag in flags:
                    if key not in existing_keys or flag in child:
                        require(child.get(flag) in {'Y', 'N'},
                                location + ' ' + repr(key[-1]) + ': requires ' + flag + ' Y or N')
                if name == CONTEXT_CSV:
                    require(key[0] not in RESERVED, location + ': reserved ordinary context')
                    contexts.add(key[0])
                elif name == GLOBAL_SEGMENT_CSV:
                    require(child['ContextCode'] == GLOBAL, location + ': invalid global branch')
        segments = tables.get(CONTEXT_SEGMENT_CSV, [])
        if len(segments) > 1:
            require(CONTEXT_CSV in tables and len(tables[CONTEXT_CSV]) > 1,
                    'Ordinary segment requires a context ancestor data row in this package')
            context_header = tables[CONTEXT_CSV][0]
            mapped = {ROOT_PREFIX + 'DescriptiveFlexfieldCode': ROOT_PREFIX + 'DescriptiveFlexfieldCode',
                      ROOT_PREFIX + 'ApplicationId': ROOT_PREFIX + 'ApplicationId', 'ContextCode': CONTEXT_REF}
            expected = [mapped[h] for h in context_header if h in mapped]
            observed = [h for h in segments[0] if h in mapped.values()]
            require(observed == expected and len(observed) == 3,
                    'COLUMN_ORDER_MISMATCH: ' + CONTEXT_CSV + ' -> ordinary segments: expected ' +
                    repr(expected) + '; observed ' + repr(observed))
            for number, cells in enumerate(segments[1:], 2):
                require(dict(zip(segments[0], cells))[CONTEXT_REF] in contexts,
                        'Ordinary segment row ' + str(number) + ': missing matching context ancestor data row')
    except (DesignError, TypeError, ValueError, AttributeError, KeyError) as error:
        issues.append({'failure_class': 'input_validation', 'message': str(error)})
    return {'status': 'blocked' if issues else 'valid_for_package_checks', 'issues': issues,
            'check_scope': 'Finished CSV ancestry, parent values, template/key order and per-row native flags',
            'member_row_counts': {k: max(0, len(v) - 1) for k, v in tables.items()} if not issues else {},
            'configuration_submitted': False, 'submission_ready': False}


def native_reader():
    # Reuse this task's existing offline native parser; no framework internals or transport.
    spec = importlib.util.spec_from_file_location('pjf_native', Path(__file__).with_name('inspect_native.py'))
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader


def read_project_inputs(reader, sources, *, project_id, limit):
    """Authorize every input against explicit workflow context before reading."""
    require(isinstance(project_id, str) and
            re.fullmatch(r'[a-z0-9]+(?:[-_][a-z0-9]+)*', project_id),
            'Explicit --project-id from the active workflow is required')
    root = reader.repository_root()
    project = root / 'project' / project_id
    paths = [Path(p).absolute() for p in sources]
    try:
        for source in paths:
            rel = source.relative_to(project)
            require(len(rel.parts) > 1 and rel.parts[0] in {'exports', 'artifacts'}
                    and '..' not in source.parts, 'Input must be a project export or artifact')
        state = json.loads(reader.read_private_file(
            project / 'state/project-state.json', 1024 * 1024))
        require(isinstance(state, dict) and state.get('project_id') == project_id and state.get('status') in
                {'initialized', 'in_progress', 'blocked', 'ready_for_review'},
                'Project state identity/status mismatch')
    except (ValueError, IndexError) as error:
        raise ValueError('Inputs must belong to one initialized project selected by --project-id') from error
    return [reader.read_private_file(p, limit) for p in paths]


def read_design_request(path, *, project_id):
    data, = read_project_inputs(native_reader(), [path], project_id=project_id,
                                limit=16 * 1024 * 1024)
    return json.loads(data.decode('utf-8'))


def check_native_zip(path, *, template_path, baseline_path, environment,
                     expected_sha256, expected_template_sha256, expected_baseline_sha256,
                     project_id):
    reader = native_reader()
    data, template, baseline = read_project_inputs(
        reader, [path, template_path, baseline_path], project_id=project_id,
        limit=reader.MAX_EXPANDED_BYTES)
    require(hashlib.sha256(data).hexdigest() == expected_sha256, 'Immutable candidate hash mismatch')
    inventory, values, release = reader.read_export(data, environment)
    require(len(values['parent']) == 1, 'Require one existing parent linkage row')
    code = values['parent'][0]['DescriptiveFlexfieldCode']
    reader.inspect_bytes(baseline, environment=environment, flexfield_code=code,
                         expected_sha256=expected_baseline_sha256, template_data=template,
                         expected_template_sha256=expected_template_sha256)
    template_inventory, template_values, template_release = reader.read_export(template, environment)
    baseline_inventory, baseline_values, _ = reader.read_export(baseline, environment)
    require(release == template_release, 'Candidate/template release mismatch')

    def metadata(raw):
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            return next(archive.read(n) for n in archive.namelist()
                        if Path(n).name == 'ASM_SETUP_CSV_METADATA.xml')

    require(metadata(data) == metadata(template), 'Candidate must preserve exact template ASM metadata')

    def tables(headers, rows):
        return {entry['member']: [entry['headers']] + [[row.get(h, '') for h in entry['headers']]
                for row in rows[role]] for role, entry in headers.items()}

    result = validate_native_tables(tables(inventory, values), tables(template_inventory, template_values),
                                    tables(baseline_inventory, baseline_values))
    result.update(candidate_sha256=expected_sha256, template_sha256=expected_template_sha256,
                  baseline_sha256=expected_baseline_sha256)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--input', type=Path, help='Logical design and evidence JSON')
    source.add_argument('--native-zip', type=Path, help='Focused final CSV check; not full import validation')
    parser.add_argument('--template-zip', type=Path)
    parser.add_argument('--baseline-zip', type=Path)
    parser.add_argument('--project-id', help='Explicit active project identity from the owning workflow; required for both modes')
    parser.add_argument('--environment')
    parser.add_argument('--expected-sha256')
    parser.add_argument('--expected-template-sha256')
    parser.add_argument('--expected-baseline-sha256')
    args = parser.parse_args()
    try:
        if args.native_zip:
            require(all((args.template_zip, args.baseline_zip, args.environment, args.expected_sha256,
                         args.expected_template_sha256, args.expected_baseline_sha256)),
                    'Native check requires bound template/baseline ZIPs, environment and all three SHA256 hashes')
        result = (check_native_zip(args.native_zip, template_path=args.template_zip,
                                  baseline_path=args.baseline_zip, environment=args.environment,
                                  expected_sha256=args.expected_sha256,
                                  expected_template_sha256=args.expected_template_sha256,
                                  expected_baseline_sha256=args.expected_baseline_sha256,
                                  project_id=args.project_id) if args.native_zip else
                  validate_design(read_design_request(args.input, project_id=args.project_id)))
    except (OSError, ValueError, csv.Error, zipfile.BadZipFile, RuntimeError) as error:
        result = {'status': 'blocked', 'issues': [{'failure_class': 'input_validation', 'message': str(error)}],
                  'configuration_submitted': False}
    print(json.dumps(result, indent=2))
    return 1 if result['status'] == 'blocked' else 0


if __name__ == '__main__':
    raise SystemExit(main())
