# Time Device Export Data Reference Lookups

## Source Basis

- Time Profiles Technical Design Document for FSCR, Confluence page 21722044713, read 2026-09-23.
- Developer-provided Time Device Export Data search requirements, 2026-09-23.


- User-provided and live-tested contracts, 27 October 2026: server-filtered Time Profile lookup by export Name and Time Device Profile lookup by export ID. Both use the current date in the active user timezone.

- Availability gate source: user-directed reuse of the Time Profiles verify_time_profile_feature_enabled contract in ../../../time-and-labor-foundation/time-profiles/ora-resource/ora_reference_lookups.md, 6 November 2026. This is a repository workflow requirement supplied by the user.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_time_profile_feature_enabled | Every Time Device Export Data request before definition search, usage lookup, validation, preview, approval, or provider handoff | Exact ProfileOptionName ORA_HXT_ENABLE_TIME_PROFILE, target environment, and authenticated current user | Delegate to /workforce-time-management/time-and-labor-common/manage-profile-options using skill hcm.workforce-time-management.time-and-labor-common.manage-profile-options; use the profile-options foundation route to read the effective profileValues resource first and, only when that value is unavailable, the exact siteProfileOptionValues child for the same ProfileOptionName | Profile option definition, enabled configuration, effective value for the authenticated current user, and exact site-level ProfileOptionValue when needed | Require the exact ProfileOptionName ORA_HXT_ENABLE_TIME_PROFILE and an effective current-user value of Enabled. When the effective value is unavailable, accept only an exact site-level ProfileOptionValue of Y for the same ProfileOptionName; do not accept a product-level value or an unverified site value. | Verified Time Device Export Data availability with evidence source | Stop only when the effective current-user value is not Enabled and the exact site-level value is not verified as Y. Show: “Time Device Export Data can’t continue because Enable Time Profile isn’t enabled for your user or at the site level. Ask your Time and Labor administrator to enable it, then start a new session. This task doesn’t change profile options.” |
| search_time_device_export_data_by_criteria | A user searches, an existing Time Device Export Data definition is updated, or a new definition is checked for a possible duplicate | Every user-provided business attribute. For create, Name followed by every supplied non-Name parent or supported child attribute when neither Name check finds a match. | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeDeviceExportDataDefinitions, following every response page until the collection is exhausted; retrieve item detail through GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeDeviceExportDataDefinitions/{TcdExpDataDefId} or follow a supported child link only when required to evaluate a supplied attribute | Every supplied parent attribute, TcdExpDataDefId, Name, Description, and supported child-resource attributes needed to evaluate supplied criteria | Name uses a case-insensitive contains match. Every other supplied attribute uses a normalized exact match. A candidate matches only when it satisfies every supplied criterion. For create, check exact Name first, then partial Name; only when neither finds a match evaluate every supplied non-Name attribute. | Sanitized matching Time Device Export Data business values; all matching candidates; selected complete record when applicable; duplicate-choice state for a matching create candidate | For search or update, show all matching candidates and request a selection when multiple match. If no candidate matches, state that no Time Device Export Data definition met every supplied criterion. For create, when any check finds a match, show it and wait for the user's choice to use it or create a new definition. Treat incomplete pages, unavailable details, or an unresolved supported child link as blocked; never infer an identity. |

| check_time_device_export_data_time_profile_usage | Every Update after exactly one existing definition is selected | Verified persisted Name and TcdExpDataDefId before proposed edits; selected environment; current date in active user timezone | GET {FA_HOST}/hcmRestApi/resources/latest/timeProfiles; effectiveDate={currentDate}; q=profileProperties.TimeDeviceExportName='{escapedCurrentName}'; fields=TimeProfileId,ProfileName;profileProperties:TimeDeviceExportDataId,TimeDeviceExportName; onlyData=true; limit=100; offset=0 | TimeProfileId, ProfileName, profileProperties.items.TimeDeviceExportDataId, profileProperties.items.TimeDeviceExportName, root and child pagination metadata | Server-side exact export Name filter is mandatory; verify every returned profile has a child association with the exact persisted Name and selected export ID. Do not replace the query with an unfiltered collection scan or local-only filtering. | All matching Time Profile business names; retain profile type and ID internally, selected export identity, effective date and complete pagination evidence | Multiple matches are valid. Zero matches means no current Time Profile usage only after complete retrieval. Missing, contradictory or incomplete association evidence blocks; never infer overall unused from this lookup alone. |
| check_time_device_export_data_device_profile_usage | Every Update after the Time Profile usage lookup completes | Same persisted export ID, environment and current date as the Time Profile lookup | GET {FA_HOST}/hcmRestApi/resources/latest/timeSetupProfiles; effectiveDate={currentDate}; q=workerTimeDeviceProfileProperties.TimeDeviceExportDataId={TcdExpDataDefId}; onlyData=true; limit=100; offset=0 | TimeProfileId, ProfileName, ProductArea and pagination metadata from the returned full records | Mandatory server-side export ID filter; accept only records with ProductArea TIME_DEVICE. The tested response need not expand workerTimeDeviceProfileProperties; do not treat its absence as an empty association. | All matching Time Device Profile business names; retain profile type and ID internally, selected export identity, effective date and complete pagination evidence | Multiple matches are valid. Zero matches means no current Time Device Profile usage only after complete retrieval. Missing names or IDs, unexpected profile type, failed requests or incomplete pagination block. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A Time Device Export Data request starts or resumes | Before any definition search, usage lookup, validation, preview, approval, or provider handoff, run verify_time_profile_feature_enabled through Time and Labor Common Manage Profile Options. Recheck when the target environment, authenticated user, or availability evidence changes. Continue only on the resolver’s verified enabled result. This task does not change profile options or authorize another execution route. |
| Update scope | Run both usage lookups after selecting exactly one persisted export-data definition and before preparing final update approval. Use the current persisted Name for the Time Profile filter and persisted ID for the Time Device Profile filter, including when a rename is proposed. Skip both for Create, read-only search and use-existing without an update. |
| Current effective date | Compute currentDate at execution in the active user timezone; format YYYY-MM-DD. Never hardcode a sample date or reuse a prior run date. Use the same date for both endpoints and every page. If the local date changes before submission, rerun both lookups, refresh disclosure and obtain fresh provider approval. |
| Shared client and query encoding | Route GET requests through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py, using REST-Framework-Version: 9. Supply effectiveDate, q, fields where declared, onlyData, limit and offset as separate --query arguments; URL-encode once through the client. Validate the persisted export ID as decimal digits, never arbitrary filter text. |
| Export Name quoting | Treat the persisted Name as data. Use a verified Fusion q string-literal escaping convention before surrounding it with single quotes; URL encoding alone is not literal escaping. If an apostrophe or other filter syntax cannot be represented using a verified convention, block this lookup with input validation failure; never concatenate an unescaped Name, guess escaping, broaden the search or omit the filter. |
| Independent complete pagination | For each endpoint start limit=100 and offset=0. Require items to be an array, hasMore to be Boolean, and returned limit to be a positive integer. Validate returned offset and count against the requested page and items. While hasMore is true advance offset by the returned limit, not item count. Reject empty nonfinal pages, repeated profile IDs across pages, nonadvancing offsets and malformed or failed pages. Stop only at hasMore=false. |
| Returned profile evidence | Require a nonempty ProfileName and TimeProfileId for every result. For timeProfiles require profileProperties.items to be an array with the projected association fields and no incomplete child coverage; reject missing or contradictory matching identity. Empty child items for a filtered parent are unresolved, not proof of unused. For timeSetupProfiles use the verified server filter and TIME_DEVICE type; no child expansion is required by this tested contract. |
| Combined usage result | Complete both searches before classifying overall usage. Return each profile once per profile type and ID; keep distinct profiles with identical names and keep the two types distinct. Mark used when either search has matches. Mark unused only when both completed searches have zero matches. Preserve partial findings internally if the other search fails, but block update rather than presenting partial usage as complete. |
| Review binding | Keep environment, persisted export identity, effective date, proposed changes, both lookup completion states and typed usage list bound to the provider review in memory. If target, selected identity, proposed changes or usage changes, invalidate confirmation and rerun both checks before redisplaying the review. Persist only sanitized diagnostics under the active project; do not write raw profile collections, protected IDs, payload snapshots or approval files. |
| Criteria search and duplicate check | Retrieve every page before evaluation. For search and update, compare every candidate against every user-provided business attribute as conjunctive criteria: Name case-insensitively contains; all other attributes normalized exact. Retrieve detail or follow a supported child link only when needed for a supplied attribute. |
| Search or update has multiple matches | Show all matching Time Device Export Data definitions and request one selection before an update is prepared. |
| Create duplicate decision | Check exact Name, then partial Name, then every supplied non-Name attribute only when neither Name check matches. If any check finds a match, show it and wait for the user's choice to use it or create a new definition. |
| Search needs no item detail | Evaluate the candidate from the paginated collection result. |
| Search needs item detail or a supported child attribute | Retrieve the item detail or follow the supported child link before evaluating the criterion. |

## Boolean Comparison and Result Values

For the five business flags, compare verified native Boolean values with their
canonical lowercase text `true`/`false` representation. Preserve explicit false
and distinguish null or omitted values from false. Do not use string truthiness
or accept an undocumented provider encoding as a Boolean. Display these flags
as `true`/`false` in candidate details and selected existing-record results.

## Search, Reuse, and Create Outcomes

Use the same operation-specific decision pattern as Time Device Event Mappings.
Retrieve every page and apply the existing comparison rules before emitting an
outcome. In a create duplicate check, stop at the first successful phase and
show every candidate from that phase. An empty non-Name criterion set produces
no equivalent-record match; it does not match every existing definition.

| Situation | Outcome | Required Behavior |
|---|---|---|
| Search or read-only reuse finds one definition | search-single | Show the existing definition and stop without preparing a create or update. |
| Search or read-only reuse finds several definitions | search-multiple | Show every match and request one selection. |
| Search or read-only reuse finds no definition | search-none | Report no matches after complete retrieval. |
| Update resolves one existing definition | update-single | Continue to both declared profile-usage checks before update preparation. |
| Update finds several or no definitions | update-multiple or update-none | Request one selection or report no matches; do not prepare an update. |
| Create finds an exact Name, partial Name, or equivalent non-Name match | create-match | Show every candidate from that phase and stop for use-existing/create-new choice. |
| No create-search phase matches | create-none | Report the completed no-match result, then continue through the preparation gate. |
| User explicitly chooses create-new after candidate disclosure | create-new-confirmed | Continue through the preparation gate with the proposed business values. |
| User selects exactly one existing candidate instead of creating | create-use-existing | Return that verified existing definition and end the create path. Do not default, generate populated artifacts, check update usage, or request load approval. |
| Parent or required child retrieval is incomplete or failed | unresolved | Block the workflow; never infer no matches or an existing identity. |

The original create request does not count as create-new confirmation after
matches are found. Reuse is not an update: proposed differences are not applied
to the existing record. If the user wants to change it, begin the explicit Update
path and complete its usage review and provider-owned approval.

Only `create-none` and `create-new-confirmed` may enter the populated-create
preparation gate. Its completed-search and disclosure checks remain mandatory
before populated workbook or payload preparation. Changed inputs or environment
invalidate the previous comparison and any duplicate choice.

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
| TDEDEXPORT_FEATURE_AVAILABILITY | decision | 5 | reference_lookup | enabled->TDEDEXPORT_VALIDATE_INPUT;not_enabled->TDEDEXPORT_FEATURE_BLOCKED;unavailable->TDEDEXPORT_FEATURE_BLOCKED;failed->TDEDEXPORT_FEATURE_BLOCKED | none | stop | Every request before definition search, usage lookup, validation, preview, approval, or provider handoff; run verify_time_profile_feature_enabled |
| TDEDEXPORT_SEARCH_EXPORT_DATA | decision | 20 | reference_lookup | search-single->TDEDEXPORT_SEARCH_MATCH;search-multiple->TDEDEXPORT_SEARCH_MULTIPLE_MATCHES;search-none->TDEDEXPORT_SEARCH_NO_MATCHES;update-single->TDEDEXPORT_CHECK_TIME_PROFILE_USAGE;update-multiple->TDEDEXPORT_SEARCH_MULTIPLE_MATCHES;update-none->TDEDEXPORT_SEARCH_NO_MATCHES;create-match->TDEDEXPORT_AWAIT_DUPLICATE_CHOICE;create-none->TDEDEXPORT_PREPARATION_GATE;create-new-confirmed->TDEDEXPORT_PREPARATION_GATE;create-use-existing->TDEDEXPORT_SEARCH_MATCH;unresolved->TDEDEXPORT_SEARCH_BLOCKED | TDEDEXPORT_VALIDATE_INPUT | stop | Search, read-only reuse, Create, or Update; use operation-specific outcomes and return a selected existing definition without mutation for reuse |
| TDEDEXPORT_CHECK_TIME_PROFILE_USAGE | step | 25 | reference_lookup | used->TDEDEXPORT_CHECK_DEVICE_PROFILE_USAGE;unused->TDEDEXPORT_CHECK_DEVICE_PROFILE_USAGE;not_applicable->TDEDEXPORT_APPLY_DEFAULTS;blocked->TDEDEXPORT_USAGE_BLOCKED | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | Update only: execute check_time_device_export_data_time_profile_usage with the selected persisted identity and current date; used or unused requires complete evidence. For read-only or use-existing without Update emit not_applicable. |
| TDEDEXPORT_CHECK_DEVICE_PROFILE_USAGE | step | 26 | reference_lookup | used->TDEDEXPORT_APPLY_DEFAULTS;unused->TDEDEXPORT_APPLY_DEFAULTS;blocked->TDEDEXPORT_USAGE_BLOCKED | TDEDEXPORT_CHECK_TIME_PROFILE_USAGE | stop | Update only: execute check_time_device_export_data_device_profile_usage with the same identity, environment and effective date; preserve both lookup results for combined usage review. |
