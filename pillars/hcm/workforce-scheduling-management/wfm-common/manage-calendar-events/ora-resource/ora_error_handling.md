# Manage Calendar Events Error Handling

## Source Basis

- User-provided failure-flow authoring request, 16 October 2026: retrieve failed Data Loader logs and display the actual errors for every Scheduling and WFM Common task; retain correct affected-record identity and existing approval/retry boundaries.

- Developer-requested event and Calendar update-impact assessment before approval

- Developer request for partial Calendar Event search and exact/close duplicate checks before creation

- Developer-authorized Calendar search and membership trials and read-only search request, 2026-10-15

- User-Facing Value Resolution Policy, user-provided authoring source, received 11 August 2026
- Manage Calender Events Test Technical Design Document for FSCIR, Confluence page 21472672490, version 3
- calendar-events-ui-rest-mapping.md, developer-provided attachment
- Complete Summary and provider-owned approval handoff, user-provided request
- Working Event and Allow shifts behavior, user-provided clarification
- Calendar flow UI and payload, user-provided request
- REST date serialization, user-provided clarification
- Calendar ID Data Loader requirement, user-provided clarification and refreshed live metadata

## Error Situations

| Situation | What Should Happen |
|---|---|
| User insists on a prohibited update or deletion, or the provider accepts an override for a product restriction | Apply Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, in ora_design_enforcement.md. Explicit approval or a user-precedence claim leaves the prohibited operation blocked and does not authorize policy maintenance. Report an input-validation blocker with the affected field or operation and source rule. Do not ask for a waiver, submit, retry, or claim success. Cancel a conflicting pending load and require a corrected supported request before a fresh provider preview. |
| An authorized status check or existing task monitor reports a failed or partially failed Data Loader load, nonzero failures, or returned error diagnostics | Continue the failure flow through MCE.FETCH_LOAD_DIAGNOSTICS using retrieve_failed_calendar_event_load_diagnostics before final disclosure. Retrieve applicable diagnostics and logs through the existing core Data Loader status provider without a separate user request for logs. This adds no automatic polling or execution route. |
| Detailed diagnostics have been retrieved for the failing submission | Read every available returned log. Include an Error Details table in the final response with the business object, verified affected record when available, failed stage when known, and every distinct actionable cause; group repeated causes with occurrence counts and link all available logs. Keep the status, known total/loaded/failed counts and provider warnings. A generic Process failed message alone is insufficient. |
| A data-set error contains a generic wrapper or unresolved placeholder | Preserve the original provider data-set error separately. In the additional Error Details, prefer resolved MessageText from failed-line or object diagnostics; use resolved Message when MessageText is blank, -1, or contains an unresolved placeholder such as {MESSAGE}. Explain the concrete cause in the log rather than substituting the wrapper. Omit raw source rows, keys, stack traces and sensitive values from chat. |
| Diagnostic reads, logs, or the affected record name are unavailable | Retain the confirmed outcome and partial errors; distinguish no detailed error returned from diagnostic retrieval failed. Disclose the unavailable stage or log, and give the supported next diagnostic action. Show a record name only when verified for this exact submission; do not confuse similarly named records or invent a cause. |
| A diagnosed failure is ready for final disclosure | Keep actionable errors and log links outside Complete Summary and Defaults Applied. Preserve the task-owned failure result and any matched submitted business settings as submitted intent, not completed changes. End with a cause-specific next action; review referenced dependency types when the error identifies them. Do not remove dependencies, resubmit unchanged data, start a diagnostic test, or retry a mutation automatically. Corrected execution requires fresh validation and existing provider approval. |
| Calendar/Event feature prerequisite is disabled, unavailable or unverified | Stop all object activity before preview or provider handoff. Identify ORA_ANC_VBCS_ORG_CAL_EVENT_ENABLED as the administrator-facing prerequisite and explain the effective-user or Site evidence gap. Request administrator enablement/verification and a new Fusion session. Never enable it automatically, use a Product-level substitute, treat failed reads as absence, or fall back from an explicit disabled effective value. |
| Event deletion is requested while Calendar references exist | List all verified affected Calendars and block deletion. Retain all memberships. Require separate membership removal and approval, followed by a fresh dependency scan before a new Event deletion preview. |
| Event deletion target is absent, ambiguous or dependency retrieval is incomplete | A completed exact-target lookup with no match returns no action, not deletion success. Ambiguity or incomplete evidence blocks. Never select a close match or treat an unavailable Calendar as unlinked. |
| Event deletion upload, initiation or server outcome fails or is uncertain | Stop without automatic retry or membership cleanup. Preserve confirmed outcomes; route requested status and reconciliation through core services before any separately approved retry. Accepted submission is not verified deletion. |
| Update target, saved baseline, affected Calendar scan, or membership retrieval is missing, ambiguous, inaccessible, or incomplete | Stop before update preview/approval; disclose the incomplete assessment and affected stage. Keep verified partial facts distinct from a complete impact result. Never report no affected Calendars from a partial scan. |
| Proposed update contains an omitted field reset, unrequested membership removal, duplicate addition, or implicit linked-object mutation | Remove unintended changes and rebuild the proposal from saved state plus explicit intent. Do not proceed until the impact and exact change set agree. |
| Baseline or affected associations change after assessment | Invalidate the assessment and pending approval, reread the required state, and regenerate the impact before a new provider approval. Do not retry a possibly completed write automatically. |
| Event or Calendar create discovery is incomplete, or a plausible candidate has unknown comparison values | Stop before creation preview; show verified partial matches separately, identify missing fields or incomplete retrieval, and resolve the comparison before concluding no duplicate exists. |
| An exact duplicate or several exact/close candidates are found | Return all exact and close candidates with business differences. Request selection; do not create another exact duplicate, silently reuse one, change existing treatment, or add duplicate membership. |
| Search criteria or proposed create values change after discovery | Invalidate the old decision and repeat the applicable discovery; existing provider approval cannot be reused after a material change. |
| Calendar search or membership retrieval fails, times out, or stops before all pages complete | Report incomplete search with the affected stage and confirmed scope. Preserve sanitized partial evidence through the existing project workflow; never claim no Calendar or no membership exists. Do not create or update anything. |
| Calendar comparison contains ambiguous identities or unsupported membership types | Show verified business facts and mark suitability unresolved. Request clarification; do not invent event identity, expand category-based membership, or recommend automatic reuse. |
| An internal value has no verified display mapping | Stop recommendation generation, mark the selection unresolved or incomplete, and request the displayed label or relevant lookup information without repeating the raw value |
| A supplied internal value conflicts with a supplied display label | Report inconsistent selection information without exposing the internal value |
| A verified field label is unavailable | Describe the field by its business purpose without exposing its internal attribute name |
| A technical URL would expose a record key | Replace the key with a descriptive placeholder |
| Required calendar-event identity or date-range input is missing or invalid | Stop before lookup, defaulting, preview, or write handoff and request the missing business value |
| Category lookup returns zero, many, unavailable, or unverified results | Stop and request a resolvable category selection; do not submit a display meaning as a category code |
| Allow shifts default would overwrite an explicit user selection | Preserve the explicit Selected or Not selected value; apply the default only when Allow shifts is not explicitly set |
| Complete Summary cannot be generated only from verified structured values | Stop before the provider-owned approval process; do not add a warning, diagnostic, technical note, placeholder, or unverified substitute to the summary |
| Create or update result is uncertain | Stop before retry and reconcile through a read-only retrieval before considering another write |
| Calendar name or start date is missing | Stop before defaulting, event selection, preview, or write handoff and request the missing business value |
| Calendar ID is missing, nonnumeric, exceeds 18 digits, duplicated within the DAT package, or inconsistent between related create parent and child records; or is absent, invalid, or replaced for update or a follow-on event add | Stop before preview or write handoff. For create, derive one private DAT-only Calendar ID and use it consistently for related records. For update or a follow-on event add, fetch and retain the existing Calendar ID; do not request it from the user, derive it, or replace it |
| A Data Loader or REST date-only value is not in strict YYYY-MM-DD format | Stop before preview or write handoff, identify the affected business date, and require a YYYY-MM-DD value; do not convert, guess, or retry with a different format |
| Calendar event type, category, or selected event cannot be resolved | Stop the event-picker action and request a resolvable Calendar-page selection without exposing internal values |
| Explicit null fails a required-field, editability, or task-scope check | Identify the business field and the exact existing restriction. Preserve the user's requested clear as intent; do not silently restore the prior value, apply a default, or submit a record deletion. |
| The existing execution provider cannot preserve or encode the requested clear | For the Data Loader DAT route, verify preservation of the source-defined #NULL string from ora_input_validation.md, not preservation of a language-level null. Null-to-blank conversion is not a blocker when the correct #NULL string is retained. If the marker is lost, altered, rejected, or cannot be represented, report the affected field and concrete limitation and stop before submission. Do not substitute blank or another marker, bypass the existing route, or modify an approved artifact. A correction requires fresh validation and provider-owned approval. |
| An approved clear fails during load or saved-value verification | Keep the submitted clear separate from confirmed saved state. Use the existing failed-load diagnostics and logs when applicable, or report the saved-value discrepancy. Do not retry automatically. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| User-facing value resolution | A selected value or field cannot be mapped to verified business terminology | Return an unresolved business-language result and do not recommend from the unresolved value |
| Inconsistent selection | A supplied display label does not represent the supplied internal selection | Request corrected selection information without exposing the internal value |
| Response sanitization | Internal or implementation-only material remains after response construction | Remove it and rerun the design-enforcement check |
| Input validation | Required event identity, required date range, or date ordering fails | Correct the affected input and rerun validation |
| Lookup gap | Category selection is zero, many, unavailable, or lacks target-validated lookup behavior | Resolve the category selection or validate the read-only lookup contract |
| Design blocker | The target write contract remains unresolved | Obtain target metadata before preview |
| Uncertain side effect | Create or update response is lost or times out | Reconcile with a read-only retrieval; do not automatically retry |
| Complete Summary | A required business value or actually applied default is not verified, or the formatted summary is not business-only | Correct the verified structured values and regenerate the summary before provider-owned approval |
| Calendar event selection | Calendar event selection is missing, ambiguous, unavailable, or an already-associated event remains in a proposed addition | Correct selections or exclude the verified already-present addition, then rerun validation and impact assessment |
| Date-only format | A Data Loader or REST date-only value is missing the strict YYYY-MM-DD format | Correct the affected business date and rerun validation before a new preview |
| Calendar ID | A create DAT record has no valid unique private Calendar ID or does not use it consistently for related records, or an update/follow-on event-add Calendar ID is missing or does not verify against the existing record | Correct the Calendar ID handling and rerun validation before a new preview |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Failed Data Loader result | Verified failed outcome and counts; concrete actionable Error Details from the matched diagnostics; available log links; explicit diagnostic gaps; and a cause-specific next action. An earlier generic wrapper must not replace the detailed cause. |
| Resolved result | Verified display labels, business names, meanings, descriptions, and user-facing field labels only |
| Unresolved selection | State that the selected value could not be resolved to a business label; do not display the value, guess a meaning, or expose a code-to-label mapping |
| Recommendation | Use business terminology and only verified resolved meanings |
| Complete Summary | Show only the required Complete Summary and Defaults Applied sections, plus populated child sections with business labels; do not show warnings, diagnostics, or technical notes |
| Technical URL | Use a descriptive placeholder such as `{RECORD_IDENTIFIER}` instead of a real identifier |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A user-facing response contains an internal value | Do not send it; resolve and sanitize the response first |
| A label would be inferred rather than verified | Do not remove prefixes, replace underscores, change capitalization, expand abbreviations, or infer from a similar value |
| A recommendation depends on an unresolved value | Do not recommend; return an unresolved or incomplete result |
| A code is not proven to be intentionally displayed by the UI | Do not present it as a business-facing code |
| Complete Summary is absent or incomplete | Do not begin the provider-owned approval process |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCE.DELETE_APPROVAL_HANDOFF | step | 75 | execution_gate | handed_off->MCE.DELETE_READY;blocked->MCE.HANDLE_ERROR | MCE.DELETE_SUMMARY | stop | Hand verified unreferenced Event deletion to existing core.data-loader validation and approval; no direct write from resource rules; require Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) in ora_design_enforcement.md to pass on the requested operation and provider-captured records, never overridden |
| MCE.DELETE_READY | terminal | 76 | terminal | none | MCE.DELETE_APPROVAL_HANDOFF | stop | Deletion preparation handed to provider-owned approval; Event has not been claimed deleted |
| MCE.DELETE_ABSENT | terminal | 77 | terminal | none | MCE.RESOLVE_DELETE_TARGET | stop | Exact target absent after complete retrieval; no deletion or other mutation submitted |
| MCE.DELETE_REFERENCED | terminal | 78 | terminal | none | MCE.ASSESS_DELETE_IMPACT | stop | Block deletion and list affected Calendars; membership removal requires a separate explicit request and approval |
| MCE.UPDATE_UNCHANGED | terminal | 39 | terminal | none | MCE.ASSESS_UPDATE_IMPACT | stop | Return the verified event and assessment with no effective change; no update was submitted |
| MCAL.UPDATE_UNCHANGED | terminal | 168 | terminal | none | MCAL.ASSESS_UPDATE_IMPACT | stop | Return the verified Calendar and membership with no effective change; no update was submitted |
| MCE.SEARCH_DONE | terminal | 9 | terminal | none | MCE.PRESENT_SEARCH | stop | Return read-only event candidates and differences; no configuration changed |
| MCE.REUSED_EVENT | terminal | 34 | terminal | none | MCE.REVIEW_CREATE_MATCHES | stop | Return the user-selected existing event without mutation; subsequent Calendar membership requires its own existing workflow |
| MCAL.REUSED_CALENDAR | terminal | 165 | terminal | none | MCAL.REVIEW_CREATE_MATCHES | stop | Return the user-selected existing Calendar and verified membership without mutation; missing events are not added implicitly |
| MCAL.SEARCH_DONE | terminal | 6 | terminal | none | MCAL.PRESENT_SEARCH | stop | Return read-only Calendar candidates, comparison evidence, and membership differences; no configuration or membership has changed |
| MCE.PROVIDER_APPROVAL_HANDOFF | step | 60 | execution_gate | handed_off->MCE.READY;blocked->MCE.HANDLE_ERROR | MCE.COMPLETE_SUMMARY | stop | Hand off the completed summary to the unchanged provider-owned approval process; do not collect, decide, or execute approval in this task; require Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) in ora_design_enforcement.md to pass on the requested operation and provider-captured records, never overridden |
| MCE.HANDLE_ERROR | step | 300 | error_handler | handled->MCE.FETCH_LOAD_DIAGNOSTICS | none | stop | Any input, lookup, default, design, summary, or response-sanitization failure. Classify and retain the failure context, then collect applicable Data Loader diagnostics before terminal disclosure. |
| MCE.RETURN_ISSUES | terminal | 310 | terminal | none | none | stop | A blocking issue was disclosed in business language  For a failed load, disclose the matched error details and log links under Error Situations before returning. |
| MCE.READY | terminal | 320 | terminal | none | MCE.PROVIDER_APPROVAL_HANDOFF | stop | Complete Summary generated and handed to the unchanged provider-owned approval process |
| MCAL.PROVIDER_APPROVAL_HANDOFF | step | 200 | execution_gate | handed_off->MCAL.READY;blocked->MCE.HANDLE_ERROR | MCAL.COMPLETE_SUMMARY | stop | Hand off the completed Calendar summary to the unchanged provider-owned approval process; do not collect, decide, or execute approval in this task; require Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) in ora_design_enforcement.md to pass on the requested operation and provider-captured records, never overridden |
| MCAL.READY | terminal | 210 | terminal | none | MCAL.PROVIDER_APPROVAL_HANDOFF | stop | Calendar Complete Summary generated and handed to the unchanged provider-owned approval process |
