# Schedule of Values Approval template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `PrjPjfScheduleOfValuesApproval` |
| Template version | `11.13.26.10.0` |
| Workflow type | `Approval` |
| SHA-256 | `9f1025b9ac6b199b2ad00bb3f2f4f5b01a430901a0c6f2ae8c0c15b3dbaacae3` |

Use [the maintained seed](seeded-templates/ScheduleOfValuesApprovalRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Schedule of Values` → `SovVersions`, `Project` → `Project`, `Project Resources` → `ProjectResources`, `Contract` → `Contract`.

Actions: `Approval Routing` → `routing`, `Job Level Range` → `levels`, `Approver Level` → `levels`, `Start Approver` → `startApprover`, `Top Approver` → `topApprover`, `Group/ User/ Role Name` → `assignee`, `Rule Priority` → `rulePriority`, `Relative-to: Minimum Job Level` → `atLeastRelative`, `Relative-to: Maximum Job Level` → `atMostRelative`, `Effective Approvers` → `utilizedParticipants`, `Include all Managers at Last Level` → `incAllMgrAtLastLevel`, `Vote Outcome` → `voteOutcome`, `Vote Percentage` → `votePercentage`, `Default Outcome` → `defaultOutcome`, `Outcome Trigger Policy` → `outcomeTriggerPolicy`.

Stages: `Approval Rules` → `PrjPjfScheduleOfValuesApprovalStage`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
