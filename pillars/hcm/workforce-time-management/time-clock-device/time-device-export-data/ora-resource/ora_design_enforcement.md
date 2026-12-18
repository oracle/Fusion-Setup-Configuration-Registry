# Time Device Export Data Design Enforcement

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#csv-export-import-and-validation-workflow | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ora_design_enforcement.md#design-rules | Existing task-specific field and operation rules; identify the applicable original row |
| ora_input_validation.md#required-groups | Existing required groups for the selected operation and field |
| ora_input_validation.md#field-validation | Existing field validation for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Verify feature availability | Pass verify_time_profile_feature_enabled before definition search, usage lookup, validation, preview, approval, or provider handoff; preserve existing declared routes and provider approval ownership |
| 2 | Validate inputs | Validate required business values and normalize Start Date when supplied. |
| 3 | Search and prevent silent duplicates | Retrieve every page and evaluate every supplied parent and supported child attribute; complete the required candidate selection or create duplicate decision. |
| 4 | Check both profile types | For Update complete both usage lookups using one current effective date; incomplete evidence blocks. |
| 5 | Apply defaults | Apply only documented defaults and preserve the absence of a default. |
| 6 | Generate Complete Summary | Always generate exactly one business-only summary from verified structured values. |
| 7 | Disclose validated archive | Immediately after the Complete Summary and Defaults Applied, show a direct Markdown link to the exact validated ZIP archive. Keep this artifact link outside the business-only summary. |
| 8 | Review update usage | Display every consuming Time Profile and Time Device Profile, proposed changes and shared impact before approval. |
| 9 | Gate provider approval | Display the Complete Summary and Defaults Applied, then the direct validated ZIP link, then the approval request without changing provider execution or approval ownership. |



## Populated Create Preparation Gate

This gate applies before generating or editing a populated create workbook,
preparing create payload data, or invoking the selected provider for creation.
An unpopulated schema template may be generated to inspect live attributes, but
its existence, the original create request, and metadata lookup success are not
evidence that the duplicate search passed.

1. Complete input validation, including the explicitly supplied Start Date.
2. Retrieve every existing-definition page through the declared shared client.
   Record completion and comparison evidence in the active workflow context;
   a failed, partial, or unavailable search is blocked, not a no-match result.
3. Apply exact Name, then partial Name; only when neither matches compare every
   supplied non-Name attribute together, including Start Date. Keep partial
   similarities distinct from matches satisfying all applicable criteria.
4. Display all matching definitions with business labels. If none match,
   explicitly state that result and which supplied criteria were evaluated.
5. If matches exist, stop until the user chooses use-existing or create-new
   after seeing them. Use-existing ends create preparation without generating
   a new definition. Only an explicit create-new choice permits continuation.
6. Emit `passed` only after this evidence and any required choice are complete.
   Otherwise emit `awaiting_choice` or `blocked`. Do not generate or overwrite
   populated workbooks, default create data, or hand off to provider approval.

Keep evidence bound to the same environment and proposed business values in
the active workflow context. Changed inputs, environment, incomplete evidence,
or loss of that context require a fresh search and redisclosure of matches.
No saved search-complete assertion substitutes for this evaluation. The
duplicate choice does not approve a live load; provider approval remains later.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocking | verify_time_profile_feature_enabled | The availability resolver has not returned verified enabled evidence | Stop and show the availability failure guidance in ora_error_handling.md; do not change profile options or continue through another route | No |
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| A Time Device Export Data search, update, or create duplicate check is prepared | Error | search_time_device_export_data_by_criteria | The search did not retrieve every page, did not evaluate every supplied parent and supported child attribute, did not use the documented comparison, or did not complete the required selection or use-existing/create-new decision | Complete the paginated criteria search and required candidate decision before preparing changes | Yes |
| A user-facing result is prepared | Error | | An identifier, code, key, opaque link, request detail, fingerprint, technical field, API detail, resolver name, rule name, internal status, technical file name, or noncanonical Boolean representation would be shown | Show only verified business labels and business display values | Yes |
| A request is ready for provider-owned approval | Error | | Complete Summary or Defaults Applied is absent or was not displayed immediately before approval; contains blank, null, unused, metadata-only, technical, identifier, code, key, opaque link, request detail, fingerprint, diagnostic, warning, or technical note; omits a verified user selection or actually applied user-facing default; or renders an empty child section | Generate and display the exact business-only summary format below immediately before requesting provider-owned approval, without changing provider execution or approval ownership | Yes |
| A validated ZIP archive is prepared for approval | Error | | The approval response omits a direct Markdown link to the exact validated archive, places it before the business-only summary, after the approval request, or inside either business-only table | Render the business-only summary first, then a direct link to the exact validated ZIP archive, then the approval request | Yes |

| Existing Time Device Export Data is updated | Error | check_time_device_export_data_time_profile_usage | Either profile-type lookup is incomplete, stale, identity-mismatched or omitted, or the combined usage review is not shown | Complete both declared lookups and display all typed usage before the provider-owned approval | No |

## Boolean Preparation and Display Enforcement

Before preparation, summary, or provider handoff, enforce the Boolean Value
Contract in `ora_input_validation.md` for all five business flags. Preserve
explicit `false` values and omitted optional fields distinctly. Search results,
Complete Summary, and update comparisons use lowercase `true`/`false`; native
JSON Boolean values and plain-text loader values follow that contract. Legacy
`Y`/`N` or other noncanonical prepared values block readiness. Correcting them
requires cancellation and fresh validation of any pending load session, not an
in-place change to captured or approval-bound records.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_time_profile_feature_enabled | Every request before export-definition activity | Verified availability and evidence source under the lookup-owned current-user and site-fallback rules | ora_reference_lookups.md |
| search_time_device_export_data_by_criteria | A criteria search, update selection, or create duplicate check | Matching business values, all matching candidates, selected complete record when applicable, and duplicate-choice state | ora_reference_lookups.md |

| check_time_device_export_data_time_profile_usage | Every Update before usage review | Complete Time Profile usage for the persisted Name and ID, environment and current date | ora_reference_lookups.md |
| check_time_device_export_data_device_profile_usage | Every Update before usage review | Complete Time Device Profile usage for the same persisted ID, environment and current date | ora_reference_lookups.md |

## Existing Export Data Update Review

| Situation | What Happens |
|---|---|
| Every Update | After the business-only Complete Summary and Defaults Applied, display the export definition name, every consuming profile name with Profile Type as Time Profile or Time Device Profile, and the current and proposed business values. Explain that the change can affect all listed profiles. Keep usage and impact outside the business-only tables. |
| One profile type has no matches | State no current usage found for that type only; display all matches for the other type. |
| Both profile types have no matches | State that both complete lookups found no current usage; update approval remains required. |
| Combined approval | The existing provider-owned final approval confirms both the update and displayed usage impact. Do not introduce an earlier, separate usage approval. Readiness for a preview is not permission to upload, submit or update. Require a later contextual affirmative after the complete review and provider preview; initial intent, silence or pending input is not approval. |
| Provider preview compatibility | Render this task's Complete Summary, Defaults Applied and usage disclosure with the provider's final validation preview before its one approval question. Do not suppress these task-required disclosures. Follow the provider's artifact lifecycle: when core.data-loader retains the plan in memory and generates ZIP only after approval, do not create or link a preapproval ZIP. The archive-disclosure rule applies only where a validated archive already exists under the selected provider. |
| Changed review | Bind approval to the same environment, persisted definition, proposed changes, current date and typed usage list; changed review inputs or date require both lookups and a fresh review and approval. |

## Required Complete Summary Format

Generate exactly this business-only structure after validation, lookup resolution,
and defaulting or preservation. Add a populated child section only when it has
business values; do not render empty child sections.

```md
## Complete Summary
| Business Setting | Selected Value |
|---|---|
| <business label> | <verified business display value> |

## Defaults Applied
| Business Setting | Default Applied |
|---|---|
| <business label> | <verified default display value> |
```

The summary must include every verified user-provided business value and every
actually applied user-facing default. Do not add warnings, diagnostics, or
technical notes. Display identifiers as resolved business display names, codes
as verified business meanings, and the five Boolean business flags as lowercase `true` or `false`. Display internal statuses using a
verified business-friendly status such as Draft or Submitted. Keep technical
values internally for validation and provider execution.

## Approval Artifact Disclosure

When a validated ZIP archive is awaiting approval, render the required Complete
Summary and Defaults Applied first. Immediately beneath the summary, render a
direct Markdown link to the exact validated ZIP archive. Place the approval
request immediately beneath that link. The archive link is a deliverable, not a
business setting: do not place it in either business-only table or disclose
archive fingerprints, internal paths, payload fields, or identifiers alongside
the link.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDEDEXPORT_ENFORCE_SUMMARY | step | 40 | design_enforcement | passed->TDEDEXPORT_PROVIDER_APPROVAL;update_ready->TDEDEXPORT_REVIEW_PROFILE_USAGE;blocked->TDEDEXPORT_SUMMARY_BLOCKED | TDEDEXPORT_APPLY_DEFAULTS | stop | Validation, criteria search, lookup resolution, defaulting or preservation, and Complete Summary generation have completed; emit update_ready for Update only after both usage lookups completed, and passed for Create; enforce canonical true/false business flag values in prepared data and displayed summaries |
| TDEDEXPORT_REVIEW_PROFILE_USAGE | decision | 45 | design_enforcement | reviewed->TDEDEXPORT_PROVIDER_APPROVAL;blocked->TDEDEXPORT_USAGE_REVIEW_BLOCKED | TDEDEXPORT_ENFORCE_SUMMARY | stop | Update only: both usage results are complete and the combined typed usage, current and proposed values and shared impact are prepared for display with the final provider preview. reviewed means ready for disclosure and approval handoff, never permission to submit. |
| TDEDEXPORT_PREPARATION_GATE | decision | 22 | design_enforcement | passed->TDEDEXPORT_APPLY_DEFAULTS;awaiting_choice->TDEDEXPORT_AWAIT_DUPLICATE_CHOICE;blocked->TDEDEXPORT_PREPARATION_BLOCKED | TDEDEXPORT_SEARCH_EXPORT_DATA | stop | Create only: complete paginated search and comparison evidence is bound to the current environment and proposed values; all matches or a no-match result have been displayed; any matching create candidate has an explicit create-new choice. Missing evidence blocks populated workbook or create-payload preparation. |
