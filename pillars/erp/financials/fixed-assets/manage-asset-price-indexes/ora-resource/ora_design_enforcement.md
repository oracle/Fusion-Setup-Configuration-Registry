# Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create collision | Error | resolve_price_index_identity | Same name exists with different requested state | Show differences; request a new name or explicit supported update | No automatic overwrite |
| Header identity or calendar change | Error | | Existing name or calendar is being changed | Preserve immutable header fields | No rename/delete-recreate workaround |
| Period identity or dates change | Error | | Existing period is renamed, reparented or moved to different dates | Keep period identity/dates; route calendar changes separately | No implicit schedule rewrite |
| Index-value update | Error | resolve_price_index_identity | Affected period is used, state is unverified, or state changed since review | Stop before import; show the affected period and retain its value | Never reset UsedFlag |
| Original value override | Error | | OriginalPriceIndexValue changes independently of a supported value change | Follow Defaulting Rules mapping | No independent correction |
| Description-only update | Error | resolve_price_index_identity | Package includes unrelated child changes or resets originals/flags | Limit package to header change and verify all retained periods afterward | Scoped package correction only |
| Additional-information mutation | Error | resolve_price_index_dff | Ownership, mapping, update or clear semantics are unresolved | Resolve affected contract before preparing that change | No inferred detail DFF or clear behavior |
| Deletion or assignments | Error | | Request deletes rows/index or changes category/asset assignments | Route assignments separately; report absent deletion contract | No implicit delete from omitted rows |
| Scope expansion | Error | | Package includes unrequested indexes, periods or fiscal years | Keep exact requested scope and required parent context | No automatic carry-forward |

Input Validation owns field validity; Reference Lookups owns target evidence;
Defaulting Rules owns omitted-value behavior. Keep these checks separate from
the parent's existing package and submission gates.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_price_index_identity | Create conflict, value eligibility or update scope | Complete exact current header and periods, usage flags and differences | ora_reference_lookups.md |
| resolve_price_index_dff | Additional-information changes | Verified scoped ownership, mapping and qualified mutation behavior | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PINDEX.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->PINDEX.PARENT_GATE;blocked->PINDEX.HANDLE_DESIGN | PINDEX.CHECK_DEPENDENCIES | stop | Apply Design Rules to exact planned changes and retained state. |
