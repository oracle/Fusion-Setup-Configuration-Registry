# Service Activities Dependency Readiness

Evaluate this task only. All related-value authority is Fusion; lookup mechanics
belong to ora_reference_lookups.md. No related setup is created here.


## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native preparation and defaults | Complete normal Data Loader schema/mapping checks and documented default preparation. |
| 2 | Parent and choices | Resolve exact identity, uniqueness and applicable Fusion LOV values. |
| 3 | Billing state | Resolve proposed billing choices and verified existing child state before design evaluation. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| activity_target | Existing activity | Conditional | Update or disable | Lookup | Fusion setup records | resolve_service_activity_target | Prevent wrong-record changes | Supply an exact code or verified identifier | Verified parent and pre-change state |
| transaction_category | Category choice | Yes | Create or category change | Lookup | Fusion field-advertised LOV | resolve_service_activity_transaction_category | Required category | Resolve supplied/defaulted choice | LineCategory |
| business_process | Process choice | Yes | Create or process change | Lookup | Fusion field-advertised LOV | resolve_service_activity_business_process | Required business choice | Supply a seeded selection | BusinessProcessCode |
| order_type | Optional order type | Conditional | OmInterfaceFlag true and value supplied | Lookup | Fusion field-advertised LOV | resolve_service_activity_order_type | Confirm applicable supplied choice | No missing-input blocker for omitted optional choice | OrderTypeCode |
| order_line_type | Order line type | Conditional | OmInterfaceFlag true | Lookup | Category-scoped Fusion LOV | resolve_service_activity_order_line_type | Required enabled field | Supply a compatible choice | OrderLineType |
| resource_activity | Optional work-order mapping | Conditional | Eligible process and mapping supplied | Lookup | Fusion field-advertised LOV | resolve_service_activity_resource_activity | Verify eligible activity | Resolve active selected choice | ResourceActivityCode |
| billing_type | Proposed billing choice | Conditional | New or changed association | Blocked until evidence supplied | Independently verified Fusion billing-choice evidence | resolve_service_activity_billing_type | Related type must exist; no live billing selector is declared | Supply authoritative code, ID and matching meaning evidence for local validation | BillingTypeCode and BillingTypeId |
| billing_state | Existing child associations | Conditional | Update, disable or existing-state verification | Lookup | Verified parent's Fusion child collection | resolve_service_activity_billing_associations | Preserve and identify child state | Bind each association to the verified parent | Current associations and child keys |
| usage_type | Optional usage choice | Conditional | Target exposes UsageTypeCode and applicable value supplied | Lookup | Fusion field-advertised LOV | resolve_service_activity_usage_type | Verify selection and capability | Resolve the target's returned choice | UsageTypeCode |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required authoritative evidence is complete | No additional action |
| Lookup | A declared applicable read is needed | Read only through the selected client |
| Blocked | Missing, ambiguous, unsupported or incomplete required evidence | No; resolve it first |
| Not Applicable | Optional input absent or owning condition false | No; record a successful applicability evaluation and the skipped transition |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SA.DEPENDENCIES | step | 100 | resolve_dependency | success->SA.DESIGN;failure->SA.ERROR | SA.BILLING_STATE | stop | Evaluate required dependencies and explicit not-applicable evidence. |
