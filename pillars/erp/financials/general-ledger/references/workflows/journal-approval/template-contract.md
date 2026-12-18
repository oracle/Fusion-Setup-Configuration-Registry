# Journal Approval template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinGlJournalApproval` |
| Template version | `11.13.25.10.0` |
| Workflow type | `Approval` |
| SHA-256 | `8d74748bab5463637b7126dc1417e9bea2cb1e9fa6a16195045bd1a0e6d79fa3` |

Use [the maintained seed](seeded-templates/JournalApprovalRulestemplate-Basic.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Journal Header` → `JournalHeader`, `Journal Line` → `JournalLine`, `Journal Batch` → `JournalBatch`, `Journal Category` → `JournalHeaderCategory`, `Journal Batch Ledger` → `JournalBatchLedger`, `Journal Batch Source` → `JournalBatchSource`, `Maximum Amount Journal` → `MaxJournalAmount`, `Maximum Amount Journal Line` → `MaxJournalLineAmount`, `Period` → `Period`, `Submitted Period` → `SubmittedPeriod`, `Journal Calendar` → `Calendar`, `Journal Batch Creator` → `BatchCreatorHCMDetails`, `Journal Batch Approval Requestor` → `BatchSubmitterHCMDetails`, `Advanced Configuration` → `AdvancedConfiguration`.

Actions: `Approval Routing` → `routing`, `Job Level Range` → `levels`, `Approver Level` → `levels`, `Start Approver` → `startApprover`, `Top Approver` → `topApprover`, `Group/ User/ Role Name` → `assignee`, `Rule Priority` → `rulePriority`, `Relative-to: Minimum Job Level` → `atLeastRelative`, `Relative-to: Maximum Job Level` → `atMostRelative`, `Effective Approvers` → `utilizedParticipants`, `Include all Managers at Last Level` → `incAllMgrAtLastLevel`, `Vote Outcome` → `voteOutcome`, `Vote Percentage` → `votePercentage`, `Default Outcome` → `defaultOutcome`, `Outcome Trigger Policy` → `outcomeTriggerPolicy`.

Stages: `Journal Approval Rules` → `SoaOLabel.JournalApprovalStage`.

Use [product semantics](policy-interpretation.md) for action meanings, scope and unavailable bindings. Match object codes and exact spreadsheet labels against this workbook.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet`. Metadata onboarding and read-only workbook inspection do not certify native Excel import/export, target availability, service access or transaction outcomes. Follow the shared SRC skill's existing validation and execution gates.
