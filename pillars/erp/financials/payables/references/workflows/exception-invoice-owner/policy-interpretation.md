# Exception Invoice Owner

Workflow code: `FinApInvoiceExceptionsOwner`. FSM task: `ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS`.

Assign the Invoice Owner for Import Rejections or Holds and Approval Rejections. This is a separate rule consumer from queue categorization. Its outcome is a target user identity, not an approval group or queue. Only interface-header attributes are available for import rejections; persisted invoice-header attributes apply to holds and approval rejections.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Import Rejections | Invoice Owner | user | Free Text | Required |
| Holds and Approval Rejections | Invoice Owner | user | Free Text | Required |

Use only the routing and action values listed for the chosen sheet. Populate routing-dependent values (user/role/group, hierarchy level, job-level range or starting approver) only when enabled for that routing. Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Invoice Header | InvoiceHeader | Import Rejections: No; Holds and Approval Rejections: Yes | No |
| Invoice Interface Header | InvoiceInterfaceHeader | Import Rejections: Yes; Holds and Approval Rejections: No | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| Import Rejections | InvoiceInterfaceHeader | No stage skip condition |
| Holds and Approval Rejections | InvoiceHeader | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Tagging |
| CreateBPMRules | false |
| CreateQueryFilter | true |

These settings describe rule processing. Successful upload, rule persistence, activation and transaction evaluation are separate checkpoints. Record the actual result of each; never infer transaction approval from a successful import.

## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Invoice Header](object-attribute-metadata/attributes/src-invoice-header.md) (`InvoiceHeader`)
- [Invoice Interface Header](object-attribute-metadata/attributes/src-invoice-interface-header.md) (`InvoiceInterfaceHeader`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/ExceptionInvoiceOwnerRulesTemplate.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
