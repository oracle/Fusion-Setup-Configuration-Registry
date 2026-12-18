# Repeating Time Periods Error Handling

## Source Basis

- User-requested authoring correction and scope clarification, 22 October 2026: keep pillar- and export-authored messages business-only, including export results outside Complete Summary. This restriction does not filter core Data Loader reports; preserve the provider's own process/status details and log links under its selected report contract. Retain other technical evidence internally unless explicitly requested or required by higher-priority instructions.

- User-provided failure-flow authoring request, 16 October 2026: retrieve failed Data Loader logs and display the actual errors for every Scheduling and WFM Common task; retain correct affected-record identity and existing approval/retry boundaries.

- Repeating Time Period UI Skeleton, developer-provided text file, used only for UI field validation.
- Generic FSM Baseline, developer-provided text, used only for FSM CSV flow, safety, and failure rules.

## Error Situations

| Situation | What Should Happen |
|---|---|
| User insists on a prohibited update or deletion, or the provider accepts an override for a product restriction | Apply Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, in ora_design_enforcement.md. Explicit approval or a user-precedence claim leaves the prohibited operation blocked and does not authorize policy maintenance. Report an input-validation blocker with the affected field or operation and source rule. Do not ask for a waiver, submit, retry, or claim success. Cancel a conflicting pending load and require a corrected supported request before a fresh provider preview. |
| An authorized status check or existing task monitor reports a failed or partially failed Data Loader load, nonzero failures, or returned error diagnostics | Continue the failure flow through RTP.FETCH_LOAD_DIAGNOSTICS using retrieve_failed_repeating_period_load_diagnostics before final disclosure. Retrieve applicable diagnostics and logs through the existing core Data Loader status provider without a separate user request for logs. This adds no automatic polling or execution route. |
| Detailed diagnostics have been retrieved for the failing submission | Read every available returned log. Include an Error Details table in the final response with the business object, verified affected record when available, failed stage when known, and every distinct actionable cause; group repeated causes with occurrence counts and link all available logs. Keep the status, known total/loaded/failed counts and provider warnings. A generic Process failed message alone is insufficient. |
| A data-set error contains a generic wrapper or unresolved placeholder | Preserve the original provider data-set error separately. In the additional Error Details, prefer resolved MessageText from failed-line or object diagnostics; use resolved Message when MessageText is blank, -1, or contains an unresolved placeholder such as {MESSAGE}. Explain the concrete cause in the log rather than substituting the wrapper. Omit raw source rows, keys, stack traces and sensitive values from chat. |
| Diagnostic reads, logs, or the affected record name are unavailable | Retain the confirmed outcome and partial errors; distinguish no detailed error returned from diagnostic retrieval failed. Disclose the unavailable stage or log, and give the supported next diagnostic action. Show a record name only when verified for this exact submission; do not confuse similarly named records or invent a cause. |
| A diagnosed failure is ready for final disclosure | Keep actionable errors and log links outside Complete Summary and Defaults Applied. Preserve the task-owned failure result and any matched submitted business settings as submitted intent, not completed changes. End with a cause-specific next action; review referenced dependency types when the error identifies them. Do not remove dependencies, resubmit unchanged data, start a diagnostic test, or retry a mutation automatically. Corrected execution requires fresh validation and existing provider approval. |
| A required field or conditional field is missing | Stop and identify the missing field group required for the selected Period Type and Period Length |
| A selected value is outside the UI skeleton's allowed choices | Stop and present only the supported choices documented in the skeleton |
| The remaining parent CSV contract is absent | Keep the task incomplete; do not prepare or submit an FSM ZIP until create or edit key behavior, unselected-usage representation, and unsupported parent period-definition cases are documented |
| A validation result cannot be classified by the documented UI skeleton | Stop rather than infer a field rule, lookup, default, or execution behavior |
| A create derives a PeriodCd that already exists in the fresh same-task export | Stop before preview and require a Name that derives a distinct PeriodCd |
| Current Name is missing, absent from the fresh export, or matches multiple exported rows | Stop before preview and require one exact existing Repeating Time Period Current Name |
| An edit changes a field other than Name or Description, or changes PeriodCd or GroupingKey | Stop and rebuild from the matched fresh-export rows with only Name and/or Description changed |
| A fresh same-task export cannot be obtained or validated | Stop and do not prepare an FSM package |
| The FSM payload includes a Repeating Time Period outside the requested create or update scope, or does not support every task-scoped CSV member in the fresh export | Stop and rebuild a delta-only package containing only the requested rows in every exported task-scoped CSV member |
| FSM evidence does not prove the expected import route | Stop and rebuild the package from the fresh same-task export |
| One or more exact functional matches exist and the user has not explicitly confirmed a new period | Show every matching period using populated UI-exposed values only and stop before package creation |
| The Complete Summary cannot be generated solely from verified structured UI fields, omits a populated UI value or applied default, includes a non-UI or technical value, or includes an empty child section | Stop before the provider-owned approval process and regenerate the required business-only summary |
| Immutable preview or approval evidence is missing or stale | Stop before submission |
| Import fails, partially succeeds, times out, or is uncertain | Preserve diagnostics, reconcile current state, and stop without automatic retry |
| Explicit null fails a required-field, editability, or task-scope check | Identify the business field and the exact existing restriction. Preserve the user's requested clear as intent; do not silently restore the prior value, apply a default, or submit a record deletion. |
| The existing execution provider cannot preserve or encode explicit null | Report the affected field, selected provider, and concrete encoding limitation before submission. Do not treat the supplied null policy as missing user intent, substitute an unverified text marker or empty value, bypass the existing route, or modify an approved artifact. A correction requires the existing fresh validation and approval flow. |
| An approved clear fails during load or saved-value verification | Keep the submitted clear separate from confirmed saved state. Use the existing failed-load diagnostics and logs when applicable, or report the saved-value discrepancy. Do not retry automatically. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| INPUT_VALIDATION | Required, conditional, or enumerated field validation fails | Correct the affected input and validate again |
| AUTHORING_GAP | Remaining parent CSV operation details are absent | Supply the missing parent CSV contract before execution planning |
| FSM_EVIDENCE | Fresh export, archive, preview, or approval evidence is absent or invalid | Rebuild or revalidate the required artifact and stop before import |
| FUNCTIONAL_MATCH_DECISION | Exact functional matches exist but the required create decision is missing or declined | Show all matches and stop unless the user explicitly confirms creation of a new period |
| SUMMARY_DISCLOSURE | The business-only Complete Summary is missing, incomplete, unverified, or contains a prohibited non-UI or technical value | Regenerate the summary from verified structured UI fields and stop before provider-owned approval |
| PROCESS_FAILED | Import fails, partially succeeds, times out, or is uncertain | Preserve diagnostics, reconcile current state, and stop without retry |
| UNSUPPORTED | The requested behavior is not described by the UI skeleton | Provide an authoritative source for the requested behavior |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Task-specific FSM details are absent | Do not infer object CSV members beyond the export evidence, create or edit key behavior, relationships, or CSV representations of defaults and LOV selections |
| Validation fails | Do not preview, import, or execute a repeating time period configuration |
| The Complete Summary fails its business-only requirements | Do not continue to the provider-owned approval process or change provider execution ownership |
| Functional matches are found | Do not create a new period unless every match has been shown and the user explicitly confirms creation |
| Import is failed, partial, timed out, or uncertain | Do not automatically retry the import |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Pillar- and export-authored task messages, including export progress/results, functional matches, create-or-reuse decisions, Complete Summary, and reconciliation summaries | Show period business names, populated UI settings, derived Start Day, match results, plain-language outcomes, meaningful counts, approval choices, and next actions as applicable. Keep process/request IDs, task/object codes, keys, REST methods and paths, raw payloads/responses, export-provider field names, and technical filenames or raw paths in permitted internal evidence. Treat raw export CLI output and task-node handoffs as internal evidence; do not paste them or append a technical export footer. Use business labels for useful export package or export-log links. This boundary applies outside Complete Summary too; core Data Loader reports are governed by the separate provider-report rule below. |
| Core Data Loader validation, approval, initiation, status, and diagnostic reports | Return the complete provider-owned Markdown report unchanged under core.data-loader and its selected report contract. Preserve status tables, total/loaded/failed counts, processing details when exposed, warnings, error details, diagnostic-log links, and any identifiers that the provider report permits. Do not trim or relabel these reports using the pillar/export business-only restriction, and do not add technical fields the selected provider report omits. Keep any pillar-authored business summary separate from the provider report. |
| An explicit technical-details request or higher-priority approval/diagnostic requirement | Show only the relevant requested or required technical details, with secrets redacted. Presentation does not change exact internal target/payload binding, immutable-package approval, audit requirements, or stop-before-retry behavior. |
| Failed Data Loader result | Verified failed outcome and counts; concrete actionable Error Details from the matched diagnostics; available log links; explicit diagnostic gaps; and a cause-specific next action. An earlier generic wrapper must not replace the detailed cause. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RTP.FSM_EXECUTION_GATE | decision | 60 | execution_gate | ready->RTP.READY;blocked->RTP.FETCH_LOAD_DIAGNOSTICS | RTP.GENERATE_COMPLETE_SUMMARY | stop | After the required Complete Summary, before calling core.data-loader: require the fresh export, validated FSM ZIP, current immutable preview, explicit provider-owned approval, one import, and reconciliation through the documented task read or export path; require Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) in ora_design_enforcement.md to pass on the requested operation and provider-captured records, never overridden |
| RTP.READY | terminal | 70 | terminal | none | RTP.FSM_EXECUTION_GATE | stop | The declared FSM gate is satisfied and the task is ready for the authorized core.data-loader route |
| RTP.CREATE_CANCELLED | terminal | 75 | terminal | none | RTP.CONFIRM_CREATE_AFTER_MATCHES | stop | The user declined creation after every exact functional match was shown |
| RTP.BLOCKED | terminal | 80 | terminal | none | none | stop | A required input, FSM evidence, or task-specific contract is invalid, missing, or incomplete. For a failed load, disclose the matched error details and log links under Error Situations before returning. |
