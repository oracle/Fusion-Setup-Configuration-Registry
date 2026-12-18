# Corporate Card Usage Policy Reference Lookups


Before any import preview, run the exact-name business-unit preflight below through the core REST client. The documented `finBusinessUnitsLOV` resource exposes name, active status, identifier and primary ledger. Require one exact active match and a primary ledger. Zero matches are unresolved in the current caller's access context, not proof of global absence; correct the name or access before submission. Multiple matches, inactive units, incomplete responses and unavailable lookup are blockers. Do not turn those outcomes into deferred FSM validation, rename the BU automatically, create a BU, or insert internal IDs into the CSV.

The LOV does not expose enterprise ID and therefore cannot prove the FSM migrator's enterprise resolution. Keep that limitation separate from a successful name/active/ledger precheck. Category enabled-status validation may still use the disclosed FSM fallback when no authoritative read-only category service is available.

```bash
python3 pillars/erp/financials/expenses/manage-corporate-card-usage-policies/scripts/check_business_unit_reference.py \
  --business-unit "<exact approved BU name>" --environment "<environment>" \
  --properties "<external properties path>" --project-root "project/<project_id>" \
  --output "project/<project_id>/artifacts/pillars/erp/financials/expenses/manage-corporate-card-usage-policies/runs/<run_id>/business-unit-reference.json"
```

Persist/register the result and account for this read in the parent task run. Task Hook must inspect the result, require PASS for the exact target name and environment, and link it to the candidate preview. The helper is read-only; PASS does not authorize import.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| resolve_business_unit | Business unit supplied | Exact user name and authoritative current enterprise business-unit context, if available | Exact-name core REST precheck with active status and primary ledger; enterprise resolution remains with FSM; SRC-BU-REST and SRC-AMIMPL | Validated BuName; internal OrgId is resolved by Fusion and not added to CSV | Zero-match: correct name/access; many: clarify; inactive/unavailable/incomplete: stop. Never defer a failed BU precheck. |
| resolve_expense_category | Category supplied | Authoritative enabled EXM_EXPENSE_TYPE_CATEGORY context, if available | Exact lookup code, lookup type and EnabledFlag Y; SRC-EO/SRC-LOOKUP | ExpenseTypeCategoryCode | Known zero-match or ambiguity: stop. Context unavailable: disclose deferred FSM validation. Do not use UI six-category list as full import domain. |
| resolve_display_flag | Explicit display label or flag supplied | Y=Yes; N=No (SRC-EO, SRC-UIEDIT) | Exact Y/N or explicit Yes/No/Boolean interpretation confirmed in the request | DisplayToUserFlag | Reject ambiguous labels; blank stays blank. |
| find_existing_policy | Update or existence check | Same-task baseline export | Exact BuName and ExpenseTypeCategoryCode | Unique existing row | Zero for update: stop; multiple: stop. Never infer a create from a missing update target. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_LOOKUPS | step | 30 | evaluate_result | pass->CC_USAGE_DEFAULTS;fail->CC_USAGE_ERROR | CC_USAGE_DEPENDENCIES | stop | All requests |


## Sources

See [source evidence](../references/source-evidence.md) for the exact implementation and package contracts.
