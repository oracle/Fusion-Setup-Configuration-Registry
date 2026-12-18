# Notification change invariants

> For FSM imports, [existing-record policy](../../profile-types-and-content-section-configuration/references/fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Required payload/provider checks and non-FSM contracts still apply.

These are deterministic execution checks, not a script for every conversation.
The [execution contract](../references/execution-contract.md) owns full details.

| Area | Required invariant |
|---|---|
| Scope | Exact ProductCode HRT from fresh export; no prefix inference, name allowlist, or other-product semantic candidate. Fail the whole selected set on unsupported/out-of-scope/invalid evidence. |
| Inventory | Complete relevant set, including future eligible rows; no five-candidate cap. Narrowing requires user scope and an auditable disposition for every eligible row. |
| Review/selection | First five CSV columns are reference-only; bind immutable provenance, environment, fingerprint, provider identity, and current state. Explicit chat selection and returned CSV are equivalent; conflicting selections need clarification. |
| Provider identity | Prefer unique NotifId; fallback unique NotifName is provisional and recorded. Blank, duplicated, missing, or changed keys fail closed. |
| Change | Only NotifEnabled becomes Y/N. Original exported raw rows supply every other value; never reconstruct from editable review columns. |
| Minimal package | ASM_SETUP_CSV_METADATA.xml unchanged; all required members present; exact ordered header, encoding/BOM/quoting/native line endings retained. Changed rows only, source row order retained; unused required CSV members header-only. Omission means unchanged, never deletion. |
| No change | Already-matching selected rows stay in preview but not import CSV. All-match means exact_match_no_change, no package or import approval. Empty selection means no_selection. |
| Inspection | Never package, invoke Data Loader, or treat returned selections as change authority. A new explicit implementation instruction is required. |
| Execution | Approved immutable package only through core.data-loader; its Task Hook and approval are authoritative. No direct REST mutation, HDL, browser, or task-local network adapter. |
| Readback | Accepted initiation is pending_readback. Only completed load plus fresh-export matches is verified; no automatic retry/correction. |

The offline helper can prepare a local package, but cannot execute it or approve
it. It is a byte-preserving local transformation, not a Fusion adapter.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.ENFORCE_DESIGN | decision | 8 | design_enforcement | no_change->TPN.RETURN_EXACT_MATCH;change_ready->TPN.EXECUTION_GATE;blocked->TPN.RETURN_VALIDATION_FAILED | TPN.APPLY_TRACE_DEFAULTS | stop | Enforce selected-row scope, immutable source/review, single-field byte preservation, minimal upsert, explicit implementation authority, and Data Loader-only execution |
