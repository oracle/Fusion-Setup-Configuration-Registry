# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid wildcard order or blank wildcard input | Reject the row and show the affected input positions. |
| Input has no match and no approved default | Assess the consuming rule or accounting exception; stop before retry. |
| Value set, lookup, segment, or COA target is unresolved | Stop before design, import, or write; obtain exact authoritative identity. |
| REST Data Loader initiation fails | Record safe diagnostics and request identity; do not retry without approved idempotency and recovery plan. |
| Existing mapping set is concurrently changed | Refresh read-only evidence and invalidate approval before considering any mutation. |
| Mapping-set value effective date is rejected | Use YYYY-MM-DD for XlaAcctgMappingSetValue EffectiveStartDate or EffectiveEndDate, revalidate the changed archive, and obtain new artifact-bound approval before resubmission. |
| REST surrogate ID or orphan parent error is returned | Compare the archive's keys and parent references with the current registration. Verify any required persisted parent identity. Stop and report unresolved mismatches. |
| Business Object Validation says the ZIP lacks a registered top-level business object | Fetch the current registration and template through core.data-loader. Check the registered root discriminator, required parent sections, and supported actions before rebuilding. |
| A prerequisite upload fails or has uncertain status | Reconcile the request and preserve partial successes. Hold dependent uploads until required parent records and keys are verified. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required business input, identity, or policy is absent | Collect the missing fact. |
| BLOCKED | Lookup contract, source domain, or current import contract is unresolved | Resolve the authoritative contract. |
| AMBIGUOUS | Lookup returns multiple candidates or rows overlap | Supply precise key or redesign mappings. |
| FAILED | Validation or mutation fails | Preserve safe diagnostics and stop. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Pre-write validation | Source workbook, worksheet, row number, rule ID, and safe explanation for every finding. |
| Duplicate or update decision | Existing identity, application, context, and required explicit operation. |
| Mutation failure | Sanitized Data Loader operation, request identity, affected components, and recovery action. |
| Upload approval | Show the target, archive contents, and dependencies when uploads are split. Apply the core Data Loader approval workflow to each immutable archive. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Source resolution is incomplete | Do not generate a write-ready import artifact or hand-built REST payload. |
| A mutation has uncertain outcome or failed | Do not retry automatically. |
| System-managed IDs, audit fields, or unsupported child fields are present | Do not emit them in an artifact; temporary file-scoped surrogate linkage values are permitted only for the declared parent-child relationships. |
| Session-wide or future-task blanket approval is supplied | Do not treat it as approval for a later or changed artifact; each materially different archive still follows the core Data Loader artifact-bound approval rule. |
| A dependent upload requires a key from an earlier upload | Hold submission until the earlier upload is reconciled and the required key is verified. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MS.READINESS | decision | 60 | execution_gate | read_only->MS.DONE_READ;approved->MS.DONE_MUTATION;blocked->MS.HANDLE_ERROR | MS.DESIGN | stop | GET passes validation, or the current immutable archive has an exact verified approval envelope under the core Data Loader policy and remains within the authorized target and business effect |
| MS.HANDLE_ERROR | step | 70 | error_handler | handled->MS.RETURN_ISSUES | none | stop | Any validation, lookup, dependency, default, enforcement, approval, or execution failure |
| MS.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | A blocking issue was classified and disclosed |
| MS.DONE_READ | terminal | 90 | terminal | none | MS.READINESS | stop | All task rules passed for the read-only REST route |
| MS.DONE_MUTATION | terminal | 100 | terminal | none | MS.READINESS | stop | Return the approved immutable artifact and the verified accountingSetupMappingSets section, action and keys to core.data-loader. Report Data Load In Progress only after acceptance. For dependent value rows, use the saved MappingSetId, MappingSetFlavorId, MappingSetCode and StripeId of the intended flavor. |
