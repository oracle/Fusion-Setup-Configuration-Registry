# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/invalid business input | Name the index and period, explain the failed rule and request corrections together; preserve valid answers |
| Required text missing | Source diagnostic FA_API_SHARED_INVALID_NOTNULL; identify the actual affected business field |
| Name collision | Source diagnostic FA_SHARED_EXISTS; reconcile exact name/current state, never rename or overwrite automatically |
| Calendar period absent | Source UI diagnostic FA_CAL_PERIOD_NOT_SETUP; verify calendar/year coverage, do not generate prerequisite periods |
| Used period value change | Stop before package preparation; the importer may retain the old value without satisfying the requested change |
| Used header deletion | Source diagnostic FA_SHARED_CANT_DEL_USED; deletion is outside this task's supported FSM contract regardless |
| Wrong task/target/schema | Classify catalog mismatch or input validation and stop |
| Reference failure | Distinguish auth/authz, transport/environment and Fusion API failure from proven absence; use owner recovery only |
| Unresolved mapping | Identify the exact field/ownership contract; do not ask the user for invented IDs or storage positions |
| Artifact persistence failure | Stop handoff and retain source artifacts; report the safe project path |
| Missing/stale approval | Classify approval blocker and resume the parent/Data Loader gate without duplicate approval flows |
| Failed/partial import | Classify process failed; retain available status, ProcessLog, successful scope and errors separately |
| Timeout or uncertain submission | Report target, task, process ID, last status, elapsed wait and next-check path; never replay an uncertain write |
| Terminal success but read-back mismatch | Report verification failure with exact changed/preserved fields; do not mark completed or retry import automatically |

## Recovery and Disclosure

Persist sanitized diagnostics under the project with stage, failure class,
message, next action, environment, artifact references and external IDs.
Never expose credentials or token contents. Refresh an expired token at most
once when selected by the core auth workflow. Do not bypass a failed route
with SQL, browser edits or a direct undeclared API. Accepted is pending; the
parent owns status and fresh export verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PINDEX.PARENT_GATE | step | 60 | execution_gate | handoff->PINDEX.READY_FOR_PARENT | PINDEX.ENFORCE_DESIGN | stop | Return validated facts to existing parent gates; never assemble or submit here. |
| PINDEX.HANDLE_INPUT | step | 70 | error_handler | reported->PINDEX.INPUT_PENDING | PINDEX.VALIDATE_INPUT | stop | Explain missing/invalid input and retain valid answers. |
| PINDEX.HANDLE_REFERENCES | step | 71 | error_handler | reported->PINDEX.REFERENCES_BLOCKED | PINDEX.RESOLVE_REFERENCES | stop | Explain the precise reference or required-DFF-input blocker. |
| PINDEX.HANDLE_DEFAULTS | step | 72 | error_handler | reported->PINDEX.DEFAULTS_BLOCKED | PINDEX.APPLY_DEFAULTS | stop | Explain unresolved internal mapping without guessing. |
| PINDEX.HANDLE_DEPENDENCIES | step | 73 | error_handler | reported->PINDEX.DEPENDENCIES_BLOCKED | PINDEX.CHECK_DEPENDENCIES | stop | Return the failed applicable dependency and next action. |
| PINDEX.HANDLE_DESIGN | step | 74 | error_handler | reported->PINDEX.DESIGN_BLOCKED | PINDEX.ENFORCE_DESIGN | stop | Explain exact unsupported or conflicting change. |
| PINDEX.NO_CHANGE | terminal | 80 | terminal | none | PINDEX.CHECK_DEPENDENCIES | stop | Return verified no change only after complete exact comparison; no import. |
| PINDEX.READY_FOR_PARENT | terminal | 81 | terminal | none | PINDEX.PARENT_GATE | stop | Facts ready for parent review, not setup completion. |
| PINDEX.INPUT_PENDING | terminal | 82 | terminal | none | PINDEX.HANDLE_INPUT | stop | Return missing/invalid input and safe resume context. |
| PINDEX.REFERENCES_BLOCKED | terminal | 83 | terminal | none | PINDEX.HANDLE_REFERENCES | stop | Return unresolved reference/mapping and next action. |
| PINDEX.DEFAULTS_BLOCKED | terminal | 84 | terminal | none | PINDEX.HANDLE_DEFAULTS | stop | Return unresolved mapping requirement. |
| PINDEX.DEPENDENCIES_BLOCKED | terminal | 85 | terminal | none | PINDEX.HANDLE_DEPENDENCIES | stop | Return unresolved prerequisite. |
| PINDEX.DESIGN_BLOCKED | terminal | 86 | terminal | none | PINDEX.HANDLE_DESIGN | stop | Return failed design check and safe correction path. |
