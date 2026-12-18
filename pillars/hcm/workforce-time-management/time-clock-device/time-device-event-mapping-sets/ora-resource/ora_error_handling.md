# Time Device Event Mapping Set Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Enable Time Profile is not enabled or its availability cannot be verified | Stop before Mapping Set activity. Show: “Time Device Event Mapping Sets can’t continue because Enable Time Profile isn’t enabled for your user or at the site level. Ask your Time and Labor administrator to enable it, then start a new session. This task doesn’t change profile options.” For a failed or ambiguous read, also identify the sanitized auth/authz, transport/environment, or Fusion API failure and unresolved evidence; do not describe a read failure as proof that the option is disabled. Do not validate or prepare configuration, search Mapping Sets, check usage, preview, request approval, or hand off to a provider; do not change profile options or substitute another route. |
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| Name is missing or empty | Stop and request Name |
| Mappings is missing, empty, or contains an entry without MappingId | Stop and request one or more Event Mappings |
| A supplied MappingId cannot be resolved exactly once | Stop and report the affected MappingId values; do not prepare a create request |
| A create has a blank, nonnumeric, or different MappingSetId on a child mapping | Block preview and import preparation. Generate one unique numeric local MappingSetId and repeat it exactly on the parent and every new child mapping. |
| An update has no verified persisted MappingSetId or an existing child relationship has no verified MappingSetDetailId | Stop before update. Read the selected parent with expand=all; do not infer a parent ID from Name or a child relationship ID from MappingId. |
| A later Fusion create request fails | Stop before retrying, retain sanitized diagnostics, and require review of the failure before another attempt |
| Complete Summary cannot be formed solely from verified structured business values | Return to validation, lookup resolution, or defaulting; do not request provider approval. |
| Complete Summary or Defaults Applied is missing, incomplete, technical, or not displayed immediately before approval | Return to summary generation; do not enter the provider-owned approval process. |
| A validated ZIP archive is prepared but its direct link is omitted from the approval response | Return to the approval-artifact disclosure gate. Display the business-only Complete Summary and Defaults Applied, then a direct link to the exact validated ZIP and the approval request; do not upload the archive before that response is shown. |
| A criteria search cannot retrieve every page, evaluate a supplied supported child attribute, or produce an unambiguous required selection | Stop before preview; do not infer an identity or treat a partial result as no match. |
| Current Time Profile usage is unknown, incomplete, stale, or cannot be verified | Stop the update before approval or submission. Classify an undocumented usage contract as catalog mismatch, read failures by their auth/authz, transport/environment, or Fusion API cause; never report unused from missing evidence. |
| Update usage has not been shown or explicit confirmation is absent, refused, pending, or invalidated | Stop before upload, submission, or update; classify as approval blocker. Show the verified usage and proposed changes, then obtain current contextual confirmation through the provider-owned approval workflow. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Input validation failure | The missing or invalid field and the required correction |
| Mapping lookup failure | The MappingId values that did not resolve exactly once |
| Parent-child ID failure | The missing, mismatched, or unresolved parent or child ID and the required correction |
| Fusion create failure | The operation, affected record identity, sanitized error response, and that no automatic retry occurred |
| Complete Summary is blocked | The missing or unverified business value, affected summary section, and one safe corrective action; do not disclose technical values. |
| Approval response for a validated ZIP | The completed business-only summary, a direct link to the exact validated ZIP immediately below it, and the approval requirement |
| Criteria search is blocked | The incomplete, unavailable, or ambiguous search condition and one safe corrective action. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDEMSET_FEATURE_BLOCKED | terminal | 95 | terminal | none | TDEMSET_FEATURE_AVAILABILITY | stop | Feature availability is not enabled, unavailable, or failed; return the availability failure guidance without continuing Mapping Set activity. |
| TDEMSET_PROVIDER_APPROVAL | step | 80 | execution_gate | ready->TDEMSET_READY;blocked->TDEMSET_APPROVAL_BLOCKED | TDEMSET_ENFORCE_SUMMARY | stop | A valid business-only Complete Summary and Defaults Applied are displayed; provider execution and approval ownership remain unchanged. For Update, require completed TDEMSET_REVIEW_UPDATE_USAGE and explicit confirmation after disclosure of current Time Profile usage and proposed changes, bound to the unchanged environment, set, usage, and artifact. Missing or refused confirmation emits blocked; do not upload, submit, or update. |
| TDEMSET_READY | terminal | 90 | terminal | none | TDEMSET_PROVIDER_APPROVAL | stop | Input, criteria search, parent-child relationship, Event Mappings, defaults, and Complete Summary passed for handoff to the provider-owned approval process |
| TDEMSET_INPUT_BLOCKED | terminal | 100 | terminal | none | TDEMSET_VALIDATE_INPUT | stop | Input validation failed |
| TDEMSET_SEARCH_MULTIPLE_MATCHES | terminal | 110 | terminal | none | TDEMSET_SEARCH_MAPPING_SETS | stop | Multiple matching Mapping Sets were shown for user selection |
| TDEMSET_SEARCH_NO_MATCHES | terminal | 120 | terminal | none | TDEMSET_SEARCH_MAPPING_SETS | stop | No Mapping Set met every supplied search criterion |
| TDEMSET_AWAIT_DUPLICATE_CHOICE | terminal | 130 | terminal | none | TDEMSET_SEARCH_MAPPING_SETS | stop | A create request has a matching Mapping Set and awaits the user's use-existing or create-new choice |
| TDEMSET_SEARCH_BLOCKED | terminal | 140 | terminal | none | TDEMSET_SEARCH_MAPPING_SETS | stop | Criteria search is incomplete, unavailable, or ambiguous |
| TDEMSET_PARENT_BLOCKED | terminal | 150 | terminal | none | TDEMSET_RESOLVE_EXISTING_PARENT | stop | Existing Mapping Set could not be resolved |
| TDEMSET_RELATION_BLOCKED | terminal | 160 | terminal | none | TDEMSET_VALIDATE_PARENT_CHILD_IDS | stop | Parent-child IDs are invalid or unresolved |
| TDEMSET_MAPPING_BLOCKED | terminal | 170 | terminal | none | TDEMSET_RESOLVE_MAPPING_IDS | stop | Event Mapping lookup did not resolve |
| TDEMSET_DEFAULTS_BLOCKED | terminal | 180 | terminal | none | TDEMSET_APPLY_DEFAULTS | stop | Defaulting could not complete safely |
| TDEMSET_SUMMARY_BLOCKED | terminal | 190 | terminal | none | TDEMSET_ENFORCE_SUMMARY | stop | Business-only Complete Summary requirements were not met |
| TDEMSET_APPROVAL_BLOCKED | terminal | 200 | terminal | none | TDEMSET_PROVIDER_APPROVAL | stop | Provider approval gate is not ready |
| TDEMSET_PROFILE_USAGE_BLOCKED | terminal | 210 | terminal | none | TDEMSET_CHECK_PROFILE_USAGE | stop | Current Time Profile usage contract or complete verified usage is unavailable; resolve the authoritative lookup contract before resuming |
| TDEMSET_UPDATE_REVIEW_BLOCKED | terminal | 220 | terminal | none | TDEMSET_REVIEW_UPDATE_USAGE | stop | Current Time Profile usage or update impact disclosure is incomplete |
