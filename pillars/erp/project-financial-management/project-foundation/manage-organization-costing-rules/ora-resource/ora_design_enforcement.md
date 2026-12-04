# Organization Costing Rule Design Enforcement

## Enforcement Order

| Sequence | Check | What Happens |
|---|---|---|
| 1 | New-row identity | Hold any existing key, same-scope/type overlap or unsupported change |
| 2 | Branch and scope | Require unique eligible scope and branch-compatible references |
| 3 | Immutable preview | Require complete schema/field-presence contracts and exact target/task/ZIP checksum |
| 4 | Approval and receipt | Use the owning Run Book/Data Loader approval and process reconciliation flow |
| 5 | Independent readback | Verify the new row and preserve all unrelated rows before completion |

## Design Rules

| Applies When | Severity | Required Lookup | What Blocks Preview | Fix Allowed? | User Guidance |
|---|---|---|---|---|---|
| New alternate key | Blocker | inspect_organization_rule_baseline | Existing key or inclusive overlap | No automatic fix | Choose an unused eligible scope/interval; do not alter existing rules |
| Scope or conditional reference | Blocker | resolve_organization_rule_scope | Ambiguous name, inactive organization, missing BU configuration or hierarchy/set eligibility | No automatic fix | Resolve complete current references |
| Native create mapping | Blocker | | Missing/reordered native headers, omitted required date, unsupported set or nonblank held overtime field | No | Use the complete template and supported new-row mapping |
| Submission or readback uncertain | Blocker | inspect_organization_rule_baseline | Missing terminal process result, row error or mismatching independent business state | Reconciliation only | Preserve request and inspect target state before recovery |

## Native Create Field Mapping

Retain the exact current template header order and original ASM metadata. Write one new row to PJF_ORG_SCH_RULE.csv; do not include baseline rows in the submission. Encode CSV fields normally, including quotes and escaping; keep every header and cell position. A blank optional cell is serialized as XML null by the native CSV conversion. This contract is for an independently verified absent key only and does not authorize clearing or modifying existing rows.

| Native Columns | New-row Value | What Blocks Preview |
|---|---|---|
| Name, Name1 | Each supplied exact independently verified BU or organization name; omitted scope is an empty cell | Both scopes missing, ambiguous supplied identity, missing required BU configuration, inactive organization or unsupported membership when both are supplied |
| ScheduleType | Explicit LABOR or NON-LABOR | Unsupported code |
| CompRuleSetName | Verified active rule for LABOR; empty cell for NON-LABOR | Missing required Labor rule or supplied rule for Nonlabor |
| RateScheduleName | Verified compatible COMMON schedule for NON-LABOR or LABOR_RATES; empty cell for LABOR_COST_EXTN | Incompatible method/type/set or forbidden schedule |
| StartDateActive, EndDateActive | Explicit resolved start and supplied end in native YYYY/MM/DD format; start not after end | Missing explicit end, invalid dates or inclusive overlap |
| EffectiveStartDate1, EffectiveEndDate1, ClassificationCode | When organization is supplied, joined current organization dates and PA_EXPENDITURE_ORG classification from the verified organization record; otherwise empty cells | Unverified joined values when organization is supplied; never substitute costing-rule dates or invent an organization |
| Name2, Name3, ElementNumber | Empty cells; overtime project/task inputs remain held | Any supplied overtime value |

Internal IDs are not submission columns. The importer resolves references and uses the task's scope/type/start alternate key; an existing match is outside this create-only skill. Its generated new ID is confirmed through independent post-import export rather than invented in the CSV.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_organization_rule_baseline | Before create and after import | Key absence/nonoverlap, complete baseline and independent comparison | ora_reference_lookups.md |
| resolve_organization_rule_scope | Every scoped rule | Unique supplied scope identities, applicable BU configuration, active organization and applicable hierarchy/set eligibility | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFOCR.DESIGN | decision | 50 | design_enforcement | valid->PJFOCR.GATE;issues->PJFOCR.ERROR | PJFOCR.DEPENDENCIES | stop | Enforce new-rule scope, reference and package controls |
