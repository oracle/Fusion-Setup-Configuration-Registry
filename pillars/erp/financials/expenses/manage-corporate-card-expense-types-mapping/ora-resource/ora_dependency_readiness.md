# Corporate Card Expense Types Mapping Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CCETM.TEMPLATE | Existing expense template in selected BU | Yes | Every mapping | Verify | Fresh complete task export | resolve_mapping_template | Existing package dependency | Correct exact BU/template; no implicit creation | Verified template and mapping existence |
| CCETM.TYPES | Existing mapped and default types | Yes | Effective names | Verify | Fresh complete task export | resolve_mapping_expense_types | Aliases resolve within template | Use names in selected template | Exact reference and itemization results |
| CCETM.CODE | Enabled card expense type | Yes | Every mapping | Verify | Independent fixed lookup capture | resolve_enabled_card_expense_type | Card code is a lookup, not an inferred issuer | Supply exact enabled code | Verified literal code |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCETM.DEPENDENCIES | step | 20 | resolve_dependency | success->CCETM.REFERENCES | CCETM.INPUT | stop | Select declared task-export and reference routes; require complete target-bound evidence |
