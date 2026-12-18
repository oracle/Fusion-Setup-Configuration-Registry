# Design Enforcement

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
| ora_error_handling.md#refusal-rules | Existing refusal rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Verify feature availability | Pass verify_time_profile_feature_enabled before mapping search, usage lookup, validation, preview, approval, or provider handoff; preserve existing declared routes and provider approval ownership |
| 2 | Validate required mapping values | Confirm Name, supplier, supplier event, and application event are valid |
| 3 | Enforce dependent selections | Clear and refresh dependent values whenever their parent changes |
| 4 | Enforce event-map scope | Use the IN map, OUT map, or both maps according to the selected application event |
| 5 | Enforce parent-child ID correlation | For create, repeat one numeric local MappingId on the parent and every new child row; for update, repeat only the persisted parent MappingId returned by Fusion |
| 6 | Enforce parent operation | Use POST only to create a mapping and PATCH only to edit one verified existing mapping; never use UPDATE for the parent mapping |
| 7 | Enforce child-row consistency | For every retained row, select a time attribute before an optional default value; determine each child REST action only from its own verified lifecycle, never from the parent action |
| 8 | Generate Complete Summary | Always generate exactly one business-only Complete Summary from verified structured fields after validation, lookup resolution, and defaulting |
| 9 | Review existing-mapping usage and shared impact | For every Update, display the complete verified usage result and the proposed changes. When used, name every affected Event Mapping Set and explain that the change can affect every set that uses the mapping. Require explicit confirmation through the provider-owned final approval before any update. |
| 10 | Disclose validated archive | Immediately after the Complete Summary and Defaults Applied, render a direct Markdown link to the exact validated ZIP archive when one was generated. Keep this artifact link outside the business-only summary. |
| 11 | Gate provider approval | Display the completed Complete Summary and Defaults Applied, then the validated archive link and approval request, and transition to the provider-owned approval process without changing provider execution or approval ownership |


## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocking | verify_time_profile_feature_enabled | The availability resolver has not returned verified enabled evidence | Stop and show the availability failure guidance in ora_error_handling.md; do not change profile options or continue through another route | No |
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| An existing mapping is updated | Error | check_time_device_mapping_usage | Usage has not been completely verified and displayed; a used mapping lacks affected-set names, a clear proposed-change explanation, or the statement that the change can affect every set that uses the mapping; or execution lacks explicit user confirmation after that disclosure | Block the update. Display the usage result and current-to-proposed business values. For used mappings, list every affected set and explain shared impact before requesting confirmation. The provider-owned final approval may serve as this confirmation only when the full disclosure precedes it; never infer consent from the original update request. | Yes |
| Always | Error | | Required mapping LOV values are missing or do not resolve | Select valid values in parent-to-child order | Yes |
| DeviceSupplierCode changes | Error | resolve_supplier_device_events | A supplier event from the prior supplier remains selected | Clear the supplier event and select a new event from the refreshed provider | Yes |
| TimeAttrFieldIdRW changes | Error | resolve_time_attribute_data_source | The previous default selection remains valid in preparation or incompatible old stored defaults lack an explicit supported clearing operation | Invalidate the old selection and validate replacement or clearing before preview; a blank source cell is not evidence of a clear | Yes |
| A default is set or cleared | Error | | The selected loader contract does not establish how the resolved default fields are saved after the lookup-owned StringValue fallback, how each incompatible previous value still requiring a clear is explicitly cleared, or how a stored display label or discriminator remains consistent | Block before preview until the exact supported loader semantics are established. Clearing syntax, display-label synchronization and required ValueType values remain unresolved where not documented; do not invent null markers, fields, codes or another execution route | No |
| A default request is ready for preview | Error | | The prepared captured request does not match the verified attribute, default intent, typed value, current row identity or required clearing | Validate the complete default-value request before submission. Check the typed mapping, including the explicit-null StringValue fallback, and every required clear against supported source columns and operation semantics. A supported non-null fallback replacement satisfies the StringValue replacement without a clear; if its resolved value is null and the current StringValue is non-null, the clearing gate still applies. This documented fallback is normal task behavior and does not require a task-rule exception override. This validates the request and does not claim what Fusion has saved | Yes |
| Create includes Event Attribute Details | Error | | The parent or any new child has a blank or nonnumeric MappingId, or a child MappingId differs from the parent MappingId | Generate one unique numeric local MappingId and repeat it exactly on the parent and every new child row | Yes |
| Update includes Event Attribute Details | Error | | The parent or any child does not use the persisted MappingId returned by Fusion, or a MappingId was generated, replaced, or inferred | Reload the verified parent and repeat its persisted MappingId on the parent and every child row | Yes |
| A parent mapping is prepared | Error | | The parent action is not POST for creation, is not PATCH for editing a verified existing mapping, or is UPDATE | Use POST only for creation and PATCH only for update or edit of one verified existing mapping | Yes |
| An Event Attribute Detail is prepared | Error | | Its action was copied, derived, or inferred from the parent mapping action | Validate the child action only against its verified child lifecycle | Yes |
| A new Event Attribute Detail is prepared | Error | | MappingDetailId is populated for the new child | Remove MappingDetailId and allow Fusion to assign it | Yes |
| Event Attribute Details are supplied | Error | resolve_time_attributes | A retained child row has no time attribute | Select a time attribute or remove the optional row | Yes |
| A request is ready for provider-owned approval | Error | | Complete Summary or Defaults Applied is absent, is not generated only from verified structured business values after validation, lookup resolution, and defaulting, omits a user-provided business value or actually applied default, includes a blank, null, unused, metadata-only, or technical value, or shows an empty child section | Generate and display the exact business-only summary format below immediately before transitioning to the provider-owned approval process, without changing provider execution or approval ownership | Yes |
| A validated ZIP archive is prepared for approval | Error | | The approval response omits a direct Markdown link to the exact validated archive, or the link is placed inside the business-only summary | Render the complete business-only summary first, then show the validated archive link and the approval request directly below it | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_time_profile_feature_enabled | Every request before mapping activity | Verified availability and evidence source under the lookup-owned current-user and site-fallback rules | ora_reference_lookups.md |
| check_time_device_mapping_usage | Every Update after exactly one existing mapping is selected and before impact review or approval | Verified mapping identity, complete usage result, and all affected Event Mapping Set names | ora_reference_lookups.md |
| resolve_device_suppliers | Before validation of the selected supplier | LookupCode, Meaning | ora_reference_lookups.md |
| resolve_supplier_device_events | After selecting or changing the supplier | LookupCode, Meaning | ora_reference_lookups.md |
| resolve_application_events | Before deciding the event attribute map scope | LookupCode, Meaning | ora_reference_lookups.md |
| resolve_time_attributes | For every retained child row | TimeAttrributeFieldId, DisplayName | ora_reference_lookups.md |
| resolve_time_attribute_data_source | Every retained child row before validating default behavior | Effective type, ImplementationType, constraints and dependency context | ora_reference_lookups.md |
| resolve_time_attribute_default_values | When a retained child row has a selectable default value | Selected Code, Value and compatible typed source value | ora_reference_lookups.md |

## Required Complete Summary Format

Generate exactly this business-only structure after validation, lookup resolution,
and defaulting. Add a populated child section only when it has business values;
do not render an empty child section. Do not add warnings, diagnostics, or
technical notes.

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

Include every user-provided business value and every default that was actually
applied. Display identifiers as resolved business display names, codes as
verified business meanings, and Boolean values as Selected or Not selected,
Enabled or Disabled, or Yes or No. Display internal statuses using a
business-friendly status such as Draft or Submitted. Keep all technical values
internally for validation and provider execution.

## Existing Mapping Update Impact Review

| Situation | What Happens |
|---|---|
| Every Update | Review and display the verified Event Mapping Set usage, even when no sets use the mapping. Display the mapping name and explain each proposed change using current and proposed business values. Keep impact disclosure outside the business-only Complete Summary and Defaults Applied tables. |
| One or more sets use the mapping | Identify every affected Event Mapping Set by name. State: This change can affect every Event Mapping Set that uses this mapping. Ask for explicit confirmation only after the affected sets, proposed change, and shared impact have been displayed. |
| Confirmation and provider ownership | The existing provider-owned final load approval can confirm the disclosed update and shared impact together; do not add a second approval for the same submission. Until a later contextual affirmative is received for that disclosed preview, do not submit, upload, or update the mapping. The initial update request, a plan approval, and silence are not confirmation. |
| Review binding changes | Bind the mapping identity, environment, proposed changes, verified affected sets, and displayed impact to the provider preview. If any of them changes, invalidate the prior review and confirmation, refresh the usage lookup, and obtain confirmation for a fresh preview before execution. |
| Verified unused mapping | State that the complete usage lookup found no Event Mapping Set using the mapping. Continue through the normal provider-owned approval workflow; do not claim that no other type of usage exists. |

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
| TDEM.GENERATE_COMPLETE_SUMMARY | step | 65 | design_enforcement | passed->TDEM.PROVIDER_APPROVAL;update-ready->TDEM.REVIEW_UPDATE_IMPACT;blocked->TDEM.INPUT_ISSUES | TDEM.LOOKUP_TIME_ATTRIBUTES | stop | Validation, lookup resolution, and defaulting have completed; emit update-ready for Update so impact review is mandatory, and passed for Create |
| TDEM.REVIEW_UPDATE_IMPACT | decision | 67 | design_enforcement | reviewed->TDEM.PROVIDER_APPROVAL;blocked->TDEM.INPUT_ISSUES | TDEM.GENERATE_COMPLETE_SUMMARY | stop | For Update, require completed check_time_device_mapping_usage evidence and display usage, affected sets when used, proposed changes, and shared impact before the provider confirmation request. reviewed means disclosure is complete, not permission to submit; provider-owned explicit confirmation is still required. This node is reached only for Update. |
