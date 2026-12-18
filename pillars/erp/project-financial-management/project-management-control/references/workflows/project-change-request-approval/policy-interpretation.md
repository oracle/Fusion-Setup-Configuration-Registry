# Project Change Request Approval

Workflow code: `PrjPjeChangeRequestApproval`. FSM task: `ORA_PJF_MANAGE_USER_DEFINED_RULES`.

Evaluate a change-request header in its project context. Raw cost, burdened cost and revenue changes must remain distinct, as must project currency and project-ledger currency. Resolve the primary project manager and active project resources using the correct project role. Change Request Impact is a registered related object but is not a selectable fact in the supplied template. Impact If Not Implemented and Justification require a template that actually exposes them.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Change Request Approval Rules | Approval Routing | routing | Supervisory Hierarchy,Group in Serial,Group in Parallel,Group First Responder,Job Level Hierarchy,User,Role,Auto Approve,Auto Reject,Skip Approval | When applicable |
| Change Request Approval Rules | Group/ User/ Role Name | assignee | Free Text | User,Group First Responder,Group in Parallel,Group in Serial |
| Change Request Approval Rules | Vote Percentage | votePercentage | Free Text | Group in Parallel |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Change Request Header | ChangeRequestHeader | Change Request Approval Rules: Yes | No |
| Project | Project | Change Request Approval Rules: Yes | No |
| Project Resources | ProjectResources | Change Request Approval Rules: No | No |
| Change Request Impact | ChangeRequestImpact | Change Request Approval Rules: No | Yes |
| Project Classification | ProjectClassification | Change Request Approval Rules: No | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| PrjPjeChangeRequestApprovalStage | ChangeRequestHeader | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | false |
| CreateQueryFilter | false |
| EnableNotification | true |
| ProhibitSelfApproval | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Fields unavailable in the supplied workbook

Do not emit conditions for these fields unless the target template exposes them and validates the same binding. Do not add hidden columns to make them appear.

| Object | Field | Registered code |
| --- | --- | --- |
| Change Request Header | Impact If Not Implemented | impactIfNotImpl |
| Change Request Header | Justification | justification |

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects and types. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Change Request Header](object-attribute-metadata/attributes/src-change-request-header.md) (`ChangeRequestHeader`)
- [Project](dependent-objects/src-project.md) (`Project`)
- [Project Resources](dependent-objects/src-project-resources.md) (`ProjectResources`)
- [Project Classification](dependent-objects/src-project-classification.md) (`ProjectClassification`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/ProjectChangeRequestApprovalRulesTemplate.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
