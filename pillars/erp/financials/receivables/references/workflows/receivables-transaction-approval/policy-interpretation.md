# Receivables Transaction Approval Rules

Workflow code: `FinArTransactionApproval`. FSM task: `ORA_MANAGE_USER_DEFINED_RULES_FOR_RECEIVABLES`.

Use the User-Based Approval Rules and Role-Based Approval Rules sheets separately. The supplied user-based sheet allows User and Auto Approve; the role-based sheet allows Auto Approve. Do not introduce generic hierarchical or group-routing values into these sheets. The selectable transaction facts are header-level values. Transaction Class uses the active display meanings for invoice and credit memo; do not assume INV/CM codes are the spreadsheet values.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| User-Based Approval Rules | Approval Routing | routing | User,Auto Approve | Required |
| Role-Based Approval Rules | Approval Routing | routing | Auto Approve | Required |
| User-Based Approval Rules | User | assignee | Free Text | User |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Transaction Header | TransactionHeader | User-Based Approval Rules: Yes; Role-Based Approval Rules: Yes | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| ARTransactionUserBasedApprovalStage | TransactionHeader | No stage skip condition |
| ARTransactionRolesBasedApprovalStage | TransactionHeader | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | false |
| CreateQueryFilter | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Transaction Header](object-attribute-metadata/attributes/src-transaction-header.md) (`TransactionHeader`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff/src-product-flexfields.md)
- [Enterprise setup](flexfields/kff/src-enterprise-setup.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/TransactionApprovalRulesTemplate.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
