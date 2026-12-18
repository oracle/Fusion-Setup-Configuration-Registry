# Journal Approval

Workflow code: `FinGlJournalApproval`. FSM task: `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET`.

Evaluate the journal batch with its journal headers and lines. A header amount, batch total, maximum journal amount, and maximum journal-line amount are different measures. Require the policy to identify the measure, ledger and currency. Keep each line condition correlated to its journal header and batch. Journal creator and approval requester are distinct people.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Journal Approval Rules | Approval Routing | routing | Supervisory Hierarchy,Group in Serial,Group in Parallel,Group First Responder,Job Level Hierarchy,User,Role,Auto Approve,Auto Reject,FYI,Skip Approval | Required |
| Journal Approval Rules | Job Level Range | levels | Free Text | Job Level Hierarchy, FYI |
| Journal Approval Rules | Approver Level | levels | Free Text | Supervisory Hierarchy, FYI |
| Journal Approval Rules | Start Approver | startApprover | Manager of Journal Creator, Manager of Journal Submitter, Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Journal Approval Rules | Top Approver | topApprover | Free Text | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Journal Approval Rules | Group/ User/ Role Name | assignee | Free Text | Group in Serial, Group in Parallel, Group First Responder, User, Role, FYI |
| Journal Approval Rules | Rule Priority | rulePriority | Highest,Higher,High,Medium,Low,Lower,Lowest | When applicable |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Journal Header | JournalHeader | Journal Approval Rules: Yes | Yes |
| Journal Line | JournalLine | Journal Approval Rules: Yes | Yes |
| Journal Batch | JournalBatch | Journal Approval Rules: Yes | No |
| Journal Category | JournalHeaderCategory | Journal Approval Rules: No | Yes |
| Journal Batch Ledger | JournalBatchLedger | Journal Approval Rules: No | No |
| Journal Batch Source | JournalBatchSource | Journal Approval Rules: No | No |
| Maximum Amount Journal | MaxJournalAmount | Journal Approval Rules: No | No |
| Maximum Amount Journal Line | MaxJournalLineAmount | Journal Approval Rules: No | No |
| Period | Period | Journal Approval Rules: No | No |
| Submitted Period | SubmittedPeriod | Journal Approval Rules: No | No |
| Journal Calendar | Calendar | Journal Approval Rules: No | No |
| Journal Batch Creator | BatchCreatorHCMDetails | Journal Approval Rules: No | No |
| Journal Batch Approval Requestor | BatchSubmitterHCMDetails | Journal Approval Rules: No | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| SoaOLabel.JournalApprovalStage | JournalBatch | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | true |
| CreateQueryFilter | false |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Starting approvers

| Choice | Identity expression | Resolution |
| --- | --- | --- |
| Manager of Journal Creator | JournalBatch.createdBy | Manager |
| Manager of Journal Submitter | Task.creator | Manager |

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Maximum Amount Journal](object-attribute-metadata/attributes/src-max-journal-amount.md) (`MaxJournalAmount`)
- [Journal Line](object-attribute-metadata/attributes/src-journal-line.md) (`JournalLine`)
- [Submitted Period](dependent-objects/src-submitted-period.md) (`SubmittedPeriod`)
- [Journal Category](dependent-objects/src-journal-header-category.md) (`JournalHeaderCategory`)
- [Maximum Amount Journal Line](object-attribute-metadata/attributes/src-max-journal-line-amount.md) (`MaxJournalLineAmount`)
- [Journal Header](object-attribute-metadata/attributes/src-journal-header.md) (`JournalHeader`)
- [Journal Batch Source](dependent-objects/src-journal-batch-source.md) (`JournalBatchSource`)
- [Journal Batch](object-attribute-metadata/attributes/src-journal-batch.md) (`JournalBatch`)
- [Journal Batch Ledger](dependent-objects/src-journal-batch-ledger.md) (`JournalBatchLedger`)
- [Journal Calendar](dependent-objects/src-calendar.md) (`Calendar`)
- [Period](dependent-objects/src-period.md) (`Period`)
- [Journal Batch Creator](dependent-objects/src-batch-creator-hcmdetails.md) (`BatchCreatorHCMDetails`)
- [Journal Batch Approval Requestor](dependent-objects/src-batch-submitter-hcmdetails.md) (`BatchSubmitterHCMDetails`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/JournalApprovalRulestemplate-Basic.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
