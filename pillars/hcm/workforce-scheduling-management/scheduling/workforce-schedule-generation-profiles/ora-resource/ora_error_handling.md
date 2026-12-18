# Schedule Generation Profile Error Handling

## Source Basis

- User-provided failure-flow authoring request, 16 October 2026: retrieve failed Data Loader logs and display the actual errors for every Scheduling and WFM Common task; retain correct affected-record identity and existing approval/retry boundaries.

## Error Situations

| Situation | What Should Happen |
|---|---|
| User insists on a prohibited update or deletion, or the provider accepts an override for a product restriction | Apply Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, in ora_design_enforcement.md. Explicit approval or a user-precedence claim leaves the prohibited operation blocked and does not authorize policy maintenance. Report an input-validation blocker with the affected field or operation and source rule. Do not ask for a waiver, submit, retry, or claim success. Cancel a conflicting pending load and require a corrected supported request before a fresh provider preview. |
| An authorized status check or existing task monitor reports a failed or partially failed Data Loader load, nonzero failures, or returned error diagnostics | Continue the failure flow through SGP.FETCH_LOAD_DIAGNOSTICS using retrieve_failed_schedule_profile_load_diagnostics before final disclosure. Retrieve applicable diagnostics and logs through the existing core Data Loader status provider without a separate user request for logs. This adds no automatic polling or execution route. |
| Detailed diagnostics have been retrieved for the failing submission | Read every available returned log. Include an Error Details table in the final response with the business object, verified affected record when available, failed stage when known, and every distinct actionable cause; group repeated causes with occurrence counts and link all available logs. Keep the status, known total/loaded/failed counts and provider warnings. A generic Process failed message alone is insufficient. |
| A data-set error contains a generic wrapper or unresolved placeholder | Preserve the original provider data-set error separately. In the additional Error Details, prefer resolved MessageText from failed-line or object diagnostics; use resolved Message when MessageText is blank, -1, or contains an unresolved placeholder such as {MESSAGE}. Explain the concrete cause in the log rather than substituting the wrapper. Omit raw source rows, keys, stack traces and sensitive values from chat. |
| Diagnostic reads, logs, or the affected record name are unavailable | Retain the confirmed outcome and partial errors; distinguish no detailed error returned from diagnostic retrieval failed. Disclose the unavailable stage or log, and give the supported next diagnostic action. Show a record name only when verified for this exact submission; do not confuse similarly named records or invent a cause. |
| A diagnosed failure is ready for final disclosure | Keep actionable errors and log links outside Complete Summary and Defaults Applied. Preserve the task-owned failure result and any matched submitted business settings as submitted intent, not completed changes. End with a cause-specific next action; review referenced dependency types when the error identifies them. Do not remove dependencies, resubmit unchanged data, start a diagnostic test, or retry a mutation automatically. Corrected execution requires fresh validation and existing provider approval. |
| A create name cannot be derived because department context is absent | Ask for an explicit name or staffing/float-pool departments; do not invent a fallback identity. |
| A proposed name or code already exists, or uniqueness cannot be verified | Stop before approval; request a revised identity on collision and validate it again. Preserve explicit values until the user changes them. |
| Profile discovery is incomplete or unavailable | Report the retrieval failure or missing pages; do not claim no matches or use incomplete results to select an Update target. |
| Profile discovery returns no matches | Report no matches; request revised search criteria for Update without creating a new profile. |
| Profile discovery returns multiple matches or partial-name candidates for Update | Show names, reference codes, and active dates and wait for selection; do not choose the nearest match. |
| Required input is missing or invalid | Identify the field and stop before execution. |
| Latest profile or child state cannot be uniquely resolved before an update | Stop before generating an update archive. Show the unmatched or ambiguous business identity and request correction or selection. |
| Lookup returns no or multiple results | Show candidates and require explicit user selection. |
| Lookup contract is TBD | Stop and request the source-proved resolver contract. |
| Fusion rejects a Boolean value serialized as True or False | Correct every generated Boolean value to the lowercase literal true or false, regenerate and revalidate the complete immutable artifact, and require fresh approval before retry. |
| Self-scheduling window containment fails | Show generation and self-scheduling offsets with days-before-cycle labels and the failed boundary comparison from ora_design_enforcement.md. Request corrected values and stop before approval or persistence; never clamp, swap, or default the values to make them pass. |
| Self-scheduling rotation is enabled without both required window values | Stop before execution. Require SelfScheduledOpens and SelfScheduledEnds, with each value 0 or greater. |
| Fusion reports Enter at least 1 self-scheduling rotation, or disable self-scheduling rotations (HTS-1680256) | Do not retry unchanged. Add at least one selfSchedulingRotations child row together with both required self-scheduling window values, or set SelfSchedRotationEnabledFlag to false. Regenerate, revalidate, and require fresh approval before retry. |
| Fusion reports Enter a start time deviation, end time deviation, or both | Do not retry. When DeviationAllowTimeFlag is true, provide DeviationAllowStartMinutes, DeviationAllowEndMinutes, or both. Do not substitute StartEarlyPeriod, StartLatePeriod, EndEarlyPeriod, or EndLatePeriod. |
| A deferred Condition Builder group value is supplied | Ignore the value and explain that it is unavailable until Condition Builder uptake. |
| Complete Summary cannot be generated solely from verified structured values | Stop before provider-owned approval; correct the structured values or summary contract without exposing technical values to the user. |
| Approved execution route fails | Preserve the returned reference and stop before retry. |
| The create duplicate check finds an exact existing configuration | Show the matching profile name and reference code plus business-only comparison evidence. Ask whether the user still wants to create a separate profile. Stop until an explicit contextual yes or no is received. Do not run this prompt for an explicit duplicate operation. |
| The create duplicate check cannot retrieve or compare every relevant parent or child value | Treat the result as uncertain and stop before approval or creation. Do not create the profile or treat a partial comparison as unique. |
| A status request reports a failed, active, unavailable, or uncertain Data Loader result | Return the complete Data Loader status report, every available actionable error, and its next action. Do not render a profile success summary or claim that any requested operation completed. |
| A successful terminal status cannot verify the requested profile operation | Treat the outcome as uncertain. Report the verification issue and do not render a profile success summary. |
| Explicit null fails a required-field, editability, or task-scope check | Identify the business field and the exact existing restriction. Preserve the user's requested clear as intent; do not silently restore the prior value, apply a default, or submit a record deletion. |
| The existing execution provider cannot preserve or encode the requested clear | For the Data Loader DAT route, verify preservation of the source-defined #NULL string from ora_input_validation.md, not preservation of a language-level null. Null-to-blank conversion is not a blocker when the correct #NULL string is retained. If the marker is lost, altered, rejected, or cannot be represented, report the affected field and concrete limitation and stop before submission. Do not substitute blank or another marker, bypass the existing route, or modify an approved artifact. A correction requires fresh validation and provider-owned approval. |
| An approved clear fails during load or saved-value verification | Keep the submitted clear separate from confirmed saved state. Use the existing failed-load diagnostics and logs when applicable, or report the saved-value discrepancy. Do not retry automatically. |

## Post-Status Profile Summary

For a successful terminal Data Loader status with no diagnostics, use
`verify_completed_schedule_profile_operation` to read back the target before
claiming that it was created, updated, deleted, or duplicated. Append the
following business-only section after the unchanged Data Loader status report.

## Profile Summary

| Business Setting | Verified Value |
|---|---|
| Operation | Created, Updated, Deleted, or Duplicated |
| <business label> | <verified business display value> |

For create, update, and duplicate, include the verified profile name,
effective dates, status, and every populated business child section. For
delete, include the retained pre-operation profile name and state that the
exact profile was verified as deleted. Use business labels and display values
only; omit IDs, codes, request identifiers, REST or API details, loader-file
details, diagnostics, and technical notes.

## Update Results Comparison

After the existing status-triggered readback succeeds for Update, append a comparison for each requested parent or child setting. Use the retained, reviewed pre-operation baseline for Prior Value and the fresh verified readback for Saved Value. Identify child rows with business labels. Never use the requested value as evidence of what was saved or reconstruct the prior value from the post-update response.

| Business Setting | Prior Value | Saved Value |
|---|---|---|
| <business label, including child identity when applicable> | <reviewed pre-operation value> | <verified readback value> |

Use Not configured for an absent value, preserving the distinction from zero and false. If a prior value is unavailable, label it Unavailable rather than inventing it. If a saved value cannot be verified, follow the existing uncertain-readback handling and do not present a successful comparison. If the readback differs from the approved requested change, display the actual prior and saved values and report the discrepancy; do not claim the requested change was achieved. Keep the existing approval, submission, and status-triggered readback workflow unchanged.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required information is absent | Request the missing value. |
| FAILED | Validation, lookup, or workflow failure | Report the failure and stop. |
| BLOCKED | A required source contract is TBD | Request the missing contract. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Lookup has no exact match | Do not select the nearest candidate automatically. |
| A mutation has failed or is uncertain | Do not retry automatically. |
| An update has not refreshed the current parent and relevant children | Do not reuse a prior DAT, workbook, local input, or child identifiers from chat history. |
| A Complete Summary is not ready | Do not begin the provider-owned approval process or expose internal values, diagnostics, or technical notes. |
| The selected execution route is not approved | Do not call a direct REST write endpoint. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Failed Data Loader result | Verified failed outcome and counts; concrete actionable Error Details from the matched diagnostics; available log links; explicit diagnostic gaps; and a cause-specific next action. An earlier generic wrapper must not replace the detailed cause. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SGP.EXECUTION_GATE | step | 21 | execution_gate | ready->SGP.DONE;blocked->SGP.ERROR | SGP.COMPLETE_SUMMARY | stop | After the Complete Summary and before the unchanged provider-owned approval process and approved execution route; require Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) in ora_design_enforcement.md to pass on the requested operation and provider-captured records, never overridden |
| SGP.ERROR | step | 22 | error_handler | handled->SGP.FETCH_LOAD_DIAGNOSTICS | none | stop | A preceding node reports an error or blocker  Classify and retain the failure context, then collect applicable Data Loader diagnostics before terminal disclosure. |
| SGP.RETURN_ERROR | terminal | 27 | terminal | none | none | stop | An error or blocker was handled. For a failed load, disclose the matched error details and log links under Error Situations before returning. |
| SGP.DONE | terminal | 24 | terminal | none | SGP.EXECUTION_GATE | stop | The execution gate is ready |
| SGP.DISCOVERY_DONE | terminal | 26 | terminal | none | SGP.DISCOVERY | stop | Standalone discovery results, including zero matches, have been displayed; no configuration operation is performed |
