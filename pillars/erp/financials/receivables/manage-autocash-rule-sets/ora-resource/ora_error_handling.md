# AutoCash Rule Set Errors and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing name, set, discount, residual disposition or intended rule list | Return exact missing business inputs; do not fill required selections from baseline frequency |
| Reference set unresolved or child SetCode missing | Stop before import; resolve the parent first and derive its child set consistently; do not copy an unrelated numeric ID |
| Duplicate name, sequence or rule | Return the conflict and intended identity; FSM merge must not become an unapproved update |
| Tolerance reset or disabled | Explain the Discount NONE requirement; report an incompatible request instead of silently unchecking tolerance |
| Legacy export I/blank values | Preserve as reference observations only; do not invent a third checkbox choice or treat blanks as new-rule defaults |
| Selected FSM fallback export failed, partial, stale, unknown mode or template-only | Preserve the failure and coverage uncertainty; never substitute a template and pass the duplicate check |
| Selected FSM fallback qualification or coverage receipt missing | Report the exact runtime evidence blocker; do not infer availability or claim import readiness |
| Changed candidate or target | Invalidate downstream validation receipts and approval; rebuild and revalidate |
| Loader or FSM process fails | Retain process status and sanitized log through the owning core/shared service; reconcile any partial success before requesting retry |
| Timeout or uncertain commit | Report target, task, process/request ID, last status, elapsed time and safe next check; no automatic replay |
| UI incident during research | Record the visible symptom and stage; do not infer a field validator or keep repeating the failing combination |
| Valid REST zero, or REST failure followed by qualified FSM zero | Record final empty and continue the remaining CREATE gates; do not require two empty sources or another absence check |
| Primary REST or selected FSM fallback finds the identity | Record the conflict and stop CREATE; no silent merge or separately unapproved update |
| Invalid request parameters naming fields/filter/limit/offset | Check the sanitized outgoing names against the lookup resource's literal dollar-prefix contract; classify the response as REST failure, never empty; the declared automatic FSM fallback remains available without export approval |
| Primary REST failure, unavailable service/scope, invalid filter/shape, unresolved set or incomplete pages | Record the specific failure after permitted bounded recovery and automatically select the declared FSM fallback; do not label failure empty or ask for backup-export approval |
| REST failed and FSM fallback is template-only, failed, partial, stale or unqualified | Preserve both receipts and final unknown; stop CREATE rather than inventing absence |
| Automatic fallback authorization | Record task-policy auto_approved export authority only; never treat it as creation/import approval |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required, enum, length, sequence, linkage or option conflict | Correct the specific input |
| catalog_or_metadata_mismatch | Wrong task, release, columns, code or incomplete resolver contract | Review source/target compatibility before planning |
| auth_authz | Read or setup permissions missing | For primary REST follow the declared failure fallback; otherwise use the owning authentication/privilege workflow; never grant access |
| transport_environment | Endpoint unavailable or transient transport fault | Owning client handles bounded read recovery; no replay of a mutation |
| fusion_api | Fusion rejected request or import validation | Preserve sanitized details and fix the documented cause |
| process_timeout | Export/import process remains nonterminal at timeout | Stop polling and return the approved next-check path |
| process_failed | Export/import completed with errors or partial success | Retrieve logs and reconcile completed rows |
| artifact_persistence | Required package, receipt or diagnostic cannot be stored | Stop handoff and repair artifact persistence |
| approval_blocker | Missing/changed immutable preview or workflow gate | Obtain approval through core.data-loader's own workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Duplicate evidence | Show selected REST/FSM source, match count, evidence time, any REST failure and automatic fallback authorization; keep import approval separate |
| Readiness | Distinguish authoring blockers, schema compatibility, live lookup coverage, UI save evidence and actual import verification |
| Preview | Target and exact task; proposed name/set, all effective flags, discount, residual disposition, ordered rules, DFF values, applied defaults, current duplicate decision, WHO omission and immutable package fingerprint |
| Concurrency | FSM is alternate-key merge; a prior name read is not an atomic no-overwrite lock |
| Scope | State whether saved setup is unassigned; dependent profile/system options and receipt processing are separate |
| Completion | Claim creation only after loader/FSM terminal success and reconciliation of one intended header plus the exact intended children; HTTP acceptance or a downloaded template is insufficient |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing runtime route or contract | No unregistered execution or browser fallback |
| Existing name | No unapproved upsert, rename, deactivation or deletion of existing setup |
| Failed mutation | No blind retry, duplicate import or compensating deletion |
| Diagnostics | No credential, token, private key, source user or customer configuration value in reusable skill files |
| Runtime validation | No readiness override used to fabricate absence, field values, current approval or completed verification |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACASH.EXECUTION_GATE | decision | 60 | execution_gate | ready->ACASH.READY_FOR_LOADER;blocked->ACASH.HANDLE_ERROR | ACASH.ENFORCE_DESIGN | stop | Require all task checks for the immutable candidate; return receipts to Data Loader Task Hook without uploading or approving |
| ACASH.HANDLE_ERROR | step | 70 | error_handler | handled->ACASH.RETURN_ISSUES | none | stop | Classify any task input, resolver, dependency, design or handoff failure and return a safe resume stage |
| ACASH.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking findings and safe next action |
| ACASH.READY_FOR_LOADER | terminal | 90 | terminal | none | ACASH.EXECUTION_GATE | stop | Resource validation passed; caller continues the separately governed Data Loader workflow |
