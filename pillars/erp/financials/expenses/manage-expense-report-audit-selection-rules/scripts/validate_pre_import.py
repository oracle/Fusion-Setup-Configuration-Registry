"""Read-only saved-workbook gate; never generates or submits an import package."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile
import audit_selection_semantics as semantics
runtime=semantics.core
from intake_workbook import parse_workbook
from lookup_values import load_catalog

ROOT=Path(__file__).resolve().parents[1]
TASK='EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES'


def digest(path):
    return hashlib.sha256(runtime.read_input_bytes(Path(path))).hexdigest()


def check_evidence(evidence, environment, workbook, baseline, references):
    """Evidence is recorded by the routed reviewer, never inferred from input cells."""
    if not isinstance(evidence,dict):raise ValueError('UI evidence must be an object.')
    if (evidence.get('schema_version')!=1 or evidence.get('task_code')!=TASK
            or evidence.get('environment')!=environment):
        raise ValueError('UI evidence must match this task and selected environment.')
    try:
        captured_at=evidence['captured_at']
        if not isinstance(captured_at,str):
            raise ValueError('captured_at must be text.')
        captured=datetime.fromisoformat(captured_at.replace('Z','+00:00'))
        age=(datetime.now(timezone.utc)-captured).total_seconds()
    except (KeyError,TypeError,ValueError):
        raise ValueError('UI evidence needs a timezone-aware capture time.')
    if not 0<=age<=3600:raise ValueError('UI evidence must be verified within the last hour.')
    for key,path in [('workbook_sha256',workbook),('baseline_sha256',baseline),('references_sha256',references)]:
        if evidence.get(key)!=digest(path):raise ValueError('Changed input invalidates UI evidence: '+key)
    if not isinstance(evidence.get('evidence_ref'),str) or not evidence['evidence_ref'].strip():
        raise ValueError('UI evidence needs its reviewed source reference.')
    if evidence.get('baseline_current_and_complete') is not True:
        raise ValueError('A fresh complete same-task baseline must be independently verified.')
    entries=evidence.get('rules')
    if not isinstance(entries,list) or any(not isinstance(r,dict) or not isinstance(r.get('name'),str) or not r['name'] for r in entries):
        raise ValueError('UI evidence requires an unambiguous rule inventory.')
    if len({r['name'] for r in entries})!=len(entries):raise ValueError('Duplicate rule identity in UI evidence.')
    return {r['name']:r for r in entries}


def check_records(parsed, contract, baseline, references, rule_evidence):
    """Validate current resulting state and update locks; return diagnostics only."""
    issues=[];operations=[]
    for row in parsed['rows']:
        name=row['Name'];cell=row.get('source_cells',{}).get('Name','workbook')
        def issue(message):issues.append({'cell':cell,'message':message})
        matches=[r for r in baseline.rows.get('EXM_AUDIT_RULE',[]) if r.get('Name')==name]
        if row['operation']=='create' and matches:
            issue('Create identity already exists; do not overwrite or rename an existing rule.');continue
        if row['operation']=='update':
            if len(matches)!=1:issue('Update requires exactly one complete saved rule.');continue
            proof=rule_evidence.get(name,{})
            # Source bean locks status 1 (past/current assignment). Future-only status 2 is editable.
            status=proof.get('assignment_status')
            if type(status) is not int or status not in (0,1,2):
                issue('Assignment edit eligibility is unverified; absence from CSV is not proof of no assignments.');continue
            if status==1:issue('The UI locks this rule because it has a past/current assignment.');continue
            if proof.get('ui_only_preservation_verified') is not True or not proof.get('evidence_ref'):
                issue('Verify preservation of keyword and other UI-only settings before updating.');continue
        values={k:v for k,v in row.items() if k not in {'Name','operation','source_row','source_column','source_cells'}}
        op={'id':'row-'+str(row['source_row']),'action':row['operation'],'entity':'EXM_AUDIT_RULE',
            'targetKey':{'Name':name},'values':values}
        try:semantics.validate(contract,{'operations':[op]},baseline)
        except (runtime.AdapterError,ValueError) as exc:issue(str(exc));continue
        retained=matches[0] if row['operation']=='update' else {}
        result={**retained,**values}
        if result.get('TotalAmountFlag')=='Y':
            permitted={r['code'] for r in references['currencies']}
            if result.get('TotalAmountCurrencyCode') not in permitted:
                issue('Resulting currency is not an enabled monetary currency in the fresh environment list.');continue
        operations.append(op)
    return issues,len(operations)


def validate(workbook, baseline_path, references_path, environment, evidence_path):
    result={'task_code':TASK,'environment':environment,'status':'invalid','issues':[],
            'ready_for_import':False,'rows_released':0}
    try:
        references=load_catalog(references_path,environment)
        if not references['currencies']:raise ValueError('A complete nonempty environment currency list is required.')
        parsed=parse_workbook(workbook,references_path,environment)
        if parsed['issues']:result['issues']=parsed['issues'];return result
        if not parsed['rows']:raise ValueError('Workbook contains no requested rules.')
        evidence=json.loads(runtime.read_input_bytes(Path(evidence_path)).decode('utf-8'))
        rules=check_evidence(evidence,environment,workbook,baseline_path,references_path)
        contract=runtime._load_contract(ROOT/'e2e-adapter.json')
        baseline=runtime._read_package(Path(baseline_path),contract)
        value=baseline.metadata['ProcessEnv'];url=urlsplit(value)
        if value!=environment and not (url.scheme=='https' and url.hostname==environment+'.fusionapps.ocs.oc-test.com' and not url.username and not url.password and url.port in (None,443)):
            raise ValueError('Baseline ProcessEnv differs from the selected environment.')
        issues,count=check_records(parsed,contract,baseline,references,rules)
        result['issues']=issues
        if not issues:
            result.update(status='validated',validated_rule_count=count,
                message='Reviewed UI/input checks passed. No rows or package released; exact-package, live qualification and governed approval gates still apply.')
    except (OSError,ValueError,KeyError,TypeError,IndexError,runtime.AdapterError,zipfile.BadZipFile,ET.ParseError) as exc:
        result['issues'].append({'cell':'pre-import','message':str(exc)})
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workbook',type=Path);p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--references',type=Path,required=True);p.add_argument('--environment',required=True)
    p.add_argument('--ui-evidence',type=Path,required=True)
    a=p.parse_args();result=validate(a.workbook,a.baseline,a.references,a.environment,a.ui_evidence)
    print(json.dumps(result,indent=2));return 0 if result['status']=='validated' else 2


if __name__=='__main__':raise SystemExit(main())
