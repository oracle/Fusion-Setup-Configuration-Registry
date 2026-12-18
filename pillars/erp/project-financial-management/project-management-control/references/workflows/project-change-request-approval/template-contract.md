# Project Change Request Approval template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `PrjPjeChangeRequestApproval` |
| Template version | `11.13.26.01.0` |
| Workflow type | `Approval` |
| SHA-256 | `7aee2b470f4fdbe09aebebabc2720805fe860e40d83da4b72c9aeed0dde58acb` |

Use [the maintained seed](seeded-templates/ProjectChangeRequestApprovalRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Change Request Header` → `ChangeRequestHeader`, `Project` → `Project`, `Project Resources` → `ProjectResources`, `Change Request Impact` → `ChangeRequestImpact`, `Advanced Configuration` → `AdvancedConfiguration`, `Project Classification` → `ProjectClassification`.

Actions: `Approval Routing` → `routing`, `Job Level Range` → `levels`, `Approver Level` → `levels`, `Start Approver` → `startApprover`, `Top Approver` → `topApprover`, `Group/ User/ Role Name` → `assignee`, `Rule Priority` → `rulePriority`, `Relative-to: Minimum Job Level` → `atLeastRelative`, `Relative-to: Maximum Job Level` → `atMostRelative`, `Effective Approvers` → `utilizedParticipants`, `Include all Managers at Last Level` → `incAllMgrAtLastLevel`, `Vote Outcome` → `voteOutcome`, `Vote Percentage` → `votePercentage`, `Default Outcome` → `defaultOutcome`, `Outcome Trigger Policy` → `outcomeTriggerPolicy`.

Stages: `Change Request Approval Rules` → `PrjPjeChangeRequestApprovalStage`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
