"""Identify audit-list CSVs and map them into the existing FSM design. No live calls."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone
from intake_workbook import catalog, load_references, normalize
from workbook_io import read_input_bytes, validate_new_outputs
import fsm_task_adapter as fsm_adapter

TASK = 'EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES'
RULE = 'EXM_AUDIT_LIST_RULE'
ASSIGNMENT = 'ORA_EXM_AUDIT_LIST_RULE_ASSIGN'
WHO = {'CREATION_DATE','CREATED_BY','LAST_UPDATE_DATE','LAST_UPDATED_BY','LAST_UPDATE_LOGIN',
       'OBJECT_VERSION_NUMBER','ZD_EDITION_NAME','ZD_SYNC'}
CRITERIA = (
    ('RECEIPT_DELAY_RULE_FLAG','RECEIPT_DELAY_DAYS','ReceiptDelayFlag','ReceiptDelayDays','ReceiptDelayListDays'),
    ('MONTHLY_TOTAL_RULE_FLAG','MONTHLY_TOTAL_ALLOWED','MonthlyTotalFlag','MonthlyTotalLimit','MonthlyTotalListDays'),
    ('MONTHLY_VIOLATIONS_RULE_FLAG','MONTHLY_VIOLATIONS_ALLOWED','MonthlyViolationsFlag','MonthlyViolationsLimit','MonthlyViolationsListDays'),
    ('MONTHLY_REPORTS_RULE_FLAG','MONTHLY_REPORTS_ALLOWED','MonthlyReportsFlag','MonthlyReportsLimit','MonthlyReportsListDays'),
)
RULE_KEYS = {'RULE_SET_ID','RULE_SET_NAME','RULE_SET_TYPE'}
RULE_FIELDS = RULE_KEYS | WHO | {'DESCRIPTION','AUDIT_TERM_DURATION_DAYS','CURRENCY_CODE'} | {v for c in CRITERIA for v in c[:2]}
DECISION_FIELDS = {'monthly_currencies','rule_names','rule_actions','exclusions','source_binding'}


def detect_csv(path):
    """Identify this task from CSV structure and discriminator, never its filename."""
    raw = read_input_bytes(path)
    if not raw or len(raw) > 10*1024*1024 or b'\x00' in raw:
        raise ValueError('Use a nonempty UTF-8 CSV no larger than 10 MB.')
    reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    headers = [v.strip().upper() for v in next(reader,[])]
    required = RULE_KEYS | {v[0] for v in CRITERIA}
    result = {'status':'not_matched','executionReady':False}
    if not RULE_KEYS <= set(headers):
        return result
    source = read_csv(path,RULE_KEYS)
    count = sum(row['values']['RULE_SET_TYPE']=='AUDIT_LIST' for row in source['rows'])
    if count:
        if not required <= set(source['headers']):
            raise ValueError('The audit-list CSV is missing required criterion flag columns.')
        result.update(status='matched',source_kind='ebs-audit-list-csv',task_code=TASK,
                      skill_path='pillars/erp/financials/expenses/manage-expense-audit-list-rules/SKILL.md',
                      source_sha256=source['sha256'],records=len(source['rows']),matching_records=count)
    return result


def digest_json(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def read_csv(path, required):
    raw = read_input_bytes(path)
    if not raw or len(raw)>10*1024*1024 or b'\x00' in raw:
        raise ValueError('Use a nonempty UTF-8 CSV no larger than 10 MB.')
    stream = csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    try: original = next(stream)
    except StopIteration: raise ValueError('CSV header is missing.')
    headers = [v.strip().upper() for v in original]
    if (not all(re.fullmatch(r'[A-Z][A-Z0-9_]*',v) for v in headers)
            or len(set(headers))!=len(headers) or not required<=set(headers)):
        raise ValueError('Use unique EBS column headers, including '+', '.join(sorted(required))+'.')
    rows = []; previous = stream.line_num
    for number, values in enumerate(stream,1):
        first = previous+1; previous = stream.line_num
        if not values: continue
        if len(values)!=len(headers):
            raise ValueError(f'CSV record {number}, lines {first}-{previous}: field count differs from header.')
        rows.append({'record':number,'line_start':first,'line_end':previous,'values':dict(zip(headers,values))})
        if len(rows)>10000: raise ValueError('CSV exceeds 10000 records. Select the intended source scope.')
    return {'path':str(Path(path).absolute()),'sha256':hashlib.sha256(raw).hexdigest(),'headers':headers,'rows':rows}


def read_decisions(path):
    def unique(items):
        result = {}
        for key,value in items:
            if key in result: raise ValueError('Duplicate decision key: '+key)
            result[key]=value
        return result
    result = json.loads(read_input_bytes(path),object_pairs_hook=unique)
    if not isinstance(result,dict) or set(result)-DECISION_FIELDS or any(not isinstance(v,dict) for v in result.values()):
        raise ValueError('Use the documented EBS mapping decisions object.')
    return result


def convert(rules_path, assignments_path, decisions, references, environment):
    """Retain every source record; release no mapped rows when a mapping is unresolved."""
    if assignments_path is not None:
        raise ValueError('Business Unit assignments are outside this skill scope. Supply only the EBS rules CSV.')
    refs = load_references(references,environment)
    if not isinstance(decisions,dict) or set(decisions)-DECISION_FIELDS or any(not isinstance(v,dict) for v in decisions.values()):
        raise ValueError('Use the documented EBS mapping decisions object.')
    for entity,identities in decisions.get('exclusions',{}).items():
        if entity != 'rules' or not isinstance(identities,dict) or any(not isinstance(v,dict) for v in identities.values()):
            raise ValueError('Exclusions must use rules, source identity, then exact field.')
    rules = read_csv(rules_path,RULE_KEYS | {v[0] for v in CRITERIA})
    if refs is None and any(row['values']['RULE_SET_TYPE']=='AUDIT_LIST' and row['values']['MONTHLY_TOTAL_RULE_FLAG']=='Y' for row in rules['rows']):
        raise ValueError('Load fresh Currency choices for the selected environment first.')
    assignments = None
    binding = {'environment':environment,'rules_sha256':rules['sha256'],
               'assignments_sha256':assignments['sha256'] if assignments else None}
    if 'source_binding' in decisions and decisions['source_binding'] != binding:
        raise ValueError('EBS decisions belong to different source bytes or environment. Review the changed source and regenerate the decisions.')
    result = {'task_code':TASK,'source_kind':'ebs-audit-list-csv','status':'invalid','executionReady':False,
              'environment':environment,'rows':[],'issues':[],'sources':{'rules':rules,'assignments':assignments},
              'decisions':decisions,'source_binding':binding,
              'decisions_sha256':digest_json(decisions),
              'lineage':[],'excluded_rows':[],'preserved_values':[]}
    issues = result['issues']; prepared = []; parents = {}; ids = set(); names = set(); target_keys = set()
    consumed=set(); exclusions_used=set()
    fields = {s['entity']:{f['key']:f for f in s['fields']} for s in catalog()['sheets']}
    def issue(entity,record,field,message):
        issues.append({'source':entity,'record':record['record'],'line':record['line_start'],'field':field,'message':message})
    def target(entity,record,key,value,out):
        try:
            if value is None or value=='': raise ValueError('A value is required.')
            out[key]=normalize(fields[entity][key],value,'inlineStr',False,refs)
            if key in ('Name','Description') and str(value).startswith(('=','+','@')):
                raise ValueError('This formula-like text cannot be transferred faithfully by the workbook writer. Resolve the literal target value.')
        except ValueError as exc: issue(entity,record,key,str(exc))
    def identity(entity,record,key,seen):
        value=record['values'].get(key,'')
        if not re.fullmatch(r'[0-9]+',value) or int(value)<=0:
            issue(entity,record,key,'A literal positive EBS identifier is required.'); return value
        canonical=int(value)
        if canonical in seen: issue(entity,record,key,'Duplicate or numerically ambiguous EBS identifier.')
        seen.add(canonical); return value
    def decision(group,key,record,required=False):
        item=decisions.get(group,{}).get(key)
        if item is None:
            if required: issue(group,record,key,'Provide the target value and its existing customer/source decision_ref.')
            return None
        consumed.add((group,key))
        if (not isinstance(item,dict) or set(item)!={'value','decision_ref'} or not isinstance(item['value'],str)
                or not item['value'] or not isinstance(item['decision_ref'],str) or not item['decision_ref'].strip()):
            issue(group,record,key,'Mapping requires nonempty value and decision_ref.'); return None
        return item['value']
    def extra_values(entity,record,allowed,identifier):
        for field,value in record['values'].items():
            if value=='': continue
            if field in WHO:
                result['preserved_values'].append({'source':entity,'record':record['record'],'field':field,'value':value,'status':'source_audit_only'})
            elif field not in allowed:
                excluded=decisions.get('exclusions',{}).get(entity,{}).get(identifier,{}).get(field)
                if (isinstance(excluded,dict) and set(excluded)=={'reason','decision_ref'}
                        and all(isinstance(v,str) and v.strip() for v in excluded.values())):
                    exclusions_used.add((entity,identifier,field))
                    result['preserved_values'].append({'source':entity,'record':record['record'],'field':field,'value':value,'status':'explicit_scope_exclusion',**excluded})
                elif excluded is None:
                    result['preserved_values'].append({'source':entity,'record':record['record'],'field':field,'value':value,'status':'source_only_not_imported'})
                else:
                    issue(entity,record,field,'Use a reason and decision_ref for an explicitly supplied source-only exclusion.')
    for record in rules['rows']:
        values=record['values']; identifier=identity('rules',record,'RULE_SET_ID',ids)
        if identifier in parents: continue
        parents[identifier]=None
        if not values['RULE_SET_TYPE']:
            issue('rules',record,'RULE_SET_TYPE','Rule family is missing; it cannot be inferred from the name.'); continue
        if values['RULE_SET_TYPE']!='AUDIT_LIST':
            result['excluded_rows'].append({'source':'rules','record':record['record'],'reason':'different_rule_family','rule_set_type':values['RULE_SET_TYPE']}); continue
        out={'entity':RULE}; mapped_name=decision('rule_names',identifier,record)
        target(RULE,record,'Name',mapped_name if mapped_name is not None else values['RULE_SET_NAME'],out)
        if out.get('Name') in names: issue('rules',record,'RULE_SET_NAME','Multiple source rules map to the same exact Fusion name.')
        names.add(out.get('Name'))
        action=decision('rule_actions',identifier,record) or 'create'
        target(RULE,record,'operation',action,out)
        if values.get('DESCRIPTION'): target(RULE,record,'Description',values['DESCRIPTION'],out)
        enabled=0
        for source_flag,source_limit,flag,limit,days in CRITERIA:
            value=values.get(source_flag)
            if value not in ('Y','N'):
                issue('rules',record,source_flag,'Use an explicit Y or N. Blank, NULL and unknown codes are not defaulted.'); continue
            target(RULE,record,flag,value,out)
            if value=='Y':
                enabled+=1
                target(RULE,record,limit,values.get(source_limit,''),out)
                target(RULE,record,days,values.get('AUDIT_TERM_DURATION_DAYS',''),out)
                result['lineage'].append({'source_record':record['record'],'source_field':'AUDIT_TERM_DURATION_DAYS','target_field':days,'translation':'shared_duration_to_enabled_criterion'})
            elif values.get(source_limit,'')!='':
                result['preserved_values'].append({'source':'rules','record':record['record'],'field':source_limit,'value':values[source_limit],'status':'inactive_criterion_not_applied'})
        if not enabled:
            issue('rules',record,'AUDIT_TERM_DURATION_DAYS','An EBS duration-only rule has no qualified equivalent in this task. Preserve the manual-audit duration requirement for review.')
        if out.get('MonthlyTotalFlag')=='Y':
            currency=decision('monthly_currencies',identifier,record,required=True)
            if currency is not None:
                if values.get('CURRENCY_CODE') and values['CURRENCY_CODE']!=currency:
                    issue('rules',record,'CURRENCY_CODE','Changing currency without converting the source amount is unsupported.')
                target(RULE,record,'MonthlyTotalCurrencyCode',currency,out)
        if values.get('CURRENCY_CODE'):
            result['preserved_values'].append({'source':'rules','record':record['record'],'field':'CURRENCY_CODE','value':values['CURRENCY_CODE'],'status':'source_context_not_implicit_monthly_unit'})
        extra_values('rules',record,RULE_FIELDS,identifier)
        parents[identifier]=out; prepared.append(out)
    if not any(v is not None for v in parents.values()):
        issues.append({'source':'rules','message':'No AUDIT_LIST rule was selected.'})
    for group,entries in decisions.items():
        if group=='source_binding':
            continue
        if group!='exclusions':
            for key in entries:
                if (group,key) not in consumed: issues.append({'source':'decisions','field':group+'.'+key,'message':'Mapping was not used. Correct its exact source identity or remove the unintended decision.'})
        else:
            for entity,identities in entries.items():
                if entity != 'rules' or not isinstance(identities,dict): raise ValueError('Exclusions must use rules and exact source identities.')
                for identifier,exclusions in identities.items():
                    if not isinstance(exclusions,dict): raise ValueError('Each exclusion must identify exact source fields.')
                    for field in exclusions:
                        if (entity,identifier,field) not in exclusions_used: issues.append({'source':'decisions','field':f'exclusions.{entity}.{identifier}.{field}','message':'Exclusion was not used for a nonempty unmapped source setting.'})
    for entity in (RULE,):
        if sum(r['entity']==entity for r in prepared)>500: issues.append({'source':entity,'message':'The workbook supports at most 500 rows per sheet. Select the intended scope.'})
    if not issues: result.update(status='parsed',rows=prepared)
    return result


def validate_model(model, references, environment):
    """Recompute an EBS review before preparing derived artifacts, as other Expenses
    adapters regenerate intent instead of trusting edited normalized reports.
    This binds data, not user authorization; workbook edits remain normal input.
    """
    if (model.get('task_code') != TASK or model.get('source_kind') != 'ebs-audit-list-csv'
            or model.get('environment') != environment or model.get('status') != 'parsed'
            or model.get('executionReady') is not False):
        raise ValueError('Use a resolved same-environment EBS review; intake is not import approval.')
    try:
        sources = model['sources']
        regenerated = convert(Path(sources['rules']['path']),
                              Path(sources['assignments']['path']) if sources['assignments'] else None,
                              model['decisions'],references,environment)
    except (KeyError,TypeError) as exc:
        raise ValueError('EBS review is missing its source or mapping binding. Regenerate intake.') from exc
    if regenerated != model:
        raise ValueError('EBS review differs from its source, decisions or binding. Regenerate intake before preparing import artifacts.')
    return regenerated


def make_fsm_design(model, references, environment, baseline_path, currency_receipts=None):
    """Map a source-bound CSV review into the existing task's FSM design input.

    This is local preparation, not import authorization. Exact Currency GET
    evidence comes from the task's existing reference-validation workflow.
    """
    import tempfile
    model = validate_model(model,references,environment)
    if model['excluded_rows']:
        raise ValueError('The CSV contains other rule families; route or resolve those records before importing a partial batch.')
    contract = json.loads(read_input_bytes(Path(__file__).resolve().parents[1]/'e2e-adapter.json'))
    baseline_bytes = read_input_bytes(baseline_path)
    # Reuse the task's package reader on one immutable, validated local snapshot.
    with tempfile.TemporaryDirectory(prefix='audit-list-csv-baseline-') as folder:
        snapshot = Path(folder)/'baseline.zip'; snapshot.write_bytes(baseline_bytes)
        baseline = fsm_adapter._read_package(snapshot,contract)
    if baseline.metadata.get('ProcessEnv') != environment or baseline.metadata.get('ProcessStatus') != 'COMPLETED':
        raise ValueError('Use a completed same-environment current-setup export for this task.')
    names = [row.get('Name') for row in baseline.rows[RULE]]
    if any(not name for name in names) or len(names)!=len(set(names)):
        raise ValueError('The baseline contains missing or ambiguous exact rule names.')
    names = set(names)
    needed = {row['MonthlyTotalCurrencyCode'] for row in model['rows'] if row.get('MonthlyTotalFlag')=='Y'}
    prerequisites = []
    if needed:
        receipt = currency_receipts or {}
        try:
            captured_at = receipt['captured_at']
            if not isinstance(captured_at,str):
                raise ValueError('captured_at must be text.')
            age = (datetime.now(timezone.utc)-datetime.fromisoformat(captured_at.replace('Z','+00:00'))).total_seconds()
            items = receipt['items']
            valid = receipt['environment']==environment and 0<=age<=3600 and isinstance(items,list)
        except (KeyError,TypeError,ValueError):
            valid = False; items = []
        if not valid:
            raise ValueError('Complete the task Currency preflight and provide fresh same-environment exact-code receipts.')
        for code in sorted(needed):
            matches = [item for item in items if isinstance(item,dict) and item.get('entity')==RULE
                       and item.get('field')=='MonthlyTotalCurrencyCode' and item.get('resolver')=='RES-CURRENCY'
                       and item.get('value')==code and item.get('status')=='verified' and item.get('evidence')]
            if len(matches)!=1:
                raise ValueError('Each monthly Currency needs one successful exact-code preflight receipt.')
            prerequisites.append({key:matches[0][key] for key in ('entity','field','resolver','value','status','evidence')})
    source_rows = [row for row in model['sources']['rules']['rows'] if row['values']['RULE_SET_TYPE']=='AUDIT_LIST']
    if len(source_rows)!=len(model['rows']):
        raise ValueError('CSV review row coverage changed; regenerate the intake.')
    operations = []
    for source,row in zip(source_rows,model['rows']):
        identity = source['values']['RULE_SET_ID']; exists = row['Name'] in names
        explicit = identity in model['decisions'].get('rule_actions',{})
        action = row['operation'] if explicit else ('update' if exists else 'create')
        if (action=='create' and exists) or (action=='update' and not exists):
            raise ValueError('The explicit rule action conflicts with the fresh baseline; resolve the exact rule identity.')
        operations.append({'id':f'CSV-{len(operations)+1:03d}','action':action,'entity':RULE,
                           'targetKey':{'Name':row['Name']},
                           'values':{key:value for key,value in row.items() if key not in ('entity','operation','Name')},
                           'preserveOtherValues':True,'preserveUnspecifiedRows':True})
    return {'task':{'name':'Manage Expense Audit List Rules','code':TASK},'operations':operations,
            'prerequisites':prerequisites,'sourceBinding':model['source_binding'],
            'baselineSha256':baseline.archive_sha256}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--detect',type=Path,help='Identify this task from CSV headers and rule family; no external calls.')
    source.add_argument('--csv','--rules',dest='rules',type=Path)
    parser.add_argument('--assignments',type=Path,help=argparse.SUPPRESS)
    parser.add_argument('--decisions',type=Path);parser.add_argument('--references',type=Path)
    parser.add_argument('--environment');parser.add_argument('--project-root',type=Path)
    parser.add_argument('--output',type=Path);parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--baseline',type=Path);parser.add_argument('--design-output',type=Path)
    parser.add_argument('--currency-receipts',type=Path)
    args=parser.parse_args()
    try:
        if args.detect:
            if any((args.assignments,args.decisions,args.references,args.environment,args.project_root,args.output,args.baseline,args.design_output,args.currency_receipts)):
                raise ValueError('Use --detect alone; detection does not prepare or import data.')
            result=detect_csv(args.detect);print(json.dumps(result));return 0 if result['status']=='matched' else 2
        if not all((args.environment,args.project_root,args.output)):
            raise ValueError('CSV mapping requires environment, project-root and output; enabled monthly amounts also require references.')
        if args.design_output and not args.baseline:
            raise ValueError('A design output requires the fresh current-setup baseline.')
        outputs=[p for p in (args.output,args.design_output) if p]
        validate_new_outputs(outputs,[p for p in (args.rules,args.assignments,args.decisions,args.references,args.baseline,args.currency_receipts) if p])
        project=args.project_root.absolute();output=args.output.absolute()
        if not (project/'state/project-state.json').is_file() or any(not p.absolute().is_relative_to(project/'artifacts') for p in outputs):
            raise ValueError('Choose an initialized project and a new report inside its artifacts directory.')
        result=convert(args.rules,args.assignments,read_decisions(args.decisions) if args.decisions else {},args.references,args.environment)
        design=None
        if args.design_output and not result['issues']:
            receipts=json.loads(read_input_bytes(args.currency_receipts)) if args.currency_receipts else None
            design=make_fsm_design(result,args.references,args.environment,args.baseline,receipts)
        if not args.dry_run:
            output.parent.mkdir(parents=True,exist_ok=True)
            with output.open('x') as stream: json.dump(result,stream,indent=2);stream.write('\n')
            if design is not None:
                args.design_output.parent.mkdir(parents=True,exist_ok=True)
                with args.design_output.open('x') as stream:json.dump(design,stream,indent=2);stream.write('\n')
        print(json.dumps({'status':result['status'],'rows':len(result['rows']),'issues':result['issues'],'outputWritten':not args.dry_run,'designWritten':not args.dry_run and design is not None}))
        return 2 if result['issues'] else 0
    except (ValueError,OSError,csv.Error,UnicodeError,KeyError,TypeError) as exc:
        print('EBS CSV intake: '+str(exc),file=sys.stderr);return 2


if __name__=='__main__':raise SystemExit(main())
