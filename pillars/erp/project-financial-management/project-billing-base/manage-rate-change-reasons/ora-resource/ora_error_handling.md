# Rate Change Reason Errors and Execution Gate

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RCR.GATE | step | 60 | execution_gate | prepared->RCR.PREPARED;issues->RCR.ERROR | RCR.DESIGN | stop | Require a current ready plan and all applicable selected-operation, native compatibility, input and design checks to pass. Prepared means validation handoff only, never approval or configuration success |
| RCR.NO_CHANGE | terminal | 81 | terminal | none | RCR.DESIGN | stop | Return ALREADY_CONFIGURED with complete checked state; no export, ZIP, preview or upload |
| RCR.VALIDATED | terminal | 82 | terminal | none | RCR.DESIGN | stop | Return VALIDATED_NO_IMPORT for validate intent after every check; no export, ZIP, preview or upload |
| RCR.PREPARED | terminal | 80 | terminal | none | RCR.GATE | stop | Return prepared task rules and exact remaining owning-workflow approval steps; no submission or business PASS |
| RCR.ERROR | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | Any input, reference, qualification, approval, transport, process or verification issue; consolidate independent causes and mark dependent checks Not assessed |
| RETURN_ISSUES | terminal | 100 | terminal | none | RCR.ERROR | stop | Return MISSING, UNSUPPORTED or FAILED as appropriate, with affected fields, implementation/business owner, safe next action and resume context |

## Error Situations

| Situation | What Should Happen |
|---|---|
| RCR_INPUT_MISSING / RCR_INPUT_AMBIGUOUS | Name missing or ambiguous business fields and affected requested codes; business owner supplies intent. Do not blame customer input for a technical gap |
| RCR_CODE_DECISION_REQUIRED | Recommend an underscore-separated code and ask for confirmation of the revised exact value; warn about possible API access/update problems without environment/test details. Hold preparation until a business decision is available. Record an exact retained-spaces acknowledgment only after the customer explicitly insists; never normalize or rename an existing key |
| RCR_SEQUENCE_CORRECTION_REQUIRED / invalid fractional sequence | Ask for a positive whole number such as 10 or 20 and wait. Zero remains valid; omitted existing negative state is preserved. Do not round, apply absolute value or choose a replacement; this is business input correction, not another load-approval request |
| RCR_REQUIRED_FIELD_CLEAR | Name every required field the request or proposed artifact would clear and hold the whole batch before preview/upload. Ask for a valid Meaning or Y/N replacement when applicable; exact LookupCode and fixed LookupType cannot be cleared or renamed. Omitted UPDATE fields preserve saved state. CREATE EnabledFlag defaults only when absent; explicit clear never triggers a default. No native submission or UI fallback is used to discover the error |
| RCR_CLEAR_INTENT_INVALID | Name the affected code and field; require unambiguous per-record clear_fields on UPDATE for supported optional fields. Reject missing intent, duplicate or unknown entries and replacement-plus-clear conflicts before packaging/preview/upload. Omission preserves saved state; never infer a clear from null, empty, whitespace or CSV quoting. Required-field and excluded-field errors retain their specific classifications. This is business input correction, not a new load-approval gate |
| RCR_SCOPE_UNSUPPORTED | Name the excluded operation/field and preserve state; no alternate route |
| RCR_REFERENCE_UNAVAILABLE / RCR_REFERENCE_AMBIGUOUS | Implementation owner diagnoses the exact resolver, target, coverage and failure; hold dependent checks. A failed read is not no-match |
| RCR_CREATE_CONFLICT / RCR_PROTECTED_OR_UNKNOWN | Stop on a conflicting create, predefined row or unknown provenance. Do not overwrite, change keys or delete/recreate |
| RCR_DATE_RANGE_INVALID | Report the resulting invalid start/end pair. Reversed nonnull intervals fail; equal dates pass. Apply the explicit optional-clear contract and compare the resulting saved-plus-requested pair |
| RCR_PRESERVATION_UNVERIFIED / RCR_QUALIFICATION_REQUIRED | Implementation owner completes the exact source, native/parser/naming/collision/partial-result or independent-reader qualification; current affected checks are Not assessed |
| Native acquisition or audit-only mismatch | Apply the owning Native schema-source acquisition and Audit reconciliation rules. Preserve unknown outer status and obtain bound original process evidence; never infer acquisition success from a ZIP or COMPLETED XML alone, resubmit an uncertain export, or compare normalized audit markers as business drift |
| Native setup rejection | Retain actual returned codes and affected row. Supplied review identifies FND_DUPLICATE_LOOKUP_CODE, FND_DUPLICATE_LKCODE_MEANING, FND_LOOKUP_VALUE_NO_UPDATE and FND_LOOKUP_VALUE_NO_DELETE; do not claim certified localized wording or interpret failure as complete rollback |
| Consumer reason error | PJF_RO_REASON_INVALID is a downstream rate-override error; bill-plan import has attribute-specific validation. Refer consumer issues to their owning task without changing rate/plan/invoice/revenue data here |
| Timeout, lost response or partial batch | Retain confirmed successes and errors separately, exact task, environment, stage, ProcessId/requestId, elapsed wait and last status. Reconcile every affected code before a corrected artifact. Never replay uncertain submission |
| Saved setup versus consumer availability | Verify complete exact saved and preserved fields independently; intended consumer availability is a separate assertion after required sign-out/sign-in. Template download, request acceptance or terminal job status alone is insufficient |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Business input missing or established field constraint violated | Correct named fields; retain unaffected valid inputs |
| catalog_or_metadata_mismatch | Wrong identity, incompatible native shape, missing source contract or unsupported selected operation | Implementation owner resolves exact mismatch; do not bypass |
| auth_expired_or_invalid | Managed cached token rejected | Delegate one permitted refresh to authentication; no configuration replay |
| authorization_or_privilege | Access denied after permitted refresh or missing privilege | Stop with the exact privilege blocker; no alternative environment or route |
| transport_or_environment | Target/source unavailable or read failed | Stop with safe diagnostic; do not infer absence |
| fusion_api_error | Fusion returns request error | Keep sanitized status/message and owner recovery path |
| process_timeout | Polling deadline expires | Stop; preserve identifiers and owner next-check route |
| process_failed | Terminal process or row error | Retain available ProcessLog/status and partial results |
| artifact_persistence | Required evidence or receipt cannot be safely retained | Stop further execution; reconcile confirmed outcome before retry |
| approval_blocker | Required exact runtime approval absent | Present exact immutable preview through the owning workflow; no authoring approval substitution |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task-rule result | Exact task code/name; current or terminal node and action; completed path; sanitized facts; independent blockers; affected fields; dependent Not assessed checks; owner, next action and resume context |
| Future completion | Separate prepared, previewed, accepted, terminal and independently verified business state. Return Created, Updated, ALREADY_CONFIGURED, VALIDATED_NO_IMPORT, Partial or Unknown only when corresponding evidence supports it |
| Private evidence | Use project workspace evidence references, redact credentials/tokens and sensitive values, and retain actual process identifiers privately through owning workflows |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unready task or missing source/reader | No preview, import, runtime readiness override, browser substitution or inferred successful state |
| Any execution | No direct framework Python function calls, helper imports, private wrappers or task-local loader/auth/REST adapter; use defined workflows or agent instructions |
| Unapproved test or write | Design approval is not test approval or mutation approval. Require separately approved exact test/execution scope through its owner |
| Failed or uncertain write | No automatic resubmission, batch rollback assumption, destructive cleanup or fallback route |
| Customer runtime | Never open or inspect a UI, require a screenshot or manual UI confirmation, or use browser fallback. Development-only UI qualification does not alter this rule |

## Native Result Interpretation

Read the actual dataset status cell and recorded errors. Failed is also a report column name and is not itself a process state. Not available yet and In progress remain nonterminal even when an error log has appeared. Terminal process counts are not a substitute for per-code child-row verification. Reconcile confirmed effects before the next import touching those codes; record any overlapping requests as a qualification limitation rather than attributing their effects to a single package without evidence.
