#!/usr/bin/env python3
"""Aggregate every COTO dependency without letting component PASS clear blockers."""
import argparse
import json
from pathlib import Path
import re
import fsm_task_adapter as adapter
import provider_prerequisites as common

ROOT=Path(__file__).resolve().parents[1]
RESOURCE=ROOT/'ora-resource/ora_dependency_readiness.md'


def aggregate(contract,baseline,blueprint,component_file):
    adapter._validate_blueprint(contract,blueprint,baseline,require_owner_evidence=True)
    context=adapter._approval_context(baseline,blueprint)
    resource_raw=RESOURCE.read_bytes()
    ids=[]
    for line in resource_raw.decode().splitlines():
        if line.startswith('|'):
            cells=[cell.strip() for cell in line.split('|')[1:-1]]
            if cells and re.fullmatch(r'COTO-[A-Z0-9_-]+',cells[0]):ids.append(cells[0])
    required=set(ids)-{'COTO-OWNER','COTO-PROVIDER'}
    if len(ids)!=len(set(ids)) or not {'COTO-OWNER','COTO-PROVIDER'}<=set(ids):
        raise ValueError('COTO_DEPENDENCY_BLOCKED: dependency contract is incomplete or ambiguous')
    if component_file is None:
        raise ValueError('COTO_DEPENDENCY_BLOCKED: all remaining dependency results are required; a component check cannot certify this resource')
    component_raw=common.artifact({'path':str(component_file.resolve()),'sha256':adapter._sha256_path(component_file)})
    envelope=json.loads(component_raw)
    expected={'baselineSha256':baseline.archive_sha256,'designSha256':adapter._sha256_bytes(adapter._canonical_bytes(blueprint)),
              'dependencyResourceSha256':common.digest(resource_raw)}
    if envelope.get('schemaVersion')!='coto-dependency-components-v1' or envelope.get('context')!=expected:
        raise ValueError('COTO_DEPENDENCY_BLOCKED: stale or mismatched dependency result context')
    records=envelope.get('components');seen=set();verified=[]
    if not isinstance(records,list):raise ValueError('COTO_DEPENDENCY_BLOCKED: missing dependency results')
    for record in records:
        identifier=record.get('id')
        if identifier not in required or identifier in seen:
            raise ValueError('COTO_DEPENDENCY_BLOCKED: duplicate, unknown or attempted owner/provider override component')
        seen.add(identifier)
        if record.get('status')!='passed':
            raise ValueError('COTO_DEPENDENCY_BLOCKED: '+str(identifier)+' did not pass; no component can overwrite it')
        artifacts=record.get('evidence')
        if not isinstance(artifacts,list) or not artifacts:
            raise ValueError('COTO_DEPENDENCY_BLOCKED: '+identifier+' lacks bound source evidence')
        for artifact in artifacts:common.artifact(artifact)
        verified.append(record)
    if seen!=required:raise ValueError('COTO_DEPENDENCY_BLOCKED: missing mandatory dependency results')
    context['dependencyComponentsSha256']=common.digest(component_raw)
    context['dependencyResourceSha256']=expected['dependencyResourceSha256']
    components=[{'id':'COTO-OWNER','status':'passed','bindings':blueprint.get('ownerEvidenceBindings',{})},
                {'id':'COTO-PROVIDER','status':'passed' if blueprint.get('providerEvidenceBindings') else 'not_applicable','bindings':blueprint.get('providerEvidenceBindings',{})}]+verified
    return {'status':'PASS','approvalContext':context,'components':components,
            'ruleResult':{'source':str(RESOURCE),'status':'passed','changes':[],
                          'issues':[{'severity':'info','code':'COTO_DEPENDENCY_BINDING','message':json.dumps(context,sort_keys=True)}]}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--blueprint',type=Path,required=True)
    parser.add_argument('--components',type=Path)
    args=parser.parse_args()
    try:
        contract=adapter._load_contract(adapter._default_contract_path());baseline=adapter._read_package(args.baseline,contract);blueprint=adapter._read_json(args.blueprint)
        result=aggregate(contract,baseline,blueprint,args.components)
    except (OSError,ValueError,TypeError,AttributeError) as exc:
        result={'status':'BLOCKED','message':str(exc),
                'ruleResult':{'source':str(RESOURCE),'status':'blocked','changes':[],
                              'issues':[{'severity':'error','code':'COTO_DEPENDENCY_BLOCKED','message':str(exc)}]}}
    print(json.dumps(result,indent=2))
    return 0 if result['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
