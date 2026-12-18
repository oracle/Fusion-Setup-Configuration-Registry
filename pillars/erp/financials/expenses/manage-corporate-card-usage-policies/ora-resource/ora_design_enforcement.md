# Corporate Card Usage Policy Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_SUBMISSION_LIMIT::BuName, EXM_SUBMISSION_LIMIT::ExpenseTypeCategoryCode, EXM_SUBMISSION_LIMIT::LimitAmount, EXM_SUBMISSION_LIMIT::WarningTolerancePerc, EXM_SUBMISSION_LIMIT::ErrorTolerancePerc, EXM_SUBMISSION_LIMIT::DisplayToUserFlag -->
<!-- fscr-update-fields: EXM_SUBMISSION_LIMIT::LimitAmount, EXM_SUBMISSION_LIMIT::WarningTolerancePerc, EXM_SUBMISSION_LIMIT::ErrorTolerancePerc, EXM_SUBMISSION_LIMIT::DisplayToUserFlag -->

Validate the complete proposed state before preview. Corporate-card usage limits concern cash expense submission thresholds for the selected business unit and expense category; they are not card credit limits or card-program configuration. Amounts use the business unit primary-ledger currency (SRC-UIEDIT); this package has no currency field. Do not silently convert amounts.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Create or update | Error |  | Invalid finite/nonnegative number, missing limit with tolerance, or warning not strictly below error | Correct the requested policy and revalidate the merged row | Only with explicit business correction |
| Update | Error | find_existing_policy | Missing or ambiguous baseline identity; attempted identity/audit change | Refresh baseline and target exact immutable keys | No inferred remapping |
| Create | Error | find_existing_policy | Identity already exists in current baseline | Clarify whether an update was intended | No silent upsert |
| Amount interpretation | Error |  | Currency or amount meaning is ambiguous | Confirm primary-ledger currency and desired cash expense limit before preview | No automatic conversion |
| Delete or end-date | Error |  | Operation has no verified FSM task representation | Use a separately supported workflow if required | No |
| Before execution | Error |  | Missing task scope, validated immutable candidate, active Run Book or Data Loader approval | Use current core.data-loader preview and approval contract | No bypass |


## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
| --- | --- | --- | --- |
| find_existing_policy | Create and update existence checks | Matching baseline row count and row | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_DESIGN | step | 50 | design_enforcement | pass->CC_USAGE_GATE;fail->CC_USAGE_ERROR | CC_USAGE_DEFAULTS | stop | All requests |


## Sources

See [source evidence](../references/source-evidence.md) for the exact implementation and package contracts.
