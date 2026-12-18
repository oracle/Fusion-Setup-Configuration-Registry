# Asset Transactions Approval template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinFaAssetTransactionsApproval` |
| Template version | `11.13.26.01.0` |
| Workflow type | `Approval` |
| SHA-256 | `df67ea123372a311246d68139b3080c730cc57f85da53cba8ffce6ffb5b9e827` |

Use [the maintained seed](seeded-templates/AssetApprovalRulesTemplate-Basic.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Asset Details` → `AssetDetails`, `Mass Transaction Details` → `MassTransactionDetails`, `Asset Assignments` → `AssetAssignments`, `Mass Asset Selection Criteria` → `MassAssetSelectionCriteria`, `Retirement Details` → `RetirementDetails`, `Mass Retirement Details` → `MassRetirementDetails`, `Addition Transaction Details` → `AdditionTransactionDetails`, `Destination Asset Assignments` → `DestinationAssetAssignments`, `Adjustment Details` → `AdjustmentDetails`, `Retirement Submitter` → `RetirementSubmitter`, `Mass Retirement Amounts` → `MassRetirementAmounts`, `Addition Submitter` → `AdditionSubmitter`, `Transfer Details` → `TransferDetails`, `Adjustment Submitter` → `AdjustmentSubmitter`, `Retirement Creator` → `RetirementCreator`, `Mass Transaction Submitter` → `MassTransactionSubmitter`, `Addition Creator` → `AdditionCreator`, `Transfer Submitter` → `TransferSubmitter`, `Adjustment Creator` → `AdjustmentCreator`, `Retirement Preparer` → `RetirementPreparer`, `Mass Transaction Creator` → `MassTransactionCreator`, `Addition Preparer` → `AdditionPreparer`, `Transfer Creator` → `TransferCreator`, `Adjustment Preparer` → `AdjustmentPreparer`, `Cost Center` → `CostCenter`, `Mass Transaction Preparer` → `MassTransactionPreparer`, `Transfer Preparer` → `TransferPreparer`, `Asset Source Details` → `AssetSourceDetails`, `Mass Addition Amounts` → `MassAdditionAmounts`, `Destination Cost Center` → `DestinationCostCenter`, `Employee` → `Employee`, `Mass Adjustment Details` → `MassAdjustmentDetails`, `Destination Employee` → `DestinationEmployee`.

Actions: `Approval Routing` → `routing`, `Job Level Range` → `levels`, `Approver Level` → `levels`, `Start Approver` → `startApprover`, `Top Approver` → `topApprover`, `Group/ User/ Role Name` → `assignee`, `Rule Priority` → `rulePriority`, `Relative-to: Minimum Job Level` → `atLeastRelative`, `Relative-to: Maximum Job Level` → `atMostRelative`, `Effective Approvers` → `utilizedParticipants`, `Include all Managers at Last Level` → `incAllMgrAtLastLevel`, `Vote Outcome` → `voteOutcome`, `Vote Percentage` → `votePercentage`, `Default Outcome` → `defaultOutcome`, `Outcome Trigger Policy` → `outcomeTriggerPolicy`.

Stages: `Addition` → `SoaOLabel.AdditionApprovalStage`, `Adjustment` → `SoaOLabel.AdjustmentApprovalStage`, `Transfer` → `SoaOLabel.TransferApprovalStage1`, `Retirement` → `SoaOLabel.RetirementApprovalStage`, `Mass` → `SoaOLabel.MassApprovalStage`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## FYI hierarchy mapping

Read-only VBA inspection of the maintained template (SHA256
`df67ea123372a311246d68139b3080c730cc57f85da53cba8ffce6ffb5b9e827`)
establishes the native representation:

- `Module3.getActionJsonForRule` converts displayed FYI to Supervisory Hierarchy
  when Approver Level is populated, or Job Level Hierarchy when Job Level Range
  is populated, and emits `responseType: ResponseType.NOT_REQUIRED`.
- `JsonToExcel.addActionToSheet` maps `levels` to Approver Level only for
  Supervisory Hierarchy; other routing values use Job Level Range. It does not
  implement the producer-only `responseType` key.
- The worksheet change handlers keep the two level columns and direct assignee
  alternatives mutually exclusive for displayed FYI.

The shared adapter imports a projected copy with the hierarchy kind retained
and responseType omitted. After the normal macro finishes, it changes only the
planned routing cells from that hierarchy kind to FYI through desktop Excel,
then saves and independently checks all cells. The exact original native JSON
remains unchanged for review, packaging and comparison. Planned sheet/cell,
expected prior routing and FYI display value are hash-bound with the macro input;
unexpected current values fail the stage. No seed, VBA or workbook XML is edited.
Direct FYI requires no projection. Supervisory and job-level FYI are therefore
distinct even for a single numeric job level. This inspection and synthetic
saved-cell testing do not establish a successful native Excel run.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
