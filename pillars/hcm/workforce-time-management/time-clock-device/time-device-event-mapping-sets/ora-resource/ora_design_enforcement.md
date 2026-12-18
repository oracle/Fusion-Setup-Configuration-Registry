# Time Device Event Mapping Set Design Enforcement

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
| ora_dependency_readiness.md#dependency-rules | Existing dependency rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Verify feature availability | Pass verify_time_profile_feature_enabled before validation, Mapping Set search, usage lookup, preview, approval, or provider handoff; preserve existing declared routes and provider approval ownership |
| 2 | Validate inputs | Require Name and at least one Event Mapping. |
| 3 | Search and prevent silent duplicates | Retrieve every page and evaluate every supplied parent and supported child attribute; complete the required candidate selection or create duplicate decision. |
| 4 | Validate parent-child relationship | Apply the documented create-time local correlation or verify the persisted update relationship. |
| 5 | Resolve Event Mappings | Verify every selected Event Mapping before any summary is formed. |
| 6 | Apply defaults | Apply only documented defaults and preserve the absence of a default. |
| 7 | Generate Complete Summary | Always generate exactly one business-only summary from verified structured values. |
| 8 | Disclose validated archive | Immediately after the Complete Summary and Defaults Applied, render a direct Markdown link to the exact validated ZIP archive when one was generated. Keep this artifact link outside the business-only summary. |
| 9 | Review update usage | For every Update, display complete current Time Profile usage and proposed changes before requesting explicit confirmation through the provider-owned approval gate. |
| 10 | Gate provider approval | Display the Complete Summary and Defaults Applied, then the validated archive link and approval request, without changing provider execution or approval ownership. |
| 11 | Gate execution handoff | Keep technical values internally; use the selected task's approved execution route and approval gates. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocking | verify_time_profile_feature_enabled | The availability resolver has not returned verified enabled evidence | Stop and show the availability failure guidance in ora_error_handling.md; do not change profile options or continue through another route | No |
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| A Mapping Set is created or updated | Error | resolve_time_device_mappings | A selected Event Mapping is not verified | Resolve every selected Event Mapping before preparing the summary | Yes |
| A Mapping Set update is prepared | Error | resolve_existing_time_device_mapping_set | The parent or requested existing child relationship is not verified | Read the selected Mapping Set and use only returned relationship data | Yes |
| A Mapping Set search, update, or create duplicate check is prepared | Error | search_time_device_mapping_sets_by_criteria | The search did not retrieve every page, did not evaluate every supplied parent and supported child attribute, did not use the documented Name comparison, or did not complete the required selection or use-existing/create-new decision | Complete the paginated criteria search and required candidate decision before preparing changes | Yes |
| A user-facing result is prepared | Error | | An identifier, code, key, opaque link, request detail, fingerprint, technical field, API detail, resolver name, rule name, internal status, technical file name, or raw Boolean would be shown | Show only verified business labels and business display values | Yes |
| A request is ready for provider-owned approval | Error | | Complete Summary or Defaults Applied is absent or was not displayed immediately before approval; contains blank, null, unused, metadata-only, technical, identifier, code, key, opaque link, request detail, fingerprint, diagnostic, warning, or technical note; omits a verified user selection or actually applied user-facing default; or renders an empty child section | Generate and display the exact business-only summary format below immediately before requesting provider-owned approval, without changing provider execution or approval ownership | Yes |
| A validated ZIP archive is prepared for approval | Error | | The approval response omits a direct Markdown link to the exact validated archive, or the link is placed inside the business-only summary | Render the complete business-only summary first, then show the validated archive link and the approval request directly below it | Yes |
| An existing Mapping Set is updated | Error | check_time_device_mapping_set_profile_usage | Current Time Profile usage is missing, incomplete, stale, identity-mismatched, or has not been shown; or explicit confirmation for the disclosed update is absent | Complete the usage lookup, display current usage and proposed changes, then obtain explicit confirmation before any upload, submission, or update through the provider-owned approval workflow | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_time_profile_feature_enabled | Every request before Mapping Set activity | Verified availability and evidence source under the lookup-owned current-user and site-fallback rules | ora_reference_lookups.md |
| search_time_device_mapping_sets_by_criteria | A criteria search, update selection, or create duplicate check | Matching business values, all matching candidates, selected complete record when applicable, and duplicate-choice state | ora_reference_lookups.md |
| resolve_time_device_mappings | Every selected Event Mapping | Verified MappingId and Event Mapping display name | ora_reference_lookups.md |
| resolve_existing_time_device_mapping_set | A Mapping Set update or existing child relationship change | Verified parent and child relationship values | ora_reference_lookups.md |
| check_time_device_mapping_set_profile_usage | Every Update after verifying the existing Mapping Set and before impact review or approval | Complete current Time Profile usage and verified profile business names for the selected Mapping Set | ora_reference_lookups.md |

## Existing Mapping Set Update Review

| Situation | What Happens |
|---|---|
| Every Update | Display the selected Mapping Set name, all current Time Profile usage by verified business name, and the current and proposed business values. Explain that the change can affect every Time Profile using this set. Keep this disclosure outside the business-only summary tables and before the approval request. |
| Verified unused set | Explicitly state that the complete lookup found no current Time Profile usage. Explicit confirmation is still required before updating. |
| Confirmation | Obtain a contextual affirmative after usage and proposed changes have been shown. The provider-owned final approval may confirm the disclosed update and impact together; do not ask twice for the same action. The initial request, plan approval, silence, refusal, or a pending reply is not confirmation. Do not upload, submit, or update until confirmed. |
| Review changes | Bind confirmation to the exact environment, selected set, proposed changes, verified usage, and immutable artifact when applicable. If any changes, invalidate confirmation, refresh usage, redisplay the review, and obtain fresh confirmation. |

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
as verified business meanings, and Booleans as Selected or Not selected,
Enabled or Disabled, or Yes or No. Display internal statuses using a verified
business-friendly status such as Draft or Submitted. Keep technical values
internally for validation and provider execution.

## Approval Artifact Disclosure

When an immutable ZIP archive has passed all validation and is awaiting
approval, render the required Complete Summary and Defaults Applied exactly as
shown above. Immediately beneath that summary, render a direct Markdown link to
the exact validated ZIP archive, followed by the approval request. The archive
link is a deliverable, not a business setting: do not place it in either
business-only table, omit it because the summary is constrained, or substitute
an unlinked file path. Do not disclose archive fingerprints, internal paths,
payload fields, or identifiers alongside the link.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDEMSET_ENFORCE_SUMMARY | step | 70 | design_enforcement | passed->TDEMSET_PROVIDER_APPROVAL;update_ready->TDEMSET_REVIEW_UPDATE_USAGE;blocked->TDEMSET_SUMMARY_BLOCKED | TDEMSET_APPLY_DEFAULTS | stop | Validation, criteria search, lookup resolution, defaulting or preservation, and Complete Summary generation have completed; emit update_ready for Update and passed for Create |
| TDEMSET_REVIEW_UPDATE_USAGE | decision | 75 | design_enforcement | reviewed->TDEMSET_PROVIDER_APPROVAL;blocked->TDEMSET_UPDATE_REVIEW_BLOCKED | TDEMSET_ENFORCE_SUMMARY | stop | Update only; require completed check_time_device_mapping_set_profile_usage evidence and display current Time Profile usage, proposed changes, and impact before requesting provider-owned explicit confirmation. reviewed means disclosure is complete, not permission to update. |
