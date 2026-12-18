# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Request scope | Bind the request to the Manage Releases task and select export, create, update or saved-state verification |
| 2 | Identity and preservation | Compare the requested change with the completed, same-target task export |
| 3 | Import candidate | Evaluate the exact archive before the owning approval workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any request | Mandatory | | The operation is ambiguous or unsupported, or the target task does not match | Clarify the requested action or return the supported operations for PJT_MANAGE_RELEASES | No automatic redirection |
| A populated export is requested | Mandatory | | Current setup data was inferred from an ambiguous request, or the requested scope is narrower than the enterprise task export | Confirm an explicit request for the authorized enterprise task scope before handing off a populated export | No automatic scope expansion |
| An existing process or artifact is provided | Mandatory | | The receipt belongs to a different project, target or task, or conflicts with an explicitly requested mode | Resolve the exact original export before using the receipt, and keep the mismatched result out of this run | No rebinding |
| One release create is requested | Mandatory | compare_release_keys | The requested Name or Number is already in use | Use the baseline to check both keys. Reject the create even when the saved Name, Number and Description all match the request. Identify the affected key or keys and stop before packaging or submission | No automatic conversion to update |
| Batch create is requested | Mandatory | compare_release_keys | Proposed Names or Numbers collide within the request, or any row conflicts with a saved base or translated Name or saved Number | Check the whole list before requesting the baseline. Apply the same collision policy at preparation and submission recheck. Identify the conflicting or already-saved row and stop the whole batch. Verify the exact saved values after submission | No automatic skipping or conversion to update |
| Update is requested | Mandatory | compare_release_keys | A selector is missing, conflicting or ambiguous, another saved release conflicts by Name or proposed Number, or the request changes the FSM match key | Use find_saved_release to resolve one saved row. Carry forward untouched fields and use its exact Name in the outgoing row. If the saved Name conflicts with another release, ask the setup owner to resolve the collision. Report already_matches when the complete row is unchanged and the keys pass | No automatic conversion to create |
| Update changes Description | Mandatory | find_release_language_rows | Exported language rows use independent sources, the source row is missing, or stored text differs from the current base Description | For proven source-linked text, show the new Description and expected Fusion propagation in the preview. Hold when Fusion may overwrite independently maintained text | Base Description only |
| FSM submission | Mandatory | | The reserved write window is unavailable, the target or approved profile changed, the fresh export is unavailable, a create key is now occupied, an update row or its translations changed, or the approved archive differs | Recheck after approval and before upload while the reserved window holds. Invalidate the approval on a mismatch and use fresh evidence and approval before a new submission | Start a new preflight when needed |
| An assisted rename is requested | Mandatory | compare_rename_names | The proposed Name conflicts with another release or translation | Resolve the original saved row, verify the proposed Name and hand off the rename for operator action. A native FSM row has one ReleaseName field. Replacing it changes the FSM match value and provides no separate selector for the existing row | Require assisted rename and populated export verification |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| compare_release_keys | Preparing a create or update | Matching or conflicting keys from the baseline | ora_reference_lookups.md |
| find_saved_release | Resolving an update | One exact saved release and its current fields | ora_reference_lookups.md |
| find_release_language_rows | Preparing or verifying an update | Baseline and expected language values for the saved release | ora_reference_lookups.md |
| compare_rename_names | Planning an assisted rename | Base and translated Name collision result | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.RELEASES.SELECT_SCOPE | decision | 10 | design_enforcement | eligible->PJT.RELEASES.DEFAULT_MODE;change->PJT.RELEASES.VALIDATE_CHANGE;submission_recheck->PJT.RELEASES.CHECK_SUBMISSION;readback->PJT.RELEASES.CHECK_READBACK;held->RETURN_ISSUES | none | stop | Route the export, create or update, post-approval submission recheck, or requested verification for this exact task |
| PJT.RELEASES.PLAN_CHANGE | decision | 120 | design_enforcement | planned->PJT.RELEASES.CHECK_CANDIDATE;already_matches->PJT.RELEASES.ALREADY_MATCHES;needs_confirmation->PJT.RELEASES.CONFIRM_UPDATE_TARGET;blocked->RETURN_ISSUES | PJT.RELEASES.RESOLVE_BASELINE | stop | For an update use suggest_saved_release before preparation. Return needs_confirmation when an exact singleton is unavailable. Apply the exact identity and preservation rules after selection and for all creates |
