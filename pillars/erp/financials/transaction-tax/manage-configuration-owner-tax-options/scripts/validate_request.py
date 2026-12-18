#!/usr/bin/env python3
"""Offline COTO schema/duplicate review. No network, package or report writes."""
import argparse
import importlib.util
import sys
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import re

TASK_ROOT=Path(__file__).resolve().parents[1]

class ValidationError(ValueError):
    pass

def contract():
    return json.loads((TASK_ROOT/'references/field-contract.json').read_text(encoding='utf-8'))

def check_value(field,value):
    if value is None or value=='':return
    name,kind=field['name'],field['type']
    if not isinstance(value,str):raise ValidationError(name+': use CSV text to preserve exact values')
    if field['maxLength'] and len(value)>field['maxLength']:
        raise ValidationError(name+': exceeds template character length')
    if kind in ('int','long'):
        if not re.fullmatch(r'-?\d+',value):raise ValidationError(name+': requires integer text')
    elif kind=='decimal':
        try:
            if not re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)',value):raise InvalidOperation
            if not Decimal(value).is_finite():raise InvalidOperation
        except InvalidOperation:raise ValidationError(name+': requires finite decimal') from None
    elif kind=='date':
        try:
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):raise ValueError
            date.fromisoformat(value)
        except ValueError:raise ValidationError(name+': requires valid YYYY-MM-DD') from None
    elif kind=='dateTime':
        try:datetime.fromisoformat(value.replace('Z','+00:00'))
        except ValueError:raise ValidationError(name+': invalid timestamp') from None

def comparable(name,value,c):
    if value in ('',None):return None
    field=next(f for f in c['fields'] if f['name']==name)
    if field['type'] in ('int','long','decimal'):
        try:return Decimal(value)
        except (InvalidOperation,TypeError,ValueError):return value
    if field['type']=='date':
        try:return date.fromisoformat(value.replace('/','-')).isoformat()
        except (ValueError,TypeError,AttributeError):return value
    return value

def key(row,c):
    return tuple(comparable(f,row.get(f),c) for f in c['keyFields'])

def native_source_checks(row,c=None):
    """Only predicates registered on the same-release EO; never infer LOV membership."""
    # Update checks run on baseline-plus-request, so inherited numeric values
    # need the same scalar validation as explicitly supplied inputs.
    for field in (c or contract())['fields']:
        if field['type'] in ('int','long','decimal'):
            check_value(field,row.get(field['name']))
    levels=[row.get('RoundingLevelHier'+str(i)+'Code') for i in range(1,5)]
    if any(levels[i] not in (None,'') and levels[i-1] in (None,'') for i in range(1,4)):
        raise ValidationError('ZX_ROUNDG_PRECEDNCE_GAP: rounding precedence must not skip a level')
    if row.get('TaxTolAmtRange') not in (None,'') and Decimal(row['TaxTolAmtRange'])<=0:
        raise ValidationError('TaxTolAmtRange: native amount tolerance must be greater than zero')
    if row.get('AllowOverrideFlag')=='N' and any(row.get(f) not in (None,'') for f in ('TaxTolerance','TaxTolAmtRange')):
        raise ValidationError('ZX_TOLERANCE_VALUE_NOT_ALLOWED: tolerance supplied while override is N')
    if row.get('IndirectTaxOrWhtFlag')=='W':
        point=row.get('WhtCalcPointFlag');invoice=row.get('TaxAuthInvCreationPoint')
        if ((point=='I' and invoice=='BOTH') or (point=='B' and invoice=='INVOICE')
            or (point=='P' and invoice in ('INVOICE','BOTH'))
            or (point=='B' and row.get('DetFactorTemplCode')=='WHTSTCC')):
            raise ValidationError('ZX_INV_CREATE_POINT_ERROR: incompatible withholding calculation/invoice creation controls')
    if row.get('DetFactorTemplCode')=='ORA_PROVIDERCALCULATION' and int(row['ApplicationId']) not in (200,222,201,10477,10046,401):
        raise ValidationError('ZX_TAX_PARTNER_NOT_ALLOWED: application not in native provider-calculation allowlist')
    if row.get('ApplicationId1') not in (None,'') and int(row['ApplicationId1'])!=int(row['ApplicationId']):
        raise ValidationError('ApplicationId1: read-only application join must agree with ApplicationId')
    if row.get('PartyTypeCode') not in ('OU','FIRST_PARTY'):
        raise ValidationError('PartyTypeCode: native owner resolver supports OU or FIRST_PARTY')

def validate_application_reference(row, environment, application_baseline):
    if row.get('ApplicationShortName') in ('', None):
        return None
    if application_baseline is None:
        raise ValidationError('COTO_APPLICATION_MAPPING_REQUIRED: supply a verified target native FSM export with --application-baseline.')
    # Load the same task-owned gate used by normalize/build/validate. A JSON
    # mapping supplied by the untrusted request is never accepted as evidence.
    name = '_coto_application_reference_runtime'
    adapter = sys.modules.get(name)
    if adapter is None:
        spec = importlib.util.spec_from_file_location(name, TASK_ROOT/'scripts/fsm_task_adapter.py')
        adapter = importlib.util.module_from_spec(spec)
        sys.modules[name] = adapter
        spec.loader.exec_module(adapter)
    try:
        native_contract = adapter._load_contract(TASK_ROOT/'e2e-adapter.json')
        package = adapter._read_package(Path(application_baseline), native_contract)
        adapter._validate_package_environment(package, environment)
        entity = native_contract['package']['entities'][0]
        if adapter._schema_fingerprint(native_contract, package) != native_contract['package']['schemaFingerprint']:
            raise adapter.AdapterError('COTO_APPLICATION_MAPPING_REQUIRED: target schema mismatch.')
        return adapter._coto_validate_application_mapping(entity, row, package)
    except (ValueError, TypeError, OSError) as exc:
        raise ValidationError(str(exc)) from exc


def validate(request,baseline=None,c=None,*,application_baseline=None):
    c=c or contract()
    errors=[];out=[]
    result={'status':'BLOCKED','validationScope':'OFFLINE_SHAPE_AND_BASELINE_ONLY',
            'loadReady':False,'submit':False,'nativeValidation':'NOT_PERFORMED',
            'fieldOperationContract':'SOURCE_MAPPED_CREATE_UPDATE_REFERENCE_CHECKS_SEPARATE','rows':out,'errors':errors}
    if not isinstance(request,dict) or request.get('taskCode')!=c['taskCode']:
        errors.append('Exact taskCode required');return result
    if not isinstance(request.get('environment'),str) or not request['environment'].strip():
        errors.append('Selected environment identity is required for evidence binding');return result
    operation=request.get('operation','create')
    if operation not in ('create','update'):
        errors.append('Only create or update inspection is supported');return result
    if operation=='update' and baseline is None:
        errors.append('Update inspection requires a baseline');return result
    data=request.get('rows')
    if not isinstance(data,list) or not data:
        errors.append('A nonempty rows array is required');return result
    specs={f['name']:f for f in c['fields']}
    old={};ambiguous=set();baseline_rows=[]
    if baseline is not None:
        for row in baseline:
            baseline_rows.append(row)
            k=key(row,c)
            if k in old:
                ambiguous.add(k)
            else:old[k]=row
    seen={}
    for idx,row in enumerate(data,1):
        entry={'row':idx,'status':'INVALID_INPUT','messages':[]};out.append(entry)
        try:
            if not isinstance(row,dict):raise ValidationError('Row must be an object')
            if set(row)-set(specs):raise ValidationError('Unknown field(s) in row')
            if set(row)&set(c['auditFields']):raise ValidationError('Audit fields are system-managed, not business inputs')
            for f,v in row.items():check_value(specs[f],v)
            if 'IndirectTaxOrWhtFlag' not in row:
                raise ValidationError('IndirectTaxOrWhtFlag: resolve intent explicitly; omit is not confirmed blank context')
            for f in ['ApplicationId','EntityCode','EventClassCode','EffectiveFrom','EnabledFlag','PartyTypeCode','PartyName']:
                if row.get(f) in ('',None):raise ValidationError(f+': unresolved owner/event/key value')
            k=key(row,c)
            if k in ambiguous:
                entry['messages'].append('Requested target has ambiguous repeated FSM alternate key; no first-match selection')
                errors.append('Baseline has ambiguous repeated FSM alternate key');return result
            if operation=='update':
                if k not in old:raise ValidationError('Update target does not exist in baseline; no implicit create')
                changes=set(row)-set(c['keyFields'])
                if not changes:raise ValidationError('Update must supply at least one non-key value')
                if any(row[f] is None for f in changes):raise ValidationError('Use an explicit empty string to clear an optional update field')
                unsupported=[f for f in changes if specs[f].get('updateContract')!='supported']
                if unsupported:raise ValidationError('Unsupported update field(s): '+', '.join(sorted(unsupported)))
                required=json.loads((TASK_ROOT/'e2e-adapter.json').read_text())['package']['entities'][0]['requiredFields']
                if any(f in required and row[f] in ('',None) for f in changes):
                    raise ValidationError('Update cannot clear a required field')
            if operation=='update' and old[k].get('EffectiveTo') not in ('',None) and 'EffectiveTo' in row:
                if comparable('EffectiveTo',old[k]['EffectiveTo'],c)!=comparable('EffectiveTo',row['EffectiveTo'],c):
                    raise ValidationError('COTO_END_DATE_LOCKED: EffectiveTo is already populated; changing or clearing it is not allowed. Preserve the existing End Date.')
            merged={**old[k],**row} if operation=='update' else row
            if merged.get('EffectiveTo') and comparable('EffectiveTo',merged['EffectiveTo'],c)<comparable('EffectiveFrom',merged['EffectiveFrom'],c):
                raise ValidationError('EffectiveTo precedes EffectiveFrom')
            if row['EnabledFlag'] not in ('Y','N'):raise ValidationError('EnabledFlag requires Y or N')
            if row.get('IndirectTaxOrWhtFlag') not in (None,'','I','W'):
                raise ValidationError('IndirectTaxOrWhtFlag requires I, W or blank context; not a Y/N checkbox')
            if row.get('DefaultRoundingLevelCode') not in (None,'','HEADER','LINE'):
                raise ValidationError('DefaultRoundingLevelCode requires HEADER or LINE after current mapping verification')
            native_source_checks(merged,c)
            if operation == 'create':
                proof=validate_application_reference(row,request['environment'],application_baseline)
                if proof:entry['applicationMappingEvidence']=proof
            if k in seen:raise ValidationError('Repeated FSM key in requested batch; reconcile rows explicitly')
            seen[k]=idx
            if k in old:
                changed=[f for f,v in row.items() if comparable(f,old[k].get(f),c)!=comparable(f,v,c)]
                entry['status']='UPDATE_REQUIRES_NATIVE_VALIDATION' if operation=='update' else 'CONFLICT_REQUIRES_DECISION' if changed else 'SKIPPED_EXISTING'
                entry['differentFields']=changed
                entry['differences']=[{'field':f,'before':old[k].get(f),'requested':row[f]} for f in changed]
                if operation=='update':entry['messages'].append('Explicit update shape checked; preserve other fields and require current reference evidence, package validation and approval')
                elif changed:entry['messages'].append('Existing setup differs; no implicit update or load')
            else:
                entry['status']='EXISTENCE_UNVERIFIED' if baseline is None else 'NEW_REQUIRES_NATIVE_CONTRACT'
                entry['messages'].append('Current owner/PTP, event/reference evidence and create/import defaults must be resolved before packaging')
                parent_fields=['ApplicationId','EntityCode','EventClassCode','PartyTypeCode','PartyName']
                related=[r for r in baseline_rows if all(comparable(f,r.get(f),c)==comparable(f,row.get(f),c) for f in parent_fields)]
                if related:
                    entry['relatedContextRows']=len(related)
                    entry['messages'].append('Related owner/event rows exist; review periods, enabled and nullable tax/WHT contexts before preparation')
                    overlap=False;unknown=False
                    for r in related:
                        try:
                            a=date.fromisoformat(row['EffectiveFrom']);b=date.fromisoformat(row['EffectiveTo']) if row.get('EffectiveTo') else date.max
                            x=date.fromisoformat(r['EffectiveFrom']);y=date.fromisoformat(r['EffectiveTo']) if r.get('EffectiveTo') else date.max
                            overlap |= max(a,x)<=min(b,y)
                        except (KeyError,ValueError,TypeError):unknown=True
                    entry['periodReview']='UNVERIFIED_BASELINE_DATES' if unknown else 'POTENTIAL_OVERLAP' if overlap else 'NONOVERLAPPING_DATES_REVIEW_NATIVE_CONTEXT'
        except ValidationError as e:entry['messages'].append(str(e));errors.append('Row '+str(idx)+': '+str(e))
    result['status']='FAIL' if errors else 'PASS_OFFLINE_CHECKS'
    result['baselineProvenanceVerified']=False
    result['requestSha256']=hashlib.sha256(json.dumps(request,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return result

def read_baseline(path,c):
    text=path.read_text(encoding='utf-8-sig')
    reader=csv.reader(io.StringIO(text))
    headers=next(reader,None)
    if headers!=c['headers']:raise ValidationError('Baseline headers/order do not match exact task contract')
    result=[]
    for row in reader:
        if len(row)!=len(headers):raise ValidationError('Baseline row width differs from exact headers')
        result.append(dict(zip(headers,row)))
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--request',type=Path,required=True)
    p.add_argument('--baseline',type=Path)
    p.add_argument('--application-baseline',type=Path,help='Verified target native FSM ZIP for application alias mapping')
    a=p.parse_args(argv)
    try:
        c=contract();r=validate(json.loads(a.request.read_text(encoding='utf-8')),read_baseline(a.baseline,c) if a.baseline else None,c,application_baseline=a.application_baseline)
    except (OSError,ValueError,TypeError):
        r={'status':'FAIL','loadReady':False,'submit':False,'errors':['Unreadable or invalid request/baseline; no data written']}
    print(json.dumps(r,indent=2))
    return 0 if r['status']=='PASS_OFFLINE_CHECKS' else 1

if __name__=='__main__':raise SystemExit(main())
