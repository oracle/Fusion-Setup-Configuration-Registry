# Search Index ESS Design Enforcement

## Mandatory accepted-request retention

Follow [the split Core ESS handoff](../references/ess-request-retention.md).
The validated approved envelope must use the supported public Python submit-once mapping first. Persist its
positive request ID and selected target before any status read. Resume only
through request-id tracking with no submission payload; polling authentication
refresh, timeout or receipt uncertainty must never replay a submission.


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIDX.DESIGN | step | 50 | design_enforcement | prepared->SIDX.EXECUTION_GATE;invalid->SIDX.RETURN_ISSUES | SIDX.DEFAULTS | stop | Before a new immediate-refresh handoff or known-request resume |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fixed job scope | Select only the named job set, never a similarly named search process or a fabricated business parameter |
| 2 | Known attempt | Preserve/reconcile existing request facts; do not use a new job as a status or recovery fallback |
| 3 | Immutable execution preview | Show exact target, complete fixed payload, timing and anticipated qualification-search impact |
| 4 | Supported core handoff | The owning workflow supplies the approved ESS delegation envelope; no private helper calls or direct scheduler transport |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any new submission | Error | | Exact target/payload execution approval absent | Continue preparation; obtain actual approval at the selected workflow's execution boundary | No automatic approval |
| Requested scoped refresh | Error | | Resource/pool/BU/qualification/date/full-incremental business filter is requested but no such parameter exists | Report SIDX.SCOPE_UNSUPPORTED for that requested scope; do not silently submit broader work | No automatic scope change |
| Known prior attempt | Error | | Supplied request conflicts with target/job identity or previous submission outcome is uncertain | Track/reconcile the known attempt rather than submit a replacement | No automatic replay |
| Existing covering refresh | Warning | | Another known automatic or standalone index request already covers the intended change | Inspect/reuse its result; do not assume another standalone submission is necessary | No extra submission inferred |
| Process completion | Error | | Caller treats request acceptance as terminal job success or reports an unobserved child outcome | Report the actual scheduler/child result and native diagnostics; do not infer indexed business values from it | No invented result |
| Explicit optional scheduler request | Error | | Requested schedule/notification operation is not supported by the selected core workflow | Report only that requested operation as unsupported; do not convert it to immediate execution or invent recipients | No silent fallback |
| Qualification searches | Warning | | Maintenance window may affect index-dependent search availability | Disclose potential impact using current target behavior; availability-only search remains a separate control | No invented cadence |
