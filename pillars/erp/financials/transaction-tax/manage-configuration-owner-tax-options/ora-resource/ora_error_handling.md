# Error and execution boundaries

SRC-FSCR and SRC-COTO-PROMPT: task rules prepare validation results; Data Loader owns preview, approval and writes. None of these task terminals assert a live import succeeded.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Malformed CSV/package/date or unsupported value | Reject before candidate submission; retain field-specific reason |
| Missing/ambiguous owner, event, PTP or reference | Block affected request and return precise missing evidence; no first-match default |
| Existing identical setup | SKIPPED_EXISTING; do not submit or change it |
| Existing conflicting create | Block and show differences; require explicit update intent, source-backed fields and fresh preview; do not auto-update |
| Required defaults/import mappings TBD | Block affected package; distinguish technical gap from business choice |
| Native validation error or skipped row warning | Preserve diagnostics/process identity; inspect row outcomes and saved state |
| Failed/partial/timed-out/uncertain submission | Check original attempt and persisted state; never automatically resubmit |
| Verified Fusion import but Run Book sync fails | Keep successful Fusion evidence separate and report synchronization pending |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation | Owner/event/date scope, all defaults and sources, unknowns, exact file/header inventory, baseline/request/candidate identity |
| Preview | Current native/Task Hook validation, immutable exact candidate and current Data Loader approval question |
| Completion | Per-row created/skipped/rejected/failed/unverified status, diagnostics, process identity and fresh FSM readback including baseline preservation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COTO.GATE | decision | 6 | execution_gate | approved->COTO.PREPARED;missing->COTO.BLOCKED | COTO.DESIGN | stop | Explicit create/update values, source-backed mapping and current reference evidence must pass before the current in-memory Data Loader approval; never execute from static graph alone |
| COTO.PREPARED | terminal | 7 | terminal | none | COTO.GATE | stop | Prepared business validation handoff only; Fusion import/reconciliation are separate |
| COTO.BLOCKED | terminal | 8 | terminal | none | none | stop | Return invalid/missing/ambiguous/unverified input or evidence with concrete safe next action |

Explicit update without an exact existing target blocks, including ambiguous full keys. Never fall back to create. Show before/after values, preserve other values and rows, and require the same in-memory approval and fresh persisted-state reconciliation as create. No automatic retry or rollback.

## Baseline-bound validation handoff

Before COTO.GATE can pass, require the current adapter validation report to have
`status=PASS`, the exact candidate hash and the selected baseline hash. Include
its `approvalContextIssue` unchanged in this resource's Task Hook `issues` array;
the informational `COTO_BASELINE_BINDING` issue carries baseline, design and
candidate hashes into the immutable approval preview. Do not use an old report
or a manually edited hash to satisfy this gate.

A changed baseline invalidates the previous normalization, validation and pending
approval context. Cancel the old session, refresh affected evidence, normalize
and validate the new baseline, then obtain a fresh Data Loader preview and
contextual approval. This is required even if the native candidate ZIP is
byte-identical. The same-baseline legacy hash is verification compatibility,
not permission to reuse an expired or changed approval.

`COTO_END_DATE_LOCKED`: the target already has an End Date. Reject the request; preserve the existing value and ask for a revised design that omits the End Date change. Do not retry, clear the date, fabricate a new identity or offer an override/rollback bypass.

`COTO_PROVIDER_PREREQUISITE`: stop before preview/upload/import. Retain the exact missing/activity/context/scope/period/hash reason; refresh authoritative evidence and normalize/validate again. Do not override, infer inheritance, reuse an old passed provider receipt, create a prerequisite implicitly, or retry a prior import to discover applicability.

COTO_OWNER_PREREQUISITE and COTO_DEPENDENCY_BLOCKED stop before approval/import. Do not invoke native copy mode or a PTP create to repair a missing prerequisite under COTO approval. Propose the separate approved PTP handoff, verify the resulting stored profile, then refresh/revalidate and renew COTO approval. Missing/inactive/ambiguous/wrong-type or stale evidence is not overrideable. Provider-only success does not clear any other blocker.
