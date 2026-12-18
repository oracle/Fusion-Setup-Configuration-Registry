# Manual Subledger Entry Approval template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinXlaAccountingEntryApproval` |
| Template version | `11.13.24.04.0` |
| Workflow type | `Approval` |
| SHA-256 | `e018d7161ef6ffe7e713860cf42984c0dcc0322fdbd648b50f245d5c9d12328d` |

Use [the maintained seed](seeded-templates/AEJournalApprovalRulestemplate-Basic.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Task` → `Task`, `Subledger Entry Header` → `AEJournalHeader`, `Subledger Entry Line` → `AEJournalLine`, `Subledger Entry Ledger` → `AccountingEntryJournalLedger`, `Subledger Entry Category` → `AEJournalCategory`, `Subledger Entry Source` → `AEJournalSource`, `Maximum Amount Subledger Entry Header` → `MaxAEJournalAmount`, `Maximum Amount Subledger Entry Line` → `MaxAEJournalLineAmount`, `Period` → `AEPeriod`, `Subledger Entry Submitted Period` → `AESubmittedPeriod`, `Subledger Entry Calendar` → `AEJournalCalendar`, `Subledger Entry Creator` → `AEJournalCreatorHCMDetails`, `Subledger Entry Approval Requestor` → `AEJournalSubmitterHCMDetails`, `Advanced Configuration` → `AdvancedConfiguration`.

Actions: `Approval Routing` → `routing`, `Job Level Range` → `levels`, `Approver Level` → `levels`, `Start Approver` → `startApprover`, `Top Approver` → `topApprover`, `Group/ User/ Role Name` → `assignee`, `Rule Priority` → `rulePriority`, `Relative-to: Minimum Job Level` → `atLeastRelative`, `Relative-to: Maximum Job Level` → `atMostRelative`, `Effective Approvers` → `utilizedParticipants`, `Include all Managers at Last Level` → `incAllMgrAtLastLevel`, `Vote Outcome` → `voteOutcome`, `Vote Percentage` → `votePercentage`, `Default Outcome` → `defaultOutcome`, `Outcome Trigger Policy` → `outcomeTriggerPolicy`.

Stages: `Subledger Entry Approval Rules` → `XlaAeJournalApprovalStage`.

Use [product semantics](policy-interpretation.md) for action meanings, scope and unavailable bindings. Match object codes and exact spreadsheet labels against this workbook.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet`. Metadata onboarding and read-only workbook inspection do not certify native Excel import/export, target availability, service access or transaction outcomes. Follow the shared SRC skill's existing validation and execution gates.
