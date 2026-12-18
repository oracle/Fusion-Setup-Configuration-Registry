# Schedule and Shift Options Error Handling

## Source Basis

- User-provided failure-flow authoring request, 16 October 2026: retrieve failed Data Loader logs and display the actual errors for every Scheduling and WFM Common task; retain correct affected-record identity and existing approval/retry boundaries.

- AC5 successful-load readback and comparison with the exact approved changes, user-provided authoring request.
- WFM-82709 AC1 proposal requirements, user-provided authoring request: identify missing, conflicting, unsupported, or ambiguous values before marking the complete proposal ready.

## Error Situations

| Situation | What Should Happen |
|---|---|
| User insists on a prohibited update or deletion, or the provider accepts an override for a product restriction | Apply Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, in ora_design_enforcement.md. Explicit approval or a user-precedence claim leaves the prohibited operation blocked and does not authorize policy maintenance. Report an input-validation blocker with the affected field or operation and source rule. Do not ask for a waiver, submit, retry, or claim success. Cancel a conflicting pending load and require a corrected supported request before a fresh provider preview. |
| An authorized status check or existing task monitor reports a failed or partially failed Data Loader load, nonzero failures, or returned error diagnostics | Continue the failure flow through SSO.FETCH_LOAD_DIAGNOSTICS using retrieve_failed_schedule_options_load_diagnostics before final disclosure. Retrieve applicable diagnostics and logs through the existing core Data Loader status provider without a separate user request for logs. This adds no automatic polling or execution route. |
| Detailed diagnostics have been retrieved for the failing submission | Read every available returned log. Include an Error Details table in the final response with the business object, verified affected record when available, failed stage when known, and every distinct actionable cause; group repeated causes with occurrence counts and link all available logs. Keep the status, known total/loaded/failed counts and provider warnings. A generic Process failed message alone is insufficient. |
| A data-set error contains a generic wrapper or unresolved placeholder | Preserve the original provider data-set error separately. In the additional Error Details, prefer resolved MessageText from failed-line or object diagnostics; use resolved Message when MessageText is blank, -1, or contains an unresolved placeholder such as {MESSAGE}. Explain the concrete cause in the log rather than substituting the wrapper. Omit raw source rows, keys, stack traces and sensitive values from chat. |
| Diagnostic reads, logs, or the affected record name are unavailable | Retain the confirmed outcome and partial errors; distinguish no detailed error returned from diagnostic retrieval failed. Disclose the unavailable stage or log, and give the supported next diagnostic action. Show a record name only when verified for this exact submission; do not confuse similarly named records or invent a cause. |
| A diagnosed failure is ready for final disclosure | Keep actionable errors and log links outside Complete Summary and Defaults Applied. Preserve the task-owned failure result and any matched submitted business settings as submitted intent, not completed changes. End with a cause-specific next action; review referenced dependency types when the error identifies them. Do not remove dependencies, resubmit unchanged data, start a diagnostic test, or retry a mutation automatically. Corrected execution requires fresh validation and existing provider approval. |
| Initial scheduleCommonSetups response is unsuccessful or lacks items | Stop and report the read failure; do not infer a current setup-option row. |
| Item update returns errorDetails | Show the returned detail strings after removing trailing parenthesized text where present. |
| Item update returns another error body | Show the returned error body through the approved executor diagnostics. |
| Common Lookup provider returns a gap, no match, or ambiguity | Stop before preview or write handoff and show the provider evidence. |
| The complete proposal has missing, conflicting, unsupported, or ambiguous values or required details | Keep the complete proposal not ready. Identify each affected setting, preserve its requested value, explain the unresolved detail and available evidence, and state the clarification needed. Do not hide the issue by omitting the setting or inventing a policy source, assumption, default, or expected impact. Return these findings separately from the Complete Summary and stop before approval handoff or persistence. |
| Complete Summary cannot be generated only from verified structured values | Stop before the provider-owned approval process; do not add a warning, diagnostic, technical note, placeholder, or unverified substitute to the summary. |
| Saved-change verification cannot complete or finds a mismatch | Keep load status separate from verification status. Report each affected business setting, approved expected value, retrieved value when available, and the mismatch or reason verification is unavailable. Never claim all changes are correct or show a verified success summary. Stop without corrective writes or automatic load replay; request specialist resolution or a later read-only recheck. |
| A save outcome is uncertain | Do not retry automatically; verify through the selected read-only status or lookup workflow. |
| A Data Loader status request succeeds | Enter the successful-load verification branch through SSO.VALIDATE with the exact approved comparison baseline and provider success evidence. Show the verified, approved Complete Summary only after SSO.VERIFY_SAVED confirms every change. Do not regenerate, infer, or add values that were not part of the approved change. |
| Explicit null fails a required-field, editability, or task-scope check | Identify the business field and the exact existing restriction. Preserve the user's requested clear as intent; do not silently restore the prior value, apply a default, or submit a record deletion. |
| The existing execution provider cannot preserve or encode the requested clear | For the Data Loader DAT route, verify preservation of the source-defined #NULL string from ora_input_validation.md, not preservation of a language-level null. Null-to-blank conversion is not a blocker when the correct #NULL string is retained. If the marker is lost, altered, rejected, or cannot be represented, report the affected field and concrete limitation and stop before submission. Do not substitute blank or another marker, bypass the existing route, or modify an approved artifact. A correction requires fresh validation and provider-owned approval. |
| An approved clear fails during load or saved-value verification | Keep the submitted clear separate from confirmed saved state. Use the existing failed-load diagnostics and logs when applicable, or report the saved-value discrepancy. Do not retry automatically. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | A required value remains missing after eligible default candidate selection, or a range, timing pair, or selection is invalid | Correct the stated field and restart validation; do not request a value or separate confirmation for an omitted setting with an eligible documented default. |
| Lookup provider | A required provider request returns a gap, is unavailable, or is ambiguous | Resolve the provider gap or select one exact provider result. |
| Fusion API | A documented read or update response fails | Show redacted diagnostics and follow the executor's next action. |
| Approval blocker | Preview or current approval is absent | Prepare the required preview and obtain approval before mutation. |
| Complete Summary | A required business value or actually applied default is not verified, or the formatted summary is not business-only | Correct the verified structured values and regenerate the summary before provider-owned approval. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Failed Data Loader result | Verified failed outcome and counts; concrete actionable Error Details from the matched diagnostics; available log links; explicit diagnostic gaps; and a cause-specific next action. An earlier generic wrapper must not replace the detailed cause. |
| Before a mutation | Exact setup-option identity, normalized ParameterValue, expected update effect, target environment, and current approval requirement. |
| After a failed operation | Failure class, sanitized provider diagnostics, whether any effect is uncertain, and one safe next action. |
| After a successful Data Loader status result | Show the standard successful status result; display the business-only Complete Summary retained from the exact approved change only after every saved setting matches. Omit the summary when the load is in progress, failed, unknown, or has errors. Also omit it when readback is incomplete, unavailable, or mismatched. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A direct REST write is requested from this resource guidance | Do not submit the write; hand off to the authorized execution workflow. |
| A write outcome is uncertain | Do not replay the update automatically. |
| Common Lookup resolution is required | Do not call a physical endpoint from this consumer; delegate to hcm.workforce-scheduling-management.workforce-scheduling-common.manage-common-lookups with its documented lookupType. |
| Complete Summary is absent or incomplete | Do not begin the provider-owned approval process. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSO.EXECUTION_GATE | step | 9 | execution_gate | handed_off->SSO.DONE;blocked->SSO.FETCH_LOAD_DIAGNOSTICS | SSO.COMPLETE_SUMMARY | stop | Hand off the completed summary to the unchanged provider-owned approval process; do not collect, decide, or execute approval in this task; require Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) in ora_design_enforcement.md to pass on the requested operation and provider-captured records, never overridden |
| SSO.ERROR | terminal | 17 | terminal | none | none | stop | Any failed, blocked, unresolved, invalid, or summary-sanitization outcome. For a failed load, disclose the matched error details and log links under Error Situations before returning. |
| SSO.DONE | terminal | 11 | terminal | none | SSO.EXECUTION_GATE | stop | Complete Summary generated and handed to the unchanged provider-owned approval process |
| SSO.VERIFIED | terminal | 14 | terminal | none | SSO.VERIFY_SAVED | stop | Every approved setting matched fresh saved configuration and the verified summary was returned; no mutation performed by verification |
