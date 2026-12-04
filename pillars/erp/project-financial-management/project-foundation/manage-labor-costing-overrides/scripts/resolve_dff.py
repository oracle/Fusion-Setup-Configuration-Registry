"""Prepare labor override DFF cells from verified Foundation metadata, offline.

Adapted from Manage Expenditure Categories' Foundation export reader. There is
no network, import, deployment, configuration creation or artifact persistence.
The owning workflow supplies observations; this reader checks their consistency,
not external truth. Prepared output never certifies a native execution branch.

CLI: --archive ZIP --receipt JSON --request JSON --dry-run. Receipt keys are
environment, target, task_code, process_id, process_completed, captured_at,
sha256 and source_ref. Request keys are environment, target, not_before,
native_headers, fields=[{field,value}], optional context/application_id and
value_sets. Each value-set evidence item has the same target/time/source binding,
definition={ValueSetCode,ValueDataType,ValidationType,MaximumLength},
applicable_rules_checked and validated_values. INDEPENDENT also needs complete
enabled/effective allowed_values and membership_complete. These are normalized
read-service observations, not Fusion payloads. Context may be an exact code,
name or identifier. Only create preparation is supported; DFF updates stay held.
Prepared context_evidence preserves the raw MultirowFlag separately from its
storage interpretation and source basis; no native flag default is written.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

TASK = 'PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS'
FLEX = 'PJF_COMP_DETAILS_DESC_FLEX'
PARENT = 'FND_APP_DESCRIPTIVE_FLEXFIELD'
CONTEXT = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT'
GLOBAL = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT'
SEGMENT = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT'
SELECTOR = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT'
MEMBERS = {
    PARENT, CONTEXT, SELECTOR, GLOBAL, SEGMENT,
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE',
    'ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW',
}
DFF_HEADERS = ['AttributeCategory'] + ['Attribute' + str(i) for i in range(1, 16)]
LIMIT = 32 * 1024 * 1024
PREFIX = PARENT + '.'
CONTEXT_KEY = CONTEXT + '.ContextCode'
SEGMENT_COLUMNS = {'SegmentCode', 'SegmentIdentifier', 'Name', 'Prompt', 'ShortPrompt',
                   'ColumnName', 'EnabledFlag', 'RequiredFlag', 'ReadOnlyFlag',
                   'ValueSetCode'}
# Source checked through ADE CodeSearch and central read-only fallback on
# 2026-11-09, FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 label 261108.1200.S:
# prj/pjf/db/data/PjfAllSetup/DescriptiveFlexfieldSD.xml:1156-1161 registers
# 10037/PJF_COMP_DETAILS_DESC_FLEX as DFF, not EFF. Its exact runtime view
# LaborCostingOverrideDFFVO.xml:13-16 also declares FND_ACFF_Type=DFF.
# Oracle FND_DF_CONTEXTS_B documents MULTIROW_FLAG as nullable, "For EFF only":
# https://docs.oracle.com/en/cloud/saas/applications-common/25d/oedma/fnddfcontextsb-27519.html
# 25D table reference is a fallback: 26D/26C table URLs were inaccessible.
# Current 26D expenseDffContexts documentation independently allows/shows null
# DFF MultirowFlag. The same label's standard PJF_PROJECTS_DESC_FLEX context
# in crm/verticals/zcx/noship/package/ADF/CS_ADF/CS_ADF_APPLCORE/flex/PJF/
# PjfProjectDefinition/DescriptiveFlexfieldSD.xml:940 uses
# <MultirowFlag isNull="true">. A literal exported blank is therefore N/A for
# this verified standard DFF identity; it is not a configuration default to N.
STANDARD_DFF_NULL_FLAG_SOURCE = {
    'series': 'FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64',
    'label': '261108.1200.S',
    'registration': 'prj/pjf/db/data/PjfAllSetup/DescriptiveFlexfieldSD.xml:1156-1161',
    'schema': 'https://docs.oracle.com/en/cloud/saas/applications-common/25d/oedma/fnddfcontextsb-27519.html',
    'current_nullable_dff_example': 'https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-expensedffcontexts-get.html',
    'schema_release_limitation': '25D fallback; 26D/26C table page unavailable',
}


class DffError(ValueError):
    def __init__(self, code, message, handoff=None):
        super().__init__(message)
        self.code, self.handoff = code, handoff


def stop(code, message):
    raise DffError(code, message)


def instant(value):
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if result.tzinfo is None or result.utcoffset() is None:
            raise ValueError()
        return result
    except (ValueError, TypeError, AttributeError):
        stop('invalid_evidence', 'Evidence time must be an aware ISO datetime')


def app_id(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]+', value):
        stop('invalid_identity', 'ApplicationId must be unsigned integer text')
    return str(int(value))


def validation_clock(now=None):
    """Use a trusted preparation clock, never a field from evidence/request JSON."""
    clock = datetime.now(timezone.utc) if now is None else now
    if (not isinstance(clock, datetime) or clock.tzinfo is None
            or clock.utcoffset() is None):
        stop('invalid_evidence', 'Validation clock must be timezone-aware')
    return clock.astimezone(timezone.utc)


def bind(evidence, environment, target, not_before, *, now=None):
    if not isinstance(evidence, dict):
        stop('invalid_evidence', 'Require an evidence object')
    if not all(isinstance(v, str) and v for v in (environment, target)):
        stop('invalid_evidence', 'Require explicit environment and exact target')
    if evidence.get('environment') != environment or evidence.get('target') != target:
        stop('wrong_target', 'Evidence must match the selected environment and exact target')
    if not isinstance(evidence.get('source_ref'), str) or not evidence['source_ref']:
        stop('invalid_evidence', 'Evidence needs a safe source reference')
    clock = validation_clock(now)
    boundary = instant(not_before)
    captured = instant(evidence.get('captured_at'))
    if boundary > clock:
        stop('invalid_evidence', 'Workflow freshness boundary cannot be future-dated')
    if not boundary <= captured <= clock:
        stop('stale_evidence', 'Evidence predates the workflow boundary or is future-dated')


def inspect_metadata(archive, receipt, *, environment, target, not_before,
                     application_id=None, now=None):
    """Select the exact registered parent; absent export rows prove no absence."""
    bind(receipt, environment, target, not_before, now=now)
    if (receipt.get('task_code') != TASK or receipt.get('process_completed') is not True
            or not receipt.get('process_id')):
        stop('invalid_evidence', 'Require a completed Foundation DFF data-export receipt')
    archive = Path(archive)
    if archive.is_symlink() or not archive.is_file() or archive.stat().st_size > LIMIT:
        stop('unsafe_archive', 'Require an ordinary immutable export ZIP')
    content = archive.read_bytes()
    if hashlib.sha256(content).hexdigest() != receipt.get('sha256'):
        stop('hash_mismatch', 'Archive differs from its bound export receipt')
    tables = {}
    try:
        with ZipFile(io.BytesIO(content)) as z:
            entries = z.infolist()
            expected = {name + '.csv' for name in MEMBERS} | {'ASM_SETUP_CSV_METADATA.xml'}
            if len(entries) != len(expected) or {e.filename for e in entries} != expected:
                stop('invalid_package', 'Require thirteen native CSV members and native metadata exactly once')
            if sum(e.file_size for e in entries) > LIMIT:
                stop('unsafe_archive', 'Expanded export exceeds reader limit')
            for entry in entries:
                path = PurePosixPath(entry.filename)
                if (path.is_absolute() or '..' in path.parts or '\\' in entry.filename
                        or entry.flag_bits & 1 or stat.S_ISLNK(entry.external_attr >> 16)):
                    stop('unsafe_archive', 'Unsafe export archive member')
                data = z.read(entry)
                if entry.filename.endswith('.xml'):
                    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
                        stop('unsafe_archive', 'XML DTD and entity declarations are unsupported')
                    root = ET.fromstring(data)
                    names = [e.text for e in root.iter() if e.tag.rsplit('}', 1)[-1] == 'ObjectShortName']
                    if names.count(TASK) != 1:
                        stop('wrong_task', 'Native metadata must identify the Foundation DFF task exactly once')
                    continue
                name = entry.filename[:-4]
                reader = csv.reader(io.StringIO(data.decode('utf-8-sig')), strict=True)
                headers = next(reader, [])
                if not headers or any(not h for h in headers) or len(headers) != len(set(headers)):
                    stop('invalid_package', 'CSV headers must be nonblank and unique')
                required = ({'ApplicationId', 'DescriptiveFlexfieldCode'} if name == PARENT
                            else {PREFIX + 'ApplicationId', PREFIX + 'DescriptiveFlexfieldCode'})
                if name in (GLOBAL, SEGMENT):
                    required |= SEGMENT_COLUMNS
                if name == SEGMENT:
                    required.add(CONTEXT_KEY)
                if name == CONTEXT:
                    required |= {'ContextCode', 'ContextIdentifier', 'Name', 'EnabledFlag', 'MultirowFlag'}
                if name == SELECTOR:
                    required |= {'ColumnName', 'RequiredFlag', 'ReadOnlyFlag', 'ValueSetCode'}
                if name == 'ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR':
                    required |= {CONTEXT_KEY, 'ValidatorCode', 'ValidatorExpression'}
                if name == 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE':
                    required |= {CONTEXT_KEY, 'ViewPrivilegeName', 'EditPrivilegeName'}
                if not required.issubset(headers):
                    stop('invalid_package', 'Missing native identity or DFF resolution columns in ' + name)
                rows = []
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(headers):
                        stop('invalid_package', 'CSV row width differs from its native header')
                    rows.append(dict(zip(headers, row)))
                tables[name] = rows
    except (BadZipFile, UnicodeError, ET.ParseError, csv.Error, RuntimeError, NotImplementedError) as exc:
        stop('invalid_package', 'Unreadable export: ' + type(exc).__name__)
    parents = [r for r in tables[PARENT] if r['DescriptiveFlexfieldCode'] == FLEX]
    if application_id is not None:
        parents = [r for r in parents if app_id(r['ApplicationId']) == app_id(application_id)]
    if len(parents) != 1:
        stop('parent_not_exported' if not parents else 'ambiguous_parent',
             'Require one exact parent; export absence does not establish missing registration')
    identity = app_id(parents[0]['ApplicationId'])
    branches = {name: [r for r in rows if r[PREFIX + 'DescriptiveFlexfieldCode'] == FLEX
                      and app_id(r[PREFIX + 'ApplicationId']) == identity]
                for name, rows in tables.items() if name != PARENT}
    return {'application_id': identity, 'flexfield_code': FLEX, 'parent': parents[0],
            'branches': branches, 'receipt': dict(receipt)}


def validate_value(value, code, evidence, *, environment, target, not_before, now=None):
    if evidence is None:
        stop('constraints_unknown', 'Resolve the referenced value-set definition; never infer rules from its name')
    bind(evidence, environment, target, not_before, now=now)
    definition = evidence.get('definition')
    if (not isinstance(definition, dict) or definition.get('ValueSetCode') != code
            or definition.get('ValueDataType') != 'VARCHAR2'):
        stop('incompatible_value_set', 'Require the exact character value-set definition')
    maximum = definition.get('MaximumLength')
    if type(maximum) is not int or maximum < 1:
        stop('constraints_unknown', 'A verified positive MaximumLength is required')
    if len(value) > maximum:
        stop('invalid_value', 'Requested value exceeds verified maximum length; do not truncate')
    validation = definition.get('ValidationType')
    if validation == 'INDEPENDENT':
        allowed = evidence.get('allowed_values')
        if (evidence.get('membership_complete') is not True or not isinstance(allowed, list)
                or any(not isinstance(v, str) for v in allowed)):
            stop('membership_unknown', 'Require complete enabled/effective allowed-value evidence')
        if value not in allowed:
            stop('invalid_value', 'Requested value is not an enabled/effective allowed value')
    elif validation != 'FORMAT':
        stop('constraints_unknown', 'This validation type needs a declared context-aware validator')
    validated = evidence.get('validated_values')
    if (evidence.get('applicable_rules_checked') is not True or not isinstance(validated, list)
            or any(not isinstance(v, str) for v in validated) or value not in validated):
        stop('constraints_unknown', 'Applicable-rule evidence must cover this exact requested value')


def native_column(row):
    column = row.get('ColumnName', '')
    if not re.fullmatch(r'ATTRIBUTE(?:[1-9]|1[0-5])', column):
        stop('unsupported_column', 'Storage is not represented by the labor override native template')
    return 'Attribute' + column[len('ATTRIBUTE'):]


def context_storage_evidence(metadata, row):
    """Interpret only the verified standard-DFF null; never rewrite metadata."""
    raw = row.get('MultirowFlag')
    if raw == 'N':
        interpretation = 'explicit_non_multirow'
        basis = None
    elif (raw == '' and metadata.get('application_id') == '10037'
          and metadata.get('flexfield_code') == FLEX):
        interpretation = 'not_applicable_standard_dff'
        basis = dict(STANDARD_DFF_NULL_FLAG_SOURCE)
    else:
        stop('unsupported_context', 'Multirow or unknown context storage is unsupported')
    return {'context_code': row['ContextCode'], 'multirow_flag_raw': raw,
            'storage_mode': 'single_row', 'interpretation': interpretation,
            'default_applied': False, 'configuration_rewritten': False,
            'source_ref': metadata['receipt']['source_ref'], 'interpretation_basis': basis}


def prepare_values(metadata, request, *, now=None):
    """Return proposed cells atomically. Keep all execution and update holds."""
    if not isinstance(request, dict) or not isinstance(request.get('fields', []), list):
        stop('invalid_input', 'Require a request object with a list of business fields')
    fields = request.get('fields', [])
    if not fields and 'context' not in request:
        return {'status': 'not_applicable', 'cells': {}, 'mappings': [],
                'configuration_submitted': False, 'execution_authorized': False}
    clock = validation_clock(now)
    environment, target, not_before = (request[k] for k in ('environment', 'target', 'not_before'))
    bind(metadata['receipt'], environment, target, not_before, now=clock)
    if metadata.get('flexfield_code') != FLEX:
        stop('wrong_flexfield', 'Require the exact labor costing override DFF parent')
    operation = request.get('operation', 'create')
    if operation == 'update':
        stop('unsupported_update', 'DFF updates remain held until separately certified; preserve the entire existing native row')
    if operation != 'create':
        stop('unsupported_operation', 'Only create value preparation is supported')
    value_sets = request.get('value_sets', {})
    if not isinstance(value_sets, dict):
        stop('invalid_input', 'Value-set evidence must be keyed by exact ValueSetCode')
    headers = request.get('native_headers')
    if (not isinstance(headers, list) or any(not isinstance(h, str) or not h for h in headers)
            or len(headers) != len(set(headers)) or not set(DFF_HEADERS).issubset(headers)):
        stop('invalid_template', 'Require unique verified labor override headers including AttributeCategory and Attribute1..15')
    branches = metadata['branches']
    context_codes = {r.get('ContextCode') for r in branches[CONTEXT]}
    for name in (SEGMENT, 'ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR',
                 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE'):
        if any(not r.get(CONTEXT_KEY) or r[CONTEXT_KEY] not in context_codes for r in branches[name]):
            stop('incomplete_metadata', 'Context child lacks an exported exact context parent')
    context = request.get('context')
    context_evidence = None
    if 'context' in request and (not isinstance(context, str) or not context):
        stop('unsupported_clear', 'Explicit context clearing is unsupported')
    if context:
        selected = [r for r in branches[CONTEXT]
                    if context in [r.get(k) for k in ('ContextCode', 'Name', 'ContextIdentifier')]]
        if len(selected) != 1 or selected[0].get('EnabledFlag') != 'Y':
            stop('invalid_context', 'Require one enabled exact context code, name or identifier')
        context_evidence = context_storage_evidence(metadata, selected[0])
        context = selected[0]['ContextCode']
        if not context:
            stop('invalid_context', 'Context code is missing')
    # Context selector metadata is not an ordinary context-sensitive field.
    selectors = branches[SELECTOR]
    if len(selectors) > 1:
        stop('incomplete_metadata', 'Multiple context selectors are unsupported')
    for row in selectors:
        if (row.get('ColumnName') != 'ATTRIBUTE_CATEGORY' or row.get('RequiredFlag') not in ('Y', 'N')
                or row.get('ReadOnlyFlag') not in ('Y', 'N')):
            stop('incomplete_metadata', 'Require complete supported context selector metadata')
        if context and row['ReadOnlyFlag'] != 'N':
            stop('unwritable_field', 'Context selector is read-only')
        if not context and row['RequiredFlag'] == 'Y':
            stop('required_context_missing', 'Required context must be explicitly resolved')
        if context and row.get('ValueSetCode'):
            validate_value(context, row['ValueSetCode'], value_sets.get(row['ValueSetCode']),
                           environment=environment, target=target, not_before=not_before, now=clock)
    segments = [(r, 'global') for r in branches[GLOBAL]] + [(r, 'context') for r in branches[SEGMENT]]
    applicable = [(r, scope) for r, scope in segments
                  if scope == 'global' or (context and r.get(CONTEXT_KEY) == context)]
    columns = {}
    for row, scope in applicable:
        if any(row.get(k) not in ('Y', 'N') for k in ('EnabledFlag', 'RequiredFlag', 'ReadOnlyFlag')):
            stop('incomplete_metadata', 'Segment enabled, required and read-only flags must be explicit')
        if not row.get('SegmentCode'):
            stop('incomplete_metadata', 'Segment code is missing')
        if row['EnabledFlag'] == 'Y':
            native = native_column(row)
            if native in columns:
                stop('mapping_conflict', 'Applicable enabled segments share one native cell')
            columns[native] = row
    # These expressions/usage guards need their own declared evaluator. Export
    # presence alone cannot certify them, and value-set checks do not cover them.
    guarded = ['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR']
    if context:
        if any(r.get(CONTEXT_KEY) == context for r in branches['ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR']):
            stop('constraints_unknown', 'Configured context validators require an owning evaluator')
        for row in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE']:
            if row.get(CONTEXT_KEY) == context and (row.get('ViewPrivilegeName') or row.get('EditPrivilegeName')):
                stop('constraints_unknown', 'Configured context privilege guards require an owning evaluator')
    if any(branches[name] for name in guarded):
        stop('constraints_unknown', 'Configured global validators require an owning evaluator')
    cells = {'AttributeCategory': context} if context else {}
    mappings, written = [], set()
    for field in fields:
        if not isinstance(field, dict):
            stop('invalid_input', 'Require business field/value objects')
        label, value = field.get('field'), field.get('value')
        if not isinstance(label, str) or not label or not isinstance(value, str) or not value:
            stop('invalid_input', 'Require exact business field and literal nonempty text; clearing is unsupported')
        all_matches = [(r, scope) for r, scope in segments
                       if label in [r.get(k) for k in ('SegmentCode', 'Name', 'Prompt', 'ShortPrompt', 'SegmentIdentifier')]]
        matches = [(r, scope) for r, scope in all_matches
                   if scope == 'global' or (context and r.get(CONTEXT_KEY) == context)]
        if not matches:
            if all_matches:
                stop('context_required', 'Requested segment belongs to another or unspecified context')
            handoff = {'reason': 'field_not_exported', 'environment': environment,
                       'target': target, 'application_id': metadata['application_id'],
                       'flexfield_code': FLEX, 'field': label, 'value': value, 'context': context,
                       'configuration_owner_task': TASK, 'request_ref': request.get('request_ref'),
                       'source_ref': metadata['receipt']['source_ref'], 'configuration_created': False,
                       'next_action': 'Verify export coverage/exclusions; coordinator retains the whole request and routes any separately authorized Foundation configuration, then refreshes metadata.'}
            raise DffError('field_not_exported', 'Field not found in this export; preserve the whole request, do not infer nonexistence', handoff)
        if len(matches) != 1:
            stop('ambiguous_field', 'Exact field label resolves to multiple applicable segments')
        row, scope = matches[0]
        if row.get('EnabledFlag') != 'Y' or row.get('ReadOnlyFlag') != 'N':
            stop('unwritable_field', 'Requested segment must be enabled and writable')
        native = native_column(row)
        if native in written:
            stop('duplicate_attribute', 'Multiple requested fields target the same native cell')
        if field.get('native_column') is not None and field['native_column'] not in (native, row['ColumnName']):
            stop('mapping_conflict', 'Supplied mapping disagrees with registered metadata')
        code = row.get('ValueSetCode')
        if not code:
            stop('constraints_unknown', 'Segment lacks a resolved value-set reference')
        validate_value(value, code, value_sets.get(code), environment=environment, target=target,
                       not_before=not_before, now=clock)
        written.add(native)
        cells[native] = value
        mappings.append({'field': label, 'segment_code': row['SegmentCode'], 'name': row.get('Name'),
                         'prompt': row.get('Prompt'), 'short_prompt': row.get('ShortPrompt'), 'scope': scope,
                         'context': context if scope == 'context' else None,
                         'enabled': True, 'writable': True, 'required': row['RequiredFlag'] == 'Y',
                         'storage_column': row['ColumnName'], 'native_header': native, 'value': value,
                         'value_set_code': code, 'source_ref': metadata['receipt']['source_ref']})
    for native, row in columns.items():
        if row['RequiredFlag'] == 'Y' and not cells.get(native):
            stop('required_field_missing', 'Applicable required field needs an explicitly resolved value; do not invent defaults')
    return {'status': 'prepared', 'cells': cells, 'mappings': mappings,
            'application_id': metadata['application_id'], 'flexfield_code': FLEX,
            'context_evidence': context_evidence,
            'configuration_submitted': False, 'saved_state_verified': False,
            'execution_authorized': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True)
    parser.add_argument('--receipt', required=True)
    parser.add_argument('--request', required=True)
    parser.add_argument('--dry-run', action='store_true', required=True,
                        help='Required: offline preparation only')
    args = parser.parse_args()
    try:
        request = json.loads(Path(args.request).read_text())
        if isinstance(request, dict) and request.get('fields', []) == [] and 'context' not in request:
            result = prepare_values(None, request)
        else:
            clock = validation_clock()
            metadata = inspect_metadata(args.archive, json.loads(Path(args.receipt).read_text()),
                                        environment=request['environment'], target=request['target'],
                                        not_before=request['not_before'], application_id=request.get('application_id'),
                                        now=clock)
            result = prepare_values(metadata, request, now=clock)
    except (DffError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'blocked', 'code': getattr(exc, 'code', 'invalid_input'),
                          'message': str(exc), 'handoff': getattr(exc, 'handoff', None),
                          'configuration_submitted': False, 'execution_authorized': False}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
