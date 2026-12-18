# Asset Transactions Approval

Workflow code: `FinFaAssetTransactionsApproval`. FSM task: `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET`.

Select the transaction class before interpreting attributes: ADDITION, ADJUSTMENT, TRANSFER, RETIREMENT or MASS_TRANSACTION. Each class has a separate rule sheet and stage. Source and destination assignments and cost centers are distinct. Mass transaction amounts and selection criteria do not represent a single asset. In Use and Depreciate use YES/NO; Intangible and Low Value Asset use Y/N. Fully Reserved, Add to Asset and PO Matched Invoice are presence tests rather than raw identifiers.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Retirement, Mass, Addition, Transfer, Adjustment | Approval Routing | routing | Supervisory Hierarchy,Group in Serial,Group in Parallel,Group First Responder,Job Level Hierarchy,User,Role,Auto Approve,Auto Reject,FYI,Skip Approval | Required |
| Retirement, Mass, Addition, Transfer, Adjustment | Job Level Range | levels | Free Text | Job Level Hierarchy, FYI |
| Retirement, Mass, Addition, Transfer, Adjustment | Approver Level | levels | Free Text | Supervisory Hierarchy, FYI |
| Addition | Start Approver | startApprover | Asset Assignment Employee,Manager of Asset Assignment Employee,Asset Assignment Cost Center Manager,Addition Submitter,Manager of Addition Submitter,Addition Creator,Manager of Addition Creator,Addition Preparer,Manager of Addition Preparer,Use Dataset,Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Adjustment | Start Approver | startApprover | Asset Assignment Employee,Manager of Asset Assignment Employee,Asset Assignment Cost Center Manager,Adjustment Submitter,Manager of Adjustment Submitter,Adjustment Creator,Manager of Adjustment Creator,Adjustment Preparer,Manager of Adjustment Preparer,Use Dataset,Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Transfer | Start Approver | startApprover | Asset Assignment Employee,Manager of Asset Assignment Employee,Asset Assignment Cost Center Manager,Destination Asset Assignment Employee,Manager of Destination Asset Assignment Employee,Destination Asset Assignment Cost Center Manager,Transfer Submitter,Manager of Transfer Submitter,Transfer Creator,Manager of Transfer Creator,Transfer Preparer,Manager of Transfer Preparer,Use Dataset,Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Retirement | Start Approver | startApprover | Asset Assignment Employee,Manager of Asset Assignment Employee,Asset Assignment Cost Center Manager,Retirement Submitter,Manager of Retirement Submitter,Retirement Creator,Manager of Retirement Creator,Retirement Preparer,Manager of Retirement Preparer,Use Dataset,Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Mass | Start Approver | startApprover | Mass Transaction Submitter,Manager of Mass Transaction Submitter,Mass Transaction Creator,Manager of Mass Transaction Creator,Mass Transaction Preparer,Manager of Mass Transaction Preparer,Use Dataset,Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Retirement, Mass, Addition, Transfer, Adjustment | Top Approver | topApprover | Free Text | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Retirement, Mass, Addition, Transfer, Adjustment | Group/ User/ Role Name | assignee | Free Text | Group in Serial, Group in Parallel, Group First Responder, User, Role, FYI |
| Retirement, Mass, Addition, Transfer, Adjustment | Rule Priority | rulePriority | Highest,Higher,High,Medium,Low,Lower,Lowest | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |
| — | — | — | — | When applicable |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Recipient and FYI interpretation

Owner-confirmed conventions apply without repeated consumer clarification:

- `User` routing supports multiple usernames in one comma-separated assignee
  value, for example `FINUSER27,FINUSER28`. Preserve every username and use
  first-responder behavior for this form when no explicit alternative is supplied.
  Do not rewrite it as Group in Parallel, require an approval group, or add
  all-responder voting. Explicit serial/all-responder requirements remain distinct.
- FYI can name a user, group or role directly; use the selected template's
  recipient field and preserve its recipient identity/type.
- FYI can follow a supervisory hierarchy with approval level, starting approver
  and top approver, or a job-level hierarchy with job level/range, starting
  approver and top approver. Infer the form from the supplied fields and policy
  wording. Do not demand an assignee for a hierarchy FYI or discard its levels.
  All FYI forms are informational and never grant approval.
- Currency omitted from the policy defaults to USD. Unspecified between ranges
  are lower-inclusive and upper-exclusive. Preserve explicit operators; see the
  [shared defaults](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/interpretation-contract.md#established-interpretation-defaults).

For hierarchy FYI, author the native producer form: `routing` is `Supervisory
Hierarchy` or `Job Level Hierarchy`, with `responseType` set to
`ResponseType.NOT_REQUIRED`. Include `levels`, `startApprover` and `topApprover`.
This selects Approver Level or Job Level Range respectively; the workbook still
displays FYI. Direct FYI keeps `routing: FYI` and its assignee. Do not emit raw
FYI plus `levels`, infer hierarchy kind from whether the level is numeric, or
populate both level columns. See [the template contract](template-contract.md#fyi-hierarchy-mapping)
for source evidence and the shared adapter's mapping. Local coverage does not
certify actual Excel execution or target outcomes.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Asset Details | AssetDetails | Addition: Yes; Adjustment: Yes; Transfer: Yes; Retirement: Yes; Mass: No | No |
| Mass Transaction Details | MassTransactionDetails | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: Yes | No |
| Asset Assignments | AssetAssignments | Addition: Yes; Adjustment: No; Transfer: Yes; Retirement: Yes; Mass: No | No |
| Mass Asset Selection Criteria | MassAssetSelectionCriteria | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: Yes | No |
| Retirement Details | RetirementDetails | Addition: No; Adjustment: No; Transfer: No; Retirement: Yes; Mass: No | No |
| Mass Retirement Details | MassRetirementDetails | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: Yes | No |
| Addition Transaction Details | AdditionTransactionDetails | Addition: Yes; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Destination Asset Assignments | DestinationAssetAssignments | Addition: No; Adjustment: No; Transfer: Yes; Retirement: No; Mass: No | No |
| Adjustment Details | AdjustmentDetails | Addition: No; Adjustment: Yes; Transfer: No; Retirement: No; Mass: No | No |
| Retirement Submitter | RetirementSubmitter | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Mass Retirement Amounts | MassRetirementAmounts | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: Yes | No |
| Addition Submitter | AdditionSubmitter | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Transfer Details | TransferDetails | Addition: No; Adjustment: No; Transfer: Yes; Retirement: No; Mass: No | No |
| Adjustment Submitter | AdjustmentSubmitter | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Retirement Creator | RetirementCreator | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Mass Transaction Submitter | MassTransactionSubmitter | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Addition Creator | AdditionCreator | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Transfer Submitter | TransferSubmitter | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Adjustment Creator | AdjustmentCreator | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Retirement Preparer | RetirementPreparer | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Mass Transaction Creator | MassTransactionCreator | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Addition Preparer | AdditionPreparer | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Transfer Creator | TransferCreator | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Adjustment Preparer | AdjustmentPreparer | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Cost Center | CostCenter | Addition: Yes; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Mass Transaction Preparer | MassTransactionPreparer | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Transfer Preparer | TransferPreparer | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Asset Source Details | AssetSourceDetails | Addition: Yes; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Mass Addition Amounts | MassAdditionAmounts | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: Yes | No |
| Destination Cost Center | DestinationCostCenter | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Employee | Employee | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Mass Adjustment Details | MassAdjustmentDetails | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |
| Destination Employee | DestinationEmployee | Addition: No; Adjustment: No; Transfer: No; Retirement: No; Mass: No | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| SoaOLabel.RetirementApprovalStage | ApprovalSummary | /task:task/task:payload/task:assetTransactionClass != "RETIREMENT" |
| SoaOLabel.MassApprovalStage | ApprovalSummary | /task:task/task:payload/task:assetTransactionClass != "MASS_TRANSACTION" |
| SoaOLabel.AdditionApprovalStage | ApprovalSummary | /task:task/task:payload/task:assetTransactionClass != "ADDITION" |
| SoaOLabel.TransferApprovalStage1 | ApprovalSummary | /task:task/task:payload/task:assetTransactionClass != "TRANSFER" |
| SoaOLabel.AdjustmentApprovalStage | ApprovalSummary | /task:task/task:payload/task:assetTransactionClass != "ADJUSTMENT" |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | false |
| CreateQueryFilter | false |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Starting approvers

| Choice | Identity expression | Resolution |
| --- | --- | --- |
| Retirement Submitter | RetirementDetails.submitterUserName | Principal |
| Manager of Retirement Submitter | RetirementDetails.submitterUserName | Manager |
| Retirement Creator | RetirementDetails.creatorUserName | Principal |
| Manager of Retirement Creator | RetirementDetails.creatorUserName | Manager |
| Retirement Preparer | RetirementDetails.preparerUserName | Principal |
| Manager of Retirement Preparer | RetirementDetails.preparerUserName | Manager |
| Asset Assignment Employee | AssetAssignments.employeeUserName | Principal |
| Manager of Asset Assignment Employee | AssetAssignments.employeeUserName | Manager |
| Asset Assignment Cost Center Manager | CostCenter.costCenterManagerUserName | Principal |
| Mass Transaction Submitter | MassTransactionDetails.submitterUserName | Principal |
| Manager of Mass Transaction Submitter | MassTransactionDetails.submitterUserName | Manager |
| Mass Transaction Creator | MassTransactionDetails.creatorUserName | Principal |
| Manager of Mass Transaction Creator | MassTransactionDetails.creatorUserName | Manager |
| Mass Transaction Preparer | MassTransactionDetails.preparerUserName | Principal |
| Manager of Mass Transaction Preparer | MassTransactionDetails.preparerUserName | Manager |
| Addition Submitter | AdditionTransactionDetails.submitterUserName | Principal |
| Manager of Addition Submitter | AdditionTransactionDetails.submitterUserName | Manager |
| Addition Creator | AdditionTransactionDetails.creatorUserName | Principal |
| Manager of Addition Creator | AdditionTransactionDetails.creatorUserName | Manager |
| Addition Preparer | AdditionTransactionDetails.preparerUserName | Principal |
| Manager of Addition Preparer | AdditionTransactionDetails.preparerUserName | Manager |
| Transfer Submitter | TransferDetails.submitterUserName | Principal |
| Manager of Transfer Submitter | TransferDetails.submitterUserName | Manager |
| Transfer Creator | TransferDetails.creatorUserName | Principal |
| Manager of Transfer Creator | TransferDetails.creatorUserName | Manager |
| Transfer Preparer | TransferDetails.preparerUserName | Principal |
| Manager of Transfer Preparer | TransferDetails.preparerUserName | Manager |
| Adjustment Submitter | AdjustmentDetails.submitterUserName | Principal |
| Manager of Adjustment Submitter | AdjustmentDetails.submitterUserName | Manager |
| Adjustment Creator | AdjustmentDetails.creatorUserName | Principal |
| Manager of Adjustment Creator | AdjustmentDetails.creatorUserName | Manager |
| Adjustment Preparer | AdjustmentDetails.preparerUserName | Principal |
| Manager of Adjustment Preparer | AdjustmentDetails.preparerUserName | Manager |
| Destination Asset Assignment Employee | DestinationAssetAssignments.employeeUserName | Principal |
| Manager of Destination Asset Assignment Employee | DestinationAssetAssignments.employeeUserName | Manager |
| Destination Asset Assignment Cost Center Manager | DestinationCostCenter.costCenterManagerUserName | Principal |

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Asset Details](object-attribute-metadata/attributes/src-asset-details.md) (`AssetDetails`)
- [Asset Assignments](object-attribute-metadata/attributes/src-asset-assignments.md) (`AssetAssignments`)
- [Retirement Details](object-attribute-metadata/attributes/src-retirement-details.md) (`RetirementDetails`)
- [Retirement Submitter](dependent-objects/src-retirement-submitter.md) (`RetirementSubmitter`)
- [Retirement Creator](dependent-objects/src-retirement-creator.md) (`RetirementCreator`)
- [Retirement Preparer](dependent-objects/src-retirement-preparer.md) (`RetirementPreparer`)
- [Cost Center](dependent-objects/src-cost-center.md) (`CostCenter`)
- [Mass Transaction Details](object-attribute-metadata/attributes/src-mass-transaction-details.md) (`MassTransactionDetails`)
- [Mass Asset Selection Criteria](object-attribute-metadata/attributes/src-mass-asset-selection-criteria.md) (`MassAssetSelectionCriteria`)
- [Mass Retirement Details](object-attribute-metadata/attributes/src-mass-retirement-details.md) (`MassRetirementDetails`)
- [Mass Retirement Amounts](object-attribute-metadata/attributes/src-mass-retirement-amounts.md) (`MassRetirementAmounts`)
- [Mass Transaction Submitter](dependent-objects/src-mass-transaction-submitter.md) (`MassTransactionSubmitter`)
- [Mass Transaction Creator](dependent-objects/src-mass-transaction-creator.md) (`MassTransactionCreator`)
- [Mass Transaction Preparer](dependent-objects/src-mass-transaction-preparer.md) (`MassTransactionPreparer`)
- [Asset Source Details](object-attribute-metadata/attributes/src-asset-source-details.md) (`AssetSourceDetails`)
- [Addition Transaction Details](object-attribute-metadata/attributes/src-addition-transaction-details.md) (`AdditionTransactionDetails`)
- [Addition Submitter](dependent-objects/src-addition-submitter.md) (`AdditionSubmitter`)
- [Addition Creator](dependent-objects/src-addition-creator.md) (`AdditionCreator`)
- [Addition Preparer](dependent-objects/src-addition-preparer.md) (`AdditionPreparer`)
- [Employee](dependent-objects/src-employee.md) (`Employee`)
- [Mass Addition Amounts](object-attribute-metadata/attributes/src-mass-addition-amounts.md) (`MassAdditionAmounts`)
- [Destination Asset Assignments](object-attribute-metadata/attributes/src-destination-asset-assignments.md) (`DestinationAssetAssignments`)
- [Transfer Details](object-attribute-metadata/attributes/src-transfer-details.md) (`TransferDetails`)
- [Transfer Submitter](dependent-objects/src-transfer-submitter.md) (`TransferSubmitter`)
- [Transfer Creator](dependent-objects/src-transfer-creator.md) (`TransferCreator`)
- [Transfer Preparer](dependent-objects/src-transfer-preparer.md) (`TransferPreparer`)
- [Destination Cost Center](dependent-objects/src-destination-cost-center.md) (`DestinationCostCenter`)
- [Destination Employee](dependent-objects/src-destination-employee.md) (`DestinationEmployee`)
- [Adjustment Details](object-attribute-metadata/attributes/src-adjustment-details.md) (`AdjustmentDetails`)
- [Adjustment Submitter](dependent-objects/src-adjustment-submitter.md) (`AdjustmentSubmitter`)
- [Adjustment Creator](dependent-objects/src-adjustment-creator.md) (`AdjustmentCreator`)
- [Adjustment Preparer](dependent-objects/src-adjustment-preparer.md) (`AdjustmentPreparer`)
- [Mass Adjustment Details](object-attribute-metadata/attributes/src-mass-adjustment-details.md) (`MassAdjustmentDetails`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/AssetApprovalRulesTemplate-Basic.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
