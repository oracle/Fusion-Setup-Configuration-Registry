# WorkDay Definitions Reference Lookups

## Source Basis

- Confluence page 22040252605, live REST describe evidence dated 2026-09-22.
- Confluence page 22040252607, UI static-option, edit, and delete eligibility behavior.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_earned_day_break_rule | Entries cross midnight and an earned-day assignment is selected | Verified WorkDay Definitions UI static options: ORA_HWM_START_DAY, ORA_HWM_STOP_DAY, ORA_HWM_SPLIT_START_TIME | Map exactly one selected constant: ORA_HWM_START_DAY to Based on entry start; ORA_HWM_STOP_DAY to Based on entry end; ORA_HWM_SPLIT_START_TIME to Split at midnight | EarnedDayBreakRule and verified business display label | Stop when the supplied value is not one of the three static options; do not call Common Lookups or REST |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_workday_definitions_by_text | A requester searches for a WorkDay Definition, a create request needs duplicate and naming checks, or an update or delete request needs a target selected by Name or Description | Name or Description search text; initial offset 0 | GET /hcmRestApi/resources/11.13.18.05/workDayDefinitions?fields=WorkDayDefinitionId,Name,Description,EarnedDayStartTime,EarnedDayBreakRuleName,EarnedDayBreakRule,IsEarnedNextDayFlag,EarnedBreakThreshold,DayStartTime,DayBreakerRuleName,DayBreakerRule,IsOvertimeNextDayFlag,IsProfileUsedFlag&orderBy=Name:asc&q=(Name like '%<search text>%' or Description like '%<search text>%')&limit=25&offset=<offset>. Start at offset 0 and increase offset by the returned-row count while hasMore is true. If no search result exists after every search page, repeat the request without q from offset 0 through every page to find and present the nearest Name or Description options | WorkDayDefinitionId; Name; Description; EarnedDayStartTime; EarnedDayBreakRuleName; EarnedDayBreakRule; IsEarnedNextDayFlag; EarnedBreakThreshold; DayStartTime; DayBreakerRuleName; DayBreakerRule; IsOvertimeNextDayFlag; IsProfileUsedFlag | Read every page. For update or delete, when exactly one returned Name equals the supplied Name, select it. For lookup/reuse, apply Reuse Assessment below before returning a reusable value. When more than one result matches the supplied Name or Description, present all matching business options and require requester selection. When no search result exists, read all pages and present nearest Name or Description options, then require selection or confirmation to create a new definition | Selected WorkDayDefinitionId retained internally; selected Name and Description; business-facing matching or nearest options | Do not choose the first row. When multiple matching or nearest options exist, show all options and ask the requester to select one. When no acceptable option is selected, ask whether the requester wants to create a new definition. Stop when pagination cannot be completed or the response omits the requested fields |
| verify_workday_definition_mutability | Update or delete is requested | WorkDayDefinitionId | GET /hcmRestApi/resources/11.13.18.05/workDayDefinitions/{WorkDayDefinitionId}?fields=WorkDayDefinitionId,Name,IsProfileUsedFlag | WorkDayDefinitionId; Name; IsProfileUsedFlag | Require exactly one item response with the requested opaque item key and IsProfileUsedFlag false | WorkDayDefinitionId; Name; IsProfileUsedFlag | Stop when the item is absent, cannot be read, has a different identity, or IsProfileUsedFlag is true |
| verify_saved_workday_definition | An authorized status or verification request confirms terminal success for the exact Create or Update submission, with zero failures and no error diagnostics | Selected environment, accepted submission, approved captured configuration, operation, and retained identity/baseline | Reuse find_workday_definitions_by_text through the existing shared REST client, including its documented projection and complete pagination. Use the approved saved/proposed Name for candidate retrieval, then enforce Successful Create and Update Readback below. No new endpoint or mutation. | Existing lookup fields, including identity, Name, Description, earned-day and overtime boundary attributes and applicable threshold | For Update, require the previously verified WorkDayDefinitionId even if Name changed. For Create, require the provider-returned identity when available; otherwise require exactly one exact approved Name and evidence from the pre-create search that this name was absent. Never accept a nearest-name candidate. Compare the saved business configuration with the approved effective configuration. | Verified saved values and per-field matched, mismatched, or unverified results; identity remains internal | Missing, ambiguous, incomplete, or unmappable saved values are unverified; report discrepancies without claiming verified completion or retrying a mutation. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A WorkDay Definitions search is requested | Use limit 25 and offset 0, order by Name ascending, and read every page before classifying zero, one, or multiple results. |
| A search returns one exact Name match | For update or delete, use that result as the selected target and retain its item key for the following item verification. For lookup/reuse, apply Reuse Assessment before selection. |
| A search returns multiple matching results | Present every matching business option and wait for requester selection; do not select the first row. |
| A search has no result after every page | Read every WorkDay Definitions page, present nearest Name or Description options, and ask the requester to select one or confirm creation of a new definition. |
| Update or delete is requested | Run verify_workday_definition_mutability before preview; do not rely on a stale table row or a name-only match. |
| The response reports IsProfileUsedFlag true | Block update and delete. |
| The item GET fails or returns an unexpected identity | Stop and request a valid existing definition item key; do not attempt a write. |

## Reuse Assessment

Source: WFM-81698 AC1 and user-approved reuse guidance, 23 October 2026.

Use the existing find_workday_definitions_by_text lookup, endpoint, projection, and pagination for lookup/reuse requests. Do not add a separate lookup. This assessment does not change update/delete target selection or their mutability checks; requested new settings need not match the saved settings of an update target.

1. Present every relevant exact and close-name result with Name, Description when populated, workday boundary, overnight-entry treatment, and overtime-day boundary. Include applicable clock times and current-day/next-day treatment using verified business labels. Translate the existing returned attributes only where their business meaning is established; an absent attribute or unresolved mapping is unknown, not false, midnight, or a match. Do not invent new response fields or a new request route.
2. Compare the saved settings with every boundary or overnight-treatment requirement the user supplied. An exact Name match alone does not establish suitability. Show matching settings and differences; do not recommend reuse when a supplied requirement conflicts or a relevant saved value is unresolved. Do not change the existing definition to make it suitable.
3. For exactly one exact-name result whose verified settings satisfy the supplied requirements, return its saved Name and configuration summary as the reusable lookup value. For a name-only request, show the saved configuration and ask the user to confirm reuse; do not invent missing business requirements or require create-only inputs.
4. When multiple candidates remain, show their configurations and require explicit selection; never select the first row. Close-name candidates also require explicit selection. Selection does not override a known configuration conflict: ask for clarification of the requirement before declaring suitability.
5. If no candidate is suitable, explain the absence or relevant configuration differences and ask whether the user wants to create a new definition. A failed or incomplete lookup is not proof that none exists. Offer the existing controlled creation path only; do not create or prepare a mutation automatically.
6. Return the confirmed saved Name as the reusable lookup value and retain its technical identity internally for downstream use. State that Work Pattern Template association and worker-assignment changes are separate activities; this lookup performs neither. Reuse does not require the definition to be unused by a profile; IsProfileUsedFlag protects update/delete only.

## Create Search Evidence and Naming Resolution

Every Create request, including a direct Create request, must use find_workday_definitions_by_text and Reuse Assessment before the creation proposal can pass its dependency gate. Reuse complete search evidence already collected in the same workflow for the same environment, reference, proposed name, and effective configuration. Do not repeat a completed search or creation confirmation solely because execution entered the Create path. Refresh evidence when the environment, reference, name, configuration, or known saved state changes, or completeness is uncertain. Record the source requirement, search scope and completeness, relevant candidate settings, suitability findings, selected name, and user decisions in the existing permitted project evidence; retain internal identities privately.

- Review exact and close-name results against the effective configuration, including applicable defaults. A suitable existing definition must be offered for reuse; do not prepare a duplicate. If reuse is confirmed, return its saved name and summary without a mutation. If reuse or suitability remains unresolved, stop for clarification.
- When the proposed name exists with different settings, show the business differences and request a distinct name. Suggest a meaningful name based on the supplied business purpose or boundary policy, without environment labels. Do not automatically rename, overwrite, or update the existing definition. Obtain acceptance of the proposed name and check it with the same lookup before continuing. A naming resolution is valid only after the accepted name has no conflicting existing match; confirmation does not authorize a duplicate name.
- Only a successful complete search can establish that no suitable candidate was found in the reviewed scope. An incomplete, failed, or ambiguous search blocks the proposal. Do not claim global functional uniqueness from a name-scoped search.
- After disclosing the search findings and resolving the name, require the user's explicit decision to prepare a new definition. Reuse a prior affirmative that followed the same findings and applies to the unchanged proposal; an initial Create request before those findings is not that decision. A changed name or configuration requires a decision covering the resolved proposal, not a repeated question when that decision has already been given. Creation intent does not replace the existing provider-owned final approval.

## Successful Create and Update Readback

The user-confirmed write contract (27 October 2026) always uses DayStartTime for
the active workday or overtime start-time input. EarnedDayStartTime in the read
projection does not authorize writing that attribute or substituting it for
DayStartTime. Keep write normalization and saved-state interpretation separate.
Retain both returned time values with the existing verification evidence and
apply only a verified branch-specific business mapping. If the values disagree
and that mapping is unresolved, report the saved workday or overtime boundary as
unverified; do not infer a persistence failure from one field alone or generate a
corrective write to the other field. This clarification adds no read route,
automatic retry, or change to the current-day/next-day flag contract.

This is a post-submission status/verification activity, not part of the pre-approval task graph. Preserve the existing provider-owned approval and initiation flow. An accepted initiation is not successful completion. Do not automatically poll or perform readback immediately after submission. On a user-requested status or verification check, first use the existing core.data-loader status provider for the exact accepted submission and environment. Invoke verify_saved_workday_definition only after it reports terminal success, zero failures, and no error diagnostics. Active, failed, partial, uncertain, or unavailable status does not authorize this successful-operation readback. Delete is outside this contract.

Before submission, retain the approved effective configuration, applicable business-field mappings, exact environment, and selected identity in permitted execution evidence. For Update, retain the verified before-state and the explicitly changed fields, with omitted fields preserved. This evidence supports comparison only and must not replace or modify the provider's immutable approved content.

Compare these saved settings with the approved effective configuration:

- Name and Description, including intentional absence when supported by the selected contract.
- Workday boundary: midnight or the supplied non-midnight clock time and applicable day relationship.
- Whether entries cross midnight and the applicable assignment method: entry start, entry end, or split at midnight; include the approved applicable threshold.
- Overtime-day boundary: midnight or the supplied non-midnight clock time and applicable current-day/next-day choice.

Use the documented returned attributes and verified mapping to business meaning. Do not assume that UI input flags are returned by the API, invent a mapping, infer midnight from a missing attribute, or confuse earned-day and overtime boundaries. If a required saved setting cannot be established from the existing projection and verified mapping, report that setting as unverified and stop short of verified completion. Preserve false and zero during comparison; missing projected fields do not prove null. Do not compare inapplicable fields as though they were required.

For Update, verify both requested changes and retained applicable settings against the approved baseline; use the retained identity rather than the old Name to identify a renamed record. For Create, an exact name without the required identity or pre-create absence evidence is insufficient attribution. No selection or user confirmation may turn an ambiguous readback into verified success.

Preserve the provider status report unchanged. Add a separate business-facing saved-configuration verification result. Report verified success only when every applicable approved setting matches. Otherwise identify each mismatched or unverified business setting, its approved value, and the saved value when known. Distinguish a successful load from an unverified or mismatched configuration. Record sanitized readback evidence using existing project persistence. Do not repair, recreate, retry, change associations, or add automatic polling.

## Value Set Resolution Delegation

Source: developer routing directive, 5 November 2026.

| Situation | What Happens |
|---|---|
| A selected task step requires Value Set definition or allowed-value resolution | Delegate resolution to hcm.workforce-time-management.time-and-labor-common.manage-value-sets at pillars/hcm/workforce-time-management/time-and-labor-common/manage-value-sets/SKILL.md. The consuming task must not invoke the underlying core Value Set provider directly |
| The delegated resolution is prepared | Supply the exact source-backed ValueSetCode, requested read-only resolution scope and active target environment. Follow the common task's identifier resolution, supported operations, prerequisites and error handling; retain returned identity and evidence without deriving resource IDs from codes |
| Resolution is absent, ambiguous, unsupported or unavailable | Stop the dependent step and report the unresolved Value Set and safe next action. Do not invent a code, call a core provider or REST endpoint as a fallback, or create or change a Value Set to satisfy the dependency |
| No Value Set resolution is required, or a task has a distinct documented time-attribute data-source or ValuesList lookup | Do not add a generic Value Set prerequisite. Preserve the task-specific lookup and value mapping; do not redirect a time-attribute LOV merely because its metadata includes ValueSetId or ValueSetCode. Existing release, capability, execution-route and approval gates remain binding; this delegation does not enable a missing route or authorize a write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WDD.SEARCH_UPDATE_DEFINITION | decision | 13 | reference_lookup | selected->WDD.VERIFY_MUTABILITY;selection_required->WDD.HANDLE_LOOKUP_ISSUE;unresolved->WDD.HANDLE_LOOKUP_ISSUE | WDD.VALIDATE_INPUT | stop | An update request needs a WorkDay Definition selected by Name or Description |
| WDD.SEARCH_DELETE_DEFINITION | decision | 14 | reference_lookup | selected->WDD.VERIFY_DELETE_MUTABILITY;selection_required->WDD.HANDLE_LOOKUP_ISSUE;unresolved->WDD.HANDLE_LOOKUP_ISSUE | WDD.VALIDATE_INPUT | stop | A delete request needs a WorkDay Definition selected by Name or Description |
| WDD.VERIFY_MUTABILITY | decision | 15 | reference_lookup | mutable->WDD.RESOLVE_CHANGE_EARNED_RULE;profile_used->WDD.HANDLE_MUTABILITY_BLOCKER;unresolved->WDD.HANDLE_LOOKUP_ISSUE | WDD.SEARCH_UPDATE_DEFINITION | stop | Update is requested |
| WDD.VERIFY_DELETE_MUTABILITY | decision | 16 | reference_lookup | mutable->WDD.ENFORCE_DELETE_DESIGN;profile_used->WDD.HANDLE_MUTABILITY_BLOCKER;unresolved->WDD.HANDLE_LOOKUP_ISSUE | WDD.SEARCH_DELETE_DEFINITION | stop | Delete is requested |
| WDD.RESOLVE_CREATE_EARNED_RULE | decision | 17 | evaluate_result | resolved->WDD.APPLY_CREATE_DEFAULTS;not_applicable->WDD.APPLY_CREATE_DEFAULTS;invalid->WDD.HANDLE_INPUT_ISSUE | WDD.VALIDATE_INPUT | stop | A create request uses the midnight-crossing assignment branch |
| WDD.RESOLVE_CHANGE_EARNED_RULE | decision | 18 | evaluate_result | resolved->WDD.APPLY_CHANGE_DEFAULTS;not_applicable->WDD.APPLY_CHANGE_DEFAULTS;invalid->WDD.HANDLE_INPUT_ISSUE | WDD.VERIFY_MUTABILITY | stop | An update request uses the midnight-crossing assignment branch |
| WDD.SEARCH_CREATE_DEFINITION | decision | 22 | reference_lookup | reviewed->WDD.CONFIRM_CREATE_INTENT;unresolved->WDD.HANDLE_LOOKUP_ISSUE | WDD.APPLY_CREATE_DEFAULTS | stop | Use existing find_workday_definitions_by_text or valid same-workflow evidence under Create Search Evidence and Naming Resolution |
