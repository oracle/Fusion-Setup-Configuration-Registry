"""Prepare definition-only native FSM packages; never uploads or imports."""
import csv
from copy import deepcopy
import hashlib
import io
import zipfile

from assignment_bridge import read_snapshot
from definition_semantics import DefinitionError, reconcile, set_key, rule_key, MUTABLE_RULE_FIELDS
from reference_catalog import catalog, ReferenceEvidenceError

PARENT = 'ORA_EXM_EXPENSE_TYPE_RULE_SET.csv'
CHILD = 'EXM_EXPENSE_TYPE_RULE.csv'
PARENT_BU = 'ORA_EXM_EXPENSE_TYPE_RULE_SET.BuName'
PARENT_NAME = 'ORA_EXM_EXPENSE_TYPE_RULE_SET.Name'


def prepare_candidate(model, template_path, baseline_path, evidence, raw_ui, *,
                      environment, request_id, request_started_at, now=None):
    if not isinstance(model, dict) or set(model) - {'rule_sets', 'rules'}:
        raise DefinitionError('Supply definition-only rule_sets and rules; assignment changes are unsupported.')
    snapshot = read_snapshot(template_path, baseline_path, environment=environment,
                             family='EXPENSE_TYPE', include_baseline_bytes=True)
    baseline = snapshot['baseline']
    refs = catalog(evidence, raw_ui, environment=environment, request_id=request_id,
                   request_started_at=request_started_at, baseline_sha256=baseline['sha256'], now=now)
    parents = baseline['rows'][PARENT]
    children = baseline['rows'][CHILD]
    # Do not substitute a derived UI label for missing native parent keys.
    normalized = []
    for child in children:
        if child['ExpRuleSetName'] != child[PARENT_NAME]:
            raise DefinitionError('Native criterion Rule Set Name conflicts with its parent reference.')
        normalized.append(dict(child, BuName=child[PARENT_BU]))
    for parent in parents:
        observed = refs['rule_sets'].get(set_key(parent))
        if observed is None:
            raise ReferenceEvidenceError('Native rule-set inventory and current complete UI evidence disagree.')
    if set(refs['rule_sets']) != {set_key(p) for p in parents}:
        raise ReferenceEvidenceError('Current UI and full native baseline identify different rule sets; refresh both.')
    proposed = reconcile(model.get('rule_sets', []), model.get('rules', []), parents, normalized, refs)
    changed_parents = {tuple(k) for k in proposed['changed_set_keys']}
    changed_children = {tuple(k) for k in proposed['changed_rule_keys']}
    replacements = {}
    native_parent_rows = deepcopy(parents)
    parent_positions = {set_key(p): i for i, p in enumerate(parents)}
    for row in proposed['rule_sets']:
        key = set_key(row)
        if key not in changed_parents:
            continue
        if key in parent_positions:
            native_parent_rows[parent_positions[key]]['Description'] = row.get('Description', '')
        else:
            new = dict.fromkeys(snapshot_headers(snapshot, PARENT), '')
            new.update(Name=row['Name'], BuName=row['BuName'], Description=row.get('Description', ''))
            native_parent_rows.append(new)
    native_child_rows = deepcopy(children)
    positions = {rule_key(row): i for i, row in enumerate(normalized)}
    for row in proposed['rules']:
        key = rule_key(row)
        if key not in changed_children:
            continue
        if key in positions:
            native = native_child_rows[positions[key]]
        else:
            native = dict.fromkeys(snapshot_headers(snapshot, CHILD), '')
            native.update({PARENT_BU: row['BuName'], PARENT_NAME: row['ExpRuleSetName'],
                           'ExpRuleSetName': row['ExpRuleSetName'], 'ExpTemplateName': row['ExpTemplateName'],
                           'ExpTypeName': row.get('ExpTypeName', ''), 'Period': row.get('Period', '')})
            native_child_rows.append(native)
        for field in MUTABLE_RULE_FIELDS:
            native[field] = row.get(field, '')
    for filename, rows, selected in ((PARENT, native_parent_rows, changed_parents),
                                      (CHILD, native_child_rows, changed_children)):
        if not selected:
            continue
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=snapshot_headers(snapshot, filename), extrasaction='raise')
        writer.writeheader(); writer.writerows(rows)
        replacements[filename] = stream.getvalue().encode('utf-8')
    output = io.BytesIO(); preserved = {}; expanded = 0
    with zipfile.ZipFile(io.BytesIO(snapshot['baseline_bytes'])) as source, zipfile.ZipFile(output, 'w') as target:
        for member in source.infolist():
            content = replacements.get(member.filename, source.read(member.filename))
            expanded += len(content)
            if expanded > 20 * 1024 * 1024:
                raise DefinitionError('Candidate exceeds the 20 MB expanded package limit.')
            if member.filename not in replacements:
                preserved[member.filename] = hashlib.sha256(content).hexdigest()
            target.writestr(member, content)
    raw = output.getvalue()
    if len(raw) > 20 * 1024 * 1024:
        raise DefinitionError('Candidate exceeds the 20 MB package limit.')
    return raw, {'environment': environment, 'request_id': request_id,
        'task_code': baseline['task_code'], 'release': baseline['release'],
        'baseline_sha256': baseline['sha256'], 'template_sha256': snapshot['template']['sha256'],
        'candidate_sha256': hashlib.sha256(raw).hexdigest(), 'changed_members': sorted(replacements),
        'preserved_member_sha256': preserved, 'rule_set_changes': len(changed_parents),
        'criterion_changes': len(changed_children), 'assignments_preserved': True,
        'import_ready': False, 'live_import_qualification_required': True,
        'qualification_gaps': ['Definition Create audit defaults and Edit acceptance require qualification on the selected release.',
            'Fresh reference/edit eligibility, shared validation, Data Loader preview/approval and UI/export verification remain mandatory.']}


def snapshot_headers(snapshot, filename):
    # The public package reader already validated the header-only template and
    # exact owning-task native signature; retain the validated baseline order.
    with zipfile.ZipFile(io.BytesIO(snapshot['baseline_bytes'])) as archive:
        return next(csv.reader(io.StringIO(archive.read(filename).decode('utf-8-sig'), newline='')))
