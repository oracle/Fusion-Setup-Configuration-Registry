# Asset Transactions Approval object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Approval Summary | ApprovalSummary | Root | N | ApprovalId |
| Addition Transaction Details | AdditionTransactionDetails | Approval Summary | N | MassAdditionId |
| Adjustment Details | AdjustmentDetails | Approval Summary | N | AdjustmentInterfaceId |
| Asset Assignments | AssetAssignments | Approval Summary | Y | TransactionInterfaceId, DistributionId, BookTypeCode |
| Asset Details | AssetDetails | Approval Summary | N | AssetId, BookTypeCode |
| Asset Source Details | AssetSourceDetails | Approval Summary | N | MassAdditionId |
| Cost Center | CostCenter | Approval Summary | Y | CostCenter |
| Destination Asset Assignments | DestinationAssetAssignments | Approval Summary | Y | TransactionInterfaceId, LineId, BookTypeCode |
| Mass Addition Amounts | MassAdditionAmounts | Approval Summary | N | ApprovalId |
| Mass Adjustment Details | MassAdjustmentDetails | Approval Summary | N | MassTransactionId |
| Mass Asset Selection Criteria | MassAssetSelectionCriteria | Approval Summary | N | MassTransactionId |
| Mass Retirement Amounts | MassRetirementAmounts | Approval Summary | N | BatchName, BookTypeCode |
| Mass Retirement Details | MassRetirementDetails | Approval Summary | N | MassTransactionId |
| Mass Transaction Details | MassTransactionDetails | Approval Summary | N | MassTransactionId |
| Retirement Details | RetirementDetails | Approval Summary | N | RetirementInterfaceId |
| Transfer Details | TransferDetails | Approval Summary | N | TransactionInterfaceId |
| Addition Creator | AdditionCreator | Addition Transaction Details | N | PersonId |
| Addition Preparer | AdditionPreparer | Addition Transaction Details | N | PersonId |
| Addition Submitter | AdditionSubmitter | Addition Transaction Details | N | PersonId |
| Adjustment Creator | AdjustmentCreator | Adjustment Details | N | PersonId |
| Adjustment Preparer | AdjustmentPreparer | Adjustment Details | N | PersonId |
| Adjustment Submitter | AdjustmentSubmitter | Adjustment Details | N | PersonId |
| Destination Cost Center | DestinationCostCenter | Destination Asset Assignments | N | CostCenter |
| Destination Employee | DestinationEmployee | Destination Asset Assignments | N | PersonId |
| Employee | Employee | Asset Assignments | N | PersonId |
| Mass Transaction Creator | MassTransactionCreator | Mass Transaction Details | N | PersonId |
| Mass Transaction Preparer | MassTransactionPreparer | Mass Transaction Details | N | PersonId |
| Mass Transaction Submitter | MassTransactionSubmitter | Mass Transaction Details | N | PersonId |
| Retirement Creator | RetirementCreator | Retirement Details | N | PersonId |
| Retirement Preparer | RetirementPreparer | Retirement Details | N | PersonId |
| Retirement Submitter | RetirementSubmitter | Retirement Details | N | PersonId |
| Transfer Creator | TransferCreator | Transfer Details | N | PersonId |
| Transfer Preparer | TransferPreparer | Transfer Details | N | PersonId |
| Transfer Submitter | TransferSubmitter | Transfer Details | N | PersonId |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
