# WorkDay Definitions Design Enforcement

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

- Developer-provided Workday Definition Skeleton.
- Confluence pages 22040252607 and 22040252605.
- User-confirmed write contract, 27 October 2026: both UI start-time inputs write DayStartTime; EarnedDayStartTime is not a substitute write target.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Enforce profile-use protection | Block update or delete if the current item reports IsProfileUsedFlag true. |
| 2 | Enforce conditional boundary design | Include only fields applicable to the selected calendar-day, midnight-crossing, and overtime branches. |
| 3 | Enforce writable-attribute boundary | Do not prepare read-only fields or WorkDayDefinitionId as create or update values. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Update or delete | Error | verify_workday_definition_mutability | IsProfileUsedFlag is true or cannot be verified | Select a different unused definition or stop the requested change | No |
| Entries cross midnight and assignment is Split at midnight | Error | | EarnedBreakThreshold remains populated | Clear the threshold because it is applicable only to start- or end-based assignment | Yes |
| Create | Error | | A request includes WorkDayDefinitionId | Remove the system-managed identifier from the proposed values | Yes |
| Update or delete | Error | verify_workday_definition_mutability | The internally resolved WorkDayDefinitionId is absent from the DAT | Add the exact verified ID to the DAT; do not request or display it to the user | Yes |
| Create or update | Error | | A request includes IsProfileUsedFlag, DayBreakerRuleName, or EarnedDayBreakRuleName as editable values | Remove read-only or system-managed fields from the proposed values | Yes |
| Create or update | Error | | A conditional boundary field is omitted or included outside its selected branch | Complete applicable fields and omit inapplicable ones before preview | Yes |
| A workday or overtime start-time change is prepared | Error | | The proposed change uses EarnedDayStartTime instead of DayStartTime, writes both time attributes for the same requested change, or takes the clock time from the inactive UI branch | Apply the branch-specific DayStartTime mapping in ora_defaulting_rules.md before provider handoff. Do not infer a write mapping from REST attribute descriptions or readback field names. | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_workday_definition_mutability | Update or delete | WorkDayDefinitionId; Name; IsProfileUsedFlag | ora_reference_lookups.md |

## Creation Proposal Evidence

Alongside the business-only Complete Summary, present the source requirement, search findings and relevant differences, accepted naming resolution, explicit creation decision, assumptions (or None), and validation outcome in business terms. These are proposal evidence, not technical fields to insert into the summary table. Unresolved boundary decisions or naming conflicts block approval; never silently apply a proposed assumption. Retain evidence with the existing project records and hand off the unchanged proposal to the existing provider-owned approval process. Revalidate and renew approval if the proposal changes.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WDD.ENFORCE_CREATE_DESIGN | decision | 30 | design_enforcement | compliant->WDD.COMPLETE_CREATE_SUMMARY;blocked->WDD.HANDLE_DESIGN_ISSUE | WDD.CHECK_CREATE_DEPENDENCIES | stop | A WorkDay Definitions create request has valid inputs and dependencies |
| WDD.ENFORCE_CHANGE_DESIGN | decision | 31 | design_enforcement | compliant->WDD.COMPLETE_CHANGE_SUMMARY;blocked->WDD.HANDLE_DESIGN_ISSUE | WDD.CHECK_CHANGE_DEPENDENCIES | stop | A WorkDay Definitions update request has valid inputs, mutability verification, and dependencies |
| WDD.ENFORCE_DELETE_DESIGN | decision | 32 | design_enforcement | compliant->WDD.COMPLETE_DELETE_SUMMARY;blocked->WDD.HANDLE_DESIGN_ISSUE | WDD.VERIFY_DELETE_MUTABILITY | stop | A WorkDay Definitions delete request has passed mutability verification |
