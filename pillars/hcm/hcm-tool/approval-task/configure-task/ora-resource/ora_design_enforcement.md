# Design Enforcement

## Source Material

- Developer-supplied exported Word document: HCM Config Task UI screenshots and REST calls for BPM based flows.
- Read-only before-and-after task configuration evidence for the serialized settings below.
- [How You Define Approvals for Human Capital Management](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/how-you-define-approvals-for-human-capital-management.html#Managing-Approval-Transactions)
- [Define When to Send Workflow Notifications](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/define-when-to-send-workflow-notifications.html#Set-Up-Notification-Scenarios)
- [Aggregate Tasks to Minimize the Number of Notifications to Send](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/aggregate-tasks-to-minimize-the-number-of-notifications-to-send.html#Set-Up-Notification-Scenarios)
- [Show Approve and Reject Options in Notifications](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/show-approve-and-reject-options-in-notifications.html)

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve the approval process | Use the process finder and require one exact Process Name result. |
| 2 | Read the current task configuration | Use the documented readTaskConfiguration action with the resolved processId. |
| 3 | Review the documented defaults | Identify which HCM family defaults will remain and which will be changed. |
| 4 | Apply task-design controls | Confirm the requested notification, aggregation, participant-action, and task-priority settings meet the documented configuration rules. |
| 5 | Gate direct REST write | Prepare an immutable preview for businessProcessApprovalRulesTasks writeTaskConfiguration with the resolved processId, complete Json, commitNeededFlag, target environment, headers, body digest, and expected effect; obtain explicit approval immediately before one shared-client POST and verify by readback. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Approval policies are configured for HCM tasks | Error | find_approval_process_by_name | The request attempts to use a task configuration without one exact approval-process result. | Use Manage Approval Transactions for Human Capital Management where applicable; BPM Worklist remains necessary for changes to rules created in Advanced Mode. | Yes |
| Notification scenarios are changed | Error |  | The requested task status, recipient, or channel outcome is not explicit. | Define the status and recipient before configuring the Notifications subtab; include reminder settings when reminders are requested. | Yes |
| Task aggregation is changed | Error |  | The aggregation choice is not explicit. | Select None, Once per task, or Once per stage according to the required notification behavior. | Yes |
| Once per stage aggregation is selected | Error | read_task_configuration | The current target field shape is unverified, the reviewed configuration does not serialize isTaskAggregate as the JSON string STAGE, or neighboring settings change without review. | Confirm the target field and type, then use STAGE and preserve the complete current configuration. | Yes |
| Assignee-level expiration is selected | Error | read_task_configuration | The requested duration is missing or invalid, the target field or type is unverified, the candidate omits expirationDurationAtAssignee as the requested ISO-8601 JSON string, or task-level expiration changes without review. | Confirm the assignee duration field and review the target's expirationDurationType and expirationDurationAtTask values. | Yes |
| Escalation levels are specified | Error | read_task_configuration | The requested count is not a positive integer, the target field types are unverified, isExpirationEscalate is not the JSON string true, escalationLevels differs from the requested count as a JSON string, or renewal settings change without review. | Confirm both target fields and types, then preserve the current renewal settings. | Yes |
| Comments are required for approve and reject | Error | read_task_configuration | The target field shape is unverified, the candidate omits either PROVIDE_COMMENTS outcome, or the combined string changes its documented separator and trailing space. | Confirm the target field shape and set the combined ApprovalPre-conditionsForMandateCommentsBeforeUpdatingOutcomes value; review notification-action requirements separately. | Yes |
| Task priority is reported | Error | read_task_configuration | The report claims a priority value when taskLevelConfigMap.priority is absent from the fresh result for the exact processId. | Report the field and its returned value when present; otherwise state that this action did not expose priority. Do not use the source sample value as the target value. | Yes |
| Task priority is changed | Error | read_task_configuration | The desired value is unspecified or unverified as a selectable target value; the fresh result lacks taskLevelConfigMap.priority; the candidate changes its JSON type or another unapproved member; or the preview lacks the exact old and new priority values. | Confirm the target's allowed choice from its General-tab UI or documented metadata, preserve the returned field type, and change only taskLevelConfigMap.priority in the complete Json. Stop if the target read omits the field. | Yes |
| Approve or reject actions must appear in notifications | Error |  | Signature Policy is not No Signature Required, either approval pre-condition is not Optional, or Perform update outcome only from task form is selected. | Configure all documented conditions before committing the task. | Yes |
| Registered task-configuration write is requested | Error | read_task_configuration | Current task configuration was not read for the exact resolved processId before changes are prepared. | Start from the readTaskConfiguration result and preserve the complete reviewed configuration in Json. | Yes |
| writeTaskConfiguration mutation is requested | Error | read_task_configuration | The direct write contract, fresh target baseline, complete request body, immutable preview, body digest, exact environment, one-POST approval, or readback plan is missing; or the candidate changes unrelated settings. | Use the selected Configure task direct REST contract through core.fusion-api.rest-api-client with --no-auth-retry, then verify the same processId with read_task_configuration. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_approval_process_by_name | Before every task-configuration read, preview, or write | One exact Process Name and processId | ora_reference_lookups.md |
| read_task_configuration | Before preparing a changed configuration or reporting task priority | Current task configuration result for the resolved processId, including taskLevelConfigMap.priority value and JSON type when exposed by this action | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TASK_CONFIG.ENFORCE_DESIGN | decision | 6 | design_enforcement | passed->TASK_CONFIG.PREVIEW_APPROVAL_REQUIRED;blocked->TASK_CONFIG.MISSING_INPUT | TASK_CONFIG.APPLY_DOCUMENTED_DEFAULTS | stop | A configuration request passed input validation and current configuration read |
