"""Reparse exact forward Description workbook/lookup sources before sealing."""
import copy,importlib.util,json
from pathlib import Path
def load(name,file):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
paths=load('_description_input_paths','ordinary_reverse.py')
SCHEMA='card-mapping-description-inputs-v1'
def contract_path():return Path(__file__).resolve().parents[1]/'references/description-state-contract.json'
def attach(design,workbook,snapshot):
    value=copy.deepcopy(design);scope=value.get('resolvedScope',{})
    paths.require(set(scope)<={'descriptionState','environment','taskCode'}and'descriptionState'in scope,'Description inputs require an isolated original forward design')
    scope['descriptionInputs']={'schemaVersion':SCHEMA,'sourceContractSha256':paths.sha(contract_path()),
        'workbook':{'path':str(Path(workbook).absolute()),'sha256':paths.sha(workbook)},
        'lookupSnapshot':{'path':str(Path(snapshot).absolute()),'sha256':paths.sha(snapshot)}}
    return value
def verify(blueprint,baseline,contract):
    scope=blueprint.get('resolvedScope',{});value=scope.get('descriptionInputs')
    paths.require(set(scope)<={'descriptionState','descriptionInputs','environment','taskCode'}and'descriptionState'in scope,'Forward Description input proof cannot mix reverse or other authority')
    paths.require(isinstance(value,dict)and set(value)=={'schemaVersion','sourceContractSha256','workbook','lookupSnapshot'}and value['schemaVersion']==SCHEMA
        and value['sourceContractSha256']==paths.sha(contract_path()),'Exact Description input schema/source contract differs')
    workbook,project=paths.artifact(value['workbook']);snapshot,other=paths.artifact(value['lookupSnapshot'])
    paths.require(blueprint.get('requestSha256')==value['workbook']['sha256'],'Normalized Description request identity differs from its actual bound workbook')
    baseline_ref={'path':str(baseline.path),'sha256':baseline.archive_sha256};_,current=paths.artifact(baseline_ref)
    paths.require(project==other==current and len({workbook,snapshot,baseline.path})==3,'Description inputs/current must be distinct sources in one exact project')
    intake=load('_description_input_intake','workbook_intake.py');refs=json.loads(snapshot.read_text())
    paths.require(('environment'not in scope or scope['environment']==refs['environment'])and('taskCode'not in scope or scope['taskCode']==contract['task']['code']),'Description input task/environment differs')
    result=intake.validate(intake.read_workbook(workbook),intake.read_package(baseline.path,refs['environment']),refs,refs['environment'],baseline.archive_sha256)
    paths.require(result.get('status')=='validated'and not result.get('issues')and not result.get('operations')
        and result.get('requestedDescriptionEdits')==[scope['descriptionState']['requestedEdit']],'Actual Description workbook/current lookup evidence differs from exact logical request')
    paths.artifact(value['workbook']);paths.artifact(value['lookupSnapshot']);paths.artifact(baseline_ref)
    paths.require(value['sourceContractSha256']==paths.sha(contract_path()),'Description input source contract changed during proof')
    return {'inputBindingSchema':'card-mapping-description-workbook-proof-v1','inputBindingValidated':True,
        'workbookSha256':value['workbook']['sha256'],'lookupSnapshotSha256':value['lookupSnapshot']['sha256']}
