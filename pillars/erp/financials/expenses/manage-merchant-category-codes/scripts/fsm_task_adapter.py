#!/usr/bin/env python3
"""Offline MCC protocol bridge. Fusion execution belongs to core Data Loader."""
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from artifact_publication import publish_files as _publish_artifact_files, publish_json as _publish_artifact_json
import argparse
import copy
import csv
import datetime as dt
import json
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fsm_contract_runtime as lower
import intake_workbook as intake
import build_import_candidate as package_io
import verify_package as verification

# Scalar/archive primitives remain internal to the lower-level module. The
# task interface never exposes generic fixture APIs that omit lookup context.
AdapterError = lower.AdapterError
SCHEMA_VERSION = lower.SCHEMA_VERSION


def inspect_contract(contract, request):
    """A static predicate is never reference preflight or authoring approval."""
    result = dict(status='PASS',scope='source-contract-only',executionAuthorized=False,
                  preflightComplete=False,candidateGenerated=False,errors=[])
    try:
        if not isinstance(request,dict):raise AdapterError('Contract check needs an object.')
        if request.get('kind') == 'scalar' and set(request)=={'kind','entity','field','value'}:
            entities={e['name']:e for e in contract['package']['entities']}
            entity=entities.get(request['entity'])
            if entity is None or request['field'] not in entity['headers']:
                raise AdapterError('Unknown source entity or field.')
            try:
                lower._validate_field_value(entity,request['field'],request['value'],'CONTRACT-CHECK')
            except AdapterError as exc:
                if 'unsupported business value' not in str(exc):raise
            normalized=lower._normalize_field_value(entity,request['field'],request['value'],'CONTRACT-CHECK')
            lower._validate_field_value(entity,request['field'],normalized,'CONTRACT-CHECK')
            result.update(entity=request['entity'],field=request['field'],requestedValue=request['value'],
                          normalizedValue=normalized,acceptedValue=normalized)
        elif request.get('kind') == 'design' and set(request)=={'kind','blueprint'}:
            lower._validate_blueprint(contract,request['blueprint'])
        else:raise AdapterError('Unknown or malformed contract-check request.')
    except (AdapterError,ValueError,KeyError,TypeError) as exc:
        result.update(status='FAIL',errors=[{'message':str(exc)}])
    return result


def normalized_manifest(contract, package, environment, base_url, template_only, contract_check=None):
    result=lower.normalized_manifest(contract,package,environment,base_url,template_only)
    if contract_check is not None:
        result['contractCheck']=inspect_contract(contract,lower._read_json(contract_check))
        if result['contractCheck']['status']!='PASS':result['status']='FAIL'
    return result


def _load_contract(path):
    contract = lower._load_contract(path)
    if contract.get("schemaVersion") not in (SCHEMA_VERSION, "fscr-fsm-task-adapter-v2"):
        raise AdapterError('Unsupported MCC descriptor schema.')
    if contract['task']['code'] != intake.TASK:
        raise AdapterError('Descriptor does not identify the exact Merchant Category Codes task.')
    return contract


def _model(value):
    allowed = {'rows', 'task_code', 'source_issues', 'schema_version', 'source_rows',
               'source_cells', 'workbook_sha256', 'issues', 'status', 'pending_checks', 'header_row', 'first_data_row',
               'type_rows', 'type_source_rows', 'type_source_cells'}
    if not isinstance(value, dict) or set(value) - allowed:
        raise AdapterError('Design must be a literal workbook model: rows, task_code and optional source_issues only.')
    model = {k:copy.deepcopy(v) for k,v in value.items() if k in {'rows','task_code','source_issues'}}
    model.setdefault('task_code', intake.TASK)
    if 'source_issues' in model and not isinstance(model['source_issues'], list):
        raise AdapterError('source_issues must be a list of workbook parse issues.')
    model.setdefault('source_issues', [])
    if 'type_rows' in value:
        if not isinstance(value['type_rows'], list): raise AdapterError('type_rows must be a list.')
        if value['type_rows']: model['type_rows'] = copy.deepcopy(value['type_rows'])
    return model


def _sources(template, baseline, snapshot_path, environment):
    snapshot = lower._read_json(snapshot_path)
    _, empty, release, _ = verification.read(template, environment)
    _, original, current_release, _ = verification.read(baseline, environment)
    if any(empty.values()) or release != current_release:
        raise AdapterError('Require header-only template and same-release current export.')
    for name, source in (('template', template), ('baseline', baseline)):
        if snapshot.get(name + '_sha256') != verification.digest(source):
            raise AdapterError('Reference snapshot is not bound to the exact ' + name + ' package.')
    return snapshot, original


def _design(contract, model, snapshot, original, environment, now=None):
    if contract['task']['code'] != intake.TASK:
        raise AdapterError('Exact Merchant Category Codes task required.')
    model = _model(model)
    checks = intake.preflight(copy.deepcopy(model), snapshot, environment, now=now)
    if checks['status'] != 'ready_for_design_review':
        raise AdapterError('Destination lookup preflight is blocked: ' + json.dumps(checks['issues']))
    no_changes = all(r['operation']=='update' and not r['changes'] for r in checks['resolved_rows'])
    expected = ({member:[] for member in package_io.CONTRACT['members']} if no_changes else
                verification.expectations(model, snapshot, original, environment,
                                          now or dt.datetime.now(dt.timezone.utc)))
    operations = []
    for ordinal, selected in enumerate(checks['resolved_rows'], 1):
        if selected['operation'] == 'update' and not selected['changes']:
            continue
        if selected['operation'] == 'create':
            verification.create_module_projection(snapshot, tuple(str(selected['identity'][k]) for k in package_io.KEY))
        operations.append(dict(id=f'OP-{ordinal:03d}', action=selected['operation'],
            entity=package_io.CODE[:-4], targetKey=selected['identity'], values=selected['changes'],
            preserveOtherValues=True, preserveUnspecifiedRows=True))
    applied_defaults=[{'operationId':f'OP-{i:03d}','entity':package_io.CODE[:-4],
                       'field':'EnabledFlag','value':'Y','sourceIds':['SRC-MCC-EO']}
        for i,(selected,record) in enumerate(zip(checks['resolved_rows'],model['rows']),1)
        if selected['operation']=='create' and not intake.present(record.get('enabled'))]
    blueprint = dict(task={k:contract['task'][k] for k in ('name','code')}, operations=operations,
        resolvedScope=dict(environment=environment, referenceSnapshotSha256=verification.object_digest(snapshot),
                           merchantCategoryInput=model),
        explicitDefaults=applied_defaults,
        preservedValues=['All retained business fields, selected translations and pre-existing rows'],
        prerequisites=['Complete fresh environment-bound lookup/set/code evidence'], warnings=[])
    requirements = []
    automatic=verification.anticipated_translations(model,snapshot,original,environment,now)
    for member in package_io.CONTRACT['members']:
        rows = verification.index(member, original[member])
        rows.update(verification.index(member, expected[member]))
        if member==package_io.TRANSLATION:rows.update(verification.index(member,automatic))
        for key, row in sorted(rows.items()):
            for field in package_io.CONTRACT['members'][member]:
                requirements.append(dict(id='MCC-' + verification.object_digest([member,key,field])[:24],
                    requirement=f'Verify {member} {key!r} field {field}, including protected state.',
                    member=member, targetKey=list(key), field=field,
                    requestedValue=verification.requested_value(model,member,key,field)))
    return blueprint, requirements


def normalize_design(contract, template, baseline, request, design, snapshot_path, environment):
    snapshot, original = _sources(template, baseline, snapshot_path, environment)
    blueprint, requirements = _design(contract, lower._read_json(design), snapshot, original, environment)
    preview = dict(status='PASS' if blueprint['operations'] else 'NO_OP',task=blueprint['task'], requestSha256=verification.digest(request),
        designSha256=verification.object_digest(blueprint), baselineSha256=verification.digest(baseline),
        operations=blueprint['operations'], requirementCount=len(requirements),
        warnings=[], executionAuthorized=False,
        taskContext={'referenceSnapshot':{'path':str(snapshot_path.resolve()),
                    'sha256':verification.digest(snapshot_path)}})
    for name in ('explicitDefaults','preservedValues','prerequisites'):
        preview[name] = blueprint[name]
    return blueprint, preview, requirements


def _bound(contract, template, baseline, blueprint_path, requirements_path, snapshot_path, environment, now=None):
    blueprint = lower._read_json(blueprint_path)
    snapshot, original = _sources(template, baseline, snapshot_path, environment)
    model = blueprint['resolvedScope']['merchantCategoryInput']
    expected, requirements = _design(contract, model, snapshot, original, environment, now)
    if blueprint != expected or lower._read_json(requirements_path) != requirements:
        raise AdapterError('Blueprint, references or requirements differ from independent task normalization.')
    return model, snapshot, blueprint, requirements


def validate_candidate(contract, template, baseline, blueprint, requirements, candidate,
                       snapshot_path, environment, now=None):
    model, snapshot, design, expected = _bound(contract,template,baseline,blueprint,requirements,
                                             snapshot_path,environment,now)
    receipt = verification.validate_candidate(model,snapshot,template,baseline,candidate,environment,now)
    native = lower._read_package(candidate,contract)
    return dict(status=receipt['status'], task=design['task'], candidateSha256=verification.digest(candidate),
        designSha256=verification.object_digest(design), requirementIds=[r['id'] for r in expected],
        errors=receipt['errors'], warnings=receipt.get('warnings',[]), unresolvedWarnings=receipt.get('unresolved_warnings',[]), taskValidationReceipt=receipt,
        templateSha256=verification.digest(template),baselineSha256=verification.digest(baseline),
        schemaFingerprint=lower._schema_fingerprint(contract,native),memberInventory=native.member_names,
        rowCounts=receipt.get('row_counts',{}),businessSummary=design['operations'],
        notImported=True)


def build_candidate(contract, template, baseline, blueprint, requirements, output, snapshot_path, environment):
    lower._validate_new_outputs([output],[template,baseline,blueprint,requirements,snapshot_path])
    model, snapshot, design, _ = _bound(contract,template,baseline,blueprint,requirements,snapshot_path,environment)
    before = verification.index(package_io.CODE, package_io.package(baseline)[1][package_io.CODE])
    if not design['operations'] or all(op['action']=='update' and
        all(verification.equivalent(field,before[tuple(str(op['targetKey'][k]) for k in package_io.KEY)][field],str(value))
            for field,value in op['values'].items()) for op in design['operations']):
        return dict(status='NO_OP',task=design['task'],reason='All requested values already match; no candidate written.',notImported=True)
    payload, _ = package_io.build(model,snapshot,template,baseline,environment)
    # Validate independently before publishing any candidate bytes.
    with tempfile.TemporaryDirectory() as raw:
        staged = Path(raw)/'candidate.zip'; staged.write_bytes(payload)
        report = validate_candidate(contract,template,baseline,blueprint,requirements,staged,snapshot_path,environment)
    if report['status'] != 'PASS':
        raise AdapterError('Independent MCC candidate validation failed: ' + json.dumps(report['errors']))
    _publish_artifact_files({output: payload})
    return report


def determinism_check(contract, template, baseline, blueprint, requirements, snapshot_path, environment):
    with tempfile.TemporaryDirectory() as raw:
        a,b = Path(raw)/'a.zip',Path(raw)/'b.zip'
        first=build_candidate(contract,template,baseline,blueprint,requirements,a,snapshot_path,environment)
        second=build_candidate(contract,template,baseline,blueprint,requirements,b,snapshot_path,environment)
        if first['status']=='NO_OP' and second['status']=='NO_OP':
            return dict(status='NO_OP',reason='Repeat no-op; no candidate written.',notImported=True)
        same = a.read_bytes() == b.read_bytes()
        return dict(status='PASS' if same else 'FAIL',firstSha256=verification.digest(a),
                    secondSha256=verification.digest(b),identical=same,byteIdentical=same,notImported=True)


def reconcile(contract, template, baseline, candidate, blueprint, requirements, exported,
              snapshot_path, environment, validation_path):
    prior = lower._read_json(validation_path)
    moment = dt.datetime.fromisoformat(prior['taskValidationReceipt']['validated_at'])
    if moment.tzinfo is None or moment > dt.datetime.now(dt.timezone.utc) or prior['status']!='PASS':
        raise AdapterError('Require a passing validation receipt with a prior aware timestamp.')
    model,snapshot,design,expected = _bound(contract,template,baseline,blueprint,requirements,
                                          snapshot_path,environment,moment)
    check = validate_candidate(contract,template,baseline,blueprint,requirements,candidate,
                               snapshot_path,environment,moment)
    if check != prior:
        raise AdapterError('Candidate validation receipt was altered or belongs to another source.')
    compared = verification.reconcile(model,snapshot,template,baseline,candidate,exported,
                                      environment,prior['taskValidationReceipt'])
    ids = {r['id'] for r in compared['requirements']}
    if ids != {r['id'] for r in expected}:
        compared['errors'].append({'code':'REQUIREMENT_COVERAGE','message':'Every normalized requirement needs a persisted disposition.'})
    matrix = [dict(row,requirementId=row['id'],passed=row['status'] in {'PASS','NOT_APPLICABLE'})
              for row in compared['requirements']]
    return dict(status='FAIL' if compared['errors'] else 'PASS',task=design['task'],
        baselineSha256=verification.digest(baseline),
        candidateSha256=verification.digest(candidate),exportSha256=verification.digest(exported),
        requirementMatrix=matrix,mismatchCount=len(compared['errors']),
        errors=compared['errors'],taskComparison=compared,liveImportVerified=False)


def make_rollback(contract, template, before, current, forward_blueprint,
                  blueprint_output, requirements_output, output, snapshot_path, environment,
                  forward_validation, forward_template, forward_snapshot, forward_requirements, forward_candidate):
    lower._validate_new_outputs([blueprint_output,requirements_output,output],
                                [template,before,current,forward_blueprint,snapshot_path])
    forward = lower._read_json(forward_blueprint)
    prior = lower._read_json(forward_validation)
    moment = dt.datetime.fromisoformat(prior['taskValidationReceipt']['validated_at'])
    if moment.tzinfo is None or moment > dt.datetime.now(dt.timezone.utc) or prior['status']!='PASS':
        raise AdapterError('Rollback requires a passing source-bound forward validation receipt.')
    checked = validate_candidate(contract,forward_template,before,forward_blueprint,forward_requirements,
                                 forward_candidate,forward_snapshot,environment,moment)
    if checked != prior:
        raise AdapterError('Forward task, design, candidate or source validation lineage differs.')
    _, original, release, _ = verification.read(before,environment)
    snapshot, present = _sources(template,current,snapshot_path,environment)
    if verification.read(current,environment)[2] != release:
        raise AdapterError('Rollback requires same-release before/current exports.')
    old, live = verification.index(package_io.CODE,original[package_io.CODE]), verification.index(package_io.CODE,present[package_io.CODE])
    reverse_map = {v:k for k,v in intake.MAP.items()}
    records = []
    for op in forward['operations']:
        if op['action'] != 'update' or op['entity'] != package_io.CODE[:-4]:
            raise AdapterError('Reverse update supports existing merchant code updates only; never deletion.')
        key = tuple(str(op['targetKey'][k]) for k in package_io.KEY)
        if key not in old or key not in live:
            raise AdapterError('Rollback target missing from complete before/current exports.')
        row = dict(lookup_type=key[0],lookup_code=key[1],set_code=key[3])
        for field,value in op['values'].items():
            if field not in reverse_map or not verification.equivalent(field,live[key][field],str(value)):
                raise AdapterError('Rollback field is unsupported or changed since the forward update.')
            restored = old[key][field]
            if not restored:
                raise AdapterError('Rollback would require an unsupported explicit clear; stop for review.')
            if field == 'EnabledFlag': restored = {'Y':'Yes','N':'No'}[restored]
            if field in {'StartDateActive','EndDateActive'}: restored = package_io.import_date(restored)
            row[reverse_map[field]] = restored
        records.append(row)
    model = dict(task_code=intake.TASK,rows=records)
    design, required = _design(contract,model,snapshot,present,environment)
    _write_new_json(blueprint_output,design); _write_new_json(requirements_output,required)
    report = build_candidate(contract,template,current,blueprint_output,requirements_output,output,snapshot_path,environment)
    report['rollbackOfDesignSha256'] = verification.object_digest(forward)
    report['rollbackScope'] = 'Restore only the fields changed by the validated forward update; never remove records.'
    return report


def _write_new_json(path,value):
    lower._validate_new_outputs([path], [])
    _publish_artifact_json(path, value)


def parse_args(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['manifest','normalize','build','validate','determinism','reconcile','rollback'])
    p.add_argument('--contract',type=Path,default=Path(__file__).resolve().parents[1]/'e2e-adapter.json')
    for name in ('template','baseline','request','design','blueprint','requirements','output','package','export','validation-report','snapshot','before','current','forward-blueprint','blueprint-output','preview-output','requirements-output','report'):
        p.add_argument('--'+name,type=Path)
    p.add_argument('--candidate',type=Path)
    p.add_argument('--contract-check',type=Path,help='Optional read-only scalar/design predicate; never lookup preflight or package approval.')
    for name in ('forward-validation','forward-template','forward-snapshot','forward-requirements','forward-candidate'):
        p.add_argument('--'+name,type=Path)
    p.add_argument('--environment',required=True);p.add_argument('--base-url')
    p.add_argument('--template-only',type=lower._bool_arg)
    a=p.parse_args(argv)
    needed={'manifest':['package','base_url','template_only'],
        'normalize':['template','baseline','request','design','snapshot','blueprint_output','preview_output','requirements_output'],
        'build':['template','baseline','blueprint','requirements','snapshot','output'],
        'validate':['template','baseline','blueprint','requirements','snapshot','package'],
        'determinism':['template','baseline','blueprint','requirements','snapshot'],
        'reconcile':['template','baseline','blueprint','requirements','snapshot','candidate','export','validation_report'],
        'rollback':['template','before','current','forward_blueprint','snapshot','blueprint_output','requirements_output','output',
                    'forward_validation','forward_template','forward_snapshot','forward_requirements','forward_candidate']}
    for name in needed[a.command]:
        if getattr(a,name) is None:p.error('--'+name.replace('_','-')+' is required for '+a.command)
    return a


def main(argv=None):
    a=parse_args(argv)
    try:
        if a.report:
            lower._validate_new_outputs([a.report],[v for k,v in vars(a).items() if isinstance(v,Path) and k!='report'])
        c=_load_contract(a.contract)
        if a.contract_check and a.command!='manifest':raise AdapterError('--contract-check is supported only for the read-only manifest command.')
        if a.command=='manifest':r=normalized_manifest(c,a.package,a.environment,a.base_url,a.template_only,a.contract_check)
        elif a.command=='normalize':
            lower._validate_new_outputs([a.blueprint_output,a.preview_output,a.requirements_output],
                                        [a.template,a.baseline,a.request,a.design,a.snapshot])
            b,r,q=normalize_design(c,a.template,a.baseline,a.request,a.design,a.snapshot,a.environment)
            for path,value in ((a.blueprint_output,b),(a.preview_output,r),(a.requirements_output,q)):_write_new_json(path,value)
        elif a.command=='build':r=build_candidate(c,a.template,a.baseline,a.blueprint,a.requirements,a.output,a.snapshot,a.environment)
        elif a.command=='validate':r=validate_candidate(c,a.template,a.baseline,a.blueprint,a.requirements,a.package,a.snapshot,a.environment)
        elif a.command=='determinism':r=determinism_check(c,a.template,a.baseline,a.blueprint,a.requirements,a.snapshot,a.environment)
        elif a.command=='reconcile':r=reconcile(c,a.template,a.baseline,a.candidate,a.blueprint,a.requirements,a.export,a.snapshot,a.environment,a.validation_report)
        else:r=make_rollback(c,a.template,a.before,a.current,a.forward_blueprint,a.blueprint_output,a.requirements_output,a.output,a.snapshot,a.environment,
                             a.forward_validation,a.forward_template,a.forward_snapshot,a.forward_requirements,a.forward_candidate)
        if a.report:_write_new_json(a.report,r)
        print(json.dumps(r,indent=2))
        return 0 if r.get('status','PASS') in {'PASS','COMPLETED','NO_OP'} else 2
    except (AdapterError,ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile,ET.ParseError,csv.Error) as exc:
        failure_class = ('artifact_persistence' if isinstance(exc,OSError) and
                         not isinstance(exc,(FileNotFoundError,IsADirectoryError)) else 'input_validation')
        print(json.dumps({'status':'FAIL','stage':a.command,'failure_class':failure_class,
                          'errors':[{'message':str(exc)}],'notImported':True}))
        return 2


if __name__=='__main__': raise SystemExit(main())
