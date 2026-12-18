# External Bank Account Approval

Workflow code: `FinPmtExtBankAccountApproval`. FSM task: `ORA_IBY_MANAGE_USER_DEFINED_RULES_FOR_EMP_BANK_ACCT_APPROVALS`.

Apply this workflow to employee external bank-account changes. The rule roots describe the account-change event, the account and account owners. Supported routing values are Users in Parallel, Role, Auto Approve and Auto Reject. Account owner user name is an identity-valued routing input; it is not the account holder display name. Change creator and last updater are distinct. The configuration enables self approval and disables its generic notification flag; do not promise a prohibition on self approval or generic notification behavior.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Approval Rules | Approval Routing | routing | Users in Parallel,Role,Auto Approve,Auto Reject | Required |
| Approval Rules | User | assignee | External Bank Account Owner.Account Owner User Name | Users in Parallel |
| Approval Rules | Role | assignee | Free Text | Role |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| External Bank Account Change | ExternalBankAccountChange | Approval Rules: No | Not specified |
| External Bank Account Owner | ExternalBankAccountOwner | Approval Rules: No | Not specified |
| External Bank Account | ExternalBankAccount | Approval Rules: Yes | Not specified |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| ExternalBankAccountApprovalStage | ExternalBankAccountChange | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Approval |
| CreateBPMRules | false |
| CreateQueryFilter | false |
| EnableNotification | false |
| EnableSelfApproval | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [External Bank Account Change](object-attribute-metadata/attributes/src-external-bank-account-change.md) (`ExternalBankAccountChange`)
- [External Bank Account Owner](object-attribute-metadata/attributes/src-external-bank-account-owner.md) (`ExternalBankAccountOwner`)
- [External Bank Account](object-attribute-metadata/attributes/src-external-bank-account.md) (`ExternalBankAccount`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff/src-product-flexfields.md)
- [Enterprise setup](flexfields/kff/src-enterprise-setup.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/ExternalBankAccountApprovalRulesTemplate.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
