# Manage Burden Cost Bases Handoff and Errors

Task nodes return validation/preview readiness, not permission to execute or proof of import success. Runbooks own processing and payloads; core.data-loader owns import execution and its one approval workflow. Load the task-node execution guide, registry, plan and source tables before evaluating these rules.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input or unresolved reference | Return field/row, failed rule and correction; preserve per-row findings |
| Missing date context | Keep checks separate: bounded type effectiveness may be deferred under its existing reference contract. Omitted create dates use the confirmed-business-timezone policy. Missing/invalid timezone or capture returns PJFBCB.DEFAULT_DATE_UNAVAILABLE; request context or an explicit date. Neither this policy nor deferral establishes UI parity |
| Explicit duplicate create | At BASELINE return input_validation with PJFBCB.DUPLICATE_CREATE, exact name/type and the existing identity evidence, even when all values match. Explain that the combination already exists; no ZIP, NOOP or implicit update. This is a skill rejection, not a claimed native Oracle error response |
| Explicit update has no match | At BASELINE return input_validation with PJFBCB.TARGET_NOT_FOUND; retain update intent and ask to correct the target. Never create the absent identity silently |
| Unknown baseline for explicit create/update | Return PJFBCB.BASELINE_REQUIRED; an unavailable-export fallback cannot prove absence or authorize replacing the requested intent with reconciliation |
| Native date representation mismatch | Return input_validation with row/field and required YYYY/MM/DD format. A calendar-equivalent YYYY-MM-DD CSV value still fails native serialization. Conflicting target-export format is catalog_mismatch and requires contract review. Preserve the failed original; only the preparation owner may produce a new checked artifact/version. Never rewrite a frozen ZIP or captured session source, waive the gate, or auto-retry import |
| Confirmed missing custom types | Apply the Batch outcome rule in ora_reference_lookups.md: only a batch with no other invalid type classifications returns dependency_required at PJFBCB.DEPENDENCY_REQUIRED, with grouped active_type identities, classifications, resolver evidence, affected rows and original request reference. Mixed-error batches retain these findings under issues instead. This is unresolved validation, not approval or creation; return control to the invoking workflow |
| Pre-import data export cannot be downloaded | Record failure; only reconcile intent may continue under resolve_cost_base_export_fallback with unknown-state warning and all remaining gates. Explicit create/update holds; no exact error signature or manufactured absence |
| No records in valid setup-data CSV | Continue with empty baseline and normal active-type validation; template-only CSV is insufficient |
| All permitted update/reconcile rows unchanged | Return no-op; do not generate or submit an empty import. An explicit duplicate create is rejected at BASELINE and cannot reach this outcome |
| Ready changed rows | Return validated row decisions, defaults/preserved values and artifact facts to the owning runbook/Data Loader; build its immutable preview before asking for approval |
| Import prerequisite missing | Report actual missing runbook/preflight/package/Task Hook requirement; never substitute direct REST or UI |
| Import outcome uncertain or partial | Preserve successful keys and row errors; retrieve status/logs via owning FSM workflow; reconcile current business state before any separately approved retry |
| PJF_CB_COST_BASE_NOT_UNIQUE | Preserve the exact failed row identity and native message. Compare the original package and fresh saved-state export by CostBase plus CostBaseType; distinguish repeated composite keys from same-name/different-type native compatibility failures. A generic uniqueness message does not prove name-only identity or a preparation mapping defect. Do not auto-rename, split, repackage or replay; return unresolved native compatibility facts and retained partial successes to the owning workflow |
| Empty dataSetErrors after a failed FSM import | Retain the failed terminal status and inspect the owning workflow's native FSM ProcessLog. Zero returned error rows does not override native row failures or prove success; verify each submitted key through a fresh export |
| Optional clearing or disabled type accepted by UI | Explicit Description/EndDateActive clearing uses the complete baseline-merged empty-cell contract. Reject ambiguous clear intent, unknown/incomplete baseline and conflicting supplied values before ZIP generation. Preserve actual import/export/UI failures; do not label an unchanged saved value a success. Retain EnabledFlag but do not reject a uniquely resolved type solely for N; effective-date checks still apply. No invented clearing sentinel, automatic enable or browser-write fallback |
| Polling timeout | Stop polling at owning workflow limit and retain diagnostics; pre-import data-export timeout without a downloaded ZIP permits the preparation fallback; import or verification timeouts remain unresolved and cannot trigger create fallback |
| Post-import verification | Owning workflow obtains a fresh setup-data export and compares every submitted composite key and all expected fields, including preserved values; do not reuse pre-import baseline as proof |
| Verification mismatch | Report expected/observed differences and partial success; do not claim completion or compensate automatically |
| Post-import export cannot be downloaded | Return verification incomplete; never apply the pre-import create fallback, report success, or repeat import |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid fields, duplicate requested keys or invalid merged row | Correct request and revalidate |
| catalog_mismatch | Wrong task, business object, release, package schema or ambiguous identity | Acquire correct artifact/context and replan |
| auth/authz | Lookup/export/import access fails | Follow owning bounded auth recovery; data-export download failure may select preparation fallback, but lookup/import privilege failures still block; failure never means absence |
| transport/environment | Network or target identity cannot be verified | Unknown target blocks; data-download transport failure on a verified target may select preparation fallback while other checks remain required |
| Fusion API | API error, invalid type, unsupported change or uncertain response | Report sanitized error and owning workflow next action |
| process_timeout | Polling window exhausted | Stop polling, preserve diagnostics; allow only pre-import data-download fallback; no resubmission |
| process_failed | Terminal job failure | Retrieve ProcessLog when available; data-download failure may select preparation fallback; no automatic import replay |
| artifact_persistence | Required artifact/evidence cannot be stored or verified, including generated project-control schema validation failure | Stop the dependent handoff; identify the exact file, validator diagnostic and owning completion gate. Preserve independent evidence and distinguish a framework blocker from a native import failure; no task-local repair or gate waiver |
| approval_blocker | Preview/envelope absent, stale or mismatched | Follow Data Loader approval lifecycle once for the exact artifact |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview readiness | Target/task, per-key requested intent and permitted create/update/no-op, exact changes, supplied/defaulted/preserved values, template release, immutable digest and outstanding issues |
| Date disclosures | Show the frozen business date and provenance: supplied or defaulted using business_timezone and captured_at. Retain type-effectiveness deferrals separately. Do not claim UI default parity from the local policy; preserve facts through normal review and loader approval |
| Fallback preview | Baseline unavailable, export-attempt failure, user-authorized create-candidate assumption, no known prior values, exact defaults and risk of existing-row effects or rejection; retain warning in owning Data Loader preview and normal approval |
| Approval | Use core.data-loader.task-hook preview, approval and archive-verification outputs; do not invent an envelope or add a second task-level approval |
| Approval invalidation | Any target, operation, input, mapping, schema, defaults or archive-byte change requires renewed owning-workflow preview/approval |
| Completion | Task identity, terminal node/outcome, evaluated path, sanitized facts, evidence references, actual side effects and safe next action; readiness is not imported/verified state |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown existing state | Do not describe the fallback as confirmed empty data, an insert-only guarantee, or preservation of unspecified existing values |
| Lookup invalid or unavailable | Do not bypass type checks just because no cost-base records exist |
| Unsupported channel | No cost-base direct REST writes, FBDI, HDL, standalone ESS, CSV deletion, key changes or clearing outside Description/EndDateActive |
| Uncertain live mutation | No automatic POST/PATCH/DELETE/import replay; only owning workflow auth recovery for safe reads |
| Sensitive material | Do not print/persist tokens, credentials, auth headers or sensitive record payloads in rule diagnostics |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCB.HANDOFF | decision | 90 | execution_gate | changed->PJFBCB.FSM_READY;unchanged->PJFBCB.NOOP;issues->PJFBCB.ERROR | PJFBCB.DESIGN | stop | Return changed batch for owning Data Loader preview, or skip write when every row is no-op; approval is not required to build preview |
| PJFBCB.FSM_READY | terminal | 100 | terminal | none | PJFBCB.HANDOFF | stop | Rules passed for changed rows; return to owning package/preview workflow, not imported/approved success |
| PJFBCB.NOOP | terminal | 101 | terminal | none | PJFBCB.HANDOFF | stop | Every permitted update/reconcile row matches baseline; no explicit duplicate create can reach this terminal; no write needed |
| PJFBCB.DEPENDENCY_REQUIRED | terminal | 102 | terminal | none | PJFBCB.TYPE | stop | Return unresolved missing custom type facts to the invoking workflow; no mutation, no successful validation, no automatic child invocation |
| PJFBCB.ERROR | step | 110 | error_handler | reported->PJFBCB.BLOCKED | none | stop | Classify and disclose prior-node issue without another external operation |
| PJFBCB.BLOCKED | terminal | 120 | terminal | none | PJFBCB.ERROR | stop | Return blocked/failed facts and the owning workflow next action |

## Recovery and bounded qualification evidence

| Situation | Required disposition |
|---|---|
| Project control/schema failure | Retain exact owner diagnostic, artifact reference, initialization completion gate and current Run Book status. Return to project services; do not remove annotations, relax schemas or mark a pending Run Book active. Prevalidation skip does not waive these gates. |
| Separately repaired framework prerequisite | Revalidate through its owner and resume from verified current state. Record changed source/context; do not replay an ambiguous submission or manufacture a preparation/import pass for a stage never reached. |
| Clear verification | Compare each requested blank field independently with fresh post-import export and UI evidence when UI parity is claimed. Check all other native fields and unrelated baseline rows. A local directive, empty UI export or accepted submission alone cannot establish native clearing. |
| Historical clearing evidence | Bounded prior qualification independently accepted empty-cell Description and EndDateActive clears using complete rows. It does not establish simultaneous clears, repeated clearing, dependency behavior, every target release or current-run parity. |
| Native identity evidence | Retained source maps BurdenCostBaseVOAltKey to entity CostBase plus CostBaseType; native export has neither stable CostBaseId nor original-type column. Do not invent a column, match a changed key by name, or implement delete-and-create as an update. Delete/name/type changes remain intentionally unsupported. |
| Acceptance report | Separate controlled preparation, checked package, accepted load, actual job/row results, saved values and UI outcomes. Retain partial success and warnings. Historical source/acceptance observations are not current target/template/clock evidence. |
