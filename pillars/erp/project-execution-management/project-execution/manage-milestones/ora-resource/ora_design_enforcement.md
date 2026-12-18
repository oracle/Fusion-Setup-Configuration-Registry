# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Classify the request | Select native code workflow, deployed DFF or lookup type planning, saved-state comparison, or template export for the scoped lookup. |
| 2 | Resolve the code | Compare exact keys from the complete snapshot. Return already matches when the requested values agree. |
| 3 | Check the package | Keep the original metadata, one parent row and only the approved planned code rows. |
| 4 | Check the evidence | Bind the final archive through Task Hook, recheck the saved baseline before submitting a live native code write, and compare saved state after the operation. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Create | Mandatory | | A saved row owns the exact key and its intended fields differ | Return MILESTONE_CODE_CONFLICT and require an explicit same-code update if appropriate. | No |
| Bulk create | Mandatory | | Any requested row conflicts, repeats an identity, or has unresolved DFF intent | Hold the whole batch before packaging. Compare both requested native and DFF values for saved codes. Require a separate explicit update when saved DFF values differ. Keep matching codes in the recheck scope and exclude them from the native archive. | No |
| Update | Mandatory | | The exact saved code could not be resolved or the request includes a field outside the native task contract | Return MILESTONE_CODE_NOT_FOUND or MILESTONE_UNSUPPORTED_INPUT. Use the exact saved key and the intended native fields. | No |
| Local preparation | Mandatory | | Template, task scope, target or native field mapping differs | Return MILESTONE_TEMPLATE_INVALID and acquire a matching completed native template. | No |
| Task Hook artifact check | Mandatory | | The final archive or its SHA-256 differs from the candidate reconstructed for the same request, template and baseline | Return MILESTONE_CANDIDATE_INVALID and stop before approval. | No |
| Submission recheck for a native code write | Mandatory | | The reservation or fresh snapshot is unavailable, the parent fields carried in the archive changed, a planned create key is now present, an omitted already-matching bulk row is missing or differs from its intended values, a saved update row differs from its approved baseline, or the archive fails its check | Hold the whole handoff. Require planned keys to remain absent even if their newly saved values match. Compare the saved update row including fields requested for change. Resume with valid evidence or restart preflight and approval after drift. | No |
| Preserving the current row | Mandatory | | An edit changes the exact code or any field the request omitted | Rebuild from the complete target snapshot. | No |
| Lookup type update or requested preview | Mandatory | resolve_milestone_extension | The caller attempts to write lookup type changes or continue a preview as a live request | End at the preview or no-op. An explicit staged DFF request can enter the task's approved write workflow. | No |
| Staged DFF execution | Mandatory | resolve_milestone_extension | The caller has not accepted separate commits, the request requires atomic completion, or any planned row or DFF intent is unresolved | Hold the whole request before either handoff. For an accepted staged request, use the native workflow for any planned code writes, then continue with verified saved code identities and exact deferred DFF items. Preserve the user's Enabled intent and disclose the intermediate values and availability before the first write. | No |
| Replace or clear a saved DFF context | Mandatory | resolve_milestone_extension | A populated context-specific value would be hidden, or shared fields cannot be verified in both schemas | Hold the context change. Preserve shared values unless the request includes an explicit edit. | No |
| Readback | Mandatory | | A requested value, a preserved value, the parent or a sibling differs | Return RECONCILE with field names and retain the process evidence. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
| --- | --- | --- | --- |
| resolve_milestone_extension | Lookup type preview or code request with DFF intent | Exact lookup and deployed writable field metadata, plus the current DFF record where applicable | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.SELECT_OPERATION | decision | 10 | design_enforcement | local->PJT.MILESTONE.VALIDATE_REQUEST;extension->PJT.MILESTONE.RESOLVE_EXTENSION;export->PJT.MILESTONE.CHECK_EXPORT;task_hook->PJT.MILESTONE.CHECK_EXECUTION_CONTEXT;submission_recheck->PJT.MILESTONE.CHECK_SUBMISSION;dff_continuation->PJT.MILESTONE.CHECK_DFF_CONTINUATION;unsupported->RETURN_ISSUES | none | stop | Select the initial extension planning branch, native branch, native submission recheck or deferred DFF continuation for the exact caller task step. |
| PJT.MILESTONE.PLAN_EXTENSION | decision | 26 | design_enforcement | preview->PJT.MILESTONE.EXTENSION_PREVIEWED;staged->PJT.MILESTONE.EXTENSION_STAGE_PREPARED;blocked->RETURN_ISSUES | PJT.MILESTONE.RESOLVE_EXTENSION | stop | Apply the task-local planner to the complete read-only evidence. For a bulk request evaluate all original ordered rows. Return the preview or no-op by default. Return a staged plan only for an explicitly accepted DFF execution request that meets the design rules. |
| PJT.MILESTONE.PLAN_ROW | decision | 60 | design_enforcement | preview->PJT.MILESTONE.PREVIEWED;prepare->PJT.MILESTONE.CHECK_TEMPLATE;verify->PJT.MILESTONE.COMPARE_SAVED_STATE;already_matches->PJT.MILESTONE.ALREADY_MATCHES;blocked->RETURN_ISSUES | PJT.MILESTONE.RESOLVE_CODES | stop | Resolve each exact code against the verified baseline and retain request order for planned bulk rows. |
| PJT.MILESTONE.CHECK_ARCHIVE | decision | 62 | design_enforcement | checked->PJT.MILESTONE.ARCHIVE_CHECKED;blocked->RETURN_ISSUES | PJT.MILESTONE.CHECK_EXECUTION_CONTEXT | stop | Run the task helper check on the Data Loader immutable archive against the exact request, complete baseline and verified template. Return its actual digest and rule result. |
| PJT.MILESTONE.CHECK_SUBMISSION | decision | 63 | design_enforcement | rechecked->PJT.MILESTONE.SUBMISSION_RECHECKED;blocked->RETURN_ISSUES | PJT.MILESTONE.SELECT_OPERATION | stop | The milestone caller runs this gate for every live native code write before entering Data Loader approved submission, including for same-prompt approval. Require the confirmed write window and a distinct complete snapshot acquired under the approved profile after approval. Run recheck-submission with the approved baseline, fresh snapshot, exact request, template, approved archive and digest. Hold the whole handoff on drift. |
