# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| System Controls row or matching enabled LOC# structure is unavailable | Stop and report the Asset Location structure setup dependency. |
| Asset Location segment-value validation is attempted outside the required Fixed Assets value-set workflow | Stop before artifact preparation. Re-run `resolve_location_segment_values` through `manage-fixed-assets-flexfield-value-sets`; do not treat a direct generic value-set REST result as valid evidence. |
| BOSS Asset Location read fails or is incomplete | Use the declared fallback in ora_reference_lookups.md. Do not retry BOSS, infer absence, or continue with failed/incomplete fallback evidence. |
| Value-set evidence is stale, incomplete, or out of scope | Mark affected rows unverified and stop. Preserve the batch; do not infer missing values or create prerequisites. |
| KFF value is missing, disabled, ineffective, ambiguous, or parent-unmapped | Report exact set/value/parent keys and follow prerequisite handoff in ora_dependency_readiness.md. Resume only after fresh verification. |
| Required DFF input or current-batch evidence is missing | Report export reference, Prompt, SegmentCode, ColumnName and ValueSetCode. Stop before ZIP creation; follow resolve_location_dff_segments. |
| Invalid dates, KFF segments, DFF context, or duplicate location | Stop before persistence and report the failing field or combination. |
| A Create request matches an exact existing Asset Location | Stop before artifact preparation and request an explicit update-versus-new decision. A previous or later import approval does not authorize converting Create to Update. |
| Attempt to delete an existing Asset Location | Stop and direct the user to disable it. |
| Existing or proposed mapping parent is disabled | Stop the affected scope. Do not enable it silently, drop the child, or submit only part of a combined request. |
| Target parent is absent during combined creation | Use resolve_enabled_asset_location's new_in_same_package branch; absence alone is not a failure. |
| Combined keys or metadata do not match | Stop with artifact/catalog mismatch. Correct and revalidate the complete scope; do not invent IDs, omit a child, or substitute a direct API call. |
| HR code and set do not resolve | Reject the row with FA_INVALID_HRCOMBINATION. |
| Asset Location segments do not resolve during import | Log Unable to find Location with segment values and stop further mapping-row processing in that CSV loop. |

## Prerequisite Continuation

Follow the continuation rules in `ora_dependency_readiness.md`; prerequisite
approval never approves the later location artifact or import.

This task returns validated_for_import. Hand the immutable artifact/hash,
target, request ID after acceptance, and verification criteria to the Fixed
Assets parent. The parent uses core.data-loader for status and ProcessLog,
shows the Post-Execution Verification Preview, and controls progression.

For combined creation, verify both the exact location (segments, enabled state,
DFF and lifecycle fields) and every requested mapping key/enabled state from
fresh target evidence. Counts or parent success alone are insufficient.

If either result fails or is missing, retain verified successes and report the
partial result with diagnostics. Do not assume rollback or resubmit the whole
create ZIP. Reconcile target state, then validate and approve only the remaining
supported change. Existing-mapping maintenance remains unsupported.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Dates, KFF, DFF, or required mapping input is invalid. | Correct the input and restart validation. |
| Dependency or reference mismatch | System control, LOC# value-set member, parent location, HR/TCA source, or mapping identity cannot resolve. | Resolve the exact prerequisite through its approved task. |
| Process failed / partial success | A combined import fails, or either approved result is missing or different during parent verification. | Preserve verified successes, retrieve available ProcessLog evidence, report affected business keys, and reconcile before any newly approved retry. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| On validation failure | Failing business key or row, reason, and required correction; never expose credentials or tokens. |
| Existing-location Create collision | `{AssetLocation}` already exists in `{StructureInstanceCode}`. The requested operation is Create. Choose: (1) Update the existing location's Enabled Flag, Effective Start Date, and/or Effective End Date; or (2) provide a new Asset Location identity to create. No artifact or import is permitted until the requester explicitly selects one option. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Display-only Manage Asset Locations mapping popup | Do not claim it creates or updates FA_LOCATION_MAPPINGS. |
| Missing lookup execution contract | Do not infer a direct REST call, browser path, or payload. |

## Batch Recovery

Report each failing value/parent once with affected record numbers. Unverified
reads stop for evidence repair; they cannot authorize prerequisite creation.
Refresh evidence after prerequisite changes. Show internal DFF/export details
only when they block work or the user asks.

## Validation and Execution Boundary

Task Hook validation is read-only and requires no approval.
validated_for_import is not import success.

Request the template/spec only at MAL.PREPARE_ARCHIVE, after all earlier nodes
pass and the operation is create_new or update_existing. Check ordered results
and current DFF evidence for every new parent. Validate the complete immutable
artifact, including linked rows for combined creation. Parent preexistence is
not required for that mode. Shared parent preview gates and Data Loader own
subsequent approval and submission.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---:|---:|---|---|---|---|---|
| MAL.PREPARE_ARCHIVE | step | 60 | execution_gate | prepared->MAL.IMPORT_GATE;blocked->MAL.HANDLE_READINESS | MAL.ENFORCE_DESIGN | stop | Design passed; verify ordered evidence and the inspected template, then prepare the complete requested artifact. |
| MAL.IMPORT_GATE | decision | 70 | execution_gate | ready->MAL.VALIDATED;incomplete->MAL.HANDLE_READINESS | MAL.PREPARE_ARCHIVE | stop | Complete immutable artifact and read-only checks are ready for Data Loader approval. |
| MAL.HANDLE_INPUT | step | 80 | error_handler | handled->MAL.ISSUES | MAL.VALIDATE_INPUT | stop | Input is invalid. |
| MAL.HANDLE_DEPENDENCY | step | 90 | error_handler | handled->MAL.ISSUES | MAL.CHECK_DEPENDENCIES | stop | A dependency is blocked or ambiguous. |
| MAL.HANDLE_OPERATION_DECISION | step | 95 | error_handler | decision_requested->MAL.OPERATION_DECISION_REQUIRED | MAL.RESOLVE_OPERATION | stop | An existing exact location conflicts with the requested operation. |
| MAL.HANDLE_LOOKUP | step | 100 | error_handler | handled->MAL.ISSUES | MAL.RESOLVE_REFERENCES | stop | A required reference cannot resolve. |
| MAL.HANDLE_DESIGN | step | 110 | error_handler | handled->MAL.ISSUES | MAL.ENFORCE_DESIGN | stop | A design rule blocks the request. |
| MAL.HANDLE_READINESS | step | 120 | error_handler | handled->MAL.ISSUES | MAL.ENFORCE_DESIGN | stop | Validation evidence, DFF-definition evidence, template package, or immutable artifact required at this stage is incomplete. |
| MAL.VALIDATED | terminal | 130 | terminal | none | MAL.IMPORT_GATE | stop | Return validated_for_import for the current validation scope; no approval, submission or Fusion completion is implied. |
| MAL.ISSUES | terminal | 140 | terminal | none | none | stop | A request stopped for correction, dependency, lookup, design, approval, or process issue. |
| MAL.OPERATION_DECISION_REQUIRED | terminal | 145 | terminal | none | none | stop | No artifact or import is permitted until the requester explicitly selects Create-new or Update-existing. |
