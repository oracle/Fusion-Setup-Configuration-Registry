"""Offline public FSM protocol backed by the Product Codes workbook pipeline.

The generic module supplies schema/blueprint mechanics only. Every business
candidate is built and independently checked by build_import_candidate.
"""
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from issuer_artifact_publication import publish_files as _publish_artifact_files, publish_json as _publish_artifact_json
import argparse
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import fsm_task_adapter as mechanical
import build_import_candidate as business
import intake_workbook as intake
import sealed_verification as sealed
import export_projections
import reverse_origin

SCHEMA = 'product-codes-public-protocol-v1'
CONTEXT = 'productCodesContext'
FIELD_MAP = {v: k for k, v in intake.MAP.items()}
CONTEXT_DEFAULTS = {'ModuleKey': 'EXM', 'ModuleType': 'APPLICATION', 'ChangeSinceLastRefresh': 'N'}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def canonical(value):
    value = dict(value)
    value.pop('confirmation', None)
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def design_sha(blueprint):
    return hashlib.sha256(canonical(blueprint)).hexdigest()


def safe(path, root=None):
    path = Path(path).absolute()
    if any(p.is_symlink() for p in [path, *path.parents]):
        raise ValueError('Linked protocol paths are unsupported.')
    if '..' in path.parts:
        raise ValueError('Protocol paths must not traverse directories.')
    if root is not None and not path.is_relative_to(Path(root).absolute()):
        raise ValueError('Protocol path is outside the selected project root.')
    return path


def new_outputs(paths, root, inputs=()):
    resolved = [safe(p, root) for p in paths if p is not None]
    if len(set(resolved)) != len(resolved):
        raise ValueError('Protocol outputs must be distinct.')
    protected = {safe(p) for p in inputs}
    for p in resolved:
        if p in protected or p.exists() or p.is_relative_to(Path(root).absolute() / 'state'):
            raise ValueError('Refusing protocol overwrite, input collision or state-directory output.')
    return resolved


def write(path, value):
    _publish_artifact_json(path, value, ensure_ascii=False)


def model_from(blueprint):
    rows = []
    for op in blueprint.get('operations', []):
        if op.get('entity') != business.CODE or op.get('action') not in {'create', 'update'}:
            raise ValueError('Public business protocol accepts code create/update operations only.')
        if op.get('preserveOtherValues', True) is not True or op.get('preserveUnspecifiedRows', True) is not True:
            raise ValueError('Code operations require complete field and row preservation.')
        key = op.get('targetKey', {})
        if set(key) != set(business.KEYS[business.CODE]) or str(key.get('ViewApplicationId')) != '0':
            raise ValueError('Code operations require the full standard-view identity.')
        row = {'lookup_type': key['LookupType'], 'lookup_code': key['LookupCode'], 'set_code': key['SetCode']}
        for field, value in op.get('values', {}).items():
            if field in CONTEXT_DEFAULTS and op['action'] == 'create':
                if value != CONTEXT_DEFAULTS[field]:
                    raise ValueError('Task-owned create context differs from its source default.')
                continue
            if field not in FIELD_MAP or value is None or value == '':
                raise ValueError('Unsupported workbook field or explicit clear in protocol operation: ' + field)
            row[FIELD_MAP[field]] = ('Yes' if value == 'Y' else 'No' if value == 'N' else value) if field == 'EnabledFlag' else value
        rows.append(row)
    return {'task_code': intake.TASK, 'rows': rows, 'type_rows': []}


def requirements(contract, blueprint):
    return mechanical._requirements(contract, blueprint) + [
        {'id': 'REQ-WORKBOOK-BINDING', 'kind': 'workbook_binding',
         'requirement': 'Use the confirmed exact-task sources, environment and immutable complete reference snapshot.'},
        {'id': 'REQ-OWNED-TRANSLATIONS', 'kind': 'owned_translations',
         'requirement': 'Preserve complete owned translation identities and independent groups; qualify every generated row.'},
    ]


def load_context(blueprint, baseline_path, contract):
    context = blueprint.get(CONTEXT)
    expected = {'schemaVersion', 'environment', 'projectRoot', 'snapshot', 'template', 'baselineSha256'}
    if (not isinstance(context, dict) or set(context) - {'reverseOf','reverseOrigin'} != expected
            or context['schemaVersion'] != SCHEMA or {'reverseOf','reverseOrigin'}<=set(context)):
        raise ValueError('Blueprint lacks its exact workbook business context.')
    root = safe(context['projectRoot'])
    if not root.is_dir():
        raise ValueError('Selected project root is unavailable.')
    for name in ['snapshot', 'template']:
        ref = context[name]
        if not isinstance(ref, dict) or set(ref) != {'path', 'sha256'}:
            raise ValueError('Malformed protocol artifact binding.')
        p = safe(ref['path'], root)
        if not p.is_file() or intake.digest(p) != ref['sha256']:
            raise ValueError('Bound protocol artifact changed: ' + name)
    baseline_path = safe(baseline_path, root)
    if intake.digest(baseline_path) != context['baselineSha256']:
        raise ValueError('Protocol baseline differs from the confirmed business context.')
    snapshot = read(context['snapshot']['path'])
    for ref in snapshot.get('source_refs', []):
        safe(ref.get('path', ''), root)
    profile = snapshot.get('translation_verification')
    if isinstance(profile, dict):
        for ref in profile.get('source_refs', []):
            safe(ref.get('path', ''), root)
    model = model_from(blueprint)
    checks = intake.preflight(model, snapshot, context['environment'])
    if checks['status'] != 'ready_for_design_review':
        raise ValueError('Workbook lookup/input preflight blocked: ' + json.dumps(checks['issues']))
    _, template, baseline = business.sources(context['template']['path'], baseline_path, snapshot, context['environment'])
    if contract != mechanical._load_contract(mechanical._default_contract_path()):
        raise ValueError('Protocol contract differs from the selected task contract.')
    mechanical._validate_blueprint(contract, blueprint, baseline)
    for op, resolved in zip(blueprint['operations'], checks['resolved_rows']):
        if op['action'] != resolved['operation'] or business.key(op['targetKey'], business.KEYS[business.CODE]) != business.key(resolved['identity'], business.KEYS[business.CODE]):
            raise ValueError('Operation identity or lifecycle differs from current destination evidence.')
    if len(blueprint['operations']) != len(checks['resolved_rows']):
        raise ValueError('Operation and workbook row populations differ.')
    if 'reverseOrigin' in context:
        reverse_proof(contract,blueprint,context,baseline)
    return context, snapshot, model, checks, template, baseline


def normalize(contract, template_path, baseline_path, request_path, design_path, snapshot_path, environment, project_root, design_value=None):
    root = safe(project_root)
    for p in [template_path, baseline_path, request_path, design_path, snapshot_path]:
        safe(p, root)
    design = read(design_path) if design_value is None else copy.deepcopy(design_value)
    allowed = {'operations', 'resolvedScope', 'explicitDefaults', 'preservedValues', 'prerequisites', 'warnings', 'evidenceUnresolvedUpdateOverrides'}
    if not isinstance(design, dict) or set(design) - allowed:
        raise ValueError('Design contains unknown fields or unsupported parent input.')
    if CONTEXT in design or design.get('evidenceUnresolvedUpdateOverrides'):
        raise ValueError('Input design cannot supply trusted context or field-policy overrides.')
    blueprint = mechanical._normalized_blueprint(contract, design)
    blueprint[CONTEXT] = {'schemaVersion': SCHEMA, 'environment': environment, 'projectRoot': str(root),
                          'snapshot': {'path': str(safe(snapshot_path)), 'sha256': intake.digest(snapshot_path)},
                          'template': {'path': str(safe(template_path)), 'sha256': intake.digest(template_path)},
                          'baselineSha256': intake.digest(baseline_path)}
    context, snapshot, model, checks, template, baseline = load_context(blueprint, baseline_path, contract)
    # Exercise source/baseline agreement and translation ownership now as well as
    # on every later build. The resulting bytes are deliberately not persisted.
    business.build(model, snapshot, template_path, baseline_path, environment)
    reqs = requirements(contract, blueprint)
    preview = {'schemaVersion': SCHEMA, 'task': blueprint['task'], 'requestSha256': intake.digest(request_path),
               'designSha256': design_sha(blueprint), 'baselineSha256': baseline.archive_sha256,
               'operations': blueprint['operations'], 'explicitDefaults': blueprint.get('explicitDefaults', []),
               'preservedValues': blueprint.get('preservedValues', []), 'prerequisites': blueprint.get('prerequisites', []),
               'warnings': blueprint.get('warnings', []), 'destinationPreflight': checks['status'],
               'executionAuthorized': False}
    return blueprint, preview, reqs


def bound(contract, baseline_path, blueprint_path, requirements_path):
    blueprint = read(blueprint_path)
    reqs = read(requirements_path)
    if reqs != requirements(contract, blueprint):
        raise ValueError('Requirements differ from the complete deterministic business contract.')
    values = load_context(blueprint, baseline_path, contract)
    for p in [blueprint_path, requirements_path]:
        safe(p, values[0]['projectRoot'])
    return blueprint, reqs, values


def normalize_reverse(contract,template_path,current_path,snapshot_path,environment,project_root,
                      origin_path,expected_origin_sha):
    """Derive a reviewable reverse design without serializing any candidate ZIP."""
    root=safe(project_root)
    for p in [template_path,current_path,snapshot_path,origin_path]:safe(p,root)
    origin,operations=reverse_origin.load(origin_path,expected_origin_sha,root,environment,contract,FIELD_MAP)
    blueprint=mechanical._normalized_blueprint(contract,{
        'operations':operations,'resolvedScope':{'rollbackOfDesignSha256':origin['forward']['designSha256']}})
    blueprint[CONTEXT]={'schemaVersion':SCHEMA,'environment':environment,'projectRoot':str(root),
                        'snapshot':{'path':str(safe(snapshot_path)),'sha256':intake.digest(snapshot_path)},
                        'template':{'path':str(safe(template_path)),'sha256':intake.digest(template_path)},
                        'baselineSha256':intake.digest(current_path),
                        'reverseOrigin':{'path':str(safe(origin_path)),'sha256':expected_origin_sha}}
    _,_,_,checks,_,_=load_context(blueprint,current_path,contract)
    reqs=requirements(contract,blueprint)
    preview={'schemaVersion':SCHEMA,'task':blueprint['task'],'requestSha256':expected_origin_sha,
             'designSha256':design_sha(blueprint),'baselineSha256':intake.digest(current_path),
             'operations':blueprint['operations'],'explicitDefaults':blueprint.get('explicitDefaults',[]),
             'preservedValues':blueprint.get('preservedValues',[]),'prerequisites':blueprint.get('prerequisites',[]),
             'warnings':blueprint.get('warnings',[]),'destinationPreflight':checks['status'],
             'rollbackOfDesignSha256':origin['forward']['designSha256'],
             'reverseOriginReceipt':dict(blueprint[CONTEXT]['reverseOrigin']),
             'candidateGenerated':False,'executionAuthorized':False}
    return blueprint,preview,reqs


def automatic_rows(model, snapshot, baseline, environment):
    if not any(r['operation'] == 'create' for r in intake.preflight(model, snapshot, environment)['resolved_rows']):
        return []
    path = Path(__file__).resolve().with_name('translation_verification.py')
    if not path.is_file() or path.is_symlink():
        raise ValueError('CREATE generated-translation policy and fresh installed-language evidence are unqualified.')
    # Fixed task-owned sibling, never a path supplied by a workbook or snapshot.
    spec = importlib.util.spec_from_file_location('_product_codes_translation_verification', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rows = module.anticipated_translations(model, snapshot, baseline, environment)
    if not isinstance(rows, list) or not rows:
        raise ValueError('CREATE requires a complete nonempty anticipated translation inventory.')
    return rows


def validate(contract, template_path, baseline_path, blueprint_path, requirements_path, candidate_path):
    blueprint, reqs, (context, snapshot, model, checks, template, baseline) = bound(contract, baseline_path, blueprint_path, requirements_path)
    if intake.digest(safe(template_path, context['projectRoot'])) != context['template']['sha256']:
        raise ValueError('Template differs from the confirmed business context.')
    safe(candidate_path, context['projectRoot'])
    proof = business.verify(model, snapshot, template_path, baseline_path, candidate_path, context['environment'])
    warnings = list(blueprint.get('warnings', []))
    try:
        anticipated = automatic_rows(model, snapshot, baseline, context['environment'])
    except ValueError as exc:
        anticipated = []
        warnings.append({'code': 'AUTOMATIC_TRANSLATION_SCOPE_UNQUALIFIED', 'message': str(exc)})
    result = {'schemaVersion': SCHEMA, 'status': 'PASS', 'task': contract['task'],
            'candidateSha256': intake.digest(candidate_path), 'baselineSha256': baseline.archive_sha256,
            'templateSha256': template.archive_sha256, 'designSha256': design_sha(blueprint),
            'schemaFingerprint': mechanical._schema_fingerprint(contract, template),
            'requirementIds': [r['id'] for r in reqs], 'errors': [], 'warnings': warnings, 'unresolvedWarnings': warnings,
            'memberInventory': template.member_names, 'rowCounts': proof['row_counts'],
            'anticipatedTranslationCount': len(anticipated), 'readyForLiveE2E': not warnings,
            'validationScope': 'offline workbook candidate; unresolved warnings block the live handoff',
            'businessSummary': {'operations': blueprint['operations'], 'explicitDefaults': blueprint.get('explicitDefaults', []),
                                'preservedValues': blueprint.get('preservedValues', []),
                                'scope': 'Code-only workbook serializer and independently verified owned translations.'},
            'executionAuthorized': False}
    if 'reverseOf' in context or 'reverseOrigin' in context:
        result['reverseUpdateProof'] = reverse_proof(contract, blueprint, context, baseline)
    if 'reverseOrigin' in context:
        result['reverseOriginReceipt']=dict(context['reverseOrigin'])
    if not warnings:
        candidate = mechanical._read_package(Path(candidate_path), contract)
        plan = sealed.prepare(contract, blueprint, reqs, context, snapshot, template, baseline,
                              candidate, anticipated, design_sha(blueprint), requirements_path)
        result['verificationPlan'] = plan
        result['verificationPlanSha256'] = sealed.sha(plan)
    else:
        result['verificationPlanStatus'] = 'BLOCKED_UNRESOLVED_WARNINGS'
    return result


def build(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path):
    blueprint, reqs, (context, snapshot, model, checks, template, baseline) = bound(contract, baseline_path, blueprint_path, requirements_path)
    if intake.digest(safe(template_path, context['projectRoot'])) != context['template']['sha256']:
        raise ValueError('Template differs from the confirmed business context.')
    new_outputs([output_path], context['projectRoot'], [template_path, baseline_path, blueprint_path, requirements_path, context['snapshot']['path']])
    data, _ = business.build(model, snapshot, template_path, baseline_path, context['environment'])
    _publish_artifact_files({Path(output_path): data})
    return validate(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path)


def determinism(contract, template_path, baseline_path, blueprint_path, requirements_path):
    blueprint, reqs, (context, snapshot, model, checks, template, baseline) = bound(contract, baseline_path, blueprint_path, requirements_path)
    if intake.digest(safe(template_path, context['projectRoot'])) != context['template']['sha256']:
        raise ValueError('Template differs from the confirmed business context.')
    if 'reverseOf' in context:
        reverse_proof(contract, blueprint, context, baseline)
    first, _ = business.build(model, snapshot, template_path, baseline_path, context['environment'])
    second, _ = business.build(model, snapshot, template_path, baseline_path, context['environment'])
    if first != second:
        raise ValueError('Repeated workbook builds differ.')
    sha = hashlib.sha256(first).hexdigest()
    return {'schemaVersion': SCHEMA, 'status': 'PASS', 'deterministic': True, 'identical': True,
            'firstSha256': sha, 'secondSha256': sha, 'candidateSha256': sha, 'designSha256': design_sha(blueprint)}


def equal(field, left, right):
    if field in {'StartDateActive', 'EndDateActive'}:
        return business.import_date(left) == business.import_date(right)
    return left == right


def reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path):
    blueprint, reqs, (context, snapshot, model, checks, template, baseline) = bound(contract, baseline_path, blueprint_path, requirements_path)
    validation = validate(contract, context['template']['path'], baseline_path, blueprint_path, requirements_path, candidate_path)
    persisted = mechanical._read_package(safe(export_path, context['projectRoot']), contract)
    business.validate_metadata(persisted, contract)
    if persisted.metadata.get('ProcessEnv') != context['environment']:
        raise ValueError('Fresh verification export environment differs from the confirmed context.')
    mechanical._validate_source_pair(contract, template, persisted)
    candidate = mechanical._read_package(Path(candidate_path), contract)
    entities = mechanical._entity_map(contract)
    # Reject duplicate full keys even in rows outside the request.
    indexes = {name: {role: mechanical._row_index(package, entity)
                     for role, package in [('baseline', baseline), ('candidate', candidate), ('persisted', persisted)]}
               for name, entity in entities.items()}
    differences = []
    expected = {name: {key: dict(row) for key, row in group['baseline'].items()} for name, group in indexes.items()}
    for name, group in indexes.items():
        for key,row in group['candidate'].items():
            incoming=dict(row)
            if name==business.CODE and key in group['baseline']:
                incoming['UpdateStartDate']=group['baseline'][key]['UpdateStartDate']
            expected[name][key]=incoming
    projections = export_projections.anticipated_module_ids(model, snapshot, baseline, context['environment'])
    projected_rows = {name: list(rows.values()) for name, rows in expected.items()}
    export_projections.apply(projected_rows, projections, contract)
    generated = automatic_rows(model, snapshot, baseline, context['environment'])
    tl_entity = entities[business.CODE_TL]
    generated_keys = set()
    for row in generated:
        if not isinstance(row, dict) or set(row) != set(tl_entity['headers']):
            raise ValueError('Anticipated translation row differs from the exact entity schema.')
        key = mechanical._row_key(tl_entity, row)
        if key in generated_keys or key in expected[business.CODE_TL]:
            raise ValueError('Duplicate or pre-existing anticipated translation identity.')
        generated_keys.add(key)
        expected[business.CODE_TL][key] = row
    source_languages = {}
    for name, rows in expected.items():
        entity = entities[name]
        for key, wanted in rows.items():
            actual = indexes[name]['persisted'].get(key)
            if actual is None:
                differences.append({'entity': name, 'key': list(key), 'field': '*', 'reason': 'missing expected row'})
                continue
            for field in entity['headers']:
                if field in entity['auditFields']:
                    continue
                value = wanted[field]
                observed = actual[field]
                if isinstance(value, dict):
                    if name != business.CODE_TL or field != 'SourceLang' or set(value) != {'kind', 'allowed'} or value['kind'] != 'installed-uniform-source-language' or not isinstance(value['allowed'], list) or not value['allowed']:
                        raise ValueError('Unsupported generated-value predicate.')
                    parent = tuple(actual.get(business.CODE + '.' + k, '') for k in business.KEYS[business.CODE])
                    prior = source_languages.setdefault(parent, observed)
                    passed = observed in value['allowed'] and observed == prior
                else:
                    passed = equal(field, value, observed)
                if not passed:
                    differences.append({'entity': name, 'key': list(key), 'field': field, 'expected': value, 'actual': observed})
    for name, group in indexes.items():
        for key in group['persisted'].keys() - expected[name].keys():
            differences.append({'entity': name, 'key': list(key), 'field': '*', 'reason': 'unexpected persisted row'})
    matrix = []
    operations = {op['id']: op for op in blueprint['operations']}
    for req in reqs:
        kind = req['kind']
        selected = differences
        if kind in {'target', 'value', 'candidate_context', 'preserve_target'}:
            op = operations[req['operationId']]
            key = mechanical._target_tuple(entities[op['entity']], op['targetKey'])
            actual = indexes[op['entity']]['persisted'].get(key)
            if kind == 'target':
                selected = [] if actual is not None else [{'reason': 'missing target'}]
            elif kind in {'value', 'candidate_context'}:
                field = req['field']
                selected = [] if actual is not None and equal(field, str(req['requestedValue']), actual[field]) else [{'field': field, 'reason': 'requested value mismatch'}]
            else:
                selected = [d for d in differences if d['entity'] == op['entity'] and tuple(d['key']) == key and d['field'] not in op['values']]
        elif kind == 'owned_translations':
            selected = [d for d in differences if d['entity'] == business.CODE_TL]
        elif kind == 'workbook_binding':
            selected = []
        matrix.append({'requirementId': req['id'], 'requirement': req['requirement'],
                       'requested': req.get('requestedValue', 'complete scoped preservation'),
                       'candidate': 'independently verified workbook candidate',
                       'persisted': 'matched' if not selected else selected,
                       'passed': not selected})
    return {'schemaVersion': SCHEMA, 'status': 'PASS' if not differences else 'FAIL', 'task': contract['task'],
            'baselineSha256': baseline.archive_sha256, 'candidateSha256': candidate.archive_sha256,
            'exportSha256': persisted.archive_sha256, 'designSha256': design_sha(blueprint),
            'requirementMatrix': matrix, 'mismatchCount': sum(not r['passed'] for r in matrix),
            'differences': differences, 'errors': [],
            'exportProjectionObservations': export_projections.observations(projections, persisted.rows[business.CODE]),
            'executionAuthorized': False}


def reverse_values(contract, forward, before, current):
    """Derive, rather than trust, the exact representable reverse operations."""
    mechanical._validate_blueprint(contract, forward, before)
    operations = []
    entity = mechanical._entity_map(contract)[business.CODE]
    originals = mechanical._row_index(before, entity)
    present = mechanical._row_index(current, entity)
    for op in forward['operations']:
        if op['entity'] != business.CODE or op['action'] != 'update':
            raise ValueError('Reverse generation supports code updates only; no CREATE deletion.')
        identity = mechanical._target_tuple(entity, op['targetKey'])
        old, actual = originals.get(identity), present.get(identity)
        if old is None or actual is None:
            raise ValueError('Reverse requires the exact original and fresh current target.')
        values = {}
        for field, after in op['values'].items():
            if field not in FIELD_MAP or not equal(field, str(after), actual[field]):
                raise ValueError('Fresh current before-value differs from the forward change: ' + field)
            value = mechanical._rollback_field_value(entity, field, old[field])
            if value == '':
                raise ValueError('Reverse would require an unsupported explicit clear: ' + field)
            values[field] = value
        operations.append({'id': 'RB-' + op['id'], 'action': 'update', 'entity': business.CODE,
                           'targetKey': dict(op['targetKey']), 'values': values,
                           'preserveOtherValues': True, 'preserveUnspecifiedRows': True})
    return operations


def reverse_proof(contract, blueprint, context, current):
    if 'reverseOrigin' in context:
        ref=context['reverseOrigin']
        if not isinstance(ref,dict) or set(ref)!={'path','sha256'}:
            raise ValueError('Malformed governing reverse-origin reference.')
        origin,operations=reverse_origin.load(ref['path'],ref['sha256'],context['projectRoot'],
                                              context['environment'],contract,FIELD_MAP)
        if blueprint['operations']!=operations:
            raise ValueError('Reverse operations differ from the governing sealed origin.')
        reverse_origin.verify_current(origin,current,contract,equal)
        return reverse_origin.proof(origin,operations,current.archive_sha256)
    refs = context.get('reverseOf')
    if not isinstance(refs, dict) or set(refs) != {'before', 'forwardBlueprint', 'forwardRequirements', 'forwardCandidate'}:
        raise ValueError('Reverse blueprint lacks complete original forward artifact bindings.')
    for ref in refs.values():
        if not isinstance(ref, dict) or set(ref) != {'path', 'sha256'} or intake.digest(safe(ref['path'], context['projectRoot'])) != ref['sha256']:
            raise ValueError('Bound forward restoration artifact changed.')
    forward, reqs, (old_context, old_snapshot, old_model, checks, template, before) = bound(
        contract, refs['before']['path'], refs['forwardBlueprint']['path'], refs['forwardRequirements']['path'])
    if 'reverseOf' in old_context:
        raise ValueError('Nested reverse histories require separate explicit qualification.')
    business.verify(old_model, old_snapshot, old_context['template']['path'], refs['before']['path'],
                    refs['forwardCandidate']['path'], context['environment'])
    expected = reverse_values(contract, forward, before, current)
    if blueprint['operations'] != expected:
        raise ValueError('Reverse operations differ from the independently derived exact restoration.')
    return {'schemaVersion': 'fscr-public-reverse-update-proof-v1', 'restorationVerified': True,
            'forwardDesignSha256': design_sha(forward), 'forwardBlueprintSha256': refs['forwardBlueprint']['sha256'],
            'beforeSha256': refs['before']['sha256'], 'forwardCandidateSha256': refs['forwardCandidate']['sha256'],
            'currentSha256': current.archive_sha256,
            'reverseOperationsSha256': hashlib.sha256(json.dumps(blueprint['operations'], sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()}


def rollback(contract, template_path, before_path, current_path, forward_blueprint_path,
             forward_requirements_path, forward_candidate_path,
             snapshot_path, environment, project_root, blueprint_output, requirements_output,
             preview_output, output_path):
    """Prepare only representable exact-field reverse updates from fresh sources."""
    for p in [template_path, before_path, current_path, forward_blueprint_path, forward_requirements_path, forward_candidate_path, snapshot_path]:
        safe(p, project_root)
    new_outputs([blueprint_output, requirements_output, preview_output, output_path], project_root,
                [template_path, before_path, current_path, forward_blueprint_path, forward_requirements_path, forward_candidate_path, snapshot_path])
    forward = read(forward_blueprint_path)
    if forward.get(CONTEXT, {}).get('baselineSha256') != intake.digest(before_path):
        raise ValueError('Reverse preimage differs from the original forward baseline binding.')
    before = mechanical._read_package(Path(before_path), contract)
    current = mechanical._read_package(Path(current_path), contract)
    for package in [before, current]:
        business.validate_metadata(package, contract)
        if package.metadata.get('ProcessEnv') != environment:
            raise ValueError('Reverse source environment mismatch.')
    if before.metadata.get('ProcessRelease') != current.metadata.get('ProcessRelease'):
        raise ValueError('Reverse sources must use the same Fusion release.')
    operations = reverse_values(contract, forward, before, current)
    source_sha = design_sha(forward)
    design = {'operations': operations, 'resolvedScope': {'rollbackOfDesignSha256': source_sha}}
    bp, preview, reqs = normalize(contract, template_path, current_path, forward_blueprint_path,
                                   forward_blueprint_path, snapshot_path, environment, project_root,
                                   design_value=design)
    bp[CONTEXT]['reverseOf'] = {name: {'path': str(safe(path, project_root)), 'sha256': intake.digest(path)}
                               for name, path in [('before', before_path), ('forwardBlueprint', forward_blueprint_path),
                                                  ('forwardRequirements', forward_requirements_path), ('forwardCandidate', forward_candidate_path)]}
    reverse_proof(contract, bp, bp[CONTEXT], current)
    preview['designSha256'] = design_sha(bp)
    preview['rollbackOfDesignSha256'] = source_sha
    preview['rollbackScope'] = 'Restore exactly the forward update fields; preserve fresh current unrelated values.'
    write(blueprint_output, bp); write(requirements_output, reqs); write(preview_output, preview)
    result = build(contract, template_path, current_path, blueprint_output, requirements_output, output_path)
    result['rollbackOfDesignSha256'] = source_sha
    result['reverseBlueprintSha256'] = design_sha(bp)
    result['restorationScope'] = operations
    result['preview'] = str(preview_output)
    return result


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ['manifest', 'normalize', 'normalize-reverse', 'build', 'validate', 'determinism', 'reconcile', 'rollback', 'check-verification-plan', 'reconcile-from-plan']:
        p = sub.add_parser(name)
        p.add_argument('--contract', type=Path, default=mechanical._default_contract_path())
        p.add_argument('--report', type=Path)
        if name in {'check-verification-plan', 'reconcile-from-plan'}:
            p.add_argument('--validation-report', type=Path, required=True)
            p.add_argument('--expected-validation-report-sha256', required=True)
            if name == 'reconcile-from-plan':
                p.add_argument('--export', type=Path, required=True)
            continue
        if name == 'manifest':
            p.add_argument('--package', type=Path, required=True)
            p.add_argument('--environment', required=True)
            p.add_argument('--base-url', required=True)
            p.add_argument('--template-only', type=mechanical._bool_arg, required=True)
            continue
        if name == 'rollback':
            p.add_argument('--before', type=Path, required=True)
            p.add_argument('--current', type=Path, required=True)
            p.add_argument('--forward-blueprint', type=Path, required=True)
            p.add_argument('--forward-requirements', type=Path, required=True)
            p.add_argument('--forward-candidate', type=Path, required=True)
        else:
            p.add_argument('--baseline', type=Path, required=True)
        if name != 'reconcile':
            p.add_argument('--template', type=Path, required=True)
        if name in {'normalize', 'normalize-reverse', 'rollback'}:
            p.add_argument('--snapshot', type=Path, required=True)
            p.add_argument('--environment', required=True)
            p.add_argument('--project-root', type=Path, required=True)
            p.add_argument('--blueprint-output', type=Path, required=True)
            p.add_argument('--requirements-output', type=Path, required=True)
        if name == 'normalize':
            p.add_argument('--request', type=Path, required=True)
            p.add_argument('--design', type=Path, required=True)
            p.add_argument('--preview-output', type=Path, required=True)
        elif name == 'normalize-reverse':
            p.add_argument('--origin-receipt',type=Path,required=True)
            p.add_argument('--expected-origin-receipt-sha256',required=True)
            p.add_argument('--preview-output',type=Path,required=True)
        elif name == 'rollback':
            p.add_argument('--preview-output', type=Path)
        elif name != 'rollback':
            p.add_argument('--blueprint', type=Path, required=True)
            p.add_argument('--requirements', type=Path, required=True)
        if name in {'build', 'rollback'}:
            p.add_argument('--output', type=Path, required=True)
        if name == 'validate':
            p.add_argument('--package', type=Path, required=True)
        if name == 'reconcile':
            p.add_argument('--candidate', type=Path, required=True)
            p.add_argument('--export', type=Path, required=True)
    return parser.parse_args(argv)


def main(argv=None):
    try:
        a = parse_args(argv)
        contract = mechanical._load_contract(a.contract)
        if a.report:
            if a.command in {'check-verification-plan', 'reconcile-from-plan'}:
                _, plan = sealed.read_report(a.validation_report, a.expected_validation_report_sha256, contract,
                                             for_approval=a.command == 'check-verification-plan')
                root = plan['projectRoot']
            else:
                root = a.project_root if hasattr(a, 'project_root') else read(a.blueprint)[CONTEXT]['projectRoot'] if hasattr(a, 'blueprint') else Path(a.report).parent
            new_outputs([a.report] + ([a.output] if hasattr(a, 'output') else []), root)
        if a.command == 'manifest':
            result = mechanical.normalized_manifest(contract, a.package, a.environment, a.base_url, a.template_only)
        elif a.command == 'check-verification-plan':
            report, plan = sealed.read_report(a.validation_report, a.expected_validation_report_sha256, contract, for_approval=True)
            result = {'schemaVersion': sealed.SCHEMA, 'status': 'PASS', 'approvalDeadline': plan['approvalDeadline'],
                      'validationReportSha256': a.expected_validation_report_sha256,
                      'verificationPlanSha256': report['verificationPlanSha256'],
                      'authority': 'Deadline/integrity check only; no design, retention or import approval.',
                      'executionAuthorized': False}
        elif a.command == 'reconcile-from-plan':
            result = sealed.reconcile(contract, a.validation_report, a.expected_validation_report_sha256, a.export)
        elif a.command == 'normalize':
            new_outputs([a.blueprint_output, a.preview_output, a.requirements_output, a.report], a.project_root,
                        [a.template, a.baseline, a.request, a.design, a.snapshot])
            bp, preview, reqs = normalize(contract, a.template, a.baseline, a.request, a.design, a.snapshot, a.environment, a.project_root)
            write(a.blueprint_output, bp); write(a.preview_output, preview); write(a.requirements_output, reqs)
            result = {'schemaVersion': SCHEMA, 'status': 'PASS', 'designSha256': design_sha(bp), 'preview': preview}
        elif a.command == 'normalize-reverse':
            new_outputs([a.blueprint_output,a.preview_output,a.requirements_output,a.report],a.project_root,
                        [a.template,a.baseline,a.snapshot,a.origin_receipt])
            bp,preview,reqs=normalize_reverse(contract,a.template,a.baseline,a.snapshot,a.environment,a.project_root,
                                              a.origin_receipt,a.expected_origin_receipt_sha256)
            write(a.blueprint_output,bp);write(a.preview_output,preview);write(a.requirements_output,reqs)
            result={'schemaVersion':SCHEMA,'status':'PASS','designSha256':design_sha(bp),'preview':preview,
                    'candidateGenerated':False,'executionAuthorized':False}
        elif a.command == 'build':
            result = build(contract, a.template, a.baseline, a.blueprint, a.requirements, a.output)
        elif a.command == 'validate':
            result = validate(contract, a.template, a.baseline, a.blueprint, a.requirements, a.package)
        elif a.command == 'determinism':
            result = determinism(contract, a.template, a.baseline, a.blueprint, a.requirements)
        elif a.command == 'reconcile':
            result = reconcile(contract, a.baseline, a.candidate, a.blueprint, a.requirements, a.export)
        else:
            preview = a.preview_output or a.blueprint_output.with_name(a.blueprint_output.stem + '.preview.json')
            result = rollback(contract, a.template, a.before, a.current, a.forward_blueprint,
                              a.forward_requirements, a.forward_candidate,
                              a.snapshot, a.environment, a.project_root, a.blueprint_output,
                              a.requirements_output, preview, a.output)
        if a.report:
            if a.command not in {'check-verification-plan', 'reconcile-from-plan'}:
                root = a.project_root if hasattr(a, 'project_root') else read(a.blueprint)[CONTEXT]['projectRoot'] if hasattr(a, 'blueprint') else Path(a.report).parent
            new_outputs([a.report], root)
            write(a.report, result)
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result.get('status') in {'PASS', 'COMPLETED'} else 2
    except (ValueError, TypeError, KeyError, OSError, mechanical.AdapterError) as exc:
        print(json.dumps({'schemaVersion': SCHEMA, 'status': 'FAIL', 'errors': [{'code': 'BUSINESS_PROTOCOL_BLOCKED', 'message': str(exc)}], 'executionAuthorized': False}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
