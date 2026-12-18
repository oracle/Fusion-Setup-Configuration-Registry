"""Declare SRC access requirements and suggest user checks after failures."""
from functools import wraps
from copy import deepcopy


BOSS_POLICIES = {
    'module': 'oraErpCoreWorkflows',
    'principal': 'Selected operator',
    'securityView': 'AllRowsAllFields',
    'read': ['ErpWorkflow', 'ErpWorkflowRuleUpload', 'Document', 'ErpWorkflowRuleUploadAttachment'],
    'create': ['ErpWorkflowRuleUpload', 'Document', 'ErpWorkflowRuleUploadAttachment'],
    'update': ['ErpWorkflowRuleUpload', 'Document'],
    'deleteRequired': False,
}


def requirements(security):
    return {
        'assessmentStatus': 'not_checked',
        'evidenceRequired': False,
        'applicationAccess': {
            'seededRole': deepcopy(security.get('seededRole')),
            'customRoleAlternative': 'A custom role containing all associated configuration privileges',
            'configurationPrivileges': deepcopy(security.get('configurationPrivileges', [])),
        },
        'bossPolicies': deepcopy(BOSS_POLICIES),
    }


def troubleshooting(context):
    if isinstance(context, dict):
        execution = context.get('executionContext') or {}
        validation = (context.get('prerequisite_evidence') or {}).get('validation') or {}
        workflow = context.get('workflowCode') or validation.get('workflowCode')
        task = context.get('fsmTaskCode') or execution.get('fsmTaskCode')
    else:
        workflow = getattr(context, 'workflow_code', None)
        task = None
    try:
        from workflow_selection import security_requirements
        security = security_requirements(workflow, task)
    except (ValueError, OSError, KeyError, TypeError):
        security = {}
    return {
        'possibleCause': 'Missing access is one possible cause; the original error is not a confirmed grant diagnosis.',
        'userAction': ('Check the selected user\'s task role or custom-role privileges '
                       'and required BOSS policies in the target environment with your security administrator.'),
        'requirements': requirements(security),
    }


def on_downstream_failure(function):
    """Preserve failure details and retry behavior; add advice without live checks."""
    @wraps(function)
    def call(context, *args, **kwargs):
        try:
            result = function(context, *args, **kwargs)
        except (ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
            exc.security_troubleshooting = troubleshooting(context)
            raise
        if (isinstance(result, tuple) and len(result) == 2
                and isinstance(result[0], dict) and result[1] not in (0, 3)):
            result[0]['security_troubleshooting'] = troubleshooting(context)
        return result
    return call
