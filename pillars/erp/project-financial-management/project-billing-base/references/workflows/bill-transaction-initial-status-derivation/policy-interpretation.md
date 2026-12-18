# Bill Transaction Initial Status Derivation

Workflow code: `PrjPjbBillTxnInitialStsDrv`. FSM task: `ORA_PJF_MANAGE_USER_DEFINED_RULES`.

Derive the initial status of a bill transaction. The allowed configured outcome is On hold, stored as ON_HOLD. If no rule matches, the initial status is Ready. The output alias hold denotes this status result; it is not an AP hold code. Cost Type means expenditure type; transaction, project and cost business units are separate attributes. Preserve each display-name-to-ID mapping when rules move between environments.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Rules | Bill Transaction Initial Status | hold | On hold | Required |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Bill Transaction | BillTransaction | Rules: Yes | Not specified |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| Rules | BillTransaction | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Tagging |
| CreateBPMRules | false |
| CreateQueryFilter | true |
| EnableNotification | true |
| ProhibitSelfApproval | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Bill Transaction](object-attribute-metadata/attributes/src-bill-transaction.md) (`BillTransaction`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/BillTransactionInitialStatusDerivationRulesTemplate.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
