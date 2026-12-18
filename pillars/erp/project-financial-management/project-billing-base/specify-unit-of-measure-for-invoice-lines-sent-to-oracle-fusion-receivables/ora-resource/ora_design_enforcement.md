# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and preservation | Limit to the two fixed profiles, Site-level values and unchanged definitions/levels |
| 2 | Reference eligibility | Validate changed codes against the qualified shared choice set |
| 3 | Complete proposal | Validate all requested profiles before any create/update handoff |
| 4 | Provider execution boundary | Return a preview only; provider owns each approved operation and independent verification |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Changed requested profile | Blocker | resolve_invoice_uom_profile_definitions | Definition inactive or activation state unresolved | Resolve definition through its owner | No definition edits here |
| Changed requested profile | Blocker | resolve_invoice_uom_profile_levels | Site is not enabled/updatable Y/Y; missing non-Site capability evidence or enabled/updatable Product/User contradicts Site-only policy | Resolve actual capability; never change levels | No |
| Changed requested profile | Blocker | resolve_invoice_uom_profile_schema | Selected collection POST for create or item PATCH for update, or ProfileOptionValue write support not advertised | Resolve provider capability | No |
| Requested profile | Blocker | resolve_invoice_uom_site_state | Site evidence failed/incomplete, ambiguous or inconsistent with item read | Report UOM_PROFILE_STATE_UNAVAILABLE; never treat lookup failure as absence | No |
| Changed supplied code | Blocker | resolve_invoice_uom_choices | Reference unqualified/unavailable or code proven ineligible | Distinguish technical reference gap from invalid code | Through owning reader or corrected input only |
| One or both supplied profiles | Blocker |  | Any requested-profile preflight fails | Return all independent established blockers; dispatch neither operation | No partial proposal submission |
| Mutation handoff | Blocker |  | Exact immediate provider approval absent, stale or declined; baseline or eligibility drifted | Return preview or refresh it before approval | Through provider only |
| Unsupported operation | Blocker |  | Delete/clear/reset, non-Site change, definition/level edit, UOM maintenance or unqualified FSM import requested | Retain Site create/update scope | No |
| Result communication | Blocker |  | Validation, accepted HTTP or first-profile success presented as whole-request completion | Verify each saved code and preservation; disclose partial/unknown outcomes | No |
| View or exact no-op | Information |  | No changed value; write capability restrictions observed | Report state without update or privilege probe | No write |

Confirmed missing Site rows are supported for either profile, with an explicit
eligible code. Existing rows select update or exact no-op. A create conflict or
presence/value drift requires read-only reconciliation and a new approved
operation; it never triggers an automatic fallback write.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_invoice_uom_profile_schema | Every request; write method gate for changed values only | Confirmed mapping and method/field capabilities | ora_reference_lookups.md |
| resolve_invoice_uom_profile_definitions | Every request and verification | Exact identities, activation and baselines | ora_reference_lookups.md |
| resolve_invoice_uom_profile_levels | Every request and verification | Complete level state | ora_reference_lookups.md |
| resolve_invoice_uom_site_state | Every request and verification | Presence, key and exact code per profile | ora_reference_lookups.md |
| resolve_invoice_uom_choices | Changed codes only | Eligible exact code and proper label | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBUOM.ENFORCE_DESIGN | decision | 9 | design_enforcement | pass->PJBUOM.RETURN_VALIDATED;blocked->PJBUOM.HANDLE_ERROR | PJBUOM.APPLY_DEFAULTS | stop | Return view/no-op or validated preview findings; never dispatch a mutation |
