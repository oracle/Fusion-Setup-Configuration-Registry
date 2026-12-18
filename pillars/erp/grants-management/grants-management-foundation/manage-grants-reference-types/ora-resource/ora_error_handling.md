# Grants Reference Type Results and Issues

## Error Situations

| Situation | What Should Happen |
|---|---|
| GRT.CONTEXT_UNAVAILABLE | Identify the missing project, environment or task binding. Return the technical blocker to the invoking workflow and mark dependent checks Not assessed |
| GRT.MISSING_INPUT or GRT.INVALID_FIELD | Identify the business field, original row and supported form. Ask the requester only for the missing or ambiguous choice |
| GRT.DUPLICATE_INPUT | Report the repeated exact identity and original row references. Hold the affected package until corrected |
| GRT.IDENTITY_UNVERIFIED | Report the ambiguous or unresolved identity and the lookup coverage. Return an incomplete read to the implementation owner; ask for an identity choice only when the completed evidence supports one |
| GRT.RESTRICTION_CONFLICT | Report the explicit create-only match or update-only absence. The requester owns the restriction decision |
| GRT.DATE_ORDER | Report both resulting dates. To Date must be on or after From Date or explicitly cleared |
| GRT.UNSUPPORTED_CHANGE | Identify the field or operation outside the supported setup contract and stop affected preparation |
| GRT.BASELINE_UNVERIFIED or GRT.PACKAGE_MISMATCH | Report the actual owner, acquisition or native contract failure. Preserve the source and keep dependent row comparisons Not assessed |
| Description readback mismatch | Report the saved parent values and any changed language rows against the approved plan and baseline. Treat any variance as unverified business completion even if the FSM import succeeded |
| GRT.DESTINATION_UNVERIFIED | Report missing, conflicting or refused owner destination evidence. Stop acquisition or handoff and return the issue to the implementation owner |
| Confirmed terminal error or uncertain submission | Use the owning Data Loader diagnostics and saved-state reconciliation for the original request. Retain request identity, actual status and business findings. A new submission requires the owning approval workflow |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Business input issue | Input is absent, ambiguous, invalid or conflicts with an explicit business restriction | Return affected fields and rows to the requester |
| Technical blocker | Context, authorization, destination, acquisition, task route, package or verification is unavailable, incomplete or inconsistent | Return to the implementation owner and mark dependent checks Not assessed |
| Approved execution evidence | The owning workflow reports status, diagnostics and external identifiers for an exact approved load | Compare fresh setup readback before claiming business completion |
| Partial or unverified outcome | Saved-state evidence is incomplete or differs from the expected plan | Preserve observed changes and reconcile the original operation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRT.RESULT | decision | 60 | execution_gate | inspection->GRT.OBSERVED;no_change->GRT.MATCHED;configuration->GRT.READY;issues->GRT.ISSUES | GRT.VALUES | stop | Classify verified inspection, identical setup or changed setup. For a change, confirm owner destination evidence and the exact resulting parent and native member mapping. When a prepared archive is present, compare its setup rows with the validated plan before the owning approval workflow |
| GRT.OBSERVED | terminal | 70 | terminal | none | GRT.RESULT | stop | Return OBSERVED with verified setup observations |
| GRT.MATCHED | terminal | 80 | terminal | none | GRT.RESULT | stop | Return ALREADY_MATCHES with current saved values |
| GRT.READY | terminal | 90 | terminal | none | GRT.RESULT | stop | Return READY_FOR_DATA_LOADER with task validation, preservation expectations and the native setup plan |
| GRT.ISSUES | terminal | 100 | terminal | none | none | stop | Return ISSUES with the original affected fields and rows, cause, owner, next action and dependent Not assessed checks |
