# SRC execution gates and error handling

Sources: [persistence and recovery](../references/steps/persistence-and-recovery.md), [native recovery](../references/run-recovery.md), [attachment recovery](../references/boss-file-attachment.md), and [ESS procedure](../references/steps/ess-submission.md). The graph returns stage readiness to the owning task; SRC.READY does not mean rules were deployed or ESS completed. Writes remain with that task's declared adapters and approvals.

## Error Situations

| Situation | What Should Happen |
|---|---|
| ZIP generation | Default to approved packaging of the accepted workbook and prepared JSON; native Excel export is an explicit backup. On native failure, use only its plan-bound prepared-JSON recovery and preserve failure evidence. Never switch methods to bypass an integrity or approval failure |
| Native timeout or ambiguous macro completion | Preserve stage/evidence, inspect the saved result, and use only the documented startup-only or save-only recovery when its proof passes |
| Unknown upload, attachment or ESS write outcome | Stop and reconcile the known operation; never treat missing response as proof of no write |
| ESS accepted but metadata update or monitoring fails | Preserve accepted request correlation; resume the same request, not a new submission |
| Version conflict or required precondition | Re-read and reconcile the exact upload; do not use wildcard If-Match or retry PATCH automatically |
| Artifact persistence failure | Stop before the next mutation and report the intended project destination; do not switch durable output to a temporary directory |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing, unsafe or inconsistent input/evidence | Correct input and regenerate affected evidence |
| catalog_or_metadata_mismatch | Unsupported product, template, task or deployed contract | Resolve mapping/capability through the owner |
| auth_expired_or_invalid | Rejected authentication | Use only the active authentication workflow's bounded renewal policy |
| authorization_or_privilege | Caller lacks effective grants | Stop and obtain correct privileges; no alternate identity |
| transport_or_environment | Unavailable target or uncertain transport outcome | Reconcile submission state before retry |
| fusion_api_error | Target API rejects the operation | Retain redacted diagnostics and fix the declared contract |
| process_timeout | Bounded native/job wait expires | Report last stage/status and same-operation resume path |
| process_failed | Native adapter or Fusion job fails | Retrieve available safe status/log evidence through the selected route |
| artifact_persistence | Evidence cannot be durably saved | Restore persistence before further side effects |
| approval_blocker | Required content acceptance or operation approval absent/stale | Present exact review artifact and stop for approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Stage handoff | Exact task/workflow, stage outcome, verified artifacts, blockers and next permitted step; readiness is not deployment success |
| Before mutation | Exact target, immutable artifact/hash, declared operation and applicable approval evidence |
| Failure or timeout | Failure class, last known stage/status, sanitized evidence references and safe reconciliation path |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing approval, route, capability or evidence | No browser/direct REST/loader fallback and no fabricated success |
| Uncertain non-idempotent write | No automatic replay or fresh-run retry |
| Diagnostic persistence | No credentials, tokens, private keys, signed parameters, raw policy/recipient data or raw response payloads in generic rule records |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRC.GATE | step | 60 | execution_gate | ready->SRC.READY;blocked->SRC.ERROR | SRC.DESIGN | stop | Verify current stage preview, evidence and applicable approvals; hand control to the owning task, never execute a write from this graph |
| SRC.READY | terminal | 70 | terminal | none | SRC.GATE | stop | Return verified stage readiness to the owning task; this is not ESS or deployment completion |
| SRC.ERROR | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | A preceding node reports invalid, unresolved, conflicting or blocked state |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return the sanitized blocker and one safe next action |
