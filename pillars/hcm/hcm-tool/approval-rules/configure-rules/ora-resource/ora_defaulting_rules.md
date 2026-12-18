# Approval Rules Defaulting Rules

Apply only defaults relevant to the selected task operation. Participant-type
defaults require that participant type to be selected. The task-file commit
default applies across approval processes for a separately approved task write.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Task-file write commit Boolean | true | A separately approved writeTaskFile operation for any compatible approval process omits an explicit commitNeededFlag value; bind this JSON Boolean default to commitNeededFlag, as described by deployed metadata | Yes |  |
| Parallel relationship ANY voting percentage: voteOutcomeAnyPerc | 50 as a JSON String | Participants are newly arranged in parallel and their new voting join has no user-specified percentage or explicit alternative voting policy. Apply to the relationship's voting node across compatible approval processes. Do not overwrite an existing join's policy or infer a missing value from a lossy readback. Do not apply this default merely because participantType is PARALLEL | No |  |
| Management hierarchy action type | Approval required | A management hierarchy rule is added and no action is selected | Yes |  |
| Conditional rule priority | High | A new rule is created with a primitive or payload-attribute condition and no priority is selected | Yes |  |
| Always-valid rule priority | Medium | A new default always-valid rule, including a Self Auto Approve rule, is created and no priority is selected | Yes |  |
| Management hierarchy route using | Line Manager | A management hierarchy rule is added and no manager type is selected | Yes |  |
| Management hierarchy approval chain of | Task.payload.transactionApprovalRequest.Requestor | A management hierarchy rule is added and no approval-chain value is selected | Yes |  |
| Management hierarchy user approver | Task.payload.transactionApprovalRequest.Requestor | A management hierarchy rule is added and no user-approver value is selected | Yes |  |
| Management hierarchy up to approver | Task.payload.transactionApprovalRequest.Requestor | A management hierarchy rule is added and no up-to-approver value is selected | Yes |  |
| Management hierarchy user tree | Task.payload.transactionApprovalRequest.Requestor | A management hierarchy rule is added and no user-tree value is selected | Yes |  |
| Management hierarchy start with for Employee | User | A management hierarchy rule starts with Employee | Yes |  |
| Management hierarchy start with for Manager | Requestor's Manager | A management hierarchy rule starts with Manager | Yes |  |
| Management hierarchy start with for Second level Manager | Second level Manager | A management hierarchy rule starts with Second level Manager | Yes |  |
| Management hierarchy number of levels | 1 | A management hierarchy rule is added and no level count is selected | Yes |  |
| Job-based line manager approval chain of | Task.payload.transactionApprovalRequest.Requestor | A JobListBuilder participant is added and no chain subject is selected | Yes |  |
| Job-based line manager up to approver | Task.payload.transactionApprovalRequest.Requestor | A JobListBuilder participant is added and no upper-bound subject is selected | Yes |  |
| Job-based line manager user tree | Task.payload.transactionApprovalRequest.Requestor | A JobListBuilder participant is added and no user tree is selected | Yes |  |
| Job-based line manager top approver | Manager | A JobListBuilder participant is added and no top approver is selected | Yes |  |
| Position hierarchy action type | Approval required | A position hierarchy rule is added and no action is selected | Yes |  |
| Position hierarchy include | All Approvers | A position hierarchy rule is added and no inclusion option is selected | Yes |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_RULES.APPLY_DEFAULTS | step | 6 | apply_default | reviewed->APPROVAL_RULES.ENFORCE_DESIGN | APPROVAL_RULES.VALIDATE_NAMED_SCOPE | stop | Review only applicable defaults for the selected rule or task operation after named-scope validation and, for topology/property work, after the current task baseline was read |

## Sources

* User-requested default, 2026-10-20: when participants are added in parallel without a specified voting percentage, use voteOutcomeAnyPerc as String 50 on the relationship's voting join. An explicit ANY percentage, outcome-specific thresholds, consensus, all-responder or first-responder policy takes precedence; preserve existing configured policy. The default is a user-authorized design policy, not an inferred Oracle default. Do not infer a default outcome from this percentage default; retain or resolve it separately and disclose the defaulted ANY value in the approval preview.
* [Management Hierarchy Approval Rule Attributes](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/management-hierarchy-approval-rule-attributes.html)
* [Position Hierarchy Approval Rule Attributes](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/position-hierarchy-approval-rule-attributes.html)
