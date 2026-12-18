"""Add exact Person/User Group audiences to an existing Private Learning Path.

Conversation selections and Core rows stay in memory; all mutations, preview
approval and serialization use Core. No parent write or indexing is prepared.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from types import SimpleNamespace

from community_create_handoff import shared
from catalog_foundations import FoundationReads
import learning_path_audience as audience
import learning_path_post_import as post
import learning_path_workbook_session as workbook
import learning_path_workflow_session as workflow


def selections(args):
    rows = []
    for field, kind, category in (('person_number','number','Person'), ('person_name','name','Person'),
            ('person_email','email','Person'), ('group_number','number','User Group'), ('group_name','name','User Group')):
        for value in getattr(args, field, ()) or ():
            rows.append({'type': category, 'reference': {'kind': kind, 'value': value}})
    return rows


def create(args, core, *, progress=lambda value: None):
    selected = selections(args)
    from self_paced_visibility import audience as validate_selections
    validate_selections(selected)
    from self_paced_state import number
    key = number(args.path_number)
    project = workbook.project_root(args.task_context)
    reads = FoundationReads(project, 'manage-learning-paths', properties=args.properties, token_cache=args.token_cache)
    config = learning_security.checked_config(core.loader.read_config(args.properties, **core.metadata.oauth_kwargs(args)))
    run_id = core.metadata.read_run_id(args.run_config)
    import learning_core
    hook = learning_core.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    if (str(run_id) != binding['workerJourneyId'] or str(run_id) != str(reads.runbook_ref)
            or hook.require_runbook_binding(binding)['serverUrl'].rstrip('/') != config['host'].rstrip('/')
            or reads.host.rstrip('/') != config['host'].rstrip('/')):
        raise ValueError('LPT-AUDIENCE: exact active project, environment and Run Book required')
    plan = hook.data_load(args.task_context, 'Manage Learning Paths', args.sequence, False)['taskValidation']
    if (plan.get('taskCode') != 'CUSTOM_LEARNING_PATHS' or plan.get('taskValidationStatus') != 'ready'
            or plan.get('skillPath') != workflow.task.SKILL):
        raise ValueError('LPT-AUDIENCE: ready exact Learning Paths task required')
    request = audience.normalize({'task':'manage-learning-paths','operation':'update','execution_route':'data_loader',
        'environment':reads.environment,'host':reads.host,'runbook_ref':reads.runbook_ref,
        'object_key':key,'scope':{'private_audience':True},
        'inputs':{'learning_path':{'learningItemNumber':key,'learningItemVisibility':'PRIVATE'}}}, selected)
    from catalog_identity import collect
    request, evidence = collect(request, properties=args.properties, token_cache=args.token_cache, no_proxy=True)
    from catalog_access import assess_access, assess_scope
    access = assess_access(request, evidence)
    if access.get('status') != 'satisfied' or assess_scope(request, access, evidence.get('cap'), evidence.get('object_access')).get('status') != 'satisfied':
        raise ValueError('LPT-AUDIENCE: establish path operation access and object scope before audience reads')
    parent = audience.current_parent(reads, {'parent_number':key})
    request, evidence, fact, proposal, schema = post.audience_prepare(request, parent, reads, project)
    if not proposal['rows']:
        return NoOp(key)
    # Explicit in-memory conversation source, not an invented on-disk workbook.
    intake = {'learning_path_number':key,'audiences':selected}
    source = core.SourceSnapshot(Path('learning-path-audience-request.json'), json.dumps(intake,ensure_ascii=False).encode())
    headers = tuple(proposal['rows'][0])
    data = tuple(tuple(row[field] for field in headers) for row in proposal['rows'])
    core.metadata.validate_source_sections((core.metadata.SourceSection('learningItemAudiences',headers),), schema)
    member = core.Member('learningItemAudiences.dat',rows=(('learningItemAudiences',headers,data),))
    load = core.Load(core.loader.timestamped_archive_name('learning-path-audiences.xlsx'),(source.name,),
        members=(member,),account=core.loader.UCM_DOCUMENT_ACCOUNT)
    active = core.LoadSession((source,),(load,),config,run_id,plan,binding,hook=hook,schemas=[schema],
        supports_task_code=core.loader._initiate_action_supports_run_book_task_code(config,getter=core.metadata.get_json))
    active.learning_path_owner = SimpleNamespace(project=project,reads=reads,request=request,evidence=evidence)
    result = workflow.Workflow(active,args,core,progress=progress)
    result.phase='audience';result.parent=parent
    result.audience_owner=workflow.AudienceOwner(request,evidence,fact,proposal,schema,reads,project)
    return result


class NoOp:
    """Terminal host result for independently verified already-present links."""
    state='success'
    confirmed=uploaded=()
    submission_started=False
    def __init__(self,key):self.key=key
    def event(self):return {'state':'success','learningItemNumber':self.key,'audiences':'verified','indexing':{'status':'not_requested'},'message':'Every requested audience is already associated; no load required.'}
    def finish(self,state):self.state=state
    def release(self):pass


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ('task-context','properties','run-config'):parser.add_argument('--'+field,type=Path,required=True)
    parser.add_argument('--path-number',required=True)
    parser.add_argument('--sequence',type=int,required=True)
    for field in ('person-number','person-name','person-email','group-number','group-name'):parser.add_argument('--'+field,action='append',default=[])
    parser.add_argument('--token-cache',default='auto')
    parser.set_defaults(access_token=None,auth_code=None,redirect_url=None,callback_timeout=1,force_login=False,open_browser=False)
    args=parser.parse_args(argv)
    if args.sequence<1:parser.error('Positive sequence required')
    core=shared('path_person_session_core','core/data-loader/scripts/load_session.py')
    output=sys.stdout
    def progress(value):output.write(json.dumps(value,ensure_ascii=False)+'\n');output.flush()
    return core.run_session(args,factory=lambda value:create(value,core,progress=progress))


if __name__=='__main__':raise SystemExit(main())
