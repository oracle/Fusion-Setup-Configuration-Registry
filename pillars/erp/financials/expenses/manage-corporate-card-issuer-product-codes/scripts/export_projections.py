"""Narrow source-backed export projections; never changes submitted CSVs."""
import hashlib
import json
from pathlib import Path

from intake_workbook import TASK, preflight
from build_import_candidate import CODE, KEYS, key

POLICY = Path(__file__).resolve().parents[1]/'references/module-export-projection.json'
START_DATE_POLICY = Path(__file__).resolve().parents[1]/'references/start-date-export-projection.json'


def policy():
    value=json.loads(POLICY.read_text())
    if (value.get('schemaVersion')!='product-codes-module-export-projection-v1' or value.get('taskCode')!=TASK
            or value.get('entity')!=CODE or value.get('operation')!='create' or value.get('field')!='ModuleId'
            or value.get('candidateValue')!='' or value.get('sourceIds')!=['SRC-CODE-06']):
        raise ValueError('Unsupported task export-projection policy.')
    return value


def start_date_policy():
    value=json.loads(START_DATE_POLICY.read_text())
    expected={'schemaVersion':'product-codes-start-date-export-projection-v1',
              'ruleId':'CPC.CREATE.COMPUTED_UPDATE_START_DATE','taskCode':TASK,
              'entity':CODE,'operation':'create','field':'UpdateStartDate',
              'candidateValue':'','expectedExportValue':'true',
              'sourceIds':['SRC-CODE-06','SRC-CODE-07','SRC-CODE-08','SRC-CODE-05'],
              'sourceEvidence':[
                  {'file':'LookupGenericVO.xml','sha256':'91acb893c58a87031fb453df2df668ea2626b3c2da50a29184fa33316fa6c3bf'},
                  {'file':'LookupGenericEO.xml','sha256':'1156dc9ae622b25bb4e9eb10ca8e161a25fc20c01b99b8ecbcba959cff980b45'},
                  {'file':'LookupGenericEOImpl.java','sha256':'9dd22bb91fbbf391ec562e95e894f7ce5e4c51006d5ff80216c4a007d43190ec'},
                  {'file':'appsLookupServiceAM.xml','sha256':'79a67549f75b6a94787e9974f39b4e1bc94b9e6c2a8bdababbfca29cd3146245'}]}
    if any(value.get(k)!=v for k,v in expected.items()) or set(value)!=set(expected)|{'sourceContract','boundary'}:
        raise ValueError('Unsupported source-qualified UpdateStartDate export policy.')
    return value


def policy_sha256():
    policy();start_date_policy()
    bindings={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [POLICY,START_DATE_POLICY]}
    return hashlib.sha256(json.dumps(bindings,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def anticipated_module_ids(model,snapshot,baseline,environment):
    rule=policy();start_rule=start_date_policy();checks=preflight(model,snapshot,environment)
    if checks['status']!='ready_for_design_review':raise ValueError('Export projection requires complete fresh task preflight.')
    result=[]
    for row in checks['resolved_rows']:
        if row['operation']!='create' or not row['changes']:continue
        identity=row['identity']
        if any(key(r,KEYS[CODE])==key(identity,KEYS[CODE]) for r in baseline.rows[CODE]):
            raise ValueError('CREATE projection cannot rewrite an existing code.')
        parents=[r for r in snapshot['types'] if r.get('LookupType')==identity['LookupType'] and str(r.get('ViewApplicationId'))==identity['ViewApplicationId']]
        if len(parents)!=1 or not isinstance(parents[0].get('ModuleId'),str) or not parents[0]['ModuleId'].strip():
            raise ValueError('CREATE ModuleId projection requires one exact existing type with nonblank ModuleId.')
        result.append({'ruleId':rule['ruleId'],'entity':CODE,'operation':'create','targetKey':dict(identity),
                       'field':'ModuleId','candidateValue':'','expectedExportValue':parents[0]['ModuleId'],
                       'sourceIds':rule['sourceIds'],
                       'reason':'Exact parent type taxonomy ModuleId projected by the reviewed export VO; no candidate authoring.'})
        result.append({'ruleId':start_rule['ruleId'],'entity':CODE,'operation':'create','targetKey':dict(identity),
                       'field':'UpdateStartDate','candidateValue':'','expectedExportValue':'true',
                       'sourceIds':start_rule['sourceIds'],
                       'reason':'Nonpersistent EO getter returns true in the declared task service AM; submitted control remains blank.'})
    return result


def apply(rows,projections,contract):
    """Apply only exact registered CREATE coordinates to an expected postimage."""
    rules={r['field']:r for r in [policy(),start_date_policy()]}
    seen=set()
    for projection in projections:
        required={'ruleId','entity','operation','targetKey','field','candidateValue','expectedExportValue','sourceIds','reason'}
        rule=rules.get(projection.get('field')) if isinstance(projection,dict) else None
        if (not isinstance(projection,dict) or set(projection)!=required or rule is None or projection['ruleId']!=rule['ruleId']
                or projection['entity']!=CODE or projection['operation']!='create'
                or projection['candidateValue']!='' or projection['sourceIds']!=rule['sourceIds']
                or not isinstance(projection['targetKey'],dict)
                or set(projection['targetKey'])!=set(KEYS[CODE])
                or not isinstance(projection['expectedExportValue'],str) or not projection['expectedExportValue'].strip()):
            raise ValueError('Malformed or unsupported field-scoped export projection.')
        if projection['field']=='UpdateStartDate' and projection['expectedExportValue']!='true':
            raise ValueError('Computed UpdateStartDate export value must be exactly true.')
        identity=key(projection['targetKey'],KEYS[CODE])
        coordinate=(identity,projection['field'])
        matches=[r for r in rows[CODE] if key(r,KEYS[CODE])==identity]
        if coordinate in seen or len(matches)!=1 or matches[0][projection['field']]!=projection['candidateValue']:
            raise ValueError('Projection lacks one exact blank candidate field.')
        seen.add(coordinate);matches[0][projection['field']]=projection['expectedExportValue']
    identities={identity for identity,field in seen}
    if any({field for found,field in seen if found==identity}!={'ModuleId','UpdateStartDate'} for identity in identities):
        raise ValueError('CREATE projection requires both exact source-qualified fields.')


def observations(projections,persisted_rows):
    result=[]
    for projection in projections:
        matches=[r for r in persisted_rows if key(r,KEYS[CODE])==key(projection['targetKey'],KEYS[CODE])]
        actual=matches[0].get(projection['field']) if len(matches)==1 else None
        result.append(dict(projection,observedExportValue=actual,passed=actual==projection['expectedExportValue']))
    return result
