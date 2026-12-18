# Specify Ledger Options Error Handling

Task-rule success returns to the caller's preview. It is neither import approval nor proof of Fusion completion. Apply the same failure policy to PL and SL, retaining the exact target and owning-primary scope.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required role-specific input missing | Identify the missing scope, account text, period or future-period choice. Reuse explicit prior input rather than asking again |
| Supplied retained earnings cannot be represented unambiguously | Request only missing delimiter/order/physical segment positions. Never replace the account or run an eligibility lookup |
| Retained earnings has no known CCID or was not checked for type/enablement/posting/effectivity | This is not a client-side blocker. Encode the supplied segments and let FSM evaluate them during the authorized import |
| Workflow tries retained-earnings account lookup or combination creation | Stop that diversion and return to the declared pass-through path; no accountCombinationsLOV, value-set validation or FBDI for retained earnings |
| Parent evidence missing or conflicting for SL | Stop before export; do not use the SL ID as primary scope or choose a PL by shared dimensions |
| Scoped export rejected, header-only, overbroad or wrong target | Preserve receipt/artifact and report the exact scope/package mismatch. Reacquire only through the declared populated export route |
| Alias, header, member, encoding or metadata drift | Stop before import. Restore the supported carrier contract rather than guessing columns or dropping rows |
| Fusion returns GL_ASM_INVALID_RET_EARN_TYPE or another account-related import error | Preserve actual status and ProcessLog. Check the submitted vector for CCID/display substitution, literal backslash-n, CRLF inside the vector, wrong slots/order or missing terminal LF. If encoding matches the supplied segments, report Fusion's account/task rejection as observed; do not claim the account was prevalidated or automatically change/create it |
| Fusion returns GL-781444 for blank assigned-method language | Preserve failed artifact and reconcile any partial result. Use the declared enabled-English language resolver for the new-ledger baseline; a corrected candidate requires recapture, validation and fresh Data Loader approval |
| Optional account or feature fails its separate role checks | Report the exact optional-field prerequisite or named manual handoff; never propagate these checks to retained earnings |
| Another accounting method requested | Preserve desired display in the manual-handoff receipt; do not author an unsupported tuple or claim full desired-state completion before readback |
| HTTP 400 or Oracle 29140 | Preserve sanitized predicate/response; classify contract/input failure, not value-not-found; do not repeat the invalid predicate |
| Cached-token 401/403 | Delegate one eligible refresh and identical GET retry to core; if still denied stop as auth/authz |
| Read timeout, 429 or 5xx | Use only bounded core read retries; preserve final transport/API diagnostic |
| No exact reference match after successful complete read | Report not-found or ambiguity for that declared non-retained-account reference only; never choose the first row |
| Candidate or captured source changed after validation | Rebuild/recapture through the caller and rerun rules; old approval cannot authorize changed bytes |
| Import initiation accepted | Report accepted initiation only and follow core status policy; do not infer successful options setup |
| Import failed, warning-bearing, partial or uncertain | Preserve result and available logs, successful units and errors array/nonzero failure status; reconcile before any retry. No automatic resubmission |
| Polling reaches the core bound | Stop with environment, GL_SPECIFY_LEDGER_OPTIONS, target role/identity, scope primary, process/request ID, last status, elapsed wait and safe next-check path |
| Readback differs or alias parity fails | Report actual field-level mismatch; do not repair automatically, modify the approved artifact or call metadata-only change proof of success |
| Artifact cannot be persisted | Stop before losing evidence; repair the safe current-project destination |
| Unsupported lifecycle or optional operation requested | Record the owning-task/manual handoff through the router; no direct UI/DB/REST fallback inside this skill |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing role-specific input, conflicting scope, ambiguous serialization or invalid range/triggered reference | Correct only the actual input or format gap |
| catalog_mismatch | Unsupported task flags, member/header/metadata, category, release or scope contract | Resolve the contract or reacquire correct populated source |
| auth_authz | Missing/expired authentication or insufficient privileges | Delegate authentication/privilege correction; user performs login |
| transport_environment | Network failure, unavailable or wrong target, incomplete paging | Fix condition; retry only eligible safe reads |
| fusion_api | HTTP/service rejection or response-contract failure | Preserve actual sanitized response and diagnose its cause |
| process_timeout | Bounded status wait expires | Check existing process later; do not submit again |
| process_failed | Terminal failure, partial success or verification mismatch | Retain logs/partial units and obtain new approval only for a separately reviewed retry |
| artifact_persistence | Safe artifact/diagnostic write fails | Correct destination before continuing |
| approval_blocker | Missing/stale core approval, unsupported route or incomplete requested handoff | Return to the owning workflow; never fabricate approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation return | Exact task/target/category/owning primary, supplied retained-earnings representation and round-trip evidence, proposed changes/defaults, preserved fields and pending handoffs; explicitly no client-side retained-earnings eligibility result |
| Preview/approval | Bind source fingerprint, environment, role/scope, field diff and rule results internally; display only Data Loader's prescribed user-facing preview and use its single gate |
| Failure/timeout | Actual class/message, operation, task, target/parent, external IDs, last/final status, elapsed wait, sanitized ProcessLog reference, partial results and one safe next action |
| Verification | Requested-value readback and alias/closure differences or no-op evidence; distinguish encoding checks, accepted initiation and verified setup |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Retained earnings supplied | No existence/semantic validation, account creation, guessed substitute, hidden shared-validator lookup or CCID requirement |
| Account format checked locally | Do not claim eligibility or successful Fusion import from serialization alone |
| Import rejection | Do not assume missing implicit DAS, BalSegValueOptionCode or RelationshipEnabledFlag is the cause and alter them without a separately proven task contract |
| Package edited | No deleting closure, flattening embedded newlines, header reordering, metadata relabeling, copied-ledger row substitution or service-state fabrication |
| Live result failed/uncertain | No automatic POST/import replay; reconcile first and follow authoritative core approval policy |
| Sensitive runtime material | No credentials/tokens in diagnostics or repository; tenant exports remain untracked under the active project |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SLO.GATE | decision | 60 | execution_gate | ready->RETURN_SUCCESS;blocked->SLO.ERROR | SLO.DESIGN | stop | All applicable task rules passed; return validated captured-source facts to the caller's preview, not live execution |
| SLO.ERROR | step | 70 | error_handler | recorded->SLO.BLOCKED | none | stop | Any declared blocked path; preserve its actual diagnostic and safe resume stage |
| SLO.BLOCKED | terminal | 80 | terminal | none | SLO.ERROR | stop | Return unresolved issues without an import |
| RETURN_SUCCESS | terminal | 90 | terminal | none | SLO.GATE | stop | Return validated proposed changes/no-op facts; not an approval or import-completion signal |
