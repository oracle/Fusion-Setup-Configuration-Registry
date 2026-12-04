# Collections Strategy Task design enforcement

## Authority and boundaries

Source IDs refer to the exact reviewed source register below. Package structure establishes serialization only. UI defaults and ListBindings establish UI behavior only. Unresolved import behavior remains TBD and cannot silently become a supported value, operation or default. Run Book owns input and orchestration; core.data-loader owns package processing, immutable preview, approval and writes.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Normalize | Extract selected-task design from NLP, XLSX or narrative; ask bounded questions and retain exact user intent |
| 2 | Validate | Apply source-backed constraints and disclose exact field/operation evidence gaps |
| 3 | Confirm design | Present complete normalized design and obtain business-design confirmation |
| 4 | Prepare preview | Active Data Loader prepares immutable preview; show environment/task/file/SHA/row counts/changes/validation and cleanup plan |
| 5 | Approve exact candidate | Follow maintenance Data Loader preflight and Task Hook build-data-load-preview, explicit approval, approve-data-load-preview and verify-approved-data-load-archive; persist and pass the returned taskValidationEnvelope unchanged; one immutable candidate, one submission |
| 6 | Verify | Terminal import success, zero failed rows, no unresolved warnings, fresh export and requested-value/unrelated-row reconciliation |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every candidate | Critical |  | Wrong exact task/template/target/release, unresolved material input, key/audit violation, invalid source-backed constraint or hash drift | Stop before candidate; obtain corrected input and fresh evidence | Only a fresh reviewed design/candidate |
| Closed-code field | Major |  | Value fails the declared source-backed closed domain or type/length constraint | Validate locally using the compiled value contract; no external resolver is required solely for a closed code | Ask for a valid explicit business value; no invented default |
| WorkType supplied or changed | Major | resolve_strategy_task_work_type | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| CategoryType supplied or changed | Major | resolve_strategy_task_category_type | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| ClosureTimeUom supplied or changed | Major | resolve_strategy_task_closure_time_uom | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| ExecutionTimeUom supplied or changed | Major | resolve_strategy_task_execution_time_uom | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| OptionWaitTimeUom supplied or changed | Major | resolve_strategy_task_option_wait_time_uom | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| ScheduleUom supplied or changed | Major | resolve_strategy_task_schedule_uom | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| TemplateName supplied or changed | Major | resolve_strategy_task_template_name | Missing, stale, ambiguous or ineligible exact target evidence for this requested value | Review the field-specific target evidence and operation.lookupEvidence binding before candidate preparation | No generic override or invented lookup result |
| Update preservation | Major |  | TBD - helper internals and live preservation not qualified | Retain baseline and all unrequested values; do not declare update executable until operation/field/ownership evidence and governance are satisfied | No rename, delete or omission semantics inferred |
| Cleanup or lifecycle | Major |  | TBD - source-backed delete/end-date/cleanup behavior not qualified | Document limitation and obtain supported cleanup or explicit retained-test-data decision before live tests | No automatic delete |
| Unknown or failed import | Critical |  | Nonterminal status, failed rows, unresolved warnings or unknown outcome | Do not resubmit candidate. Preserve evidence, obtain fresh export to detect partial persistence, identify owning defect and prepare fresh attempt only after repair | No automatic retry |

## Design Lookup Requirements

| Resolver | When Required | Values Needed |
|---|---|---|
| resolve_strategy_task_work_type | Only when WorkType is explicitly supplied or changed | Exact enabled/active code and applicable feature context; reviewed source, operation, target, environment, release and baseline SHA binding |
| resolve_strategy_task_category_type | Only when CategoryType is explicitly supplied or changed | Exact eligible code and effective WorkType context; reviewed source, operation, target, environment, release and baseline SHA binding |
| resolve_strategy_task_closure_time_uom | Only when ClosureTimeUom is explicitly supplied or changed | Exact enabled/active time-unit code; reviewed source, operation, target, environment, release and baseline SHA binding |
| resolve_strategy_task_execution_time_uom | Only when ExecutionTimeUom is explicitly supplied or changed | Exact enabled/active time-unit code; reviewed source, operation, target, environment, release and baseline SHA binding |
| resolve_strategy_task_option_wait_time_uom | Only when OptionWaitTimeUom is explicitly supplied or changed | Exact enabled/active time-unit code; reviewed source, operation, target, environment, release and baseline SHA binding |
| resolve_strategy_task_schedule_uom | Only when ScheduleUom is explicitly supplied or changed | Exact enabled/active time-unit code; reviewed source, operation, target, environment, release and baseline SHA binding |
| resolve_strategy_task_template_name | Only when TemplateName is explicitly supplied or changed | Exact BI Publisher report/template and reportContext; reviewed source, operation, target, environment, release and baseline SHA binding |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX_TASK_DESIGN | step | 5 | design_enforcement | success->IEX_TASK_RESULT;failure->IEX_TASK_RETURN_ISSUES | IEX_TASK_DEFAULTS | stop | Selected exact task before candidate preparation |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IEX_STRATEGY_TASK::CategoryType, ORA_IEX_STRATEGY_TASK::ClosureTimeLimit, ORA_IEX_STRATEGY_TASK::ClosureTimeUom, ORA_IEX_STRATEGY_TASK::EnabledFlag, ORA_IEX_STRATEGY_TASK::ExecutionTimeUom, ORA_IEX_STRATEGY_TASK::Name, ORA_IEX_STRATEGY_TASK::OptionWaitTime, ORA_IEX_STRATEGY_TASK::OptionWaitTimeUom, ORA_IEX_STRATEGY_TASK::PostExecutionWait, ORA_IEX_STRATEGY_TASK::PreExecutionWait, ORA_IEX_STRATEGY_TASK::ScheduleUom, ORA_IEX_STRATEGY_TASK::TemplateName, ORA_IEX_STRATEGY_TASK::WorkType -->
<!-- fscr-update-fields: ORA_IEX_STRATEGY_TASK::Description -->

<!-- E2E-DISCOVERY:COLLECTIONS-SOURCE-BUSINESS-RULES -->
## Executable source-backed business rules

Explicit create inputs are Name, WorkType, CategoryType and EnabledFlag. No FSM import defaults are proven. OptionWaitTime, PreExecutionWait, PostExecutionWait and ClosureTimeLimit must be nonnegative when supplied. For TrxLevelFlag=Y, ExecutionConditionCode is required; ORA_DAYS_LATE requires ExecutionConditionValue and ExecutionConditionOperator and prohibits positive pre/post execution waits; ORA_NA prohibits a positive ExecutionConditionValue. Evaluate effective rows after merging update values with the baseline. Preserve omitted values. UI type/category filtering, seeded-row edit restrictions and ORA_EXTERNAL change-listener clearing are UI-only; they do not establish FSM import restrictions or side effects. Lookup seed codes and labels do not prove target availability; extensible domains remain open to customer values with qualified resolution evidence. TemplateName remains a programmatic BI Publisher reference and is not task identity.

<!-- E2E-DISCOVERY:COLLECTIONS-DESCRIPTION-UPDATE-QUALIFIED -->
## Qualified Description update boundary

Supported: explicit non-empty Description update for an existing custom (non-predefined) task matched by exact Name. Source maps persistent DESCRIPTION and permits custom-task editing; user-reported successful FSM import and UI show the requested value. Confirm custom status using authoritative UI/source evidence before design confirmation; CSV alone does not expose SeededFlag. Omit Description to preserve it. Blank/null clearing, seeded tasks, standalone translations and complete translation/unrelated-row preservation remain unqualified. Source: SRC-LIVE-DESCRIPTION-UPDATE-20261028.

<!-- E2E-DISCOVERY:COLLECTIONS-LOOKUP-EXECUTION-CONTRACTS -->
## Field-specific lookup execution

Six closed-code fields use local validation: EnabledFlag, EscalateYn, OptionalYn, TrxLevelFlag, ExecutionConditionCode and ExecutionConditionOperator. WorkType, CategoryType and ClosureTimeUom/ExecutionTimeUom/OptionWaitTimeUom/ScheduleUom retain target-dependent eligibility checks; seed lists remain extensible. TemplateName requires an exact BI Publisher report/template reference. No public resolver endpoint is claimed or required solely because the UI uses a lookup. Use operation.lookupEvidence keyed by exact field. Each reviewed receipt binds taskCode, operationId, targetKey, field, code, lookupType, environment, release and baselineSha256; requires reviewed=true, matchCount=1, eligible=true, nonblank sourceRef, evidenceKind fusion-ui-lookup/supported-read-only-lookup/reviewed-target-lookup-data, and timezone-qualified verifiedAt reviewed today. These are workflow evidence controls, not new Fusion product rules. Lookup receipts also declare viewApplicationId=695, enabled=true and activeForVerificationDate=true except CategoryType, whose reviewed query has no date filter. CategoryType receipt must match the effective WorkType context. ORA_EXTERNAL WorkType selection needs externalTaskFeatureEnabled=true for the reviewed UI feature filter; no FSM prohibition is inferred. TemplateName needs reportContext instead of lookup date/flag fields. Receipts describe reviewed evidence, not an automated source-authenticity check. Source seed files and setup-task exports alone do not prove target lookup availability. Generic satisfied prerequisites and unresolved-field overrides cannot bypass these checks. Closed-code validation does not introduce import defaults or qualify additional update fields. The assisted skill must inspect cited target evidence before creating a receipt. Missing target evidence triggers a bounded follow-up before candidate creation; no automatic lookup or live import is authorized.

<!-- E2E-DISCOVERY:COLLECTIONS-ACCEPTED-TRANSLATION-RECONCILIATION -->
## Translation reconciliation and preservation

Translation reconciliation matches exported parent Name reference plus Language within the same environment, release and compatible language scope. Source declares physical WorkItemTempId/Language linkage; accepted manual US/KO round trip validates snapshot matching and preservation. This is not a hidden-ID import key, a new independent child operation, cross-environment remapping verification or a translation mutation contract. Reject duplicate/blank snapshot keys and orphan parent references. Parent Description is translated: the registered VL view selects TL.DESCRIPTION for the session language. A controlled Description-only FSM import changed both US and KO Description values when both SourceLang values were US and both original Descriptions matched the parent. This observation does not establish a universal propagation algorithm. Before such an update, disclose and confirm every evidence-backed expected translation effect, bound to the exact parent, Language, original Description, requested resulting Description and unchanged SourceLang. Do not silently infer or ignore a translation effect. Reconcile each declared effect exactly and preserve all remaining translation business values and unrelated rows. Unknown language/source-language or independently translated-value behavior requires bounded clarification and authoritative target evidence; no independent translation write or new field mutability is granted.

## Optional create operation boundary

Apply the release-bound optional create contract in `ora_input_validation.md`. Permit only declared optional fields for 11.13.27.01.0 with explicit values and existing target receipts. This removes the four-field-only preparation restriction; it does not broaden update overrides, grant independent translation writes, or qualify values/releases beyond the controlled persisted observation (SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105).

## Correspondence preflight scope

A valid TemplateName operation requires its reviewed report/template receipt and reportContext; it does not require FulfilTempId, FulfilTempName or XdoTemplateId. Their independent mutation restrictions are not blockers for this reviewed correspondence path. Do not infer a mapping for an explicitly requested FulfilTemp* operation. The documented TemplateName create value has controlled persistence evidence for 11.13.27.01.0 (SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105); this grants no independent FulfilTemp* mutability or broad release qualification.
