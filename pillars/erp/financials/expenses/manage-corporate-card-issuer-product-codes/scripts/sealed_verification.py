"""Prepare expected state before approval; verify only a new export afterward.

The trusted input is the exact native validation report retained by the
governing controller. Its expected digest must come from that sealed reference,
never a newly calculated replacement for a missing or changed approval.
"""
import copy
import datetime as dt
import hashlib
import json
import re
from pathlib import Path

import fsm_task_adapter as mechanical
import build_import_candidate as business
from intake_workbook import digest
import export_projections

SCHEMA = 'product-codes-sealed-verification-plan-v1'
ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / 'references/generated-translations.json'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sha(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def safe(path, root=None):
    path = Path(path).absolute()
    if any(p.is_symlink() for p in [path, *path.parents]):
        raise ValueError('Sealed verification paths cannot contain links.')
    path = path.resolve()
    if root is not None and not path.is_relative_to(Path(root).resolve()):
        raise ValueError('Sealed verification path is outside the bound project.')
    return path


def expected_rows(contract, baseline, candidate, automatic, projections):
    result = {}
    for entity in contract['package']['entities']:
        name = entity['name']
        rows = {key: dict(row) for key, row in mechanical._row_index(baseline, entity).items()}
        for key,row in mechanical._row_index(candidate,entity).items():
            incoming=dict(row)
            if name==business.CODE and key in rows:
                # The serializer deliberately leaves this nonupdateable control
                # blank. It is not an instruction to change its baseline value.
                incoming['UpdateStartDate']=rows[key]['UpdateStartDate']
            rows[key]=incoming
        if name == business.CODE_TL:
            for row in automatic:
                if not isinstance(row, dict) or set(row) != set(entity['headers']):
                    raise ValueError('Automatic verification rows differ from the exact schema.')
                key = mechanical._row_key(entity, row)
                if key in rows:
                    raise ValueError('Automatic verification identity already exists or is duplicated.')
                rows[key] = copy.deepcopy(row)
        result[name] = [rows[key] for key in sorted(rows)]
    export_projections.apply(result, projections, contract)
    return result


def prepare(contract, blueprint, requirements, context, snapshot, template, baseline, candidate,
            automatic, design_sha, requirements_path):
    """Called only after real workbook preflight and independent candidate proof."""
    captured = dt.datetime.fromisoformat(snapshot['captured_at'])
    now = dt.datetime.now(dt.timezone.utc)
    if captured.tzinfo is None or not -60 <= (now-captured).total_seconds() <= 3600:
        raise ValueError('Verification-plan preparation requires fresh reference evidence.')
    from product_codes_protocol import model_from
    projections = export_projections.anticipated_module_ids(model_from(blueprint), snapshot, baseline, context['environment'])
    plan = {
        'schemaVersion': SCHEMA, 'task': contract['task'], 'environment': context['environment'],
        'projectRoot': context['projectRoot'], 'release': baseline.metadata['ProcessRelease'],
        'schemaFingerprint': mechanical._schema_fingerprint(contract, template),
        'contractSha256': digest(mechanical._default_contract_path()), 'policySha256': digest(POLICY),
        'projectionPolicySha256': export_projections.policy_sha256(),
        'baselineSha256': baseline.archive_sha256, 'templateSha256': template.archive_sha256,
        'candidateSha256': candidate.archive_sha256, 'designSha256': design_sha,
        'requirementsSha256': digest(requirements_path), 'requirementsContentSha256': sha(requirements),
        'snapshotSha256': context['snapshot']['sha256'],
        'preparedAt': now.isoformat(), 'referenceCapturedAt': captured.isoformat(),
        'approvalDeadline': (captured+dt.timedelta(hours=1)).isoformat(),
        'preparationProcessIds': {'baseline': baseline.metadata.get('ESSRequestId'),
                                  'template': template.metadata.get('ESSRequestId')},
        'operations': copy.deepcopy(blueprint['operations']), 'requirements': copy.deepcopy(requirements),
        'expectedRows': expected_rows(contract, baseline, candidate, automatic, projections),
        'exportProjections': projections,
        'sourceDigestProvenance': {'baseline': baseline.archive_sha256, 'template': template.archive_sha256,
                                   'candidate': candidate.archive_sha256, 'snapshot': context['snapshot']['sha256'],
                                   'referenceReads': [r['sha256'] for r in snapshot.get('source_refs', [])],
                                   'languageReads': [r['sha256'] for r in snapshot.get('translation_verification', {}).get('source_refs', [])]},
        'authority': 'Preapproval expected state only. The governing controller must retain this entire native report by immutable hash; no import or retention approval is granted.'}
    return plan


def read_report(path, expected_report_sha, contract, for_approval=False, now=None):
    """Read retained JSON and current code contracts; never historical inputs."""
    if contract != mechanical._load_contract(mechanical._default_contract_path()):
        raise ValueError('Provided contract differs from the exact manifest-bound task contract.')
    path = safe(path)
    if not isinstance(expected_report_sha, str) or not re.fullmatch('[0-9a-f]{64}', expected_report_sha) or digest(path) != expected_report_sha:
        raise ValueError('Native validation report differs from the actual controller-sealed digest. Do not recalculate a replacement digest.')
    report = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(report, dict):
        raise ValueError('Retained native validation report must be an object.')
    plan = report.get('verificationPlan')
    required = {'schemaVersion', 'task', 'environment', 'projectRoot', 'release', 'schemaFingerprint',
                'contractSha256', 'policySha256', 'projectionPolicySha256', 'baselineSha256', 'templateSha256', 'candidateSha256',
                'designSha256', 'requirementsSha256', 'requirementsContentSha256', 'snapshotSha256',
                'preparedAt', 'referenceCapturedAt', 'approvalDeadline', 'preparationProcessIds',
                'operations', 'requirements', 'expectedRows', 'exportProjections', 'sourceDigestProvenance', 'authority'}
    if not isinstance(plan, dict) or set(plan) != required or plan['schemaVersion'] != SCHEMA or report.get('verificationPlanSha256') != sha(plan):
        raise ValueError('Native report has a missing, malformed or changed verification plan.')
    safe(path, plan['projectRoot'])
    if (report.get('status') != 'PASS' or report.get('errors') or report.get('unresolvedWarnings')
            or report.get('readyForLiveE2E') is not True or plan['task'] != contract['task']
            or plan['contractSha256'] != digest(mechanical._default_contract_path())
            or plan['policySha256'] != digest(POLICY)
            or plan['projectionPolicySha256'] != export_projections.policy_sha256()
            or plan['schemaFingerprint'] != contract['package']['schemaFingerprint']):
        raise ValueError('Verification plan is unqualified or differs from the current task/contract/policy.')
    for key in ['contractSha256', 'policySha256', 'projectionPolicySha256', 'baselineSha256', 'templateSha256', 'candidateSha256',
                'designSha256', 'requirementsSha256', 'requirementsContentSha256', 'snapshotSha256']:
        if not isinstance(plan[key], str) or not re.fullmatch('[0-9a-f]{64}', plan[key]):
            raise ValueError('Sealed verification artifact digest is malformed: ' + key)
    provenance = plan['sourceDigestProvenance']
    if not isinstance(provenance, dict) or set(provenance) != {'baseline', 'template', 'candidate', 'snapshot', 'referenceReads', 'languageReads'}:
        raise ValueError('Sealed source digest provenance is malformed.')
    for role in ['baseline', 'template', 'candidate', 'snapshot']:
        if provenance[role] != plan[role+'Sha256']:
            raise ValueError('Sealed source digest provenance contradicts its artifact binding.')
    for role in ['referenceReads', 'languageReads']:
        values = provenance[role]
        if not isinstance(values, list) or any(not isinstance(v, str) or not re.fullmatch('[0-9a-f]{64}', v) for v in values):
            raise ValueError('Sealed raw source digest provenance is malformed.')
    if not isinstance(plan['operations'],list) or any(not isinstance(o,dict) for o in plan['operations']):
        raise ValueError('Sealed operations must be an exact operation list.')
    if not provenance['referenceReads'] or (any(o.get('action') == 'create' for o in plan['operations']) and not provenance['languageReads']):
        raise ValueError('Sealed source digest provenance lacks required qualification reads.')
    for key in ['baselineSha256', 'templateSha256', 'candidateSha256', 'designSha256']:
        if plan[key] != report.get(key) or not isinstance(plan[key], str) or not re.fullmatch('[0-9a-f]{64}', plan[key]):
            raise ValueError('Sealed report and expected-state source bindings differ.')
    if sha(plan['requirements']) != plan['requirementsContentSha256'] or [r['id'] for r in plan['requirements']] != report.get('requirementIds'):
        raise ValueError('Sealed verification requirements differ from the native report.')
    # The requirement model is regenerated from the captured operations, not
    # accepted merely because a supplied list happens to be nonempty.
    from product_codes_protocol import requirements as expected_requirements
    blueprint = {'task': {'name': contract['task']['name'], 'code': contract['task']['code']},
                 'operations': plan['operations']}
    mechanical._validate_blueprint(contract, blueprint)
    if plan['requirements'] != expected_requirements(contract, blueprint):
        raise ValueError('Sealed requirement model is incomplete or inconsistent with its operations.')
    if set(plan['expectedRows']) != {e['name'] for e in contract['package']['entities']}:
        raise ValueError('Sealed verification entity inventory differs from the exact task.')
    for entity in contract['package']['entities']:
        rows = plan['expectedRows'][entity['name']]
        if not isinstance(rows, list) or any(not isinstance(r, dict) or set(r) != set(entity['headers']) for r in rows):
            raise ValueError('Sealed expected row/header contract is malformed.')
        keys = [mechanical._row_key(entity, row) for row in rows]
        if len(keys) != len(set(keys)):
            raise ValueError('Sealed expected row identities are duplicated.')
    if not isinstance(plan['exportProjections'], list):
        raise ValueError('Sealed export projections must be an exact list.')
    # Reconstruct the literal candidate side for the narrow projection guard;
    # source snapshot/ZIPs are never reopened after approval.
    original_rows = copy.deepcopy(plan['expectedRows'])
    creates = {business.key(op['targetKey'], business.KEYS[business.CODE]) for op in plan['operations'] if op['action']=='create' and op['entity']==business.CODE}
    if len(plan['exportProjections']) != 2*len(creates):
        raise ValueError('Sealed CREATE projection population differs from the requested code creates.')
    for projection in plan['exportProjections']:
        if not isinstance(projection,dict) or not isinstance(projection.get('targetKey'),dict):
            raise ValueError('Malformed sealed export projection.')
        identity=business.key(projection['targetKey'],business.KEYS[business.CODE])
        if identity not in creates:raise ValueError('Export projection targets an unrequested or existing code.')
        matches=[r for r in original_rows[business.CODE] if business.key(r,business.KEYS[business.CODE])==identity]
        field=projection.get('field')
        if field not in {'ModuleId','UpdateStartDate'} or len(matches)!=1 or matches[0].get(field)!=projection.get('expectedExportValue'):
            raise ValueError('Sealed projected postimage differs from its source-bound expectation.')
        matches[0][field]=''
    export_projections.apply(original_rows,plan['exportProjections'],contract)
    captured, prepared, deadline = [dt.datetime.fromisoformat(plan[k]) for k in ['referenceCapturedAt', 'preparedAt', 'approvalDeadline']]
    now = now or dt.datetime.now(dt.timezone.utc)
    if any(t.tzinfo is None for t in [captured, prepared, deadline, now]) or deadline != captured+dt.timedelta(hours=1) or not -60 <= (prepared-captured).total_seconds() <= 3600:
        raise ValueError('Sealed verification preparation chronology is invalid.')
    if for_approval and (now < prepared-dt.timedelta(seconds=60) or now > deadline):
        raise ValueError('Verification plan expired for approval; requalify before sealing or requesting approval.')
    return report, plan


def compare(contract, plan, persisted):
    """Independently compare fresh readback with the complete sealed inventory."""
    entities = mechanical._entity_map(contract)
    indexes = {name: mechanical._row_index(persisted, entity) for name, entity in entities.items()}
    expected = {name: {mechanical._row_key(entities[name], row): row for row in rows}
                for name, rows in plan['expectedRows'].items()}
    differences, source_languages = [], {}
    for name, rows in expected.items():
        entity = entities[name]
        for key, wanted in rows.items():
            actual = indexes[name].get(key)
            if actual is None:
                differences.append({'entity': name, 'key': list(key), 'field': '*', 'reason': 'missing expected row'})
                continue
            for field in entity['headers']:
                if field in entity['auditFields']:
                    continue
                value, observed = wanted[field], actual[field]
                if isinstance(value, dict):
                    if (name != business.CODE_TL or field != 'SourceLang' or set(value) != {'kind', 'allowed'}
                            or value['kind'] != 'installed-uniform-source-language'
                            or not isinstance(value['allowed'], list) or not value['allowed']
                            or any(not isinstance(v, str) or not v for v in value['allowed'])
                            or value['allowed'] != sorted(set(value['allowed']))):
                        raise ValueError('Unsupported sealed generated-value predicate.')
                    parent = tuple(actual.get(business.CODE+'.'+k, '') for k in business.KEYS[business.CODE])
                    passed = observed in value['allowed'] and observed == source_languages.setdefault(parent, observed)
                elif field in {'StartDateActive', 'EndDateActive'}:
                    passed = business.import_date(value) == business.import_date(observed)
                else:
                    passed = value == observed
                if not passed:
                    differences.append({'entity': name, 'key': list(key), 'field': field, 'expected': value, 'actual': observed})
        for key in indexes[name].keys()-rows.keys():
            differences.append({'entity': name, 'key': list(key), 'field': '*', 'reason': 'unexpected persisted row'})
    matrix, operations = [], {o['id']: o for o in plan['operations']}
    for req in plan['requirements']:
        selected = differences
        if req['kind'] in {'target', 'value', 'candidate_context', 'preserve_target'}:
            op = operations[req['operationId']]
            key = mechanical._target_tuple(entities[op['entity']], op['targetKey'])
            actual = indexes[op['entity']].get(key)
            if req['kind'] == 'target':
                selected = [] if actual is not None else [{'reason': 'missing target'}]
            elif req['kind'] in {'value', 'candidate_context'}:
                field = req['field'];want = str(req['requestedValue'])
                passed = actual is not None and ((business.import_date(want) == business.import_date(actual[field])) if field in {'StartDateActive', 'EndDateActive'} else want == actual[field])
                selected = [] if passed else [{'field': field, 'reason': 'requested value mismatch'}]
            else:
                selected = [d for d in differences if d['entity'] == op['entity'] and tuple(d['key']) == key and d['field'] not in op['values']]
        elif req['kind'] == 'owned_translations':
            selected = [d for d in differences if d['entity'] == business.CODE_TL]
        elif req['kind'] == 'workbook_binding':
            selected = []
        matrix.append({'requirementId': req['id'], 'requirement': req['requirement'],
                       'requested': req.get('requestedValue', 'complete scoped preservation'),
                       'candidate': 'independently verified and retained before approval',
                       'persisted': 'matched' if not selected else selected, 'passed': not selected})
    return differences, matrix


def reconcile(contract, report_path, expected_report_sha, export_path):
    report, plan = read_report(report_path, expected_report_sha, contract)
    persisted = mechanical._read_package(safe(export_path, plan['projectRoot']), contract)
    business.validate_metadata(persisted, contract)
    if (persisted.metadata.get('ProcessEnv') != plan['environment'] or persisted.metadata.get('ProcessRelease') != plan['release']
            or mechanical._schema_fingerprint(contract, persisted) != plan['schemaFingerprint']):
        raise ValueError('New verification export differs from the sealed task/environment/release/schema.')
    previous = plan['preparationProcessIds'].get('baseline')
    if previous and persisted.metadata.get('ESSRequestId') == previous:
        raise ValueError('Verification cannot reuse the original baseline export process.')
    differences, matrix = compare(contract, plan, persisted)
    return {'schemaVersion': 'product-codes-sealed-reconciliation-v1', 'status': 'FAIL' if differences else 'PASS',
            'task': contract['task'], 'baselineSha256': plan['baselineSha256'], 'templateSha256': plan['templateSha256'],
            'candidateSha256': plan['candidateSha256'], 'exportSha256': persisted.archive_sha256,
            'designSha256': plan['designSha256'], 'requirementMatrix': matrix,
            'mismatchCount': sum(not r['passed'] for r in matrix), 'differences': differences,
            'validationReportSha256': expected_report_sha, 'verificationPlanSha256': report['verificationPlanSha256'],
            'exportProjectionObservations': export_projections.observations(plan['exportProjections'], persisted.rows[business.CODE]),
            'referenceEvidence': 'Historically qualified and sealed before approval; no new reference freshness is claimed.',
            'originalPreparationInputsRead': False, 'executionAuthorized': False}
