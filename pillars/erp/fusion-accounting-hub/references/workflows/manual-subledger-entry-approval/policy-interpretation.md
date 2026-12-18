# Manual Subledger Entry Approval

Workflow code: `FinXlaAccountingEntryApproval`. FSM task: `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET`.

Evaluate a manual subledger journal entry and its lines. Keep entered amounts separate from accounted amounts, and the entry currency separate from ledger currency. Creator, approval requester, maximum entry amount and maximum line amount have distinct meanings. Preserve the line-to-header relationship when aggregating or matching accounting segments.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Subledger Entry Approval Rules | Approval Routing | routing | Supervisory Hierarchy,Group in Serial,Group in Parallel,Group First Responder,Job Level Hierarchy,User,Role,Auto Approve,Auto Reject,FYI,Skip Approval | Required |
| Subledger Entry Approval Rules | Job Level Range | levels | Free Text | Job Level Hierarchy, FYI |
| Subledger Entry Approval Rules | Approver Level | levels | Free Text | Supervisory Hierarchy, FYI |
| Subledger Entry Approval Rules | Start Approver | startApprover | Manager of Subledger Entry Creator,Manager of Subledger Entry Submitter,Add Custom Value | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Subledger Entry Approval Rules | Top Approver | topApprover | Free Text | Supervisory Hierarchy,  Job Level Hierarchy, FYI |
| Subledger Entry Approval Rules | Group/ User/ Role Name | assignee | Free Text | Group in Serial, Group in Parallel, Group First Responder, User, Role, FYI |
| Subledger Entry Approval Rules | Rule Priority | rulePriority | Highest,Higher,High,Medium,Low,Lower,Lowest | When applicable |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Subledger Entry Header | AEJournalHeader | Subledger Entry Approval Rules: Yes | No |
| Subledger Entry Line | AEJournalLine | Subledger Entry Approval Rules: Yes | Yes |
| Subledger Entry Ledger | AccountingEntryJournalLedger | Subledger Entry Approval Rules: No | No |
| Subledger Entry Category | AEJournalCategory | Subledger Entry Approval Rules: No | No |
| Subledger Entry Source | AEJournalSource | Subledger Entry Approval Rules: No | No |
| Maximum Amount Subledger Entry Header | MaxAEJournalAmount | Subledger Entry Approval Rules: No | No |
| Maximum Amount Subledger Entry Line | MaxAEJournalLineAmount | Subledger Entry Approval Rules: No | No |
| Period | AEPeriod | Subledger Entry Approval Rules: No | No |
| Subledger Entry Submitted Period | AESubmittedPeriod | Subledger Entry Approval Rules: No | No |
| Subledger Entry Calendar | AEJournalCalendar | Subledger Entry Approval Rules: No | No |
| Subledger Entry Creator | AEJournalCreatorHCMDetails | Subledger Entry Approval Rules: No | No |
| Subledger Entry Approval Requestor | AEJournalSubmitterHCMDetails | Subledger Entry Approval Rules: No | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| XlaAeJournalApprovalStage | AEJournalHeader | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | false |
| CreateQueryFilter | false |
| EnableNotification | true |
| ProhibitSelfApproval | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Starting approvers

| Choice | Identity expression | Resolution |
| --- | --- | --- |
| Manager of Subledger Entry Creator | AEJournalHeader.createdBy | Manager |
| Manager of Subledger Entry Submitter | Task.creator | Manager |
| Add Custom Value | — | — |

## Fields unavailable in the supplied workbook

Do not emit conditions for these fields unless the target template exposes them and validates the same binding. Do not add hidden columns to make them appear.

| Object | Field | Registered code |
| --- | --- | --- |
| Subledger Entry Line | Header ID | aeHeaderId |
| Subledger Entry Header | Header ID | aeHeaderId |
| Subledger Entry Header | Application ID | applicationId |
| Subledger Entry Header | Creator Id | creatorId |
| Subledger Entry Header | Submitter Id | submitterId |

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Maximum Amount Subledger Entry Header](object-attribute-metadata/attributes/src-max-aejournal-amount.md) (`MaxAEJournalAmount`)
- [Subledger Entry Line](object-attribute-metadata/attributes/src-aejournal-line.md) (`AEJournalLine`)
- [Subledger Entry Submitted Period](dependent-objects/src-aesubmitted-period.md) (`AESubmittedPeriod`)
- [Subledger Entry Category](dependent-objects/src-aejournal-category.md) (`AEJournalCategory`)
- [Maximum Amount Subledger Entry Line](object-attribute-metadata/attributes/src-max-aejournal-line-amount.md) (`MaxAEJournalLineAmount`)
- [Subledger Entry Header](object-attribute-metadata/attributes/src-aejournal-header.md) (`AEJournalHeader`)
- [Subledger Entry Source](dependent-objects/src-aejournal-source.md) (`AEJournalSource`)
- [Subledger Entry Ledger](dependent-objects/src-accounting-entry-journal-ledger.md) (`AccountingEntryJournalLedger`)
- [Subledger Entry Calendar](dependent-objects/src-aejournal-calendar.md) (`AEJournalCalendar`)
- [Period](dependent-objects/src-aeperiod.md) (`AEPeriod`)
- [Subledger Entry Creator](dependent-objects/src-aejournal-creator-hcmdetails.md) (`AEJournalCreatorHCMDetails`)
- [Subledger Entry Approval Requestor](dependent-objects/src-aejournal-submitter-hcmdetails.md) (`AEJournalSubmitterHCMDetails`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/AEJournalApprovalRulestemplate-Basic.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
