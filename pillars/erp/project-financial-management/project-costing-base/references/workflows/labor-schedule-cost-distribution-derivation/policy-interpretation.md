# Labor Schedule Cost Distribution Derivation

Workflow code: `PrjPjcLaborDistTxnDrv`. FSM task: `ORA_PJF_MANAGE_USER_DEFINED_RULES`.

Derive Expenditure Type Name using attributes from the labor cost distribution line and its associated Person Assignment. This is a non-approval rule: the output alias is hold, but its value is an expenditure type, not a transaction hold. When multiple rules match, the lowest spreadsheet row number wins. Person Assignment joins to Labor Cost Distribution on RunId; assignment and effective-date fields are part of the Person Assignment evaluation identity, not additional object join conditions. Numbered Rule Attribute fields require their actual populated customer mapping before a policy meaning can be assigned.

This derivation overrides the existing expenditure type on the labor cost distribution line when a rule matches. If no derivation rule is defined or no rule matches, retain the line's existing expenditure type.

## Rule sheets and permitted actions

| Sheet | Action display name | Output key | Values / input type | Applies when |
| --- | --- | --- | --- | --- |
| Rules | Expenditure Type Name | hold | Free Text | Required |

The action is a lookup even though its value type is Free Text. Select Expenditure Type Name and store the corresponding expenditure type ID as text using the configured query:

```sql
SELECT TO_CHAR(expenditure_type_id) AS stored_value,
       expenditure_type_name AS display_value
FROM pjf_exp_types_vl
```

The template defines no approver routing actions. Do not generate approver-routing inputs for this workflow.

Resolve dataset outputs to the same value type as the action. A name prefixed with `$` is a dataset reference only where the template supports it.

## Object scope

| Spreadsheet object | Object code | Initial sheet usage | Aggregate function support |
| --- | --- | --- | --- |
| Labor Cost Distribution | LaborScheduleCostDistribution | Rules: Yes | No |
| Person Assignment | PersonAssignment | Rules: Yes | No |

Initial sheet usage describes the supplied workbook layout; it is not permission to bypass workbook validation. Add optional facts through the supported template controls. Keep repeated-child conditions correlated to their parent. Confirm any/each/all/count/sum intent explicitly. Use only aggregate functions enabled for the fact and attribute in the selected workbook.

## Evaluation stages

| Stage key | Collection | Skip condition |
| --- | --- | --- |
| Rules | LaborScheduleCostDistribution | No stage skip condition |

## Configuration behavior

| Setting | Value |
| --- | --- |
| WorkflowType | Tagging |
| CreateBPMRules | false |
| CreateQueryFilter | true |
| EnableNotification | true |
| ProhibitSelfApproval | true |

These settings describe rule processing. The latest successfully uploaded rules are the current active rules; no additional activation step is required after upload. During labor cost distribution creation, the system evaluates the active rules against the distribution line and its associated Person Assignment attributes to determine whether to override the expenditure type. Verify upload completion and transaction evaluation separately.


## Authoring and output

Resolve policy terms with the object dictionaries below. Names and synonyms are interpretation aids; write the exact SRC spreadsheet display name into the workbook. Keep field codes case-sensitive. Do not derive database column names from SRC codes. Use the target tenant values for business units, ledgers, users, projects, types and flexfields. Stop only the affected rule when a term, identity, mapping or scope is ambiguous.

Return the interpreted rule with workflow code, sheet, scope, criteria, value types, routing/action, datasets, unresolved inputs and expected transaction outcome. Pass it to `pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/` for workbook authoring, validation, ZIP creation, UCM upload and ESS processing. Include the generated workbook and the actual validation/deployment result in the end-to-end output; this metadata alone is not a generated rule workbook.

## Product references

- [Person Assignment](dependent-objects/src-person-assignment.md) (`PersonAssignment`)
- [Labor Cost Distribution](object-attribute-metadata/attributes/src-labor-schedule-cost-distribution.md) (`LaborScheduleCostDistribution`)
- [Object relationships](object-attribute-metadata/associations.md)
- [Flexfields](flexfields/dff.md)
- [Enterprise setup](flexfields/kff.md)
- [Enablement](enablement.md)
- [Template](seeded-templates/LaborScheduleCostDistributionDerivationRulesTemplate.xlsm)
- [Test scenarios](test-cases/acceptance-cases.md)
