# Manage Calendar Events Design Enforcement

## Source Basis

- User-approved deletion policy: block and list affected Calendars until memberships are removed separately. Existing task provider owns validation, approval and writes; deleting an Event never authorizes removing its memberships.

- Developer-provided half-day selection rule: select the half-day option when the event should divide an elapsed work schedule into two parts.

- Developer-requested pre-update event and Calendar impact assessment, with business-facing changes presented before provider-owned approval

- Developer request for Calendar Event partial search and exact/close matches before creating either a Calendar Event or a Calendar

- Developer-requested Calendar search with exact/close candidates and membership differences, 2026-10-15

- User-Facing Value Resolution Policy, user-provided authoring source, received 11 August 2026
- Manage Calender Events Test Technical Design Document for FSCIR, Confluence page 21472672490, version 3
- calendar-events-ui-rest-mapping.md, developer-provided attachment
- Workforce Scheduling Common Manage Common Lookups routing and lookup type, user-provided request
- Complete Summary and provider-owned approval handoff, user-provided request
- Working Event and Allow shifts behavior, user-provided clarification
- Calendar flow UI and payload, user-provided request

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Classification gate | Classify every value intended for a user-facing response as business-facing or internal |
| 2 | Resolution gate | Resolve each internal value privately from the highest-priority reliable source available |
| 3 | Meaning gate | Evaluate conditions and recommendations using the verified business meaning |
| 4 | Presentation gate | Present only verified labels, business names, meanings, descriptions, user-facing field labels, and intentionally displayed business codes |
| 5 | Sanitization gate | Confirm that no unresolved value, internal identifier, implementation detail, or real identifier in a technical URL remains |
| 6 | Complete Summary | Generate the required business-only summary from verified structured values after validation, lookup resolution, defaulting, and design enforcement, then hand off to the unchanged provider-owned approval process |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Profile-option resolution is required | Blocker | | The consumer bypasses the Workforce Scheduling Manage Profile Options provider | Invoke hcm.workforce-scheduling-management.workforce-scheduling-common.manage-profile-options with the documented profileOptionCode only. Do not call core.fusion-api.apps-common.profile-options or profile-option REST endpoints from this consumer. Stop on missing or unresolved provider evidence. | No |
| Every Calendar Event and Calendar operation | Error | verify_calendar_event_feature_enabled | Feature availability is disabled or not verified; an explicit disabled effective value cannot be overridden with Site fallback | Stop before searches, configuration reads, source preparation, preview or mutations. Use the shared provider's exact option and evidence scope; do not infer enablement from earlier successful operations. Request administrator verification and a new Fusion session. Never change profile values as part of this task. | No |
| Creating a Calendar Event or explicitly changing its half-day treatment | Error |  | The requirement states that the event should divide an elapsed work schedule into two parts but Half day for elapsed work schedules is not selected, or the proposed selection conflicts with the stated intent | Select Half day for elapsed work schedules when the stated event purpose is to divide an elapsed work schedule into two parts. If intent is unclear or conflicts with an explicit selection, ask the user to clarify before approval; do not silently override it. Do not infer this purpose from event duration, name, or All Day alone. Preserve existing half-day treatment during unrelated updates. Include the resolved selection in the Complete Summary; if it changes values already used for duplicate discovery or update impact, repeat those checks before approval. | Yes |
| Existing Calendar Event update | Error | read_calendar_event_update_state | No explicit update intent, no verified baseline, unintended defaulted changes, or an incomplete affected-Calendar assessment | Apply Update Impact Assessment rules before update preview. Preserve omitted values, except for the documented Allow shifts update default when Working Event is explicitly enabled and Allow shifts is omitted. Present all changed fields and every directly affected Calendar; never update linked Calendars implicitly. | No |
| Existing Calendar or membership update | Error | read_calendar_update_state | No explicit update intent, unavailable baseline, ambiguous additions/removals, duplicate membership additions, or unrequested changes | Apply Update Impact Assessment rules. Compare current/proposed configuration and membership, omit already-present additions from writes, and require the existing approval process for the exact change set. | No |
| Event search results are presented | Error | find_calendar_event_candidates | The response hides close matches, differences, unresolved fields, or incomplete retrieval | Show exact-for-supplied-criteria and close results separately with verified business values, match reasons, and differences. Explicitly distinguish a search match from an exact same-values create duplicate. | No |
| Calendar Event creation is requested | Error | find_calendar_event_candidates | Broad discovery is incomplete, an exact same-values duplicate exists, or plausible candidates remain unresolved | Apply Create Comparison Rules and return every exact and close match, even when an exact match exists. Ask the user to select an existing exact event for reuse; no duplicate create. If only close candidates exist, require a reuse-or-distinct-create decision with visible differences. No matches permits the existing creation preview and provider approval. | No |
| Calendar creation is requested | Error | fetch_calendar_event_membership | Broad Calendar discovery or candidate membership retrieval is incomplete, an exact duplicate exists, or membership suitability is unresolved | Return every exact and close Calendar with dates and membership differences. Require selection for reuse; do not add events already present. If only close candidates exist, confirm reuse or a distinct create. Missing membership requires a separately approved update, never an implicit change during search or reuse. | No |
| Any create discovery decision is made | Error |  | Search is treated as approval, existing configuration is silently changed, or a no-match conclusion is based on truncated results | Keep search results outside the mutation Complete Summary. Reuse returns a verified existing object without mutation; creation still passes the unchanged summary and provider-owned approval. Preserve sanitized evidence and repeat checks after material input changes. | No |
| Calendar search results are presented | Error | fetch_calendar_event_membership | A candidate is labeled exact or suitable despite incomplete retrieval, unresolved comparison, or hidden membership differences | Present business name, description, dates, match classification and reasons, matching/missing/additional events, supplied treatment differences, and search scope. Use Calendar Search Comparison Rules. Disclose incomplete results separately; never interpret missing evidence as empty membership. | No |
| A Calendar search candidate is proposed for reuse | Error | find_calendar_candidates | A candidate is automatically selected, changed, or assigned events based on a close match | Ask the user to confirm the intended Calendar. Search performs no mutations and grants no approval; any subsequent creation, update, or membership change must use the existing workflow and provider approval. | No |
| Any user-facing response | Error |  | A lookup value, enumeration, record key, REST key, internal object or attribute name, service alias, endpoint identifier, finder value, bind value, or other implementation-only value would be exposed | Resolve the value privately and present only its verified business label, name, meaning, or description | Yes |
| A user supplied an internal value | Error |  | Confirmation, explanation, or recommendation repeats the raw value | Accept the value only as private processing input, verify its business meaning, and use only that meaning in the response | Yes |
| Both an internal value and display label were supplied | Error |  | The pair was not verified as one selection, or a conflict message would disclose the internal value | Verify the pair; when inconsistent, report inconsistent selection information using business language only | Yes |
| An internal value cannot be resolved | Error |  | The response guesses a label, exposes the raw value, or recommends an action based on it | Mark the selection unresolved or incomplete and request the displayed label or relevant lookup information | No |
| A field or attribute is mentioned to the user | Error |  | An internal field name is used when a verified user-facing label exists | Use the verified label; otherwise describe the field by business purpose without exposing the internal name | Yes |
| A code is proposed for display | Error |  | The UI does not explicitly present it as a meaningful business field, or it is only a lookup, enumeration, database, or implementation identifier | Omit it unless UI evidence confirms an intentionally displayed business code under a user-facing label | Yes |
| A technical URL is shown | Error |  | The URL contains a real record or implementation identifier | Replace the value with a descriptive placeholder such as `{RECORD_IDENTIFIER}` | Yes |
| Final response construction | Error |  | A recommendation uses unresolved or implementation-only values, an internal code-to-label mapping is exposed, or the response requires implementation knowledge | Resolve first, reason second, and present only the business meaning | Yes |
| Working event is selected and Allow shifts is explicitly deselected | Info |  | The default was incorrectly reapplied over the explicit selection | Preserve the explicit Not selected value; the Selected default applies only when Allow shifts was not explicitly set | Yes |
| A calendar-event write is proposed | Error |  | Read-only target describe evidence, exact date-time contract, preview, or current approval is absent | Complete the separate writable workflow; do not submit from ora-resource guidance | No |
| A calendar-event category is resolved | Error | resolve_calendar_event_category | Calendar Events directly invokes a Common Lookup REST endpoint or the provider cannot return one active selectable category | Delegate category resolution to Manage Common Lookups with LookupType=PER_CAL_EVENT_CATEGORY and use only its provider-returned LookupCode for the request | No |
| A provider-owned approval is about to begin | Error |  | The Complete Summary is absent; is not generated only from verified structured values; omits a user-provided business value or an actually applied default; includes blank, unused, metadata-only, diagnostic, or technical information; or presents a populated child record without business labels | Regenerate the Complete Summary using the required business-only format, then continue to the unchanged provider-owned approval process | Yes |
| A calendar is created or updated | Error |  | Calendar name or start date is missing | Supply the missing Calendar-page value | Yes |
| Calendar events are added | Error | resolve_calendar_events_for_calendar | A selected event is not uniquely available, or the proposed write still contains an already-associated event as a new addition | Resolve selection and exclude already-present additions after baseline verification; show them as retained membership in the update impact | No |
| Calendar event category filtering is used | Error | resolve_calendar_event_category_filter | The event category is not one active selectable category, or its private filter value is used as a user-facing value | Resolve one category, use its business meaning in the response, and use the private value only for filtering | No |
| An explicit field clear reaches the existing execution-provider handoff | Error | | The named clear is omitted, defaulted, replaced by empty text, false, zero, or the text null; or the Data Loader source does not preserve the exact #NULL string required by ora_input_validation.md | Preserve semantic null in the requested change set and use the source-defined #NULL string for the existing Data Loader DAT route. Keep the source field present and the marker unchanged through provider capture and serialization. Do not switch routes, invent another marker, add a direct REST mutation, or modify an approved artifact. Preserve provider-owned approval and deferred in-memory DAT generation; no pre-approval DAT artifact is required. | Yes |
| A preview includes an explicit field clear | Error | | The proposed removal is hidden by blank/null summary suppression or its current value is unverified | Show the business field and Current Value to Clear in the task's existing preview/comparison structure. Show Not configured only when the verified current value is absent. Clear is a meaningful business operation, not an unused null to suppress; keep it visible in the Complete Summary. It is not a default. Preserve the existing provider-owned approval gate. | Yes |
| The task's existing post-success verification evaluates an approved clear | Error | | The saved value is still populated or null cannot be confirmed from the existing authoritative readback | Require the returned field to be null or explicitly absent under an already documented provider null-response contract. A missing projected attribute is not proof of null. Report any mismatch or unavailable verification; do not claim the value was cleared. Do not add polling or a new read route. | No |
| A request seeks to bypass an existing operation or field restriction | Blocker | | A restricted update, clear, field removal, or deletion is requested, or an applicable product restriction is failed, skipped, unevaluated, or marked overridden | Enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, on the requested operation and provider-captured data. Explicit approval, user-precedence claims, waiver requests, readiness overrides, and generic Data Loader validation waivers do not satisfy this gate or authorize policy changes. Return blocked; stop before preparation, approval preview, or submission. Correcting the request to comply is allowed; waiving the restriction is not. | No |

## User-Facing Resolution Source Order

| Priority | Verified Source | Required Use |
|---|---|---|
| 1 | Display label supplied with the selected value | Use after confirming that it represents the selected value |
| 2 | Name, Meaning, DisplayName, Label, or Description attribute | Use the verified display attribute, not its internal key |
| 3 | Active list of values or selection provider | Resolve against the active selectable result |
| 4 | Configured value and display attributes | Use the configured display attribute after verifying the mapping |
| 5 | Verified lookup-service result | Resolve privately and retain only sanitized evidence for the response |
| 6 | Verified REST response display attribute | Use a documented display attribute from the selected record |
| 7 | Verified metadata definition | Use the documented user-facing label or meaning |
| 8 | Verified static value-to-label mapping | Use only a checked and current mapping |
| 9 | Checked-in application source | Use only when higher-priority sources are unavailable and the mapping is explicit |

Do not derive a label by removing prefixes, replacing underscores, changing
capitalization, expanding abbreviations, or comparing similar internal values.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_calendar_event_feature_enabled | Before every Calendar Event or Calendar request | Verified availability for the exact option and evidence source; Site fallback is not proof of current-session effectiveness | ora_reference_lookups.md |
| read_calendar_event_update_state | Before event update impact assessment | Verified existing event, baseline, and explicit proposed changes | ora_reference_lookups.md |
| read_calendar_update_state | Before Calendar update impact assessment | Verified Calendar baseline and complete current/proposed membership | ora_reference_lookups.md |
| find_calendar_event_candidates | Event search or before event creation | Complete candidates and exact/close/unresolved comparisons against requested or effective create values | ora_reference_lookups.md |
| find_calendar_candidates | Read-only Calendar search | Verified candidates, search scope, and completeness | ora_reference_lookups.md |
| fetch_calendar_event_membership | Calendar candidate comparison | Verified membership and comparison evidence for each candidate | ora_reference_lookups.md |
| resolve_calendar_event_category | Before preview or mutation handoff when a calendar-event category is selected or defaulted | One active selectable category from hcm.workforce-scheduling-management.workforce-scheduling-common.manage-common-lookups using LookupType=PER_CAL_EVENT_CATEGORY; provider-returned LookupCode and receipt-only Meaning | ora_reference_lookups.md |
| resolve_calendar_event_selector | Before calendar-event selection when the Calendar-page event picker is used | One active selectable event-picker type | ora_reference_lookups.md |
| resolve_calendar_event_category_filter | Before calendar-event retrieval when the selected event type exposes Event Category | One active selectable category and its private filter value | ora_reference_lookups.md |
| resolve_calendar_events_for_calendar | Before preview or mutation handoff when calendar events are added | Every selected event's verified business name and private child-record identifier | ora_reference_lookups.md |

## Update Impact Assessment

| Applies When | What Must Happen |
|---|---|
| Constructing proposed update values | Start from verified saved business values and apply explicitly requested changes plus the documented Allow shifts default when Working Event is explicitly enabled and Allow shifts is omitted. All other omitted fields retain their current value; unrelated create-time defaults must not reset existing settings. Resolve category selections privately and validate the resulting full date range and treatment. An intentional clear must be explicit and valid under the target update contract. |
| Assessing an event change | Show event name/code, each changed field's current and proposed business value, and all directly associated Calendar names/dates from the complete dependency scan. Explain that those Calendars reference this same event and may be affected by its changed dates, category, description, or treatment. Show an informational review flag when proposed event dates extend outside a linked Calendar's recorded range; do not invent an Oracle rejection rule or silently change Calendar dates. |
| Assessing a Calendar change | Show Calendar name, each changed configuration field's before/after values, retained events, requested additions, requested removals, and already-present additions that will be skipped. Name the affected events and their dates. Explain that adding/removing membership changes association, not the shared Event definition; changing the shared Event requires its own explicit update and assessment. Missing requested removals are already absent, not permission to remove another record. |
| Explaining impact boundaries | State the environment and authorized retrieval scope in business terms. Do not claim organization-wide completeness when access is restricted or unknown. Worker coverage, rule-based applicability, generated schedules, absences, and time-card recalculation are not assessed by direct membership retrieval; identify them as external review needs when relevant, never as verified unaffected. An explicitly required broader dependency scope that cannot be inspected blocks update. |
| Presenting the assessment | Present a separate business-only Update Impact Assessment before the existing Complete Summary and provider-owned approval. Include before/after values, affected Calendars/events, membership differences, and applicable review limitations. Keep IDs, API paths, raw payloads, and diagnostics out of the business report. Do not add an extra approval prompt; the existing provider confirmation covers the assessed exact change set. |
| Changed evidence or proposal | Keep baseline, proposed changes, affected associations, and sanitized evidence bound to the pending preview in permitted runtime state. A material input change, refreshed baseline difference, changed membership, environment change, or resumed stale assessment invalidates it; repeat the reads and assessment and obtain fresh provider approval. The assessment is not a lock or a guarantee against concurrent edits. |
| No effective change | If requested fields already equal saved values and membership additions/removals are already satisfied, return a no-change result with verified business details. Submit no update and do not claim that a mutation occurred. |

## Event Deletion Impact Assessment

| Applies When | What Must Happen |
|---|---|
| Deleting a saved Event | Use the verified target and complete Event deletion dependency scan. If any Calendar references the Event, block before a deletion preview and list every affected Calendar with dates and the retained Event membership. Require a separate explicit membership-removal request and its approval. Never automatically detach memberships, delete Calendars, or assume cascade behavior. |
| Incomplete dependency evidence | Block even when no references were found in the available subset. State the authorized environment and scope and identify incomplete retrieval; do not claim organization-wide absence when access completeness is unknown. The existing direct-membership scan does not assess worker applicability or downstream schedule, absence or time-card effects. |
| No Calendar references remain | Present a separate Deletion Impact Assessment identifying the Event, code, dates, treatment, complete checked scope and zero direct Calendar references. Explain that the operation deletes the Event definition, not merely its association. This policy is evaluated from the named Fusion lookup evidence; it is not inferred Oracle cascade behavior. |
| Provider handoff for deletion | Use the existing core.data-loader deletion workflow only after its live metadata, target contract, source and identity validation pass. The source must select only the verified existing Event for deletion, with no Calendar or membership changes. Do not turn this resource guidance into a direct REST write or a payload template. Show the Complete Summary with Operation: Delete Calendar Event and saved business details, then obtain the provider-owned preview approval. Readiness is not execution success. |
| Evidence changes before approval | A changed target, environment, membership, proposal or expired session invalidates the pending deletion preparation. Refresh target and dependency evidence before a new preview. A previously blocked deletion cannot resume merely on a claim that memberships were removed; verify them again. |

## Complete Summary Contract

Always generate the Complete Summary only after validation, lookup resolution, defaulting, and design enforcement have succeeded. Build it solely from verified structured values. Keep technical values internally for validation and provider execution.

- Include every user-provided business value and every default that was actually applied.
- Place actually applied defaults only in Defaults Applied.
- Omit blank, null, unused, and metadata-only values. Add a populated child section only when it has values, and use business labels for its records and values.
- Render resolved identifiers as business display names, resolved codes as verified business meanings, Boolean values as Selected or Not selected, Enabled or Disabled, or Yes or No, and statuses as business-friendly values such as Draft or Submitted.
- Never put IDs, codes, keys, internal identifiers, opaque links, request identifiers, fingerprints, REST or API details, import-file details, resolver names, rule identifiers, task-node names, internal statuses, diagnostics, warnings, or technical notes in the summary.

Use this exact user-facing structure and no additional user-facing content:

## Complete Summary

| Business Setting | Selected Value |
|---|---|
| <business label> | <verified business display value> |

## Defaults Applied

| Business Setting | Default Applied |
|---|---|
| <business label> | <verified default display value> |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCE.ASSESS_DELETE_IMPACT | decision | 73 | design_enforcement | clear->MCE.DELETE_SUMMARY;referenced->MCE.DELETE_REFERENCED;blocked->MCE.HANDLE_ERROR | MCE.FETCH_DELETE_MEMBERSHIP | stop | Apply Event Deletion Impact Assessment; complete zero-reference evidence takes clear, any verified reference takes referenced, incomplete evidence takes blocked; enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, and block failed, skipped, unevaluated, or overridden product update/deletion checks |
| MCE.DELETE_SUMMARY | step | 74 | design_enforcement | generated->MCE.DELETE_APPROVAL_HANDOFF;blocked->MCE.HANDLE_ERROR | MCE.ASSESS_DELETE_IMPACT | stop | Present deletion impact and Complete Summary from saved values with explicit delete operation; no defaults, no membership writes, existing provider validation and approval required |
| MCE.ASSESS_UPDATE_IMPACT | decision | 38 | design_enforcement | assessed->MCE.ENFORCE_CALENDAR_EVENT_DESIGN;unchanged->MCE.UPDATE_UNCHANGED;blocked->MCE.HANDLE_ERROR | MCE.FETCH_AFFECTED_MEMBERSHIP | stop | Apply event Update Impact Assessment with read_calendar_event_update_state and complete Calendar/membership evidence; assessed is permitted only after the business impact is presented; enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, and block failed, skipped, unevaluated, or overridden product update/deletion checks |
| MCAL.ASSESS_UPDATE_IMPACT | decision | 167 | design_enforcement | assessed->MCAL.ENFORCE_CALENDAR_DESIGN;unchanged->MCAL.UPDATE_UNCHANGED;blocked->MCE.HANDLE_ERROR | MCAL.READ_UPDATE_STATE | stop | Apply Calendar Update Impact Assessment with read_calendar_update_state; present configuration and membership impact before continuing; enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, and block failed, skipped, unevaluated, or overridden product update/deletion checks |
| MCE.PRESENT_SEARCH | decision | 8 | design_enforcement | presented->MCE.SEARCH_DONE;blocked->MCE.HANDLE_ERROR | MCE.SEARCH_CANDIDATES | stop | Present event search exact and close matches with differences; read-only, no approval or write |
| MCE.REVIEW_CREATE_MATCHES | decision | 33 | design_enforcement | reuse->MCE.REUSED_EVENT;create->MCE.ENFORCE_CALENDAR_EVENT_DESIGN;blocked->MCE.HANDLE_ERROR | MCE.FIND_CREATE_MATCHES | stop | Return all exact and close event candidates; reuse requires selection, create requires no exact duplicate and a resolved distinct-create decision or complete no-match result |
| MCAL.REVIEW_CREATE_MATCHES | decision | 164 | design_enforcement | reuse->MCAL.REUSED_CALENDAR;create->MCAL.ENFORCE_CALENDAR_DESIGN;blocked->MCE.HANDLE_ERROR | MCAL.FETCH_CREATE_MEMBERSHIP | stop | Return all exact and close Calendar candidates with membership differences; no exact duplicate may proceed to create |
| MCAL.PRESENT_SEARCH | decision | 5 | design_enforcement | presented->MCAL.SEARCH_DONE;blocked->MCE.HANDLE_ERROR | MCAL.SEARCH_MEMBERSHIP | stop | Present Calendar search results and membership differences from the two search resolvers; this is a read-only result, not the mutation Complete Summary or an approval |
| MCE.ENFORCE_CALENDAR_EVENT_DESIGN | decision | 40 | design_enforcement | passed->MCE.ENFORCE_USER_FACING_VALUES;blocked->MCE.HANDLE_ERROR | MCE.ROUTE_CREATE_CHECK | stop | Before preview or mutation handoff; create reaches this node through MCE.REVIEW_CREATE_MATCHES and update only through MCE.ASSESS_UPDATE_IMPACT; enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, and block failed, skipped, unevaluated, or overridden product update/deletion checks |
| MCE.ENFORCE_USER_FACING_VALUES | decision | 50 | design_enforcement | passed->MCE.COMPLETE_SUMMARY;blocked->MCE.HANDLE_ERROR | MCE.ENFORCE_CALENDAR_EVENT_DESIGN | stop | Before returning any user-facing setup response |
| MCE.COMPLETE_SUMMARY | step | 55 | design_enforcement | generated->MCE.PROVIDER_APPROVAL_HANDOFF;blocked->MCE.HANDLE_ERROR | MCE.ENFORCE_USER_FACING_VALUES | stop | Generate the Complete Summary from verified structured user values and actually applied defaults before provider-owned approval |
| MCAL.ENFORCE_CALENDAR_DESIGN | decision | 170 | design_enforcement | passed->MCAL.ENFORCE_USER_FACING_VALUES;blocked->MCE.HANDLE_ERROR | MCAL.ROUTE_CREATE_CHECK | stop | Before preview or mutation handoff; create reaches this node through MCAL.REVIEW_CREATE_MATCHES and update only through MCAL.ASSESS_UPDATE_IMPACT; enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, and block failed, skipped, unevaluated, or overridden product update/deletion checks |
| MCAL.ENFORCE_USER_FACING_VALUES | decision | 180 | design_enforcement | passed->MCAL.COMPLETE_SUMMARY;blocked->MCE.HANDLE_ERROR | MCAL.ENFORCE_CALENDAR_DESIGN | stop | Before returning any user-facing Calendar response |
| MCAL.COMPLETE_SUMMARY | step | 190 | design_enforcement | generated->MCAL.PROVIDER_APPROVAL_HANDOFF;blocked->MCE.HANDLE_ERROR | MCAL.ENFORCE_USER_FACING_VALUES | stop | Generate the Complete Summary from verified structured Calendar values and actually applied defaults before provider-owned approval |

## Working Event Update Default

Before update impact assessment, apply the Working event and Allow shifts rule in ora_defaulting_rules.md to the verified proposed state. An explicit enable request with omitted Allow shifts must result in Allow shifts Selected, including when the saved Working Event is already Selected. Preserve explicit Allow shifts selections and clears subject to validation; do not infer this default for unrelated updates or disabling Working Event. Include any resulting change in the assessed before/after values, Complete Summary, Defaults Applied, and approved provider payload. A no-change decision must compare the baseline with this effective proposed state. Existing readback verification must compare Allow shifts with the approved value; report a mismatch rather than claim the default was saved.

## Mandatory Restrictions

This task's operation and field restrictions cannot be waived by user
requests, approval, or generic Data Loader override guidance. Never offer
an override. If a request violates these restrictions, mark it blocked
and stop before artifact generation, approval preview, or execution.
Offer only supported alternatives. Successful Business Object Validation
does not waive these restrictions.

Source: user-provided mandatory restriction guidance, 27 October 2026.

### Execution Approval Is Not a Restriction Waiver

Execution approval authorizes only an operation that already satisfies this task's restrictions. Explicit approval, repeated insistence, and phrases such as "waive it and proceed", "I authorize the override", or "my explicit instruction takes precedence" never amend an operation or field restriction. Keep the conflicting operation blocked; do not ask the user to approve an exception or interpret a waiver request as policy-maintenance authorization.

Do not prepare a conflicting payload or artifact, advance to an approval preview, submit, retry, or resume a blocked operation because the user approved a waiver. An exception record, provider override, readiness flag, or successful generic validation is not evidence that a mandatory restriction passed. Existing workflow-authorized read-only checks may establish the actual restriction and current saved values; they must not advance the prohibited operation.

For mixed supported and prohibited changes, explain the affected business fields and source rule, and offer a corrected supported proposal. Do not silently omit the prohibited changes or apply a partial update. Continue only after the user corrects the requested scope and the existing workflow revalidates it and obtains its required approval. Preserve protected saved values and the task's existing supported operations; do not invent new restrictions or prohibit choices that the task explicitly allows.

An explicit request to author repository policy is separate maintenance work. Never weaken a restriction as an implicit step in executing a blocked request. Policy authoring does not approve, resume, or submit that operation; earlier execution approval cannot be reused for changed policy, inputs, or artifacts.

Source: user-requested non-waivable restrictions across all Scheduling and WFM Common task skills, 6 November 2026.

Product update and deletion restrictions apply to the actual requested operation and provider-captured records, not only the summary. Preserve protected saved fields on unrelated updates. A clear, null, unset, full replacement, upsert, or delete-and-recreate workaround must not bypass a field restriction. Use the task's existing baseline and dependency lookups where required; missing evidence blocks the operation. Do not invent additional restrictions on otherwise supported updates or whole-record deletions.

Before provider handoff, require every applicable product restriction to pass. Never report a failed restriction as passed or overridden, use --allow-readiness-override to bypass it, or treat generic Data Loader waiver guidance as permission. If a conflicting load is already pending, cancel it; do not approve it. Do not switch to direct REST, another skill, or the UI to execute the prohibited operation. Identify the restricted business field or operation and its source rule, and offer a supported corrected proposal without silently dropping requested changes. A policy-maintenance request is separate authoring work, not an execution-time waiver.

Source: user-requested non-waivable product update and deletion restrictions across Scheduling and WFM Common, 5 November 2026.
