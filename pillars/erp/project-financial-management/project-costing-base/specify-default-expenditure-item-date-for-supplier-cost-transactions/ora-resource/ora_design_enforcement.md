# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Limit business effect | Only maintain the fixed Site value; no clearing, other scopes, parent/lookup/level changes or transaction operations |
| 2 | Select branch | Create only after complete zero-row observation; update only one independently identified existing row |
| 3 | Verify native eligibility | Active profile, SITE enabled/updatable Y/Y, expected lookup contract and enabled/effective selected choice; native method/field metadata must match |
| 4 | Verify execution ownership | Profile-options capability executes through the shared client; Run Book only controls project activation/tracking |
| 5 | Protect approval and baseline | Exact immutable preview, operation-specific approval, current access evidence and fresh baseline; no concurrent writer for initial isolated tests |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any mutation | Error | resolve_pjc_supplier_date_context | Inactive definition, SITE not Y/Y, unknown lookup contract, or selected choice missing/disabled/ineffective | Correct request or restore approved setup/access through its owner | No automatic parent, level or lookup edits |
| Create | Error | resolve_pjc_supplier_date_context | Any Site row exists, read pagination is incomplete, or native POST/create-field contract unavailable | Report existing Site and request Set when appropriate | No implicit upsert or overwrite |
| Update | Error | resolve_pjc_supplier_date_context | Not exactly one SITE row, wrong item identity, or native PATCH/value contract unavailable | Re-resolve exact existing row | No create fallback after a failed PATCH |
| Any mutation | Error | | Method/path/body exceeds the task allowlist: declared GETs; collection POST with only LevelValue=SITE and ProfileOptionValue; exact item PATCH with only ProfileOptionValue | Reject before dispatch, including Upsert-Mode and alternate scope/identity headers | Narrow request and rebuild preview |
| Every phase | Error | | Run Book is treated as profile executor/approval owner, a task-local client is required, or any proposed step writes Core source, manifests, tests or environment properties | Use the existing shared profile capability. Keep Core read-only and persist task artifacts in the project. For readiness use Run Book read commands with the explicit existing binding; hold missing, inactive or mismatched environment bindings | Do not submit profile data through Run Book, run dashboard/create/merge to establish readiness, stamp runID, rewrite auth settings or modify Core |
| Execute phase | Error | | The approved Apps Common Profile Options workflow is unavailable, or a pillar-owned POST/PATCH is proposed | Hold; use the declared provider workflow with managed authentication, exact binding, consumed reservation and no mutation replay | No silent dispatch-mode switch |
| Execute phase | Error | resolve_pjc_supplier_date_write_access | Current own-principal access evidence is unresolved, incomplete or contradicted | Attempt the declared account/role reads and documented seeded-role mapping during preview; request precise missing evidence only if those checks fail | No assumed administrator privilege, permission change or test write to prove access |
| Existing preview | Error | resolve_pjc_supplier_date_context | Presence, raw value, desired choice, capability, target, method or payload differs from preview | Invalidate the plan and revalidate; never silently switch create/update | Renew exact preview/approval |
| Concurrent mutation | Error | | Serialized execution cannot be established, or atomic stale-write behavior is claimed without a verified conditional-write contract | Hold concurrent execution; initial isolated tests require no concurrent writer | Fresh GET alone is not atomic protection |
| Uncertain prior mutation | Error | | Response or durable result is lost, or a prior operation is unresolved | Reconcile exact Site state and available operation evidence | No replay or route switch |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_pjc_supplier_date_context | Create and changed Set | Exact parent/Site presence, raw baseline, choice eligibility and native operation contract | ora_reference_lookups.md |
| resolve_pjc_supplier_date_write_access | Create and changed Set before execution; attempt during preview | Exact own-account match, complete current role assignments and documented seeded inheritance, or current authoritative effective-privilege evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCEID.DESIGN_GATE | decision | 6 | design_enforcement | preview_ready->PJCEID.UPDATE_PREVIEW_READY;execute_ready->PJCEID.EXECUTION_GATE;fail->PJCEID.ERROR | PJCEID.CLASSIFY_REQUEST | stop | Update branch only; enforce existing row, eligibility and preservation. Preview returns read-only delta; execute requires prior approval, local reservation and the governed Apps Common Profile Options workflow |
| PJCEID.CREATE_DESIGN_GATE | decision | 7 | design_enforcement | preview_ready->PJCEID.CREATE_PREVIEW_READY;execute_ready->PJCEID.CREATE_EXECUTION_GATE;fail->PJCEID.ERROR | PJCEID.CLASSIFY_REQUEST | stop | Create branch only; require proven absence, explicit choice and native contract without upsert. Separate read-only preview from previously approved execution |
