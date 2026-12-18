"""Pure, task-scoped explicit REST recovery decisions for Goal Management metadata.

The trusted owning host persists returned decisions through project services.
No Fusion calls, retries, payload storage or mutation approval are performed.
"""
from copy import deepcopy
from mutation_route_capabilities import FAILURE_CLASSES, select_capability_route
from goal_management_operation_contracts import TASK_CODES, provider_identity, validate_target
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

OWNER = 'goal-plan/goal-plans'
SKILL = 'pillars/hcm/goal-management/goal-plan/goal-plans/SKILL.md'
BINDING_FIELDS = ('projectRoot', 'serverUrl', 'workerJourneyId', 'workerJourneyTaskId',
                  'taskCode', 'skillPath', 'sequence', 'planFingerprint',
                  'scopeFingerprint', 'operationId', 'object', 'operation', 'recordCount')


def _binding(context):
    if not isinstance(context, dict) or context.get('dispatchState') != 'not_submitted':
        raise ValueError('REST recovery requires current no-submission evidence; reconcile dispatch first')
    binding = {key: context.get(key) for key in BINDING_FIELDS}
    for key, value in binding.items():
        if key in ('sequence', 'recordCount'):
            if type(value) is not int or value < 1:
                raise ValueError('Positive recovery binding required: ' + key)
        elif not isinstance(value, str) or not value.strip():
            raise ValueError('Missing recovery binding: ' + key)
    owner = binding['object']
    if (owner not in TASK_CODES
            or binding['skillPath'] != 'pillars/hcm/goal-management/' + owner + '/SKILL.md'
            or binding['taskCode'] != TASK_CODES[owner]
            or binding['operation'] not in ('create', 'update')):
        raise ValueError('Recovery requires the exact owning task create/update')
    for key in ('targetPath', 'packageProfile'):
        if key in context:
            binding[key] = context[key]
    if 'targetPath' in binding:
        validate_target(binding['object'], binding['operation'], binding['targetPath'])
    if binding.get('packageProfile') == 'goal_plan_template_goal' and 'targetPath' not in binding:
        raise ValueError('Template-goal recovery requires an exact targetPath')
    origin = urlsplit(binding['serverUrl'])
    if (origin.scheme != 'https' or not origin.hostname or origin.username or origin.password
            or origin.path or origin.query or origin.fragment):
        raise ValueError('Recovery requires the configured HTTPS origin')
    if not Path(binding['projectRoot']).is_absolute():
        raise ValueError('Recovery requires an absolute project workspace')
    for key in ('planFingerprint', 'scopeFingerprint'):
        if not re.fullmatch(r'[a-f0-9]{64}', binding[key]):
            raise ValueError('Current business scope and approved plan fingerprints are required')
    return binding


def _offer_id(binding, provider):
    return hashlib.sha256(json.dumps([binding, provider], sort_keys=True,
                                    separators=(',', ':')).encode()).hexdigest()


def offer_rest_recovery(blocker, context):
    raise ValueError("DIRECT_REST_MUTATION_UNSUPPORTED: use core.data-loader; reconcile loader failures before retrying.")



def record_rest_recovery_choice(offer, *, selection, user_response_ref):
    raise ValueError("DIRECT_REST_MUTATION_UNSUPPORTED: use core.data-loader; reconcile loader failures before retrying.")



def validate_rest_recovery_choice(decision, context):
    raise ValueError("DIRECT_REST_MUTATION_UNSUPPORTED: use core.data-loader; reconcile loader failures before retrying.")
