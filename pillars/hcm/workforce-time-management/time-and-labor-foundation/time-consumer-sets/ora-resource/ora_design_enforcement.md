# Time Consumer Sets Design Enforcement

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

## Source Basis

- User-directed dual-profile update usage checks and authorized live response-shape evidence, 29 October 2026: Time Profiles use the exact current Consumer Set Name filter; Time Processing Profiles use the persisted Consumer Set ID filter and ProductArea CORE. Both tested collections returned profile identity, business name and complete root pagination without expanded association children.

- Time Consumer Sets authoring pack: 01-functional-specification.md, 03-authoring-guardrails.md, 05-crud-lifecycle-behavior.md, and 06-rest-describe-evidence.md.
- Developer-provided business-only Complete Summary requirements, 2026-09-09.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Confirm environment release support | Retrieve environment_version_details through shared.baseline-assessment.topology-manager.environment-info. Before 27A, display the exact Unsupported release message from ora_error_handling.md Disclosure Rules and stop. |
| 2 | Confirm REST capability | For 27A and later, or unavailable release details, require one exact usable current timeConsumerSets Data Loader registration and metadata set. |
| 3 | Verify feature availability | Pass verify_time_consumer_sets_feature_enabled after release and REST-capability checks, before validation, Consumer Set search, usage lookup, preview, approval, or provider handoff |
| 4 | Validate selected consumers | Require at least one selected consumer and a Time Category for each selected consumer. |
| 5 | Search and prevent silent duplicates | For search and update, return candidates that meet every supplied condition. Before preparing or submitting a create, check exact Name first and then partial Name. Only when neither matches, compare every applicable user-supplied parent and configuration parameter against existing records and retrieve complete candidate details as needed. If an equivalent record is found, present it and wait for the user's use-existing or create-new choice before creating anything. |
| 6 | Enforce supported routing | Require one documented Absence Approval Routing value. |
| 7 | Preserve child identity boundaries | Use ConfigurationId only from a verified existing child record; do not infer a nested create/update contract. |
| 8 | Generate Complete Summary | Always generate exactly one business-only Complete Summary from verified structured fields after validation, lookup resolution, and defaulting or preservation. Keep ApprovalWorkflowForWorkersFlag internal and omit Worker approval. |
| 9 | Review update usage | For every Update, display complete Time Profile and Time Processing Profile usage, proposed changes and shared impact before provider-owned final approval. |
| 10 | Gate provider approval | Display the completed business-only Complete Summary and Defaults Applied, then request the provider-owned approval process without changing provider execution or approval ownership. |
| 11 | Gate execution handoff | Do not present a direct REST write as authored by these resources; use the selected task's approved execution route and approval gates. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request after release and REST-capability checks | Blocking | verify_time_consumer_sets_feature_enabled | The availability resolver has not returned verified enabled evidence | Stop and show availability failure guidance from ora_error_handling.md; do not change profile options or substitute another route | No |
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| A Time Consumer Sets request is prepared | Error | resolve_environment_release_support | The target release is before 27A | Display the exact Unsupported release message from ora_error_handling.md Disclosure Rules and stop before validation, lookup, sample generation, approval, or execution | No |
| The release is 27A or later, or release details are unavailable | Error | resolve_time_consumer_sets_rest_capability | One exact usable current timeConsumerSets registration and metadata set was not confirmed | Stop; do not select an FSM fallback, reuse historical metadata, or use a direct REST route | No |
| A consumer is selected | Error | resolve_time_category | The selected consumer has no verified TimeCategoryId | Resolve one supported Time Category before preview | Yes |
| A criteria search or create duplicate check is prepared | Error | search_time_consumer_sets_by_criteria | The search did not retrieve every page, did not apply every supplied condition, did not compare all applicable user-supplied parent and configuration parameters after both name checks had no match, or did not present an equivalent record for a create choice | Complete the paginated search, retrieve candidate details as needed, and present the required candidates or use-existing/create-new choice | Yes |
| An existing Consumer Set is updated | Error | search_time_consumer_sets_by_criteria | The current Consumer Set was not selected from candidates meeting every supplied condition and read completely before an update is shaped | Use the verified current record as the preservation source and add only the requested consumer | Yes |
| A new Consumer Set or explicit routing change is prepared | Error |  | The routing code is missing or outside the two documented static values | Select Absence approval rules or Time approval rules | Yes |
| A child update or delete is prepared | Error | resolve_existing_configuration | ConfigurationId was not returned by a verified current detail read | Resolve the selected child before preparing a separately authorized child operation | Yes |
| A nested parent payload is prepared | Error |  | UI nesting is treated as proof of a REST nested-write contract | Use only the approved execution route; retain nested-write semantics as a source gap until verified | Yes |
| A user-facing result is prepared | Error |  | A sample ID, opaque key, internal consumer code, or endpoint identifier would be shown as business guidance | Show only the verified business label or a descriptive placeholder | Yes |
| A validated request is ready for provider-owned approval | Error |  | Complete Summary or Defaults Applied is absent or was not displayed immediately before the approval request; contains a blank, metadata-only, technical, identifier, code, key, opaque link, request detail, fingerprint, diagnostic, warning, Worker approval, or ApprovalWorkflowForWorkersFlag; omits a verified user selection or actually applied user-facing default; or uses a technical label where a verified business label is available | Generate and display the exact business-only summary format below immediately before requesting provider-owned approval, without changing provider execution or approval ownership | Yes |
| An existing Consumer Set is updated | Error | check_time_consumer_set_time_profile_usage | Either usage lookup is incomplete, stale, identity-mismatched or omitted, or combined disclosure or explicit confirmation is absent | Complete both usage checks, disclose every consuming profile by type and the proposed changes, then obtain provider-owned final approval before upload, submission or update | No |
| An existing Consumer Set is updated | Error | check_time_consumer_set_processing_profile_usage | Either usage lookup is incomplete, stale, identity-mismatched or omitted, or combined disclosure or explicit confirmation is absent | Complete both usage checks, disclose every consuming profile by type and the proposed changes, then obtain provider-owned final approval before upload, submission or update | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_time_consumer_sets_feature_enabled | Every request after release and REST-capability checks and before Consumer Set activity | Verified availability and evidence source under the lookup-owned current-user and site-fallback rules | ora_reference_lookups.md |
| resolve_environment_release_support | Every Time Consumer Sets request | environment_version_details and a release comparison to 27A | shared.baseline-assessment.topology-manager.environment-info |
| resolve_time_consumer_sets_rest_capability | The release is 27A or later, or release details are unavailable | Confirmed current registration and metadata evidence for timeConsumerSets | ora_reference_lookups.md |
| resolve_time_category | Every selected consumer needs a Time Category | TimeCategoryId and verified Time Category name | ora_reference_lookups.md |
| search_time_consumer_sets_by_criteria | A criteria search, create duplicate check, or existing Consumer Set update | Matching business values, required complete record, private update identity, and duplicate-choice state | ora_reference_lookups.md |
| resolve_existing_configuration | A separately authorized existing child configuration is changed or deleted | ConfigurationId and current child values | ora_reference_lookups.md |
| check_time_consumer_set_time_profile_usage | Every Update before impact review and approval | Complete current typed usage evidence for the selected Consumer Set | ora_reference_lookups.md |
| check_time_consumer_set_processing_profile_usage | Every Update before impact review and approval | Complete current typed usage evidence for the selected Consumer Set | ora_reference_lookups.md |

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
actually applied user-facing default. Retain ApprovalWorkflowForWorkersFlag as
false internally for execution, but never display it as Worker approval.
Display identifiers as resolved business display
names, codes as verified business meanings, and booleans as Selected or Not
selected, Enabled or Disabled, or Yes or No. Display internal statuses using a
verified business-friendly status such as Draft or Submitted. Keep technical
values internally for validation and provider execution.

## Update Impact Review

| Situation | What Happens |
|---|---|
| Every Update | After Complete Summary and Defaults Applied, display the selected Consumer Set name, every consuming profile name with Profile Type as Time Profile or Time Processing Profile, and current and proposed business values. Explain that the change can affect all listed profiles. Keep usage and impact outside the business-only summary tables and before approval. |
| Both completed lookups are empty | State that no current Time Profile or Time Processing Profile usage was found for the effective date. Explicit final approval is still required before updating. |
| Confirmation | Obtain a contextual affirmative after usage and proposed changes are displayed. The provider-owned final approval confirms the disclosed update and shared impact together; do not ask twice for the same action. The initial update request, silence, refusal or a pending reply is not confirmation. Do not upload, submit or update until confirmed. |
| Review changes | Bind confirmation to the exact environment, persisted Consumer Set identity, effective date, proposed changes, both completed lookup results, typed usage list and immutable provider artifact when applicable. If any changes, invalidate confirmation, rerun both checks, redisplay the review and obtain fresh provider approval. Keep protected runtime evidence in memory; persist only sanitized diagnostics through the owning project workflow. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TCS.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->TCS.PROVIDER_APPROVAL;update_ready->TCS.REVIEW_UPDATE_USAGE;blocked->TCS.HANDLE_ERROR | TCS.APPLY_DEFAULTS | stop | Validation, lookup resolution, defaults, preservation, and Complete Summary generation have completed after release support and REST capability confirmation. Emit update_ready for Update only after both usage lookups completed; passed is Create only. |
| TCS.REVIEW_UPDATE_USAGE | decision | 55 | design_enforcement | reviewed->TCS.PROVIDER_APPROVAL;blocked->TCS.HANDLE_ERROR | TCS.ENFORCE_DESIGN | stop | Update only; require both completed usage checks and display combined current profile usage, proposed changes and shared impact before provider-owned explicit confirmation. reviewed means disclosure is complete, not permission to update. |
