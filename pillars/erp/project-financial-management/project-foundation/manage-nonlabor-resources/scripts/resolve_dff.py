"""Read verified Foundation DFF exports and prepare nonlabor values offline.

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
SCOPES = {
    'resource': ('PJF_NONLAB_RES_DESC_FLEX', 'PJF_NON_LABOR_RESOURCE.csv', ('NlrName',)),
    'assignment': ('PJF_NONLAB_RES_ORG_DESC_FLEX', 'PJF_NON_LABOR_RESOURCE_ORG.csv', ('NlrName', 'Name')),
}
DFF_HEADERS = ['AttributeCategory'] + ['Attribute' + str(i) for i in range(1, 16)]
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
    if not isinstance(evidence, dict):
        stop('invalid_evidence', 'Require an evidence object from the owning workflow')
    if evidence.get('environment') != environment or evidence.get('target') != target:
        stop('wrong_target', 'Evidence must match the exact selected environment and target')
    if not evidence.get('source_ref'):
        stop('invalid_evidence', 'Evidence needs a safe source reference')
    if instant(evidence.get('captured_at')) < instant(not_before):
        stop('stale_evidence', 'Refresh evidence through its owning read-only workflow')


def inspect_metadata(archive, receipt, *, environment, target, not_before,
                     application_id=None, scope=None):
    """Select one exact parent and its branches; absence never proves nonexistence."""
    flex, member, keys = scope_contract(scope)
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
    parents = [r for r in tables[PARENT] if r['DescriptiveFlexfieldCode'] == flex]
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
        branches[name] = [r for r in rows if r[PARENT + '.DescriptiveFlexfieldCode'] == flex
                          and app_id(r[PARENT + '.ApplicationId']) == identity]
    for name in ('ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT',
                 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT'):
        required = {'SegmentCode', 'ColumnName', 'EnabledFlag', 'ReadOnlyFlag',
                    'RequiredFlag', 'ValueSetCode'}
        if name == 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT':
            required.add(CONTEXT + '.ContextCode')
        for row in branches[name]:
            if not required.issubset(row) or not row['SegmentCode']:
                stop('invalid_package', 'Segment metadata is missing required identity/constraint columns')
            if name == 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT' and not row[CONTEXT + '.ContextCode']:
                stop('invalid_package', 'Ordinary contextual segment is missing its context key')
    return {'application_id': identity, 'flexfield_code': flex,
            'scope': scope, 'native_member': member,
            'parent': parents[0], 'branches': branches, 'receipt': dict(receipt)}


def evidence_text_list(evidence, name):
    values = evidence.get(name)
    if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
        stop('invalid_evidence', name + ' must be a list of exact strings')
    return values


def validate_request_shape(request):
    if not isinstance(request, dict):
        stop('invalid_input', 'Request must be a JSON object')
    if 'value_sets' in request and not isinstance(request['value_sets'], dict):
        stop('invalid_input', 'value_sets must be an object keyed by value-set code')


def validate_value(value, code, evidence, *, environment, target, not_before):
    if evidence is None:
        stop('constraints_unknown', 'Resolve the referenced value-set definition; never infer rules from its name')
    bind(evidence, environment, target, not_before)
    definition = evidence.get('definition', {})
    if not isinstance(definition, dict):
        stop('invalid_evidence', 'Value-set definition must be a JSON object')
    if definition.get('ValueSetCode') != code or definition.get('ValueDataType') != 'VARCHAR2':
        stop('incompatible_value_set', 'Require the exact character value-set definition for this native column')
    maximum = definition.get('MaximumLength')
    if type(maximum) is not int or maximum < 1:
        stop('constraints_unknown', 'A verified positive MaximumLength is required')
    if len(value) > maximum:
        raise DffError('invalid_value', 'Requested value exceeds the verified maximum length; do not truncate',
                       {'constraint': 'MaximumLength', 'result': 'failed',
                        'scope': 'affected resource request only'})
    checks = [{'constraint': 'MaximumLength', 'applicability': 'applicable',
               'result': 'passed', 'source_ref': evidence['source_ref'],
               'reason': 'Requested character count is within the verified limit'}]
    validation = definition.get('ValidationType')
    if validation == 'INDEPENDENT':
        if evidence.get('membership_complete') is not True:
            stop('membership_unknown', 'Require complete enabled/effective valid-value evidence')
        if value not in evidence_text_list(evidence, 'allowed_values'):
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
            'scope': 'affected resource request only',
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
                                'scope': 'affected resource request only'})
        else:
            unresolved(field, 'Constraint applicability or comparison remains unresolved for ' + field)
    return checks


def scope_contract(scope):
    if scope not in SCOPES:
        stop('invalid_scope', 'Require scope resource or assignment')
    return SCOPES[scope]


def row_binding(request):
    flex, member, keys = scope_contract(request.get('scope'))
    key = request.get('row_key')
    if not isinstance(key, dict) or set(key) != set(keys) or any(
            not isinstance(key[k], str) or not key[k].strip() for k in keys):
        stop('invalid_row_key', 'Require exact NlrName and, for assignment scope, organization Name')
    if request.get('flexfield_code', flex) != flex:
        stop('scope_conflict', 'Supplied flexfield code disagrees with the requested scope')
    if request.get('operation', 'create') == 'update':
        baseline = request.get('baseline')
        if not isinstance(baseline, dict) or any(baseline.get(k) != key[k] for k in keys):
            stop('baseline_unknown', 'Update baseline must identify this exact resource/organization row')
    return {'scope': request['scope'], 'row_key': dict(key), 'native_member': member}


def resolve_context(contexts, label):
    selected = [r for r in contexts if label in
                [r.get(k) for k in ('ContextCode', 'ContextIdentifier', 'Name')]]
    if len(selected) != 1 or selected[0].get('EnabledFlag') != 'Y':
        stop('invalid_context', 'Require one enabled context matching the exact business name, identifier or code')
    code = selected[0].get('ContextCode')
    if not code:
        stop('invalid_context', 'Resolved context is missing its native code')
    return code


def verify_deployment(metadata, request):
    """Retain known blockers; absence of a separate receipt is not a preparation hold."""
    state = {'status': 'unknown', 'source_ref': None, 'source_type': None,
             'metadata_sha256': None, 'verified': False}
    if 'deployment' not in request:
        return state
    evidence = request['deployment']
    if not isinstance(evidence, dict):
        stop('invalid_evidence', 'Optional deployment evidence must be an object')
    bind(evidence, request['environment'], request['target'], request['not_before'])
    if (evidence.get('flexfield_code') != metadata['flexfield_code']
            or app_id(evidence.get('application_id')) != metadata['application_id']):
        stop('scope_conflict', 'Deployment evidence must identify the exact application and scoped flexfield')
    if evidence.get('source_type') not in ('owning_configuration_workflow', 'owning_status_workflow'):
        stop('deployment_unknown', 'Supplied deployment evidence must come from its declared non-UI owning workflow')
    digest = evidence.get('metadata_sha256')
    if digest is not None and digest != metadata['receipt']['sha256']:
        stop('deployment_unknown', 'Supplied deployment evidence conflicts with the inspected metadata export')
    statuses = [evidence[k] for k in ('status', 'deploymentStatus', 'jobStatus', 'validationStatus') if k in evidence]
    if not statuses or any(not isinstance(s, str) or not s.strip() for s in statuses):
        stop('invalid_evidence', 'Deployment evidence needs explicit nonblank status values')
    normalized = [re.sub(r'[^A-Z0-9]', '', s.upper()) for s in statuses]
    if any(s in ('FAILED', 'ERROR', 'UNDEPLOYED', 'NOTDEPLOYED', 'DEPLOYMENTFAILED', 'VALIDATIONFAILED', 'CANCELLED', 'CANCELED') for s in normalized):
        stop('deployment_failed', 'Known deployment or validation failure blocks the affected DFF request')
    if any(s in ('RUNNING', 'PENDING', 'INPROGRESS', 'DEPLOYING', 'SUBMITTED') for s in normalized):
        stop('deployment_in_progress', 'Configuration deployment is in progress; acquire stable metadata before preparation')
    allowed = {'DEPLOYED', 'COMPLETED', 'SUCCEEDED', 'SUCCESS', 'VALID', 'VALIDATED',
               'UNKNOWN', 'NOTSUBMITTED', 'NOJOB', 'NOASSOCIATEDJOB'}
    if any(s not in allowed for s in normalized):
        stop('invalid_evidence', 'Unrecognized deployment state; retain it for owning-workflow diagnosis')
    state.update(source_ref=evidence['source_ref'], source_type=evidence['source_type'], metadata_sha256=digest)
    if 'DEPLOYED' in normalized:
        state['status'] = 'reported_deployed'
        state['verified'] = (evidence['source_type'] == 'owning_configuration_workflow'
                             and digest == metadata['receipt']['sha256']
                             and all(s in {'DEPLOYED', 'COMPLETED', 'SUCCEEDED', 'SUCCESS', 'VALID', 'VALIDATED'} for s in normalized))
    # Unknown/no-job never becomes Deployed. Native saved-state verification remains mandatory.
    return state


def preserve_omitted_update(request):
    headers = request.get('native_headers', [])
    baseline = request.get('baseline')
    binding = row_binding(request)
    required = DFF_HEADERS
    if not headers or len(headers) != len(set(headers)) or not set(required).issubset(headers):
        stop('invalid_template', 'Nonlabor template is missing unique required native DFF columns')
    if (not isinstance(baseline, dict) or not set(required).issubset(baseline)
            or any(not isinstance(baseline[h], str) for h in required)):
        stop('baseline_unknown', 'Update requires every existing DFF cell, including known blanks')
    return {'status': 'prepared', 'cells': {h: baseline[h] for h in required}, 'mappings': [],
            'clear_intents': [], 'desired_state': {}, 'execution_ready': True,
            'required_serialization': None, **binding, 'configuration_submitted': False, 'saved_state_verified': False}


def native_column(row):
    column = row.get('ColumnName', '')
    if not isinstance(column, str) or not re.fullmatch(r'ATTRIBUTE(?:[1-9]|1[0-5])', column):
        stop('unsupported_column', 'Segment storage is not represented by the nonlabor native template')
    return 'Attribute' + column[len('ATTRIBUTE'):]


def plan_context_transition(metadata, request, context):
    """Establish complete affected ownership before applying any field intent."""
    branches = metadata['branches']
    old = request['baseline']['AttributeCategory']
    if old:
        rows = [r for r in branches[CONTEXT] if r.get('ContextCode') == old]
        if len(rows) != 1 or rows[0].get('EnabledFlag') != 'Y':
            stop('invalid_context', 'Baseline context must identify one enabled native context')
    selectors = branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT']
    if (len(selectors) != 1 or not selectors[0].get('SegmentCode')
            or selectors[0].get('ColumnName') != 'ATTRIBUTE_CATEGORY'
            or selectors[0].get('RequiredFlag') not in ('Y', 'N')):
        stop('context_selector_unknown', 'Require one scoped ATTRIBUTE_CATEGORY selector with known constraints')
    selector = selectors[0]
    # The native selector schema has no EnabledFlag. Enabled status belongs to
    # the context definitions; never invent that column on the selector.
    if selector.get('ReadOnlyFlag') != 'N':
        stop('unwritable_context', 'Context selector must be confirmed writable')
    if not context and selector['RequiredFlag'] != 'N':
        stop('required_context_clear', 'Clear requires a confirmed optional context selector')
    global_columns = set()
    for row in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT']:
        if row.get('EnabledFlag') not in ('Y', 'N'):
            stop('context_ownership_conflict', 'Global segment ownership has unknown enabled state')
        if row['EnabledFlag'] == 'Y':
            column = native_column(row)
            if column in global_columns:
                stop('context_ownership_conflict', 'Multiple enabled globals own one native column')
            global_columns.add(column)
    owners = {}
    for side, code in (('old', old), ('new', context)):
        if not code:
            continue
        for row in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT']:
            if row.get(CONTEXT + '.ContextCode') != code:
                continue
            column = native_column(row)
            if row.get('EnabledFlag') != 'Y' or row.get('ReadOnlyFlag') != 'N':
                stop('unwritable_field', 'Transition needs enabled writable contextual owners')
            if row.get('RequiredFlag') not in ('Y', 'N'):
                stop('context_ownership_conflict', 'Contextual owner has unknown required status')
            if side == 'old' and row['RequiredFlag'] != 'N':
                stop('required_field_clear', 'Departing required contextual fields need a separately verified contract')
            entry = owners.setdefault(column, {})
            if column in global_columns or side in entry:
                stop('context_ownership_conflict', 'Context storage collides with a global or another same-context owner')
            entry[side] = row
    for column, entry in owners.items():
        if 'old' not in entry and request['baseline'][column]:
            stop('unknown_context_ownership', 'Nonblank affected baseline cell lacks a known old-context owner')
    return {'old_context': old, 'new_context': context or '', 'owners': owners,
            'selector_source_ref': metadata['receipt']['source_ref']}


def prepare_values(metadata, request):
    """Return proposed cells only; unresolved input never returns a partial row.

    Request includes environment, target, not_before, native_headers, fields,
    optional context, operation and complete nonlabor baseline for updates.
    Value-set evidence is returned by the declared owning workflow, not fetched
    here. The caller remains responsible for preview, approval and readback.
    execution_ready covers this helper's serialization only; it never grants
    approval or establishes complete task readiness or saved-state acceptance.
    """
    validate_request_shape(request)
    operation = request.get('operation', 'create')
    if operation not in ('create', 'update'):
        stop('unsupported_operation', 'Only nonlabor create/update value preparation is supported')
    binding = row_binding(request)
    fields = request.get('fields', [])
    if not isinstance(fields, list) or any(not isinstance(f, dict) for f in fields):
        stop('invalid_input', 'Fields must be a list of business field requests')
    if not fields and 'context' not in request and 'context_code' not in request:
        if request.get('operation', 'create') == 'update':
            return preserve_omitted_update(request)
        return {'status': 'not_applicable', 'cells': {}, 'mappings': [], 'configuration_submitted': False}
    environment, target, not_before = (request[k] for k in ('environment', 'target', 'not_before'))
    bind(metadata['receipt'], environment, target, not_before)
    flex, member, keys = scope_contract(request['scope'])
    if metadata.get('scope') != request['scope'] or metadata.get('flexfield_code') != flex:
        stop('scope_conflict', 'Metadata belongs to another DFF scope')
    deployment_state = verify_deployment(metadata, request)
    headers = request.get('native_headers', [])
    if not headers or len(headers) != len(set(headers)):
        stop('invalid_template', 'Require unique headers from the verified nonlabor template')
    baseline = request.get('baseline')
    dff_headers = DFF_HEADERS
    if not set(dff_headers).issubset(headers):
        stop('invalid_template', 'Nonlabor template is missing required native DFF columns')
    if operation == 'update' and (not isinstance(baseline, dict) or not set(dff_headers).issubset(baseline)
                                  or any(not isinstance(baseline[h], str) for h in dff_headers)):
        stop('baseline_unknown', 'Update requires every existing DFF cell, including known blanks')
    branches = metadata['branches']
    contexts = branches[CONTEXT]
    explicit_context = 'context' in request or 'context_code' in request
    context_clear = isinstance(request.get('context'), dict)
    if explicit_context:
        if context_clear:
            if (request['context'] != {'intent': 'clear'} or operation != 'update'
                    or 'context_code' in request):
                stop('invalid_context_intent', 'Context clear is update only and cannot include a code or other values')
            context = ''
        else:
            supplied = [request[k] for k in ('context', 'context_code') if k in request]
            if any(not isinstance(v, str) or not v for v in supplied):
                stop('unsupported_clear', 'Use an explicit update context clear intent, not an empty context value')
            resolved = [resolve_context(contexts, v) for v in supplied]
            if len(set(resolved)) != 1:
                stop('context_conflict', 'Context name and code resolve to different contexts')
            context = resolved[0]
    else:
        context = baseline['AttributeCategory'] if operation == 'update' else None
        if context:
            # A baseline contains a native code, never a display label.
            selected = [r for r in contexts if r.get('ContextCode') == context]
            if len(selected) != 1 or selected[0].get('EnabledFlag') != 'Y':
                stop('invalid_context', 'Preserved context must remain uniquely enabled')
    transition = None
    if operation == 'update' and (context_clear or (context or '') != baseline['AttributeCategory']):
        transition = plan_context_transition(metadata, request, context)
    segments = [(r, 'global') for r in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT']]
    segments += [(r, 'context') for r in branches['ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT']]
    cells = {h: baseline[h] for h in dff_headers} if operation == 'update' else {}
    if context or transition:
        cells['AttributeCategory'] = context
    mappings, written, clear_intents, desired_state = [], set(), [], {}
    if transition:
        desired_state['AttributeCategory'] = context
        if context_clear:
            clear_intents.append({'field': 'Context Prompt', 'native_header': 'AttributeCategory'})
    for field in fields:
        label, value = field.get('field'), field.get('value')
        intent = field.get('intent', 'set')
        if not isinstance(label, str) or not label or intent not in ('set', 'clear'):
            stop('invalid_input', 'Require a field and a set or clear intent')
        if intent == 'clear':
            if operation != 'update' or 'value' in field:
                stop('invalid_input', 'Clear is update only and must not include a value')
        elif not isinstance(value, str) or not value:
            stop('invalid_input', 'Set requires literal nonempty text')
        all_matches = [(r, scope) for r, scope in segments
                       if label in [r.get(k) for k in ('SegmentCode', 'Name', 'Prompt', 'SegmentIdentifier')]]
        matches = [(r, scope) for r, scope in all_matches if scope == 'global' or r.get(CONTEXT + '.ContextCode') == context]
        if 'context' in field:
            qualifier = field['context']
            if not transition or intent != 'clear' or not isinstance(qualifier, str) or not qualifier:
                stop('invalid_context_intent', 'A field context qualifier is supported only for a departed-context clear')
            qualified = resolve_context(contexts, qualifier)
            if qualified != transition['old_context']:
                stop('invalid_context_intent', 'Clear qualifier must identify the departed context')
            matches = [(r, scope) for r, scope in all_matches if scope == 'context'
                       and r.get(CONTEXT + '.ContextCode') == qualified
                       and 'new' not in transition['owners'].get(native_column(r), {})]
        elif transition and intent == 'clear':
            # Only old-only cells can be cleared using their departed owner.
            # Shared storage always needs one final-context action.
            matches += [(r, scope) for r, scope in all_matches if scope == 'context'
                        and r.get(CONTEXT + '.ContextCode') == transition['old_context']
                        and 'new' not in transition['owners'].get(native_column(r), {})]
        if not matches:
            if all_matches:
                stop('context_required', 'Requested field belongs to another or unspecified context')
            handoff = {'reason': 'field_not_exported', 'environment': environment,
                       'target': target, 'application_id': metadata['application_id'],
                       'flexfield_code': flex, **binding, 'field': label, 'value': value,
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
        native = native_column(row)
        if native in written:
            stop('duplicate_attribute', 'Multiple requested fields target the same native cell')
        supplied = field.get('native_column')
        if supplied is not None and supplied not in (column, native):
            stop('mapping_conflict', 'Supplied mapping disagrees with verified metadata')
        code = row.get('ValueSetCode')
        constraint_checks = []
        if intent == 'clear':
            if row.get('RequiredFlag') != 'N':
                stop('required_field_clear', 'Clear requires a confirmed non-required segment')
            clear_intents.append({'field': label, 'native_header': native})
            desired_state[native] = ''
            cells[native] = ''
        else:
            if not code:
                stop('constraints_unknown', 'Requested segment lacks a resolved value-set reference')
            constraint_checks = validate_value(value, code, request.get('value_sets', {}).get(code), environment=environment,
                           target=target, not_before=not_before)
            cells[native] = value
        written.add(native)
        mappings.append({'field': label, 'segment_code': row['SegmentCode'], 'name': row.get('Name'),
                         'prompt': row.get('Prompt'), 'scope': scope, 'row_scope': request['scope'], 'row_key': dict(request['row_key']),
                         'context': row.get(CONTEXT + '.ContextCode') if scope == 'context' else None,
                         'storage_column': column, 'native_header': native, 'intent': intent, 'value': value,
                         'value_set_code': code, 'source_ref': metadata['receipt']['source_ref'],
                         'value_set_source_ref': request.get('value_sets', {}).get(code, {}).get('source_ref')
                         if intent == 'set' else None,
                         'constraint_result': 'validated exact value' if intent == 'set' else 'confirmed optional clear',
                         'constraint_checks': constraint_checks,
                         'deployment_source_ref': deployment_state['source_ref'],
                         'deployment_source_type': deployment_state['source_type'],
                         'deployment_metadata_sha256': deployment_state['metadata_sha256']})
    if transition:
        if set(transition['owners']) - written:
            stop('context_values_required', 'Every old/new contextual column needs an explicit final set or clear, including blank cells')
        affected = []
        for native, entry in transition.pop('owners').items():
            mapping = next(m for m in mappings if m['native_header'] == native)
            affected.append({'native_header': native,
                             **{side + '_owner': {'segment_code': row['SegmentCode'],
                                                  'context': row[CONTEXT + '.ContextCode']}
                                for side, row in entry.items()},
                             'intent': mapping['intent'], 'value': cells[native]})
            desired_state[native] = cells[native]
        transition['affected_columns'] = affected
    # Do not invent defaults. Missing applicable required fields need an explicit
    # workflow decision, even when their configured default might be applied later.
    for row, scope in segments:
        applicable = scope == 'global' or row.get(CONTEXT + '.ContextCode') == context
        if applicable and row.get('EnabledFlag') == 'Y' and row.get('RequiredFlag') == 'Y':
            native = 'Attribute' + row.get('ColumnName', '')[len('ATTRIBUTE'):]
            if not cells.get(native):
                stop('required_field_missing', 'Applicable required DFF field needs a supplied/preserved or independently resolved default value')
    return {'status': 'prepared', 'cells': cells, 'mappings': mappings,
            'application_id': metadata['application_id'], 'flexfield_code': flex, **binding,
            'clear_intents': clear_intents, 'desired_state': desired_state,
            'context_transition': transition, 'deployment_state': deployment_state,
            'execution_ready': True,
            'required_serialization': 'empty native cell; verify actual saved clear' if clear_intents else None,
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
        validate_request_shape(request)
        if request.get('operation', 'create') not in ('create', 'update'):
            stop('unsupported_operation', 'Only nonlabor create/update value preparation is supported')
        row_binding(request)
        if not request.get('fields') and 'context' not in request and 'context_code' not in request:
            result = prepare_values({}, request)
        else:
            metadata = inspect_metadata(args.archive, json.loads(Path(args.receipt).read_text()),
                                        environment=request['environment'], target=request['target'],
                                        not_before=request['not_before'], application_id=request.get('application_id'),
                                        scope=request['scope'])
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
