# Manage Tax Regions — Error Handling

This file owns failure classification, disclosure, retry boundaries and recovery.
It does not supply an import adapter. Read it before preview or live activity.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Task unavailable or identity mismatch | Stop; compare exact task, offering visibility, supported scope and effective access. Do not select a similarly named tax task. |
| Region missing from selection | Check the complete baseline and exact State; absence does not authorize creation. |
| Authentication or access failure | Stop and record the failure class. Use the declared authentication/access workflow; no direct credential path or automatic privilege expansion. |
| Read transport failure or malformed response | Preserve incomplete-baseline status and sanitized diagnostics; do not interpret failure as zero matches. |
| Optional Tax Regions REST cross-check returns HTTP 403 after the core workflow's permitted login refresh | Stop that REST cross-check and record optional REST unavailable. Do not keep retrying or expand roles. A complete verified FSM data export remains the primary baseline and verification evidence; the optional REST failure alone does not block package preparation or import |
| Required populated data export fails, has unverified scope or lacks required rows/columns | Preserve incomplete-baseline status and stop dependent matching, package preparation and success claims. Resume or correct the selected shared export workflow; do not turn a template, failed job or optional REST result into evidence of a complete export |
| A non-key update is reported as working in the UI | Apply the same field and operation rules to every row, regardless of audit metadata. Retain UI evidence separately; require the declared package/approval checks and independent read-back before reporting an FSM import as successful |
| Missing execution or authoritative contract | Preserve unresolved canonical contract entries and stop the affected operation; retain the supported contract. Do not fabricate headers, endpoints, method codes or authority. A scoped readiness waiver must remain explicit and never replace the route's upload approval |
| Preview/import requested | Use core.data-loader. Validate the final immutable ZIP and persisted preflight, then evaluate Task Hook rules and build its preview. Require ready evaluation or an explicit scoped readiness waiver. Obtain the route-required exact-load approval, then use Task Hook approval and archive-verification helpers to produce the unchanged taskValidationEnvelope. Bind the same archive digest, environment and Run Book context through submission |
| Import initiation accepted | Preserve returned identifiers and the initiation report. Stop after accepted initiation; query status and errors through core.data-loader only on an explicit status/results request. Acceptance is not persisted-state verification |
| Process timeout | Preserve environment, task, request/process identifier, last observed status, elapsed wait and diagnostics. Do not resubmit or start automatic polling. Resume core.data-loader status/error retrieval on an explicit user request; then reconcile the exact State using a fresh populated data export through the declared local resolver before considering any new mutation |
| FSM rejects blank ReportingLimitMethodCode with JBO-27014 | Report Method as missing; ask the user to select Method, resolve its import code, reconcile persisted state and prepare a new reviewed candidate. Do not silently insert FEDERAL or blindly retry. |
| Process fails or partially succeeds | Preserve per-row outcomes, errors and available process logs; return failed/partial status. Reconcile actual state before any retry. |
| Change not reflected | Read persisted values and reconcile the exact approved fields; report the observed mismatches without inferring a reporting result. |
| Successful but unwanted change | Preserve baseline and exact change record. Automatic rollback and deletion are unsupported. Any requested correction is a separate same-State update with a fresh baseline, validated package and exact-load approval. |
| Audit policy not enabled or evidence absent | State audit evidence unavailable. Preserve other allowed verification evidence without claiming an audit trail exists. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required/invalid/ambiguous State, reserved prefix, missing Method, supplied Code type/range/uniqueness, unsupported Method, negative or nonnumeric Amount, field intent, date or duplicate | Apply the validation rules in ora_input_validation.md; correct input and preserve unresolved rows |
| Catalog mismatch | Task, support flags, or scope do not match | Reconcile exact catalog/target identity |
| Auth/authz | Login, token, role or data access fails | Use selected core authentication/access workflow |
| Transport/environment | Network or environment failure | Check environment through the declared route; preserve uncertain outcome |
| Fusion API | API response is rejected or malformed | Capture sanitized status/error and review the supported contract |
| Process timeout | Export/import monitoring expires | Resume status checking through the route; never blind resubmission |
| Process failed | Failed or partial import/export | Retrieve available logs and reconcile successful rows before retry |
| Artifact persistence | Baseline, logs or immutable package cannot be safely stored | Stop before further side effects; repair approved workspace path |
| Approval blocker | Unapproved or changed operation/artifact, or incomplete readiness | Resolve the exact blocker and re-preview as required |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before delegated execution | Exact environment, task, scope, state keys, operation, before/after values, field intent, immutable artifact, expected impacts and route approval |
| Completion | Separate planned, performed, verified, blocked and pending work; read back every intended field and report mismatches |
| Diagnostics | Status, stage, failure class, message, recommended action, safe artifact references and route-permitted external process identifiers |
| Persistence | Use selected project artifact/baseline/export/run locations and register outputs; redact secrets, tokens, private keys and protected payload content |
| Recovery | Exact observed partial state, preserved baseline, supported next check and unverified compensation limits |
| Reporting impact | A setup correction does not correct a generated report or submitted filing; reporting-owner follow-up is separate |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| No verified mutation contract | No guessed REST POST/PATCH/DELETE, direct SQL update, speculative adapter or manual-click sequence |
| GET example is available | Do not treat it as an independent execution route or write capability |
| Related option has a material side effect | Do not enable combined filing or withholding reporting or update invoice distributions as part of region maintenance |
| Uncertain write result | Do not automatically retry; reconcile persisted state first. Use the chosen route's idempotency/approval rules. |
| Cached authentication failure | No retry loop; at most one refresh when the selected core workflow permits it |
| Delete or rollback requested | Do not promise automatic deletion, seeded-data restoration, automatic rollback or reversal of filings |
| Failure after some rows succeeded | Do not label the entire request successful or blindly replay the full batch |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR.GATE | step | 60 | execution_gate | ready->TR.DONE;blocked->TR.ERROR | TR.DESIGN | stop | Evaluate readiness for the selected route; this node performs no mutation |
| TR.DONE | terminal | 65 | terminal | none | TR.GATE | stop | Return completed rule evaluation only; no import or reporting success is implied |
| TR.ERROR | step | 70 | error_handler | reported->RETURN_ISSUES | none | stop | Reached by a failure transition; classify and preserve unresolved or partial outcomes |
| RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return missing, unsupported or failed result with one safe next action |

## Recovery Acceptance Cases

| Case | Expected Result |
|---|---|
| Unsupported write contract | Planner refuses; exact missing contracts remain visible |
| Concurrent baseline edit | Recompare; invalidate material stale approval |
| Accepted import later times out | Preserve uncertain outcome; status check before retry |
| Partial success | Record successful and failed rows separately; no batch-wide success claim |
| Persisted values differ from candidate | Verification fails for those fields |
| No audit evidence | Explicit limitation; no claim of captured history |
| Corrected setup after filing | Separate reporting-owner action; no automatic filing repair |

## Assurance Boundary

Read-back verifies stored values, not audit-policy activation, reporting output
or filing correctness. Missing audit evidence must be disclosed but does not
block ordinary record creation or update. Recovery rules prescribe safe
handling; they do not provide automatic rollback.
