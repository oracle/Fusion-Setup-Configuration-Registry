# Product-code preview checks

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every candidate | Error | resolve_product_code_references | Stale, incomplete, mismatched or ambiguous destination evidence | Refresh and revalidate before preview | No silent corrections |
| Existing records | Error | resolve_product_code_references | Missing export-backed row, incompatible set/view, forbidden seeded-code field change, duplicate meaning or retained date conflict | Correct input or resolve the preservation gap | No |
| Task scope | Error | resolve_product_code_references | Custom lookup purpose is unconfirmed or belongs to another Expenses task | Obtain exact product-code scope or route the other task separately | No |
| Parent mutation | Error | | Any lookup-type or type-translation row in a candidate | Keep both parent members header-only; no direct PATCH fallback | No |
| Package | Error | | Wrong task/environment/release pairing, member/header/node mismatch, short/long CSV row or unintended record changes | Rebuild from exact fresh exports and validate all four entities | No |
| Submission | Error | | Missing current core preview, active Run Book or exact-candidate approval | Follow core Data Loader; never submit from task scripts | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_product_code_references | Workbook generation and every candidate | Exact task/view/module, complete code and set populations, configuration permissions and capture freshness | ora_reference_lookups.md |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::ModuleKey, FUN_APP_GENERIC_LOOKUP::ModuleType, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPC_DESIGN | step | 5 | design_enforcement | success->CPC_GATE | CPC_DEFAULT | stop | Verify reference preflight, preservation and exact package integrity before the core preview |
