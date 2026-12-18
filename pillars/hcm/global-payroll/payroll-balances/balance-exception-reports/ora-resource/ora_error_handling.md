# Error Handling

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return BEXR.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required input is blank, invalid, ambiguous, duplicated, or incompatible | Return a field-specific result and stop before preview, import preparation, or live execution. |
| Report display/base name exceeds 80 characters | Return input validation failure at BEXR.VALIDATE-REQUEST and follow RETURN-ISSUES. Report the actual length and maximum, request a corrected name, and stop before identity export, creation reference checks, package preparation, approval or submission. Never truncate or treat an exception-selection correction as fixing the name. |
| REST, export or reference resolution fails during creation | Stop dependent work and classify the actual failing stage. Do not open the application UI, automate its scope selector, or switch to UI creation. |
| A UI scope selector omits the requested LDG | Do not treat this as authoritative LDG absence, API privilege evidence, or permission to substitute another LDG. Use only declared exact-identity lookup evidence. |
| Network, TLS or endpoint transport fails | Classify as transport/environment; retain stage and safe diagnostics. Preserve certificate verification. Do not infer token expiry or automatically start login. |
| A lookup or export returns an HTTP/schema error | Classify according to evidence as Fusion API, catalog/schema, or auth/authz failure. A failed lookup is not absence; an export failure does not establish an LDG problem. |
| Upload/initiation is accepted | Report submission accepted using Data Loader's output, without claiming creation or polling automatically. |
| ESS wrapper succeeds but FSM import fails | Report the task-import failure and its ProcessLog diagnostics. Wrapper completion is not report creation; do not resubmit automatically. |
| User requests creation verification | Require successful task import and fresh exact-name/base-name report readback in the requested LDG before confirming creation; disclose incomplete verification truthfully. |
| Task-specific FSM template/export evidence is missing | Classify as catalog mismatch or artifact-persistence blocker;do not infer filenames, headers, keys, actions, or child-row syntax. |
| Target-pod lookup, capability, privilege, or environment evidence is absent or conflicting | Classify as auth/authz, catalog mismatch, or transport/environment;stop and capture only redacted diagnostics. |
| An FSM import process fails or times out | Retrieve and persist redacted status and ProcessLog when available;do not retry the import without idempotency or explicit approval. |
| FSM ProcessLog reports a null child logical row | Treat as a child-relationship validation failure; compare the child view instance and grouping key to a current task export before preparing a replacement package. |
| FSM ProcessLog reports `HRC_FK_ATTR_UNABLE_TO_RESOLVE2` for `ConsolidationSetId` or `PayrollId` | Treat as an FSM null-encoding failure when no corresponding restriction was requested; replace empty identifier fields with `#null` and prepare a newly approved package. |
| FSM ProcessLog reports `HRC_FK_ATTR_UNABLE_TO_RESOLVE2` for `BalExceptionId` | Treat as an exception-identity binding failure. Re-run the seeded-reference evaluator using the user-supplied name, report LDG, and legislation context; preserve `BaseBalExceptionName` and apply its child binding. Do not substitute an existing-report export or ask the user to supply an ID. Obtain fresh approval for any replacement package. |
| Another internal UI mutation is proposed as a substitute for FSM creation | Refuse the operation; route creation and maintenance through the approved Data Loader workflow. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Supplied report name, LDG, references, or included exceptions fail validation | Correct the field-specific issue and rerun validation. |
| catalog mismatch | Task-specific FSM schema or capability does not match the requested operation | Obtain current task template/export evidence and reconcile the mismatch. |
| auth/authz | Read, export, import, or status access lacks the required role or privilege | Obtain the appropriate access and repeat only the approved read-only check. |
| transport/environment | Pod identity, connectivity, or environment evidence is unavailable | Confirm the target environment and capture redacted diagnostic evidence. |
| process failed | An FSM process returns a failure | Preserve redacted ProcessLog/status and correct the underlying data or artifact before a newly approved submission. |
| process timeout | An FSM process does not complete in the permitted interval | Record task code, ProcessId, last status, elapsed wait, and next-check path;do not resubmit automatically. |
| approval blocker | The live import lacks approval bound to the exact target and immutable ZIP | Obtain explicit approval immediately before submission. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before live FSM import | Exact target environment, task code, operation, immutable ZIP/hash, preview/validation result, and approval requirement. |
| On failed or timed-out process | Environment, task code, ProcessId/requestId when available, last status, elapsed time, redacted ProcessLog reference, and safe next action. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Current template schema is unavailable | Do not hand-build an import ZIP or reuse PAY_MANAGE_BALANCE_EXCEPTIONS artifacts. |
| Approval is missing or stale | Do not submit, retry, or replay an FSM import. |
| Reference match is unresolved | Do not choose a match automatically or put a display name in an ID/code field. |
| Creation cannot proceed on its declared API/FSM route | Do not navigate the application or use browser automation as a fallback. OAuth sign-in alone is not application UI creation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEXR.RELEASE_BLOCKED | terminal | 26 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
| BEXR.EXECUTION-GATE | decision | 14 | execution_gate | ready->RETURN-SUCCESS;blocked->RETURN-ISSUES | BEXR.ENFORCE-FSM-DESIGN | stop | A live FSM import is requested after all preceding checks |
| RETURN-SUCCESS | terminal | 15 | terminal | none | BEXR.EXECUTION-GATE | stop | All applicable gates passed |
| RETURN-ISSUES | terminal | 30 | terminal | none | none | stop | Any blocking validation, lookup, design, execution, or approval result occurs |
