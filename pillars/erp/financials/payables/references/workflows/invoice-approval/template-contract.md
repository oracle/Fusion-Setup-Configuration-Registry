# SRC workbook contract observed in the supplied template

Scope: `FinApInvoiceApproval`, template `11.13.25.10.0`, English. This is an
observed producer/importer contract, not a universal SRC service schema. The
runtime-generated metadata report pins the workbook digest. VBA was statically
extracted with oletools 0.60.2; no macro was executed during inspection.

Use this as observed output-format evidence and verify it against the selected
template. The generic workflow profile does not pin every policy to this
workbook or to its example fields. The LLM authors native SRC JSON using the
[shared output contract](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/interpretation-contract.md)
and the actual template's exposed metadata. Validator and readback
limits are documented [separately](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/local-validation-limits.md).

| Representation | Observed VBA evidence |
| --- | --- |
| Root `workflowName`, `templateVersion`, `excelVersion`, `workflowType`, `stageBlock:[{stages:[...]}]`, `datasets`, `lists` | `Module3.ExportToJson`, lines 891–1070 |
| Stage `stageKey`, `sheetName`, `blockParticipant`, `ruleBlock` | `Module3.ExportToJson`, lines 911–1043; `JsonToExcel.proceedWithJson`, lines 777–842 |
| Block `blockName`, `approvalRules` | `Module3.generateJsonForBlock`, lines 1492–1510; spaces in block names become underscores |
| Rule `ruleDescription`, lowercase `rulePriority`, string `ruleEnable` (`True` / `False`) | `Module3.generateJsonForBlock`, lines 1512–1533; disabled state is derived from font color 48 |
| Voting fields are rule siblings, not children of `action`: `voteOutcome`, `votePercentage`, `defaultOutcome`, `outcomeTriggerPolicy`; all strings | `Module3.generateJsonForBlock`, lines 1534–1550 |
| Import writes voting values on the **first row of the block** | `JsonToExcel.getCellElementFromJSON`, lines 163–168. Keep first-responder and unanimous approvals in separate blocks; different voting policies cannot safely share one block. |
| Conditions `[{label, value}]`; qualified fact/attribute labels and string expressions | `Module3.generateJsonForBlock`, lines 1688–1757 |
| Repeated labels are supported as distinct columns | `JsonToExcel.getUsedFactAndAttributes`, lines 549–568, counts repeated attributes; `getCellElementFromJSON`, lines 234–244, writes each occurrence to its next column. Use `>=1000` and `<10000`, not an inclusive between or a rounded upper limit. |
| Currency conversion is optional condition metadata (`currency`, `conversionDate`, `conversionType`) | `Module3.generateJsonForBlock`, lines 1688–1720. Include only when the policy requires conversion and the selected attribute/template supports it; resolve currency, date and rate type. |
| Actions use aliases from Actions Metadata | `Module3.getActionJsonForRule`, lines 3136–3246; routing, levels, startApprover, topApprover, assignee |
| Dataset references remain `$Name` in the action | Same function; dataset routing maps groups to `approvalGroup`, User to `userName`, Role to `role`, and hierarchy to `levels`. Use the recipient type supported by the actual policy, action and selected template. |
| FYI uses `routing: FYI` with a dataset reference in `assignee` | In the bundled version inspected here, `Module3.getActionJsonForRule` serializes FYI datasets using `approvalGroup` (lines 3161–3163, 3228–3230). Actions Metadata row 7 permits FYI in the shared Group/User/Role Name field. This field name alone does not prove that a username has become a group assignment. FYI with a level instead becomes hierarchy routing with `responseType:ResponseType.NOT_REQUIRED`. |
| Dataset `datasetName`, optional `attributeOperatorMap`, `datasetRows` | `Module3.readDataSets1`, lines 1190–1218; rows contain qualified condition labels and `approver:{approvalGroup:...}` at lines 1300–1355 |
| List `{"name":"...","value":["..."]}` (singular `value`) | `Module14.GetListsJson`, lines 29–60; `JsonToExcel.proceedWithJson`, lines 900–927 |
| Empty `conditions: []` and an empty single-block participant expression | Supplied Invoice Request Approval Rules sample; preserve the stage's unconditional rule instead of inferring a predicate from its name. |
| Aggregate `aggregateFunctionBlock` entries: `aggregateFunction`, `mainCondition`, `conditions`, optional `alias` | `Module3.generateAggregateFunctionBlock`; `sum`, `avg`, `min`, `max`, `count`; count's main label is the fact, others use a qualified attribute. Filters carry `connectiveOperator`. |
| Condition `complexExpression:{method, params?}` | `Module3.generateComplexExpressionCondition`; exact method labels come from Advanced Configuration attributes. Sub String, Replace All and Index Of Character use colon-separated parameters. |
| Absence `additionalOperator:"there is no case where"` on conditions | `Module3.generateNoCaseWhereCondition`; count-zero serialization. Shape alone does not establish the intended multi-condition absence/correlation semantics. |
| Dataset hierarchy `approver:{levels, startUser?, startsWithManager?}`; role recipient `role` | `Module3.readDataSets1` and `getActionJsonForRule`; manager flag is string `true`. Keep every referenced row and exact range values. |
| Serial block order is `A-B-C`; same-level blocks use `(A,B)` | `Module3.getBlockParticipantFromRuleBlockConfigSheet` and `getParallelParticipant`, lines 2828–3020; `JsonToExcel.getSerialAndParallelParticipantsDic`, lines 1446–1505 |
| Import checks workflow identity and reads stage sheet names | `JsonToExcel.proceedWithJson`, lines 797–835. FSCR also verifies the template version and digest. |
| Rules file import defaults to UTF-16LE with BOM on Mac and Windows | The bundled Basic Template’s `ReadUtf16Json` requires even byte length and a UTF-16 BOM. Check the selected template’s importer before using a different encoding. |
| Combined ZIP contains the workbook copy and exported JSON | `Module3.ExportToJson` calls `Zip_ActiveWorkbook` at lines 1088–1092; `Zip_ActiveWorkbook`, lines 2086–2182, saves the workbook copy and packages the Rules directory. Preserve native member names and validate their workflow/version correspondence. |

## Hidden-sheet roles

`Workflow Configuration` supplies identity, stage keys/sheets and capability
flags. `SRCTemplateVersionDetails` supplies version/type. `Facts Metadata` maps
fact labels to object names and attribute ranges. `Attributes Metadata` supplies
types and function/conversion flags, not a universal attribute-code catalog.
`Configuration` provides selected explicit label/code bindings. `Actions
Metadata` supplies aliases, value lists, conditional enablement and tooltips;
`Action Values` supplies named dropdown ranges. `Special Attributes` identifies
boolean and flexfield special cases. `Migration Configuration` maps sheet roles.
The hidden `JSON` sheet is a migration staging area, not the schema definition.

## Product reconciliation

The supplied dictionary's `Invoice Type Lookup Code` maps to template label
`Invoice Header.Invoice Type` via `Configuration!B6:C6`, code
`InvoiceHeader.invoiceTypeLookupCode`. `Invoice Amount` and `Business Unit Name`
have explicit code bindings at B5:C5 and B4:C4. Currency code comes from product
metadata, with label/type checked against the template. Do not assume every
workbook attribute index is a metadata code. Other observed differences include
`Invoice Requestor` versus `Invoice Requester`, `Supplier DFF` versus the longer
product label, and `InvoiceInstallment` versus `InvoiceInstallments`; those need
review against the selected template if used. These observations do not define
an attribute allowlist or justify guessing a reconciliation.

## Completion limits

The shared `prepare --validation-scope authoring` path checks these native shapes
and selected-template exposure without claiming semantic or desktop verification.
It preserves the supplied sample's lists, hierarchy datasets, functions,
aggregates, parallel blocks and intentional unconditional rule. The dictionary
label `Invoice Line.Line Type Lookup Code` differs from template `Invoice Line.Line Type`;
the authoring report retains that binding gap rather than inventing a code mapping.
Group By In Aggregate and Sensor are disabled in this selected workbook. Temporal
aggregation is not established by its exposed UI; a VBA field is not proof of support.

VBA proves serialization and spreadsheet import behavior, not server semantics.
Manager-chain shortages, self-approval, group resolution, pending responses,
rejection propagation, success-only FYI and complete supplied rule-set review need
the product's runtime contract and authorized transaction tests.

The importer writes the dataset recipient value into the shared recipient
column; the exporter reconstructs its JSON key from the action routing.
For the pinned source workbook, the profile records the observed FYI native
serialization from `userName` to `approvalGroup`. ZIP comparison projects that
declared field encoding in the expected JSON only. It still compares every
recipient value, dataset condition, reference, routing, threshold and rule order.
Do not infer a policy change or demand approval groups from the field name alone.
Tenant recipient resolution remains a separate target prerequisite and runtime
check; native serialization is not proof of delivered notifications. Do not
change vendor VBA or manually package a deployment ZIP.

Oracle's [26D spreadsheet guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/manage-workflow-rules-using-a-spreadsheet.html)
describes FYI as information-only routing and datasets as varying recipient
mappings. It does not document this internal JSON key. The key mapping above is
observed template evidence, not an Oracle-documented runtime-type equivalence.

`ExportToJson` clears a `Rules` working directory. On Mac it derives that location
from Excel's default file path, not necessarily the workbook's directory. Do not
invoke generation until that exact scratch location is inspected and isolated.
