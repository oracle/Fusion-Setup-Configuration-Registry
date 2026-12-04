# Manage Collections Strategies outcome handling

## Reference preflight outcomes

| Code | Meaning | Required action |
|---|---|---|
| REFERENCE_MISSING | Zero exact matches in the declared complete authorized source scope | Hold parent; return exact owner handoff or correction, never implicit creation |
| REFERENCE_AMBIGUOUS | More than one exact source match | Clarify identity/evidence; never select the first match |
| REFERENCE_WRONG_SET | Transaction name exists only outside the selected SetCode | Correct exact transaction/set context; do not substitute a set |
| REFERENCE_INELIGIBLE | Selected transaction fails the active-invoice LOV predicate | Correct the reference; do not change master eligibility as a side effect |
| REFERENCE_SCOPE_REQUIRED | Required task Name or transaction name/set is incomplete | Ask only for the missing exact identity |
| REFERENCE_STALE | Baseline binding or source hash differs | Refresh through owning workflow, review and regenerate; no hash-only repair |
| REFERENCE_WRONG_ENVIRONMENT / REFERENCE_WRONG_TASK | Source/binding targets another environment, release or task | Stop and obtain matching authorized source |
| REFERENCE_DENIED | The source-read receipt records denied access | Stop; request authorized access/evidence, not a replacement record |
| REFERENCE_UNAVAILABLE | Missing, incomplete, malformed, failed or unverifiable source | Stop verification; do not classify the reference as absent |
| FEATURE_EVIDENCE_REQUIRED | Conditional category lacks same-target feature proof | Resolve its supported evidence route or choose another approved design |

These are local authored preflight outcomes, not guaranteed native Fusion error
messages. Synthetic injected denial/ambiguity is not proof of live permission
enforcement or actual duplicate records. Keep execution layers and applicability
explicit in test reports.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing material input or unverified prerequisite | Return a bounded clarification or selected-workflow prerequisite request. Never manufacture a code, task, scope or ID. Distinguish confirmed missing task from unknown, incomplete, stale or unauthorized evidence. |
| Confirmed missing reusable task | Return the exact missing Name and owner ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS to project orchestration using the SKILL.md handoff contract; do not create a Strategies candidate or task definition implicitly. |
| Missing or incompatible owning skill | Report prerequisite handoff blocked and its owning skill ID. Do not borrow another branch or replace the route with direct REST, UI or database writes. |
| Declined, failed, partial or unknown prerequisite creation | Keep the affected Strategies request blocked. Preserve actual process/recovery identity under the active core's retention policy. Never retry, infer completion or resume from initiation alone. |
| Resume with stale or cross-task approval | Revalidate the original parent request with fresh affected evidence and use its own design/execution gates. Prerequisite approval cannot authorize a Strategies write, and Strategies approval cannot authorize a prerequisite write. |
| Native reference miss or XML/application error | The hook may retain an unresolved FK or write -99; exceptions enter MigratorStatus. Use actual Data Loader diagnostics and row visibility; never promise a particular native rejection. |
| Failed/partial/unknown result | Stop. Establish actual persisted state through the selected read/export/status workflow before any fresh candidate or approval. |
| Accepted initiation | Report initiation only. Later authorized status/read-back must establish terminal outcome, counts, warnings and persisted values. |
| Completed setup import | Reconcile every requested value, parent/reference, omitted field and unrelated row from fresh exact-task export; verify progression/escalation separately. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before execution preview | Complete normalized design; exact environment/task and proposed changes; required validation and cleanup limits; active core binding and approval information. |
| Before success claim | Terminal outcome with no unresolved failed rows/warnings and fresh read-back reconciliation. A source/catalog flag or upload is not success. |

## Source and execution boundary

Source contracts: exact-task FSM metadata/template, task import AM/VO/EO, declared view links, migration helper and ADF XML/entity lifecycle. Source-level support is distinct from a successful live import. Run Book and the selected Data Loader own processing, approval and writes. These rules do not create a separate execution route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STRATEGY_EXECUTION_BOUNDARY | step | 60 | execution_gate | pass->STRATEGY_RULES_READY;missing->STRATEGY_RETURN_ISSUES;failed->STRATEGY_RETURN_ISSUES | STRATEGY_CHECK_DESIGN | stop | When this task is selected |

## Issue Terminal

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STRATEGY_RETURN_ISSUES | terminal | 70 | terminal | none | none | stop | When a prior rule returns missing or failed |
| STRATEGY_RULES_READY | terminal | 80 | terminal | none | STRATEGY_EXECUTION_BOUNDARY | stop | All task-rule checks passed; no import success or execution approval inferred |
