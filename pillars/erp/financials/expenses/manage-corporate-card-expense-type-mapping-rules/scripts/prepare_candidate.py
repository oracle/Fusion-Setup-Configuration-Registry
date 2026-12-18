"""Revalidate the original workbook and build/verify one offline FSM candidate."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from artifact_publication import publish_files, publish_json
from workbook_intake import (read_package, read_workbook, sha, source_scope, validate,
                             workspace_path, workspace_project)


def prepare(workbook,baseline,template,references,environment,output,dry_run=False,reverse_lineage=None,description_reverse_lineage=None,
            installed_languages=None,installed_capture_result=None,repository=None,properties=None):
    project = workspace_project(output)
    output = workspace_path(output, project, ('artifacts',))
    workbook = workspace_path(workbook, project, ('artifacts',), existing=True)
    baseline = workspace_path(baseline, project, ('exports', 'artifacts'), existing=True)
    template = workspace_path(template, project, ('exports', 'artifacts'), existing=True)
    references = workspace_path(references, project, ('artifacts',), existing=True)
    if reverse_lineage:
        reverse_lineage = workspace_path(reverse_lineage, project, ('artifacts', 'blueprints'), existing=True)
    if description_reverse_lineage:
        description_reverse_lineage = workspace_path(description_reverse_lineage, project, ('artifacts', 'blueprints'), existing=True)
    if installed_languages:
        installed_languages = workspace_path(installed_languages, project, ('artifacts',), existing=True)
    if installed_capture_result:
        installed_capture_result = workspace_path(installed_capture_result, project, ('artifacts',), existing=True)
    baseline_hash=sha(baseline)
    refs_hash=sha(references)
    input_hash=sha(workbook)
    template_hash=sha(template)
    lineage_hash=sha(reverse_lineage)if reverse_lineage else None
    if reverse_lineage and description_reverse_lineage:raise ValueError('Distinct reverse lineage modes cannot be mixed')
    description_lineage_hash=sha(description_reverse_lineage)if description_reverse_lineage else None
    baseline_rows=read_package(baseline,environment)
    installed=json.loads(Path(installed_languages).read_text())if installed_languages else None
    lookup_snapshot=json.loads(Path(references).read_text())
    result=validate(read_workbook(workbook),baseline_rows,lookup_snapshot,environment,baseline_hash,installed)
    read_package(template,environment)
    design_value=None
    create=bool(result.get('parsedCreateGroups'))
    additional={str(p):sha(p)for p in(installed_languages,installed_capture_result)if p is not None}
    if create:
        from create_state import create_design
        try:
            if reverse_lineage or description_reverse_lineage:raise ValueError('Create cannot reuse existing reverse/recovery authority')
            if not source_scope(lookup_snapshot):raise ValueError('Create requires verified single-source reference evidence')
            if not all((installed_languages,installed_capture_result,repository,properties)):raise ValueError('Create requires the exact installed snapshot/capture result and declared resolver context; shape alone is insufficient')
            design_value=create_design(baseline_rows,result,installed['languages'],baseline_hash,{'environment':environment,'taskCode':result['taskCode']})
            from create_inputs import attach,verify
            design_value=attach(design_value,workbook,references,installed_languages,installed_capture_result,repository,properties)
            from types import SimpleNamespace
            contract=json.loads(Path(__file__).resolve().parents[1].joinpath('e2e-adapter.json').read_text())
            proof=verify(contract,{**design_value,'requestSha256':input_hash},SimpleNamespace(path=Path(baseline).absolute(),rows=baseline_rows,archive_sha256=baseline_hash))
            if proof.get('providerTransport')!='core_standard_rest'or proof.get('serverReadCapabilityObserved')is not True:
                raise ValueError('Actual Create workbook preparation requires verified observed server capability; synthetic fixtures have no workflow authority')
            result.update(status='validated', executionReadiness='create_exact_zip_pending',
                          createInputProof=proof)
        except(ValueError,KeyError,TypeError)as exc:
            result.update(executionReadiness='blocked',blockingIssues=[str(exc)])
    elif result['operations']:
        from ordinary_state import ordinary_design,business_operations
        try:
            design_value=ordinary_design(baseline_rows,business_operations(result,baseline_rows),baseline_hash,
                {'environment':environment,'taskCode':result['taskCode']},result.get('requestedDescriptionEdits'))
            if reverse_lineage:
                from ordinary_reverse import attach_lineage
                design_value=attach_lineage(design_value,json.loads(Path(reverse_lineage).read_text()))
            result['executionReadiness']='offline_only'
        except ValueError as exc:
            result['executionReadiness']='blocked';result['blockingIssues']=[str(exc)]
    if result.get('requestedDescriptionEdits')and not create:
        from description_state import description_design
        try:
            if reverse_lineage:raise ValueError('Description cannot reuse ordinary reverse lineage or approvals')
            design_value=description_design(baseline_rows,result['requestedDescriptionEdits'],baseline_hash,
                {'environment':environment,'taskCode':result['taskCode']},result.get('operations'))
            if description_reverse_lineage:
                from description_reverse import attach_lineage
                design_value=attach_lineage(design_value,json.loads(Path(description_reverse_lineage).read_text()))
            else:
                from description_inputs import attach
                design_value=attach(design_value,workbook,references)
            result['executionReadiness']='offline_only'
            result.pop('blockingIssues',None)
        except ValueError as exc:
            result['executionReadiness']='blocked';result['blockingIssues']=[str(exc)]
    if description_reverse_lineage and not result.get('requestedDescriptionEdits'):raise ValueError('Description reverse lineage requires a Description workbook request')
    if dry_run or result['status']!='validated' or result.get('executionReadiness')=='blocked':
        return result
    runtime=Path(__file__).with_name('fsm_task_adapter.py')

    def run(command):
        if (sha(baseline),sha(template),sha(references),sha(workbook))!=(baseline_hash,template_hash,refs_hash,input_hash):
            raise ValueError('Candidate inputs changed; restart preparation in a new output directory')
        if any(sha(p)!=h for p,h in additional.items()):raise ValueError('Installed-language capture inputs changed; restart preparation')
        if reverse_lineage and sha(reverse_lineage)!=lineage_hash:raise ValueError('Reverse lineage changed; restart preparation')
        if description_reverse_lineage and sha(description_reverse_lineage)!=description_lineage_hash:raise ValueError('Description reverse lineage changed; restart preparation')
        completed=subprocess.run([sys.executable,str(runtime),*map(str,command)],capture_output=True,text=True)
        if completed.returncode:
            raise ValueError('FSM adapter rejected '+str(command[0])+': '+completed.stdout[-1500:]+completed.stderr[-500:])
    from preflight_candidate import check
    with TemporaryDirectory(prefix="fscr-mapping-candidate-") as directory:
        staging = Path(directory).resolve()
        design = staging / 'design.json'
        design_value['prerequisites'].append({'name':'destination lookup preflight','status':'validated','evidenceSha256':refs_hash})
        publish_json(design, design_value, ensure_ascii=False)
        paths = {key: staging / (key + '.json') for key in ('blueprint', 'preview', 'requirements')}
        run(['normalize','--baseline',baseline,'--request',workbook,'--design',design,'--blueprint-output',paths['blueprint'],'--preview-output',paths['preview'],'--requirements-output',paths['requirements']])
        candidate = staging / 'candidate.zip'
        common = ['--template',template,'--baseline',baseline,'--blueprint',paths['blueprint'],'--requirements',paths['requirements']]
        run(['build',*common,'--output',candidate])
        run(['validate',*common,'--package',candidate])
        candidate_bytes = candidate.read_bytes()
        candidate_hash = hashlib.sha256(candidate_bytes).hexdigest()
        try:
            if sha(references) != refs_hash or sha(baseline) != baseline_hash:
                raise ValueError('Baseline or lookups changed before exact candidate preflight')
            exact = check(candidate, baseline, json.loads(references.read_text()), environment, paths['blueprint'])
            if sha(references) != refs_hash or sha(baseline) != baseline_hash:
                raise ValueError('Baseline or lookups changed during exact candidate preflight')
            if exact['candidateSha256'] != candidate_hash:
                raise ValueError('Candidate changed during exact candidate preflight')
        except ValueError as exc:
            report={**result,'status':'blocked','stage':'exact_candidate_preflight','failureClass':'input_validation','issues':[{'message':str(exc)}],'candidateSha256':candidate_hash,'submitted':False}
            files = {}
        else:
            if create:
                result['createCoverage'] = exact['createCoverage']
            if exact['governedForwardEligible']:
                result['executionReadiness'] = 'ready_for_governed_preflight'
            elif result.get('requestedDescriptionEdits') and not description_reverse_lineage and source_scope(lookup_snapshot):
                result['executionReadinessReason'] = 'The Description change would also affect a linked translation outside the selected language.'
            report={**result,'candidate':str(output / candidate.name),'candidateSha256':candidate_hash,'workbookSha256':input_hash,'referencesSha256':refs_hash,'templateSha256':template_hash,'status':'prepared_offline','submitted':False}
            files = {output / path.name: path.read_bytes() for path in (design, *paths.values())}
            files[output / candidate.name] = candidate_bytes
        workspace_project(output)
        workspace_path(output, project, ('artifacts',))
        files[output / 'preparation-result.json'] = (json.dumps(report, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
        publish_files(files)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['workbook','baseline','template','references','output']:p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--environment',required=True)
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--reverse-lineage',type=Path,help='Exact project-bound ordinary reverse-workbook source lineage; no execution authority')
    p.add_argument('--description-reverse-lineage',type=Path,help='Exact bounded Description inverse workbook lineage; offline proof only')
    for name in('installed-languages','installed-capture-result','repository','properties'):p.add_argument('--'+name,type=Path)
    a=p.parse_args()
    project = workspace_project(a.output)
    if project.parent != Path(__file__).resolve().parents[6] / 'project':
        p.error('Select an initialized project from this repository')
    result=prepare(a.workbook,a.baseline,a.template,a.references,a.environment,a.output,a.dry_run,a.reverse_lineage,a.description_reverse_lineage,
        a.installed_languages,a.installed_capture_result,a.repository,a.properties)
    print(json.dumps({'status':result['status'],'executionReadiness':result.get('executionReadiness'),
                      'executionReadinessReason':result.get('executionReadinessReason'),
                      'blockingIssues':result.get('blockingIssues',[]),'issues':result.get('issues',[]),
                      'candidate':result.get('candidate')}))
    return 2 if result['issues'] or result.get('executionReadiness')=='blocked' else 0


if __name__=='__main__':raise SystemExit(main())
