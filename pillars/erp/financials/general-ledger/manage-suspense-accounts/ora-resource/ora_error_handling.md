# Manage Suspense Accounts Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous reference or unsupported operation | Stop before preview with the affected field/key, evidence scope and correction needed; do not guess |
| Missing account combination | Return UNSUPPORTED with missing_existing_account_combination. This skill requires an existing eligible combination; no preview/import, implicit creation or unnamed dependency handoff |
| Identical update | Follow CHECK_BASELINE no_change to NO_CHANGE; return evaluated comparison evidence with no loader handoff, upload, approval or import. Exclude FSM-managed audit values; DFF transport equality is not domain validation |
| Missing native account eligibility | Return MISSING with reason missing_suspense_ui_eligibility and exact account/context requiring a fresh task search. Acquire via the explicitly selected assisted preparation and resume MSA.CHECK_ACCOUNT_ELIGIBILITY after freshness checks. Oracle's native result replaces hidden context extraction; no import, SQL call, guessed endpoint or automatic UI fallback |
| Bulk account resolution fails | Retain available business-object/row diagnostics. The task reads the bulk result without visible branching and may copy unresolved CCID; do not promise a specific wrapper error |
| Row import errors | MigratorHelper captures RowReadXMLException details and refreshes failed rows. Other helper exceptions populate processing-error status. Treat remaining rows and account-combination state as potentially changed |
| Commit boundary | Task AM commits when root after helper returns and records outer exceptions without explicit rollback. Global atomic rollback is not established; never claim all-or-nothing |
| Warnings/errors or partial success | Review FSM status, process summary, GL_SUSPENSE_ACCOUNT business-object log and Row Identifier details; reconcile all intended keys and unrelated-state preservation before preparing a correction |
| Timeout/uncertain submission | Preserve the original request/process identity; check that same process through the selected executor. Do not replay a submission or create a new package until state is reconciled |
| Above-255 vector | Report service precision 255 versus staging precision 800 and absent boundary-test evidence; stop unresolved compatibility before approval, never truncate |
| Fusion rejects DFF | Report the returned failure and retain payload integrity. Do not add skill-side DFF validation or silently replace supplied values |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing request/authority, malformed CSV/XML/vector or conflicting selectors | Correct named inputs before preview |
| catalog mismatch | Task flags, artifact identity or current specification incompatible | Resolve selected catalog/specification; no alternate loader |
| auth/authz | Selected executor cannot read authorized evidence or access task | Use its approved authentication/access workflow; refresh cached-token reads at most once when permitted |
| transport/environment | Failed/incomplete read, target mismatch or missing authoritative evidence | Correct environment/source; a failed read is not absence |
| Fusion API | Executor reports service/metadata error | Retain redacted response and selected route; no undocumented fallback |
| process timeout | Executor's bounded polling window expires | Report target, task, process/request ID, last status, elapsed wait and same-process next-check path |
| process failed | Terminal warning/error or row failure | Preserve partial successes and errors; reconcile before any corrected submission |
| artifact persistence | Candidate, diagnostics or receipt cannot be saved/registered | Stop the next side effect and repair persistence |
| approval blocker | Missing exact-artifact approval or changed approval-bound context | Use core.data-loader's current authoritative approval flow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preflight | Task/target/specification, source provenance and scope, requested operation and exact tuple, account state/creation risk, digest and unresolved checks; no credentials |
| Loader handoff | Every task rule passed or an explicit supported waiver recorded; immutable artifact belongs to the same task/target and is ready for the loader's preview/approval flow |
| Failure | Stage, failure class, sanitized issue list, partial-success status, available process/log references and reconciliation next action |
| Verification | Distinguish validated/prepared, submitted, process-completed and readback-reconciled. Rule success is not imported setup or a successful posting test |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Mutation retry | No automatic re-upload, import, ESS call, rollback-by-deletion or recreation; reconcile the original process and prepare a newly validated/approved correction through the selected route |
| Evidence missing | No guessed key, CCID, target state, undeclared UI/SQL fallback or inferred global absence. The named Assisted Account Eligibility phase is the declared UI evidence route, not a failed-API bypass |
| Approval | No second task-level approval for the same loader action and no direct service call to bypass loader validation/approval |
| Sensitive diagnostics | Never print/store credentials, tokens, private keys or sensitive row payloads in reusable files; retain protected runtime material only in approved private storage |

Delegate monitoring windows/intervals and bounded recoverable-read retries to the
selected executor. Persist sanitized diagnostics and partial-success errors in
the selected project. No account-length boundary or failure import was executed
in authoring; source tracing is not an empirical import qualification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.EXECUTION_GATE | decision | 60 | execution_gate | pass->MSA.READY;blocked->MSA.HANDLE_ERROR | MSA.ENFORCE_DESIGN | stop | Verify task-rule readiness and exact artifact/context for return to invoking framework; no upload, import or second approval occurs here |
| MSA.READY | terminal | 70 | terminal | none | MSA.EXECUTION_GATE | stop | Return task-rule results and readiness to invoking workflow; never claim Fusion import or posting completed |
| MSA.NO_CHANGE | terminal | 75 | terminal | none | MSA.CHECK_BASELINE | stop | Return no_change and current business-state comparison evidence for an identical update; invoking workflow skips loader handoff, upload, approval and import; do not report an import success |
| MSA.HANDLE_ERROR | step | 90 | error_handler | reported->MSA.RETURN_ISSUES | none | stop | Classify, disclose and persist sanitized missing/failed/unsupported results; never retry a mutation |
| MSA.RETURN_ISSUES | terminal | 100 | terminal | none | MSA.HANDLE_ERROR | stop | Return blockers and evidence with safe next action; no approval or execution handoff |
