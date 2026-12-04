# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input | Stop before mutation; provide exact supported choice, action or identity correction |
| Missing Site on View | Return observed absence; never infer POTRNSDT or create |
| Missing Site on Set/Create | Require explicit choice and creation branch gates; no implicit default/reset |
| Existing row on explicit Create | Stop as duplicate; do not convert into update |
| Changed presence/value before submission | Invalidate preview; do not switch branches automatically |
| User cancels or declines a preview before dispatch | Return cancelled with no mutation from this run; cancellation after dispatch requires outcome reconciliation and cannot undo a completed change |
| HTTP 401/403 on a read | Shared cache-managed refresh/retry at most once |
| Any write rejection, timeout or lost response/receipt | No automatic retry, including authentication refresh; reconcile exact Site state and sanitized results first |
| Runner proposes a different dispatch mode | Keep the selected Apps Common Profile Options execution workflow with managed authentication; do not switch routes or replay a mutation |
| Duplicate/race conflict on POST | Re-read Site and report conflict or uncertain outcome; do not retry/upsert |
| Readback mismatch | Do not report success; preserve known result and prepare a separately approved correction |
| Effective-session discrepancy | Report configured Site persistence separately; current-session profileValues may be restricted to an authorized category |
| Required artifact unavailable | Hold before submission; if already dispatched, reconcile before another action |

## Execution Gates

| Gate | What Must Be Shown |
|---|---|
| Reviewed design | Current task version approved for the selected create/update scope; earlier existing-only approval does not approve expanded creation |
| Project readiness | Routed configured project; for a new project runbook_control.status=active; Run Book never submits profile data |
| Current access | Run resolve_pjc_supplier_date_write_access before asking for manual evidence. Require current own-account assignments plus documented standard seeded-role inheritance, or authoritative effective-privilege evidence, bound to the configured target and actual principal; profile GET/describe alone is insufficient |
| Exact preview | Target, task/profile/application/Site scope, operation, presence/raw prior value, desired code/meaning, endpoint and exact body checksum |
| Operation approval | One approval immediately before the profile capability's write, bound to the exact current preview; no duplicate Run Book approval |
| Phase boundary | Preview invocation is read-only and ends at a preview terminal. Execute starts only after exact preview approval satisfies unchanged Core pre-start checks |
| Submit-once mode | Reserve the approved handoff locally, then the selected Apps Common Profile Options workflow invokes its declared client once with managed authentication. Record actual provider evidence; never expose tokens or use task-local transport. If unavailable, hold |
| Fresh baseline | Re-read exact presence/value/capabilities; any change invalidates preview. Keep initial testing serialized |
| Durable evidence | Writable sanitized project audit destination and independent readback readiness; protected raw material stays outside project/reusable files |
| Completion | Native successful result and independent exact Site read matching desired value, unchanged parent/level business metadata; audit timestamps may change |
| Terminal meaning | UPDATE_PREVIEW_READY and CREATE_PREVIEW_READY are read-only deltas. UPDATE_READY and CREATE_READY are approved handoffs only; none is write completion |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing mutation choice, bad type/code/action/scope, blank/null, extra fields or explicit Create duplicate | Correct request; preserve state |
| catalog_or_metadata_mismatch | Wrong identity, lookup contract or native field/method capability | Resolve the exact task contract |
| auth_expired_or_invalid | Rejected read token | One shared read refresh only |
| authorization_or_privilege | Current write privilege evidence absent, or native 403 | Restore approved access; no broadening or alternate route |
| transport_or_environment | Incomplete read or unreliable dispatch result | Bounded safe reads; reconcile uncertain writes |
| fusion_api_error | Native rejection | Preserve sanitized status and request identifiers; do not replay |
| artifact_persistence | Required preview/result cannot be persisted | Hold or reconcile after dispatch |
| approval_blocker | Missing/stale review, runtime approval, changed baseline or concurrent/uncertain operation | Return exact missing gate and safe resume step |
| process_timeout or process_failed | Separately requested export times out/fails | Resume known process through the export owner; never submit a duplicate blindly |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before mutation | Exact selected branch/effect and original/defaulted fields; creation does not imply any other setup change |
| Result | Exact task, observed path, terminal/action, validated facts, missing gates and verified side effects |
| Sensitive material | No credentials, tokens, Authorization headers, token-cache contents or protected raw payloads in reusable/project artifacts |
| Test claims | Distinguish actual native reads/writes from Codex prompt evaluation, injected failures, compiler tests and unexecuted cases |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Deletion requested | Excluded by user scope; no supported action, payload, endpoint or execution branch |
| Clearing requested | Unsupported pending native UI/save verification; explain the parity gap rather than claiming Oracle requires a nonblank Profile Value. No null write or row removal |
| Native FSM import requested | No fallback from catalog flags or empty exports; held import route stays disabled |
| Another scope/definition/lookup/transaction requested | No mutation through this task |
| Uncertain prior result | No automatic compensation, restoration or replay |
| Native lifecycle not exercised | Do not certify Save, Cancel, cache refresh, creation or transaction derivation from metadata or local tests |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCEID.EXECUTION_GATE | decision | 8 | execution_gate | ready->PJCEID.UPDATE_READY;blocked->PJCEID.ERROR | PJCEID.DESIGN_GATE | stop | Require exact reviewed update preview, project/access/approval, fresh baseline and result/readback gates; no submission |
| PJCEID.CREATE_EXECUTION_GATE | decision | 9 | execution_gate | ready->PJCEID.CREATE_READY;blocked->PJCEID.ERROR | PJCEID.CREATE_DESIGN_GATE | stop | Require exact reviewed creation preview, absent-row baseline, project/access/approval and result/readback gates; no submission |
| PJCEID.ERROR | step | 10 | error_handler | handled->PJCEID.RETURN_ISSUES | none | continue | Input, read, design, authorization, submission, verification or persistence failure |
| PJCEID.VIEW_VERIFIED | terminal | 11 | terminal | none | PJCEID.CLASSIFY_REQUEST | continue | Complete exact read context; observed absence/ineligibility may be reported with diagnostics; no write |
| PJCEID.NOOP_VERIFIED | terminal | 12 | terminal | none | PJCEID.CLASSIFY_REQUEST | continue | Existing state preserved because choice omitted or exact desired/current match; no write |
| PJCEID.UPDATE_READY | terminal | 13 | terminal | none | PJCEID.EXECUTION_GATE | continue | Approved handoff for exactly one existing-Site update; not completed persistence |
| PJCEID.CREATE_READY | terminal | 14 | terminal | none | PJCEID.CREATE_EXECUTION_GATE | continue | Approved handoff for exactly one absent-Site creation; not completed persistence |
| PJCEID.RETURN_ISSUES | terminal | 15 | terminal | none | none | continue | Return missing, unsupported, failed or uncertain result and one safe resume action |
| PJCEID.UPDATE_PREVIEW_READY | terminal | 16 | terminal | none | PJCEID.DESIGN_GATE | continue | Read-only update preview prepared; return exact delta and missing execution prerequisites; no mutation or business-completion claim |
| PJCEID.CREATE_PREVIEW_READY | terminal | 17 | terminal | none | PJCEID.CREATE_DESIGN_GATE | continue | Read-only create preview prepared after complete absence check; no mutation or business-completion claim |
