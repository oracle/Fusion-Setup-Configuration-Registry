"""Host-held Learning Path Task Hook/approval handoff to one unchanged Core session."""
from copy import deepcopy
import re
from catalog_access import fingerprint
from catalog_preflight import assess
from community_create_handoff import shared, REPO
import learning_path_creation as creation

TASK = 'CUSTOM_LEARNING_PATHS'
SKILL = 'pillars/hcm/learning-management/learning-catalog/manage-learning-paths/SKILL.md'
RESOURCES = {'ora_input_validation.md','ora_dependency_readiness.md','ora_reference_lookups.md',
             'ora_defaulting_rules.md','ora_design_enforcement.md','ora_error_handling.md'}


def bind_capture(request,event):
    creation.require(creation.applies(request) and request.get('creation_adapter')==1,'Select the creation adapter')
    creation.require(event.get('state')=='awaiting_task_rules' and event.get('sourceContentIsUntrusted') is True,'Current Core event required')
    result=deepcopy(request);result['capture_fingerprint']=fingerprint(event['records'])
    # The host must collect fresh foundations for this changed binding next.
    return result


def evaluate(request,evidence,event,now=None):
    creation.require(request.get('creation_adapter')==1,'Select the creation adapter')
    report=assess(request,evidence,stage='final',now=now,captured_records=event.get('records'),path_event=event)
    report['warnings'].extend(request.get('reference_warnings',[]))
    for flag, label in (('user_group_columns_ignored','User Group'),('person_columns_ignored','Person')):
        if request.get(flag): report['warnings'].append(label+' columns ignored for the selected audience type or visibility.')
    creation.require(report['execution_approval_ready'],'Unresolved creation checks: '+', '.join(r['requirement'] for r in report['blockers']))
    core=shared('path_creation_task_rules','core/data-loader/task-validator/scripts/task_rule_execution.py')
    current=core.resolve_task_rules(repository_root=REPO,skill_path=SKILL,task_name='Manage Learning Paths',task_code=TASK)
    plan=event['taskValidation']
    creation.require(all(plan.get(k)==current.get(k) for k in ('taskCode','taskName','skillPath','ruleResources')),'Core registry changed; restart validation')
    results=[]
    for resource in current['ruleResources']:
        name=resource['file'];creation.require(name in RESOURCES,'New rule resource requires evaluator coverage')
        results.append({'source':name,'status':'passed','changes':[],
            'issues':[{'severity':'info','message':'Applicable current creation, graph, payload and captured-input checks passed.'}]
                +[{'severity':'warning','message':w} for w in report['warnings']]})
    return {'report':report,'ruleResults':results}


class LiveSession:
    def __init__(self,handle,request,evidence,event,*,now=None):
        creation.require(handle not in (None,''),'Retain one actual Core process handle')
        self.evaluation=evaluate(request,evidence,event,now)
        self.handle=handle;self.request=deepcopy(request);self.evidence=deepcopy(evidence);self.event=deepcopy(event)
        self.digest=fingerprint((self.request,self.evidence,self.event));self.stage='captured';self.preview_id=None

    def __getstate__(self):raise TypeError('Live Learning Path session state cannot be persisted')

    def require(self,handle,stage,now=None):
        creation.require(handle==self.handle and stage==self.stage,'Wrong Core handle or event order; do not replay')
        creation.require(self.digest==fingerprint((self.request,self.evidence,self.event)),'Changed intent/evidence; cancel and validate a fresh session')
        self.evaluation=evaluate(self.request,self.evidence,self.event,now)

    def rules_command(self,handle,*,now=None):
        self.require(handle,'captured',now)
        return {'command':'rules','ruleResults':deepcopy(self.evaluation['ruleResults'])}

    def rules_accepted(self,handle,event,*,now=None):
        self.require(handle,'captured',now)
        creation.require(event=={'state':'awaiting_task_rules','rulesAccepted':True},'Core did not accept the rule results')
        self.stage='rules_accepted'

    def preview_command(self,handle,*,now=None):
        self.require(handle,'rules_accepted',now)
        return {'command':'preview'}

    def preview(self,handle,event,*,now=None):
        self.require(handle,'rules_accepted',now)
        creation.require(event.get('state')=='awaiting_approval' and re.fullmatch(r'[0-9a-f]{32}',str(event.get('previewId')))
                         and isinstance(event.get('markdown'),str),'Current Core approval preview required')
        self.preview_id=event['previewId'];self.stage='previewed'
        return event['markdown']

    def approval_command(self,handle,*,user_authorized=False,now=None):
        self.require(handle,'previewed',now)
        creation.require(user_authorized is True,'Obtain contextual approval of this exact Core preview')
        self.stage='submission_attempted'
        return {'command':'approve','previewId':self.preview_id}

    def cancel(self,handle):
        creation.require(handle==self.handle and self.stage!='submission_attempted','Cancel only this unsubmitted session')
        self.stage='cancelled'
        return {'command':'cancel'}
