"""Read verified Foundation DFF exports and prepare category values offline.

No network, imports, deployment, persistence or configuration creation. Evidence
bindings are supplied by the owning workflow; this reader checks their local
consistency, not the truth of an external observation or approval.
"""
import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

TASK = 'PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS'
FLEX = 'PJF_EXP_CATEGORIES_DESC_FLEX'
PARENT = 'FND_APP_DESCRIPTIVE_FLEXFIELD'
CONTEXT = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT'
MEMBERS = {
    PARENT, CONTEXT, 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE',
    'ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW',
}

# Preserve the complete rule-bearing projection from the declared value-set
# owner. An absent key is unknown; an explicitly null optional bound is unset.
CONSTRAINT_FIELDS = (
    'ValueSubtype', 'UppercaseOnlyFlag', 'ZeroFillFlag', 'SecurityEnabledFlag',
    'Precision', 'Scale', 'MinimumValue', 'MaximumValue',
    'MinimumValueNumber', 'MaximumValueNumber', 'MinimumValueDate',
    'MaximumValueDate', 'MinimumValueTimestamp', 'MaximumValueTimestamp',
)
CHAR_BOUND_SOURCE = 'https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/validation-type-options-for-value-sets.html'
SECURITY_SCOPE_SOURCE = 'https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/overview-of-value-sets.html'


class DffError(ValueError):
    def __init__(self, code, message, handoff=None):
        super().__init__(message)
        self.code = code
        self.handoff = handoff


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
    if not re.fullmatch(r'[0-9]+', str(value)):
        stop('invalid_identity', 'ApplicationId must be an unsigned integer')
    return str(int(value))


def bind(evidence, environment, target, not_before):
    if evidence.get('environment') != environment or evidence.get('target') != target:
        stop('wrong_target', 'Evidence must match the exact selected environment and target')
    if not evidence.get('source_ref'):
        stop('invalid_evidence', 'Evidence needs a safe source reference')
    if instant(evidence.get('captured_at')) < instant(not_before):
        stop('stale_evidence', 'Refresh evidence through its owning read-only workflow')


def inspect_metadata(archive, receipt, *, environment, target, not_before,
                     application_id=None):
    """Select one exact parent and its branches; absence never proves nonexistence."""
    bind(receipt, environment, target, not_before)
    if receipt.get('task_code') != TASK or receipt.get('process_completed') is not True or not receipt.get('process_id'):
        stop('invalid_evidence', 'Require a completed Foundation DFF data-export receipt')
    archive = Path(archive)
    if archive.is_symlink() or not archive.is_file() or archive.stat().st_size > 32 * 1024 * 1024:
        stop('unsafe_archive', 'Require an ordinary immutable export ZIP')
    if hashlib.sha256(archive.read_bytes()).hexdigest() != receipt.get('sha256'):
        stop('hash_mismatch', 'Archive differs from its bound export receipt')
    tables = {}
    try:
        with ZipFile(archive) as z:
            entries = z.infolist()
            expected = {name + '.csv' for name in MEMBERS} | {'ASM_SETUP_CSV_METADATA.xml'}
            if len(entries) != len(expected) or {e.filename for e in entries} != expected:
                stop('invalid_package', 'Require the exact thirteen-member CSV contract plus native metadata')
            if sum(e.file_size for e in entries) > 32 * 1024 * 1024:
                stop('unsafe_archive', 'Expanded export exceeds reader limit')
            for entry in entries:
                path = PurePosixPath(entry.filename)
                if path.is_absolute() or '..' in path.parts or '\\' in entry.filename or entry.flag_bits & 1 or stat.S_ISLNK(entry.external_attr >> 16):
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
                reader = csv.reader(io.StringIO(data.decode('utf-8-sig')))
                headers = next(reader, [])
                if not headers or any(not h for h in headers) or len(headers) != len(set(headers)):
                    stop('invalid_package', 'CSV headers must be nonblank and unique')
                rows = []
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(headers):
                        stop('invalid_package', 'CSV row width differs from its native header')
                    rows.append(dict(zip(headers, row)))
                required = {'ApplicationId', 'DescriptiveFlexfieldCode'} if entry.filename == PARENT + '.csv' else {PARENT + '.ApplicationId', PARENT + '.DescriptiveFlexfieldCode'}
                if not required.issubset(headers):
                    stop('invalid_package', 'Missing parent-qualified identity columns')
                tables[entry.filename[:-4]] = rows
    except (BadZipFile, UnicodeError, ET.ParseError, csv.Error, RuntimeError) as exc:
        stop('invalid_package', 'Unreadable export: ' + type(exc).__name__)
    parents = [r for r in tables[PARENT] if r['DescriptiveFlexfieldCode'] == FLEX]
    if application_id is not None:
        parents = [r for r in parents if app_id(r['ApplicationId']) == app_id(application_id)]
    if len(parents) != 1:
        stop('parent_not_exported' if not parents else 'ambiguous_parent',
             'Require one exact parent; export absence does not establish missing registration')
    identity = app_id(parents[0]['ApplicationId'])
    branches = {}
    for name, rows in tables.items():
        if name == PARENT:
            continue
        branches[name] = [r for r in rows if r[PARENT + '.DescriptiveFlexfieldCode'] == FLEX
                          and app_id(r[PARENT + '.ApplicationId']) == identity]
    return {'application_id': identity, 'flexfield_code': FLEX,
            'parent': parents[0], 'branches': branches, 'receipt': dict(receipt)}


def validate_value(value, code, evidence, *, environment, target, not_before):
    if evidence is None:
        stop('constraints_unknown', 'Resolve the referenced value-set definition; never infer rules from its name')
    bind(evidence, environment, target, not_before)
    definition = evidence.get('definition', {})
    if definition.get('ValueSetCode') != code or definition.get('ValueDataType') != 'VARCHAR2':
        stop('incompatible_value_set', 'Require the exact character value-set definition for this native column')
    maximum = definition.get('MaximumLength')
    if type(maximum) is not int or maximum < 1:
        stop('constraints_unknown', 'A verified positive MaximumLength is required')
    if len(value) > maximum:
        raise DffError('invalid_value', 'Requested value exceeds the verified maximum length; do not truncate',
                       {'constraint': 'MaximumLength', 'result': 'failed',
                        'scope': 'affected category request only'})
    checks = [{'constraint': 'MaximumLength', 'applicability': 'applicable',
               'result': 'passed', 'source_ref': evidence['source_ref'],
               'reason': 'Requested character count is within the verified limit'}]
    validation = definition.get('ValidationType')
    if validation == 'INDEPENDENT':
        if evidence.get('membership_complete') is not True:
            stop('membership_unknown', 'Require complete enabled/effective valid-value evidence')
        if value not in evidence.get('allowed_values', []):
            stop('invalid_value', 'Requested value is not an enabled/effective allowed value')
        checks.append({'constraint': 'membership', 'applicability': 'applicable',
                       'result': 'passed', 'source_ref': evidence['source_ref'],
                       'reason': 'Exact value is in complete enabled/effective membership evidence'})
    elif validation != 'FORMAT':
        stop('constraints_unknown', 'This validation type needs a declared context-aware validation contract')
    def unresolved(field, reason):
        raise DffError('constraints_unknown', reason, {
            'reason': 'constraint_applicability_unresolved', 'value_set_code': code,
            'constraint': field, 'result': 'unresolved', 'completed_checks': checks,
            'scope': 'affected category request only',
            'next_action': 'Acquire rule-specific applicability/comparison evidence from the declared value-set owner; retain the request and do not classify its value as invalid',
        })

    missing = [field for field in CONSTRAINT_FIELDS if field not in definition]
    if missing:
        unresolved(missing[0], 'Value-set definition omits rule metadata: ' + ', '.join(missing))
    evaluations = evidence.get('constraint_evaluations', [])
    if not isinstance(evaluations, list) or any(not isinstance(item, dict) for item in evaluations):
        unresolved('constraint_evaluations', 'Require a list of rule-specific evaluation records')
    by_field = {}
    for item in evaluations:
        field = item.get('constraint')
        if field not in CONSTRAINT_FIELDS or field in by_field:
            unresolved('constraint_evaluations', 'Unknown or repeated constraint evaluation')
        by_field[field] = item

    for field in CONSTRAINT_FIELDS:
        observed = definition[field]
        # Source-backed applicability precedes interpreting a nullable property.
        # Keep the acquired value intact; do not rewrite null to a flag default.
        policy = None
        if field in ('MinimumValue', 'MaximumValue') and not code.endswith('_VALIDATE_CHAR_MINMAX'):
            policy = (CHAR_BOUND_SOURCE, 'Character min/max enforcement requires the exact _VALIDATE_CHAR_MINMAX code suffix; this acquired code does not opt in')
        elif field == 'SecurityEnabledFlag' and validation == 'FORMAT' and observed in (None, '', 'N'):
            policy = (SECURITY_SCOPE_SOURCE, 'Value-set data security applies to independent, dependent or table validation, not this FORMAT request; acquired nullable flag is preserved')
        if policy:
            if field in by_field:
                unresolved(field, 'Do not override a documented locally evaluated applicability rule')
            checks.append({'constraint': field, 'observed_value': observed,
                           'applicability': 'not_applicable', 'result': 'not_applicable',
                           'source_ref': policy[0], 'definition_ref': evidence['source_ref'],
                           'reason': policy[1]})
            continue
        if field == 'ValueSubtype' and (not isinstance(observed, str) or not observed.strip()):
            unresolved(field, 'Value subtype must be explicitly acquired; null is not an unrestricted text subtype')
        if field in ('UppercaseOnlyFlag', 'ZeroFillFlag', 'SecurityEnabledFlag') and observed not in ('Y', 'N'):
            unresolved(field, 'Rule flag must be explicitly acquired as Y or N; do not assume its default')
        # These are explicit metadata states, not inferred product defaults.
        if observed is None or observed == '' or (
                field in ('UppercaseOnlyFlag', 'ZeroFillFlag', 'SecurityEnabledFlag') and observed == 'N'):
            checks.append({'constraint': field, 'applicability': 'not_applicable',
                           'result': 'not_applicable', 'source_ref': evidence['source_ref'],
                           'reason': 'Bound is explicitly unset or flag explicitly disabled in acquired definition'})
            if field in by_field:
                unresolved(field, 'Do not supply an evaluation for an unset or disabled constraint')
            continue
        if field == 'ValueSubtype' and observed == 'TEXT':
            checks.append({'constraint': field, 'applicability': 'applicable',
                           'result': 'passed', 'source_ref': evidence['source_ref'],
                           'reason': 'Literal text is retained without subtype conversion'})
            if field in by_field:
                unresolved(field, 'TEXT subtype is checked locally; do not override it')
            continue
        item = by_field.get(field)
        if not item:
            unresolved(field, 'Missing applicability evidence for configured constraint ' + field)
        if (type(item.get('observed_value')) is not type(observed)
                or item.get('observed_value') != observed or item.get('value') != value
                or item.get('definition_ref') != evidence['source_ref']
                or json.dumps(item.get('definition'), sort_keys=True) != json.dumps(definition, sort_keys=True)):
            unresolved(field, 'Constraint evaluation must bind this metadata value, definition and exact requested value')
        if not isinstance(item.get('source_ref'), str) or not item['source_ref'].strip() or not isinstance(item.get('reason'), str) or not item['reason'].strip():
            unresolved(field, 'Constraint evaluation needs authority reference and applicability/comparison explanation')
        applicability, result = item.get('applicability'), item.get('result')
        if applicability == 'not_applicable' and result == 'not_applicable':
            checks.append(dict(item))
        elif applicability == 'applicable' and result in ('passed', 'failed'):
            checks.append(dict(item))
            if result == 'failed':
                raise DffError('invalid_value', 'Requested value violates verified constraint ' + field,
                               {'constraint': field, 'result': 'failed', 'completed_checks': checks,
                                'scope': 'affected category request only'})
        else:
            unresolved(field, 'Constraint applicability or comparison remains unresolved for ' + field)
    return checks


def preserve_omitted_update(request):
    headers = request.get('native_headers', [])
    baseline = request.get('baseline')
    required = ['AttributeCategory'] + ['Attribute' + str(i) for i in range(1, 16)]
    if not headers or len(headers) != len(set(headers)) or not set(required).issubset(headers):
        stop('invalid_template', 'Category template is missing unique required native DFF columns')
    if not isinstance(baseline, dict) or not set(required).issubset(baseline):
        stop('baseline_unknown', 'Update requires every existing DFF cell, including known blanks')
    return {'status': 'prepared', 'cells': {h: baseline[h] for h in required}, 'mappings': [],
            'clear_intents': [], 'desired_state': {}, 'execution_ready': True,
            'required_serialization': None, 'configuration_submitted': False, 'saved_state_verified': False}


def prepare_values(metadata, request):
    """Return proposed cells only; unresolved input never returns a partial row.

    Request includes environment, target, not_before, native_headers, fields,
    optional context, operation and complete category baseline for updates.
    Value-set evidence is returned by the declared owning workflow, not fetched
    here. The caller remains responsible for preview, approval and readback.
    execution_ready covers this helper's serialization only; it never grants
    approval or establishes complete task readiness or saved-state acceptance.
    """
    operation = request.get('operation', 'create')
    if operation not in ('create', 'update'):
        stop('unsupported_operation', 'Only category create/update value preparation is supported')
    fields = request.get('fields', [])
    if not fields and 'context' not in request:
        if request.get('operation', 'create') == 'update':
            return preserve_omitted_update(request)
        return {'status': 'not_applicable', 'cells': {}, 'mappings': [], 'configuration_submitted': False}
    environment, target, not_before = (request[k] for k in ('environment', 'target', 'not_before'))
    bind(metadata['receipt'], environment, target, not_before)
    headers = request.get('native_headers', [])
    if not headers or len(headers) != len(set(headers)):
        stop('invalid_template', 'Require unique headers from the verified category template')
    baseline = request.get('baseline')
    dff_headers = ['AttributeCategory'] + ['Attribute' + str(i) for i in range(1, 16)]
    if not set(dff_headers).issubset(headers):
        stop('invalid_template', 'Category template is missing required native DFF columns')
    if operation == 'update' and (not isinstance(baseline, dict) or not set(dff_headers).issubset(baseline)):
        stop('baseline_unknown', 'Update requires every existing DFF cell, including known blanks')
    context = request.get('context', baseline.get('AttributeCategory') if baseline is not None else None)
    if 'context' in request and not context:
        stop('unsupported_clear', 'Explicit context clearing is unsupported')
    if operation == 'update' and context != baseline['AttributeCategory']:
        stop('unsupported_context_change', 'Context changes need a separate preservation/clearing contract')
    branches = metadata['branches']
    contexts = branches[CONTEXT]
    if context:
        selected = [r for r in contexts if r.get('ContextCode') == context]
        if len(selected) != 1 or selected[0].get('EnabledFlag') != 'Y':
            stop('invalid_context', 'Require one enabled exact context')
    segments = [(r, 'global') for r in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT']]
    segments += [(r, 'context') for r in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT']]
    cells = {h: baseline[h] for h in dff_headers} if operation == 'update' else {}
    if context:
        cells['AttributeCategory'] = context
    mappings, written, clear_intents, desired_state = [], set(), [], {}
    for field in fields:
        label, value = field.get('field'), field.get('value')
        intent = field.get('intent', 'set')
        if not isinstance(label, str) or not label or intent not in ('set', 'clear'):
            stop('invalid_input', 'Require a field and a set or clear intent')
        constraint_checks = []
        if intent == 'clear':
            if operation != 'update' or 'value' in field:
                stop('invalid_input', 'Clear is update only and must not include a value')
        elif not isinstance(value, str) or not value:
            stop('invalid_input', 'Set requires literal nonempty text')
        all_matches = [(r, scope) for r, scope in segments
                       if label in [r.get(k) for k in ('SegmentCode', 'Name', 'Prompt', 'SegmentIdentifier')]]
        matches = [(r, scope) for r, scope in all_matches if scope == 'global' or r.get(CONTEXT + '.ContextCode') == context]
        if not matches:
            if all_matches:
                stop('context_required', 'Requested field belongs to another or unspecified context')
            handoff = {'reason': 'field_not_exported', 'environment': environment,
                       'target': target, 'application_id': metadata['application_id'],
                       'flexfield_code': FLEX, 'field': label, 'value': value,
                       'context': context, 'configuration_owner_task': TASK,
                       'request_ref': request.get('request_ref'), 'configuration_created': False,
                       'next_action': 'Verify export coverage/exclusions. If absence is confirmed, ask whether to configure an additional field, select an existing field, or explicitly omit it. Coordinator routes; Foundation creation route is not implemented by this skill.'}
            raise DffError('field_not_exported', 'Field not found in this export; preserve the whole request, do not infer nonexistence', handoff)
        if len(matches) != 1:
            stop('ambiguous_field', 'Field label resolves to multiple applicable segments; clarify exact segment/context')
        row, scope = matches[0]
        if row.get('EnabledFlag') != 'Y' or row.get('ReadOnlyFlag') != 'N':
            stop('unwritable_field', 'Requested segment must be enabled and writable')
        column = row.get('ColumnName', '')
        if not re.fullmatch(r'ATTRIBUTE(?:[1-9]|1[0-5])', column):
            stop('unsupported_column', 'Segment storage is not represented by the category native template')
        native = 'Attribute' + column[len('ATTRIBUTE'):]
        if native in written:
            stop('duplicate_attribute', 'Multiple requested fields target the same native cell')
        supplied = field.get('native_column')
        if supplied is not None and supplied not in (column, native):
            stop('mapping_conflict', 'Supplied mapping disagrees with verified metadata')
        code = row.get('ValueSetCode')
        if intent == 'clear':
            if row.get('RequiredFlag') != 'N':
                stop('required_field_clear', 'Clear requires a confirmed non-required segment')
            clear_intents.append({'field': label, 'native_header': native})
            desired_state[native] = ''
        else:
            if not code:
                stop('constraints_unknown', 'Requested segment lacks a resolved value-set reference')
            constraint_checks = validate_value(value, code, request.get('value_sets', {}).get(code),
                                               environment=environment, target=target, not_before=not_before)
            cells[native] = value
        written.add(native)
        mappings.append({'field': label, 'segment_code': row['SegmentCode'], 'name': row.get('Name'),
                         'prompt': row.get('Prompt'), 'scope': scope, 'context': context if scope == 'context' else None,
                         'storage_column': column, 'native_header': native, 'intent': intent, 'value': value,
                         'value_set_code': code, 'source_ref': metadata['receipt']['source_ref'],
                         'constraint_checks': constraint_checks})
    # Do not invent defaults. Missing applicable required fields need an explicit
    # workflow decision, even when their configured default might be applied later.
    for row, scope in segments:
        applicable = scope == 'global' or row.get(CONTEXT + '.ContextCode') == context
        if applicable and row.get('EnabledFlag') == 'Y' and row.get('RequiredFlag') == 'Y':
            native = 'Attribute' + row.get('ColumnName', '')[len('ATTRIBUTE'):]
            if not cells.get(native):
                stop('required_field_missing', 'Applicable required DFF field needs a supplied/preserved or independently resolved default value')
    return {'status': 'prepared', 'cells': cells, 'mappings': mappings,
            'application_id': metadata['application_id'], 'flexfield_code': FLEX,
            'clear_intents': clear_intents, 'desired_state': desired_state,
            'execution_ready': not clear_intents,
            'required_serialization': 'unverified native DFF clear encoding' if clear_intents else None,
            'configuration_submitted': False, 'saved_state_verified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True)
    parser.add_argument('--receipt', required=True, help='Sanitized export binding JSON; see reference lookup contract')
    parser.add_argument('--request', required=True, help='Runtime request and verified value-set evidence JSON')
    parser.add_argument('--dry-run', action='store_true', required=True, help='Required: read-only preparation, never import')
    args = parser.parse_args()
    try:
        request = json.loads(Path(args.request).read_text())
        if request.get('operation', 'create') not in ('create', 'update'):
            stop('unsupported_operation', 'Only category create/update value preparation is supported')
        if not request.get('fields') and 'context' not in request:
            result = (preserve_omitted_update(request) if request.get('operation', 'create') == 'update'
                      else {'status': 'not_applicable', 'cells': {}, 'mappings': [], 'configuration_submitted': False})
        else:
            metadata = inspect_metadata(args.archive, json.loads(Path(args.receipt).read_text()),
                                        environment=request['environment'], target=request['target'],
                                        not_before=request['not_before'], application_id=request.get('application_id'))
            result = prepare_values(metadata, request)
    except (DffError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'blocked', 'code': getattr(exc, 'code', 'invalid_input'),
                          'message': str(exc), 'handoff': getattr(exc, 'handoff', None),
                          'configuration_submitted': False}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
