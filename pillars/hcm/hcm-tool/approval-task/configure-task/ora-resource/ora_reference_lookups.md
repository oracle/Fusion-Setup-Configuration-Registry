# Reference Lookups

## Source Material

- Developer-supplied exported Word document: HCM Config Task UI screenshots and REST calls for BPM based flows.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_approval_process_by_name | approval_process passed input validation | approval_process unchanged and URL encoded only for transport | GET /hcmRestApi/resources/11.13.18.05/businessProcessApprovalOptions?finder=findByProcessName;Name={url_encoded_approval_process}&fields=Name,ProcessId,ApprovalDisabledFlag | Name, ProcessId, and ApprovalDisabledFlag | Require exactly one returned Process Name equal to approval_process; do not use partial or similar-name matching. | ProcessId, process name, and current approval-bypass flag | Return APPROVAL_PROCESS_NOT_FOUND for no result. Return APPROVAL_PROCESS_AMBIGUOUS for multiple results and request an exact selection. |
| read_task_configuration | One exact processId is resolved | processId from find_approval_process_by_name | POST /hcmRestApi/resources/11.13.18.05/businessProcessApprovalRulesTasks/action/readTaskConfiguration with Content-Type application/vnd.oracle.adf.action+json | processId request field and result | Submit only the resolved processId. Parse result as a JSON object when the action returns it as a serialized string. | Current task configuration result, including taskLevelConfigMap.priority when present; retain its complete configuration only in the approved write-preview flow | Return READ_TASK_CONFIGURATION_FAILED when the result is unavailable or unusable. If priority is absent, report that priority is unavailable from this response; do not infer a value. |
| get_approval_users | Approval-user mappings are needed for task configuration review | processId from find_approval_process_by_name | POST /hcmRestApi/resources/11.13.18.05/businessProcessApprovalBuilderRules/action/getApprovalUsers with Content-Type application/vnd.oracle.adf.action+json | processId request field and result | Submit only the resolved processId. | Approval-user mapping results | Stop and report the unavailable lookup result; do not infer user mappings. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| The approval-process finder returns one exact result | Continue with its processId. |
| The configuration read returns a result for the resolved processId | Use it as the basis for reviewing the complete configuration. |
| Task priority is requested for any exactly resolved supported approval process | Report the current taskLevelConfigMap.priority value from the freshly parsed read_task_configuration result when present. Describe it as task priority on BPM Task Configuration General, and retain its returned JSON type. If the field is absent, report priority as unavailable from this action; do not substitute approval-rule priority or the sample value 3. |
| An approved writeTaskConfiguration POST has returned | Reuse read_task_configuration for the same processId and compare the complete result with the approved candidate; never repeat the POST as verification. |
| Approval-user mappings are required | Perform get_approval_users only after the exact processId is resolved. |

Use the listed minimal finder projection to resolve any requested approval
process. Additional optional approval-options fields are unnecessary for task
configuration identity and can be rejected by the target. If the listed
projection itself fails, report the lookup failure instead of inferring an
identity or substituting an undocumented projection.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| TASK_CONFIG.FIND_APPROVAL_PROCESS | decision | 2 | reference_lookup | found->TASK_CONFIG.READ_CONFIGURATION;not_found->TASK_CONFIG.APPROVAL_PROCESS_NOT_FOUND;ambiguous->TASK_CONFIG.APPROVAL_PROCESS_AMBIGUOUS | TASK_CONFIG.VALIDATE_INPUT | stop | approval_process is present | find_approval_process_by_name |
| TASK_CONFIG.READ_CONFIGURATION | decision | 3 | reference_lookup | read->TASK_CONFIG.GET_APPROVAL_USERS;read_failed->TASK_CONFIG.READ_CONFIGURATION_FAILED | TASK_CONFIG.FIND_APPROVAL_PROCESS | stop | One exact approval process is resolved | read_task_configuration |
| TASK_CONFIG.GET_APPROVAL_USERS | step | 4 | reference_lookup | mapped->TASK_CONFIG.APPLY_DOCUMENTED_DEFAULTS;not_required->TASK_CONFIG.APPLY_DOCUMENTED_DEFAULTS;lookup_failed->TASK_CONFIG.READ_CONFIGURATION_FAILED | TASK_CONFIG.READ_CONFIGURATION | stop | Approval-user mapping review is requested | get_approval_users |
