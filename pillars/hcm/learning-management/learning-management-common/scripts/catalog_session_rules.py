"""Shared Learning rule plumbing for captured input; no approval or transport."""
from pathlib import Path
import sys
import catalog_import as C

ROOT = C.learning_import.ROOT
sys.path.insert(0, str(ROOT / 'core/data-loader/task-validator/scripts'))
from learning_core import task_rules
resolve_task_rules = task_rules().resolve_task_rules


def task_plan(event, slug):
    code=C.TASKS.get(slug)
    C.require(code is not None, 'Unsupported catalog task.')
    path='pillars/hcm/learning-management/learning-catalog/'+slug+'/SKILL.md'
    p=event.get('taskValidation',{})
    C.require(event.get('state')=='awaiting_task_rules' and p.get('taskCode')==code
              and p.get('skillPath')==path and p.get('taskValidationStatus')=='ready', 'Wrong or unready session task.')
    current=resolve_task_rules(repository_root=ROOT,skill_path=path,task_name=p['taskName'],task_code=code)
    C.require(current['ruleResources']==p.get('ruleResources'), 'Task rules changed; restart session.')
    return current


def sections(event):
    out=[]
    for r in event.get('records',[]):out.extend(r.get('sections',[]))
    for r in event.get('nativeSources',[]):out.extend(C.native_sections(r.get('text')))
    C.canonical(out)
    return out


def compare(event, slug, expected):
    """Expected is ordered (discriminator, list-of-dicts) from domain validation.

    Column order belongs to the captured workbook; every value and every row
    must match. No unknown or blank extra columns are silently dropped.
    """
    actual=sections(event)
    C.require(len(actual)==len(expected),'Captured section count differs from resolved intent.')
    normalized=[]
    for section,(name,rows) in zip(actual,expected):
        headers=section['headers']
        C.require(rows and all(set(r)==set(headers) for r in rows),'Captured columns differ from resolved intent.')
        normalized.append({'discriminator':name,'headers':headers,'rows':[[r[h] for h in headers] for r in rows]})
    return C.compare_captured(event,task_code=C.TASKS[slug],expected_sections=normalized)


def binding(provider, value):
    C.require(value.get('serverUrl')==provider.host and str(value.get('workerJourneyId'))==provider.runbook_ref,
              'Project Run Book differs from selected target.')


def results(plan, messages, warning=None):
    out=[]
    for r in plan['ruleResources']:
        name=r['file'];C.require(name in messages,'New rule resource needs evaluator coverage.')
        issues=[{'severity':'info','message':messages[name]}]
        if warning:issues.append({'severity':'warning','message':warning})
        out.append({'source':name,'status':'passed','issues':issues,'changes':[]})
    return {'ruleResults':out,'write_eligible':False,'status':'ready_for_session_preview'}
