# Time Device Export Data Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Enable Time Profile is not enabled or its availability cannot be verified | Stop before export-definition activity. Show: “Time Device Export Data can’t continue because Enable Time Profile isn’t enabled for your user or at the site level. Ask your Time and Labor administrator to enable it, then start a new session. This task doesn’t change profile options.” For a failed or ambiguous read, also identify the sanitized auth/authz, transport/environment, or Fusion API failure and unresolved evidence; do not describe a read failure as proof that the option is disabled. Do not search definitions, check usage, validate or prepare configuration, preview, request approval, or hand off to a provider; do not change profile options or substitute another route. |
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| Name is missing or empty | Stop and request Name. |
| Start Date is missing or lacks explicit user confirmation | Stop create or update preparation as input validation failure. Request a date or explicit confirmation of the exact displayed date; never substitute the current date. |
| Number Of Days in Period or Number Of Objects in Batch is supplied but is not a positive whole number | Stop as input validation failure and identify the field requiring a whole number greater than zero. Reject zero, negatives, fractions, nonnumeric text, and Boolean values; do not round, truncate, or silently substitute a value. |
| Start Date is ambiguous or cannot be normalized | Stop and request an unambiguous Start Date before provider handoff. |
| A field value cannot be preserved as supplied | Stop before provider handoff and request a corrected value. |
| A criteria search cannot retrieve every page, evaluate a supplied supported child attribute, or produce an unambiguous required selection | Stop before provider handoff; do not infer an identity or treat a partial result as no match. |
| Defaulting cannot complete safely | Stop before summary generation and request the missing or invalid business value. |
| Complete Summary cannot be formed solely from verified structured business values | Return to validation, lookup resolution, or defaulting; do not request provider approval. |
| Complete Summary or Defaults Applied is missing, incomplete, technical, or not displayed immediately before approval | Return to summary generation; do not enter the provider-owned approval process. |
| A validated ZIP archive is prepared but its direct link is omitted or out of order | Return to the approval-artifact disclosure gate. Display the business-only Complete Summary and Defaults Applied, then the direct validated ZIP link, then the approval request; do not upload the archive before that response is shown. |
| The provider-owned create or update operation reports an error | Stop before retrying, retain sanitized diagnostics, and require review before another attempt. |

| Either profile-type usage request fails or returns malformed, contradictory or incomplete evidence | Block the update. Classify by input validation, auth/authz, transport/environment or Fusion API cause. Retain sanitized diagnostics and safe next action; never infer unused from partial results. |
| Export identity, current date or review inputs changed | Invalidate previous confirmation, rerun both profile-type lookups and redisplay the update review before fresh approval. |
| Either usage result or impact disclosure is missing before provider approval | Block provider handoff as approval blocker; complete both lookups and the combined review. |
| Provider confirmation is absent, refused or pending | No upload, submission or update. Keep the prepared review pending in the selected provider's approval workflow; do not request a duplicate usage confirmation. |

## Noncanonical Boolean Values

If any supplied business flag uses a prepared value other than native Boolean
`true`/`false` or the lowercase text representation required by its loader
transport, stop validation. Identify the business field and required
`true`/`false` value. Do not treat a blank as false or infer intent from `Y`, `N`,
`1`, `0`, or a nonempty string. Cancel a pending load session before correcting
its source, then run fresh validation and obtain approval for the new preview.

## Preparation Failure

A missing or incomplete duplicate search, undisclosed matching candidates, or
a pending use-existing/create-new choice blocks populated create preparation.
Stop before generating or overwriting a populated workbook or preparing a
create payload. State the missing step and resume at the declared search or
choice node. A generic sample file is not proof that this check completed.

## Reuse and Create Decision Handling

A create match pauses for the user's explicit use-existing/create-new choice
with all matching business details displayed. Use-existing returns the selected
existing definition and stops without a create, update, populated artifact, or
load approval. Create-new confirmation resumes only the proposed new definition.
An unanswered choice cannot continue. Search-only matches also stop at their
result or selection node. Incomplete retrieval is unresolved, never no matches.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Input validation failure | The missing or invalid business field and the required correction. |
| Criteria search is blocked | The incomplete, unavailable, or ambiguous search condition and one safe corrective action. |
| Complete Summary is blocked | The missing or unverified business value, affected summary section, and one safe corrective action; do not disclose technical values. |
| Approval response for a validated ZIP | The completed business-only summary, a direct link to the exact validated ZIP immediately below it, and the approval request immediately below the link. |
| Provider operation failure | The affected business record, sanitized error response, and that no automatic retry occurred. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDEDEXPORT_FEATURE_BLOCKED | terminal | 65 | terminal | none | TDEDEXPORT_FEATURE_AVAILABILITY | stop | Feature availability is not enabled, unavailable, or failed; return the availability failure guidance without continuing export-definition activity. |
| TDEDEXPORT_PROVIDER_APPROVAL | step | 50 | execution_gate | ready->TDEDEXPORT_READY;blocked->TDEDEXPORT_APPROVAL_BLOCKED | TDEDEXPORT_ENFORCE_SUMMARY | stop | A valid business-only Complete Summary and Defaults Applied are displayed; provider execution and approval ownership remain unchanged. For Update require the combined usage review ready for display with the final preview. ready means handoff to the provider-owned approval process only; upload, submission and update still require its later contextual affirmative bound to the displayed review. |
| TDEDEXPORT_READY | terminal | 60 | terminal | none | TDEDEXPORT_PROVIDER_APPROVAL | stop | Input, criteria search, defaulting, and Complete Summary passed for handoff to the provider-owned approval process |
| TDEDEXPORT_INPUT_BLOCKED | terminal | 70 | terminal | none | TDEDEXPORT_VALIDATE_INPUT | stop | Input validation failed. |
| TDEDEXPORT_SEARCH_MULTIPLE_MATCHES | terminal | 80 | terminal | none | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | Multiple matching Time Device Export Data definitions were shown for user selection. |
| TDEDEXPORT_SEARCH_NO_MATCHES | terminal | 90 | terminal | none | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | No Time Device Export Data definition met every supplied search criterion. |
| TDEDEXPORT_AWAIT_DUPLICATE_CHOICE | terminal | 100 | terminal | none | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | A create request has a matching Time Device Export Data definition and awaits the user's use-existing or create-new choice. |
| TDEDEXPORT_SEARCH_BLOCKED | terminal | 110 | terminal | none | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | Criteria search is incomplete, unavailable, or ambiguous. |
| TDEDEXPORT_DEFAULTS_BLOCKED | terminal | 120 | terminal | none | TDEDEXPORT_APPLY_DEFAULTS | stop | Defaulting could not complete safely. |
| TDEDEXPORT_SUMMARY_BLOCKED | terminal | 130 | terminal | none | TDEDEXPORT_ENFORCE_SUMMARY | stop | Business-only Complete Summary requirements were not met. |
| TDEDEXPORT_APPROVAL_BLOCKED | terminal | 140 | terminal | none | TDEDEXPORT_PROVIDER_APPROVAL | stop | Provider approval gate is not ready. |
| TDEDEXPORT_USAGE_BLOCKED | terminal | 150 | terminal | none | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | Either profile-type lookup failed, is incomplete or cannot verify the selected identity and current effective date; no update is permitted. |
| TDEDEXPORT_USAGE_REVIEW_BLOCKED | terminal | 160 | terminal | none | TDEDEXPORT_ENFORCE_SUMMARY | stop | Combined profile usage and proposed update disclosure is incomplete; complete the review before provider approval. |
| TDEDEXPORT_PREPARATION_BLOCKED | terminal | 170 | terminal | none | TDEDEXPORT_PREPARATION_GATE | stop | Required search, disclosure, duplicate choice, or environment/input binding is incomplete; no populated create artifacts may be prepared. |
| TDEDEXPORT_SEARCH_MATCH | terminal | 85 | terminal | none | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | Search or read-only reuse returns one definition, or Create uses exactly one selected existing candidate. Return the verified existing business values and end preparation without create, update, or provider approval. |
