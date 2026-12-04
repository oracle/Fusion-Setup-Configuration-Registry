# Collections Strategy Task reference lookups

## Authority and boundaries

Source IDs refer to the exact reviewed source register below. Package structure establishes serialization only. UI defaults and ListBindings establish UI behavior only. Unresolved import behavior remains TBD and cannot silently become a supported value, operation or default. Run Book owns input and orchestration; core.data-loader owns package processing, immutable preview, approval and writes.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_strategy_task_category_type | When CategoryType is supplied or changed | CategoryType | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_closure_time_uom | When ClosureTimeUom is supplied or changed | ClosureTimeUom | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_enabled_flag | When EnabledFlag is supplied or changed | EnabledFlag | Not applicable: local validator | Code and unique source label | Unique match in the closed source map | Canonical package code; no implicit default | Ask for an exact supported code; reject invalid or ambiguous input |
| resolve_strategy_task_escalate_yn | When EscalateYn is supplied or changed | EscalateYn | Not applicable: local validator | Code and unique source label | Unique match in the closed source map | Canonical package code; no implicit default | Ask for an exact supported code; reject invalid or ambiguous input |
| resolve_strategy_task_execution_time_uom | When ExecutionTimeUom is supplied or changed | ExecutionTimeUom | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_option_wait_time_uom | When OptionWaitTimeUom is supplied or changed | OptionWaitTimeUom | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_optional_yn | When OptionalYn is supplied or changed | OptionalYn | Not applicable: local validator | Code and unique source label | Unique match in the closed source map | Canonical package code; no implicit default | Ask for an exact supported code; reject invalid or ambiguous input |
| resolve_strategy_task_schedule_uom | When ScheduleUom is supplied or changed | ScheduleUom | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_template_name | When TemplateName is supplied or changed | TemplateName | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_work_type | When WorkType is supplied or changed | WorkType | Assisted review of target UI lookup or supported read-only source; no endpoint invented | Exact code; target context; enabled/active applicability; source reference | Exactly one reviewed eligible target match, bound to operation and baseline | Canonical package code; no implicit default | Zero/multiple/ineligible/stale matches stop before candidate; ask a bounded follow-up |
| resolve_strategy_task_trx_level_flag | When TrxLevelFlag is supplied or changed | TrxLevelFlag | Not applicable: local validator | Code and unique source label | Unique match in the closed source map | Canonical package code; no implicit default | Ask for an exact supported code; reject invalid or ambiguous input |
| resolve_strategy_task_execution_condition_code | When ExecutionConditionCode is supplied or changed | ExecutionConditionCode | Not applicable: local validator | Code and unique source label | Unique match in the closed source map | Canonical package code; no implicit default | Ask for an exact supported code; reject invalid or ambiguous input |
| resolve_strategy_task_execution_condition_operator | When ExecutionConditionOperator is supplied or changed | ExecutionConditionOperator | Not applicable: local validator | Code and unique source label | Unique match in the closed source map | Canonical package code; no implicit default | Ask for an exact supported code; reject invalid or ambiguous input |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Source of business codes | UI select-option values may be ADF indexes. Never serialize them as package codes. UI source code and target export have distinct evidentiary uses. |
| Internal mechanism | WorkType and CategoryType are filtered lookups; TemplateName is a programmatic BI Publisher report-template lookup. Neither establishes a supported public setup API. |
| Target-value verification | Seeded definitions do not prove current configured values. Do not invent labels, lookup codes or prerequisite IDs. |
| Public search result | No qualified exact setup resolver established. Runtime collections strategy assignment APIs are excluded as substitutes. |
| Evidence-unresolved field | Disclose the exact gap and anticipated FSM validation surface. A governed candidate-specific acceptance cannot bypass a proven-invalid rule, key/audit boundary or any approval gate. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX_TASK_LOOKUPS | step | 2 | reference_lookup | success->IEX_TASK_DEPENDENCIES;failure->IEX_TASK_RETURN_ISSUES | IEX_TASK_INPUT | stop | Selected exact task before candidate preparation |

<!-- E2E-DISCOVERY:COLLECTIONS-SOURCE-CONTEXT-BOUNDARIES -->
## Reviewed lookup context and UI-only rules

Lookup seed source: IexLookupTypeSD.xml, application 695. IEX_YES_NO codes Y/N; do not infer these for NotifyYn or SameResourceYn. WorkType/category/time-unit domains are extensible. The reviewed UI category filter maps MANUAL to CALL/VISIT/REVIEW, AUTOMATIC to EMAIL/FAX/PRINTER, ORA_EXTERNAL to ORA_EXTERNAL, and WORKFLOW to WORKFLOW. This is UI filtering evidence, not an import-side closed compatibility rule. WorkType UI excludes WORKFLOW and requires IEX_EXTERNAL_STR_TASK_INT=Y for ORA_EXTERNAL. WorkType/shared lookup UI filters enabled and active dates; CategoryType has an enabled predicate but no date predicate. Exact target availability, context, zero/multiple-match handling and import validation remain unresolved. Do not silently use disabled/end-dated seed values or assume custom values are invalid. No public BI Publisher resolver for TemplateName has been qualified.

## Optional create contract

For optional creates on 11.13.27.01.0, apply the same operation/baseline-bound receipts to ExecutionTimeUom, OptionWaitTimeUom, ClosureTimeUom and TemplateName when supplied. TemplateName requires reportContext; FulfilTempName/FulfilTempId remain unqualified create bindings. Source mappings do not prove real target availability.

## Correspondence binding scope

The reviewed correspondence LOV returns TemplateName and a TaskTemplateName display value, not FulfilTempId, FulfilTempName or XdoTemplateId. Resolve only the requested TemplateName using the existing reportContext receipt. Do not invent an ID resolver or ask for those fields as prerequisites. ScheduleUom retains its existing exact target unit receipt for optional create.
