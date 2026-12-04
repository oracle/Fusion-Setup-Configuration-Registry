# Project Priority readiness, errors and recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input | Report exact field/correction before dependent reads; no dropped row/field |
| Missing/denied reference | Report failed/incomplete state, never infer absence |
| Known access denial | Stop before dispatch; denied business action is failed, not a role probe or retry permission |
| Missing optional role probe | Use the declared authenticated execution contract, not an invented API; separately required deployment role evidence remains mandatory |
| Required native acquisition unresolved | Apply the selected-mode contract and owning reference acquisition table: stop and reconcile the bound process through supported reads; only its qualified explicit template-status exception can permit use of an unresolved required template. An unresolved baseline blocks both modes. Keep the actual owner outcome unresolved |
| Completed template, unresolved owner result | Use the acquisition evidence table in ora_reference_lookups.md. Explicit template mode is blocked without its qualified exception; an unused template is not a baseline-mode prerequisite. A source-mode change requires a new proposal and validation, never silent fallback. Do not report Run Book failure, import failure or process timeout solely because the result collection is empty |
| Write route unqualified | Retain the valid requested intent and prepared values; name the selected existing workflow and unmet mutation-routing qualification; stop dependent writes without claiming Fusion lacks the operation or requiring an unselected Task REST command |
| Native clear outside the qualified scope-specific contracts | Return native_clear_contract_missing with status blocked, catalog_or_metadata_mismatch, lookup_code or lookup_type scope, exact changed-clear fields, unresolved native_clear_representation, mutation_allowed false, zip null and submission_occurred false. The CLI writes this sanitized JSON to stderr and exits 2 with no prepared stdout. Preserve business input separately; do not label this a failed import or a proven Fusion restriction |
| Native package mismatch | Stop on missing populated parent, schema/ASM drift, conflicts or unsupported rows; never synthesize parent/audit data |
| DFF phase pending | Report base and DFF separately. A base-only ZIP retains held_pending_write_route_qualification while the dependent DFF write route is unqualified; no dependent base dispatch is permitted. After route qualification, the child still requires verified base state |
| Approval missing/stale | Do not submit; bind current exact request/target/profile, baseline and effects through the selected public owner |
| Accepted action | Record actual owner acceptance, then independently read saved state; acceptance is not verification |
| Uncertain/partial outcome | Stop dependent writes; preserve known results and reconcile through reads, no automatic replay or rollback assumption |
| Saved state differs | Report exact intended/normalized/observed values; no automatic corrective write |
| Persistence failure | Stop further writes, retain unknown outcome if acceptance may have occurred |
| Unsupported request | Return unsupported; no alternate writer or implicit change of intent |
| Parent scope or metadata invalid | Reject mixed parent/code or text/security intent, Module/key/configuration edits, incomplete state, wrong-resource describe or an unwritable changed field before any write; retain the intended parent values for correction |
| Parent security readback unavailable | Report requested access effect and verification incomplete; do not reset access, retry the change or reinterpret it as a failed FSM import |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Invalid shape/value | Correct and revalidate |
| catalog_or_metadata_mismatch | Wrong task/target/scope, selected write route not policy-qualified or completed acquisition with unresolved owner-result contract | Resolve the exact binding or route qualification; distinguish framework policy from unavailable Fusion functionality, invalid business input and failed import |
| auth_expired_or_invalid | Authentication rejected | Follow owning bounded read recovery; never replay mutation |
| authorization_or_privilege | Known denied privilege | Stop and report the actual denial; no inferred absence |
| transport_or_environment | Target unavailable | Restore selected target |
| fusion_api_error | Owner request rejected with HTTP error | Preserve sanitized response diagnostic and reconcile |
| process_timeout | Process remains incomplete when its bounded wait ends | Retain known process/status and supported next-check path |
| process_failed | Owner reports terminal failure or completed-errors | Preserve actual failure and retrieve available ProcessLog through the owner |
| artifact_persistence | Required evidence unavailable | Repair persistence before more writes |
| approval_blocker | Exact approval absent/stale | Present current immutable proposal |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Proposal | Business input, exact target/identity, changes, defaults, explicit clear normalization and omitted preservation; for native work include selected schema-source kind, original process/hash binding and successful acquisition evidence separately from local artifact validation |
| DFF proposal | Resolved segment/context, deployed validation, before/after values and separate base/DFF outcome |
| Parent proposal | Fixed lookup identity, text or security operation, actual changed parent fields, preserved code count, complete baseline binding, explicit clear or access-choice mapping and any unqualified write-route hold |
| Result | Prepared, accepted, verified, partial, failed, unknown and unattempted remain distinct |
| Already configured | Report matching eligible customer state as already configured with no write required, no ZIP and no submission. Preserve omitted optional values; do not describe the result as a new creation or an update. |
| Write availability | Distinguish valid business input, exposed Fusion operation and existing public workflow from policy-qualified execution; retain pending effects and the exact unmet prerequisite |
| Failure location | State the last completed phase and first blocked phase, whether a business write was dispatched, and which identifier type exists. An active Run Book or an export ProcessId is not an import execution |
| Diagnostics | Sanitized facts/fingerprints/evidence refs only; raw bodies, opaque links, ETags, credentials and tokens stay private |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Proposal-ready terminal | Never claim approval, submission, live saved-state success or production readiness |
| Unsupported field/channel | No silent omission, route fallback or undocumented writer |
| Framework delegation | No imports/calls of framework Python functions, private adapters or replayable approval files |
| Uncertain action | No retry, automatic cleanup, repeated import or assumed rollback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.GATE | decision | 70 | execution_gate | create_ready->PJFPR.CREATE_READY;fsm_ready->PJFPR.FSM_READY;update_ready->PJFPR.UPDATE_READY;dff_ready->PJFPR.DFF_READY;parent_ready->PJFPR.PARENT_READY;security_ready->PJFPR.SECURITY_READY;no_op->PJFPR.NO_OP;issues->PJFPR.ISSUES | PJFPR.DESIGN | stop | Matching complete state is no_op; selected write route not policy-qualified, acquisition blocked under the owning reference contract or conflicting evidence is issues; consume any qualified bounded template-status exception without rewriting the owner result; otherwise any validated native create/code-update/parent operation is fsm_ready; validated REST create is create_ready, REST code update is update_ready, DFF update is dff_ready, REST parent text is parent_ready and REST parent access is security_ready; all are proposals only |
| PJFPR.CREATE_READY | terminal | 80 | terminal | none | PJFPR.GATE | stop | Base create proposal only after the selected public workflow's actual prerequisites and write-route qualification pass; unqualified routes return ISSUES |
| PJFPR.UPDATE_READY | terminal | 81 | terminal | none | PJFPR.GATE | stop | Non-key sparse standard update proposal only after the selected public workflow's actual prerequisites and write-route qualification pass; local normalization alone returns no execution readiness |
| PJFPR.NO_OP | terminal | 82 | terminal | none | PJFPR.GATE | stop | Matching complete requested state; no write |
| PJFPR.FSM_READY | terminal | 83 | terminal | none | PJFPR.GATE | stop | Native create, non-key code update or separate parent text/access package ready for persistent Data Loader validation and approval; unchanged records excluded, customer-code and parent Description clears require their separate field-specific native contracts, unqualified clears held; pending DFF still requires its existing qualification and later base verification |
| PJFPR.DFF_READY | terminal | 84 | terminal | none | PJFPR.GATE | stop | Existing DFF update proposal only after metadata, complete child state, selected public workflow prerequisites and write-route qualification pass; no mutation yet |
| PJFPR.PARENT_READY | terminal | 85 | terminal | none | PJFPR.GATE | stop | Parent text proposal only after parent metadata, complete preservation state, selected public workflow prerequisites and write-route qualification pass; no execution or approval inferred |
| PJFPR.SECURITY_READY | terminal | 86 | terminal | none | PJFPR.GATE | stop | Separate parent access proposal only after explicit business choice, actual parent metadata, complete baseline and policy-qualified public workflow; no security change or approval inferred |
| PJFPR.ISSUES | terminal | 90 | terminal | none | none | stop | Missing prerequisite, input/design conflict or incomplete evidence; no write |
| PJFPR.FAILED | terminal | 91 | terminal | none | none | stop | Failed/incomplete named reference; no inferred absence |
| PJFPR.UNSUPPORTED | terminal | 92 | terminal | none | none | stop | Excluded operation/field/channel; no alternate executor |
