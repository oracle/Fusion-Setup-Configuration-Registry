# Manage Bonus Rules: Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or invalid business input | Report the field, entered value and failed Input Validation rule. Ask for the affected values together. |
| Wrong task or unsupported package | Classify catalog mismatch or input validation; stop preparation. |
| Reference lookup failure | Distinguish auth/authz, transport/environment and Fusion API failures from actual missing or multiple matches. Follow the owning client's recovery rules. |
| Incomplete skill contract | Report the missing contract needed by the selected operation or fields and its next evidence requirement. Do not block for an omitted optional field or an unselected variant. |
| Artifact cannot be saved | Classify artifact persistence; preserve the original package and stop handoff. |
| Approval missing or stale at submission | Classify approval blocker; use the parent's and Data Loader's existing approval flow. Task validation does not request submission approval. |
| Import fails or partially succeeds | Classify process failed; retain available status, errors and logs. Report successful and failed scope separately. |
| Import times out or outcome is uncertain | Classify process timeout where applicable; report the target, task, process ID, last status, elapsed wait and next-check path. Do not resubmit automatically. |

## Customer Response

State what failed, which rule or rate is affected, and the next action in plain
language. Preserve valid answers so the customer does not repeat them. Keep
credentials and technical payloads out of the response.

The parent owns import status and fresh read-back verification. An accepted
request is pending verification, not completed setup. Persist sanitized
diagnostics and artifact references in the project. Never bypass a failed
workflow with SQL, a browser or an undeclared API.

## Parent Handoff

The execution gate consumes the Final Import Readiness result from Dependency
Readiness. Missing, stale or mismatched evidence follows Error Situations.
Data Loader owns submission approval after task validation; no submission or
completion is inferred from this handoff.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BONUS.IMPORT_GATE | decision | 60 | execution_gate | validated->BONUS.HANDOFF;blocked->BONUS.HANDLE_ISSUES | BONUS.CHECK_FINAL_READINESS | stop | Consume the passed Final Import Readiness result from Dependency Readiness for the unchanged target, scope and immutable artifact. Missing or stale evidence follows Error Situations. Return validated_for_import without requesting submission approval or inferring an upload receipt; Data Loader owns submission and this graph performs no mutation. |
| BONUS.HANDOFF | terminal | 70 | terminal | none | BONUS.IMPORT_GATE | stop | Return validated_for_import to the parent only after all applicable checks pass; no accepted initiation or completion is inferred. |
| BONUS.HANDLE_ISSUES | step | 80 | error_handler | disclosed->BONUS.ISSUES | none | stop | Disclose failure class, affected request, retained evidence and one safe next action. |
| BONUS.ISSUES | terminal | 90 | terminal | none | BONUS.HANDLE_ISSUES | stop | Return the unresolved/failed scope without mutation or automatic retry. |
| BONUS.DONE_MATCH | terminal | 71 | terminal | none | BONUS.CLASSIFY_CHANGE | stop | Return verified existing match for the complete requested scope without package or import. |
| BONUS.INPUT_PENDING | terminal | 72 | terminal | none | BONUS.REQUEST_INPUT | stop | Return the proposal and missing business inputs; retain context for the next answer. |
