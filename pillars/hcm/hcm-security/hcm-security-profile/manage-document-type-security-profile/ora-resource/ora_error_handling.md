# Document Type Security Profile Error Handling

## Failures and disclosure

| Situation | Required behavior |
|---|---|
| Missing package/template/baseline | Return needs_acquisition and run shared FSM data/template export with its prerequisites and approval. The update PK GET does not replace native package layout |
| Missing/stale/ambiguous update identity or mismatched parent/source PK | Input/identity validation failure; acquire/correct the declared Core GET evidence and rerun offline preparation. Never guess IDs or report a generic missing-reassociation contract for a PK-backed update |
| Blank exported IDs with one exact logical match | Continue resolution. For a selection update, copy the existing selection/parent PKs from validated GET evidence into FSM cells; blank source cells do not prove parser loss or a failed Fusion update |
| Deletion requested | Explain that deletion is currently unsupported until the model-side enhancement request is implemented. Stop before package generation/submission; do not invent an enhancement-request number, action column, omission-based deletion or another adapter |
| Wrong write route, conflicting IDs or malformed package | Stop before submission; correct the source/identity problem without product REST CUD, native directives or direct import APIs |
| Routine GET without current complete data | Acquire shared FSM data, validate metadata/completion and resolve locally. A missing file is not profile-not-found; a template cannot prove absence |
| Auth/authz prerequisite missing | Use Core's declared checks; preserve backend-only/no-browser preference. A blocked cached GET is not authorization to launch login or a browser |
| Shared export timeout/failure or ProcessLog result | Retain task/process ID, status, elapsed wait and safe resume path. Never parse ProcessLog as ZIP or automatically create another export |
| Unsafe path or persistence failure | Stop before side effects; preserve safe diagnostics under the active project |
| Transport failure or uncertain upload/import | Preserve known identifiers and partial results; no automatic replay or compensating writes |
| Requested status finds failed/timed-out import | Use Core FSM diagnostics and available ProcessLog; report last status, elapsed wait, identifiers and next action |
| Missing verification evidence | Distinguish accepted/job-completed from verified state. For selection-update verification, use declared Core GET readback to confirm same selection/parent PKs, requested reference and unchanged siblings/settings; shared FSM export may supplement reconciliation |
| No preview approval | Remain pending in the same Core process; local readiness is not approval |
| Changed source/scope, expired or lost session | New Core validation and preview required; no saved approval replay |
| Accepted initiation | Return Core report immediately; no automatic polling or live-success claim |

Core owns one approval and submission workflow. Return captured-source rule
results before Core preview; do not add a task-level approval question.
Authoring/offline checks do not prove live FSM create/update success. Persist
redacted project runs, source references, failures and token usage; never
credentials, tokens or private keys. Data Loader source remains unchanged.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DTSP.GATE | decision | 3 | execution_gate | ready->DTSP.LOAD_READY;blocked->DTSP.ERROR | DTSP.FSM_CHECK | stop | Return validated captured FSM source to Core for preview while approval remains outstanding |
| DTSP.LOAD_READY | terminal | 4 | terminal | none | DTSP.GATE | stop | Task validation finished; Core preview, approval and submission remain outstanding |
| DTSP.ERROR | step | 5 | error_handler | stopped->DTSP.BLOCKED | none | stop | Input, FSM contract, scope or session failure; record a redacted blocker |
| DTSP.BLOCKED | terminal | 6 | terminal | none | none | stop | Stop without an external action or alternate execution route |
