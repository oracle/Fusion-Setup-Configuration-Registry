# Collections Strategy Task dependencies

## Authority and boundaries

Source IDs refer to the exact reviewed source register below. Package structure establishes serialization only. UI defaults and ListBindings establish UI behavior only. Unresolved import behavior remains TBD and cannot silently become a supported value, operation or default. Run Book owns input and orchestration; core.data-loader owns package processing, immutable preview, approval and writes.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact target baseline | Fresh exact-task current-data export and template; do not substitute historical source environments |
| 2 | Choice and reference evidence | Resolve exact field-specific contract before a supported automated resolver claim |
| 3 | Parent/translation package | Preserve root/translation topology; translation package membership does not prove independent implementor ownership |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| IEX_CHOICE_01 | CategoryType | Conditional | When CategoryType is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_category_type | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_02 | ClosureTimeUom | Conditional | When ClosureTimeUom is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_closure_time_uom | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_03 | EnabledFlag | Conditional | When EnabledFlag is supplied or changed | Satisfied | Reviewed closed source code set | resolve_strategy_task_enabled_flag | No external identity resolution for closed codes; SRC-CODE-LOOKUP-VALUES-REVIEW | Validate codes locally; reject unknown values; no default | Canonical package code |
| IEX_CHOICE_04 | EscalateYn | Conditional | When EscalateYn is supplied or changed | Satisfied | Reviewed closed source code set | resolve_strategy_task_escalate_yn | No external identity resolution for closed codes; SRC-CODE-LOOKUP-VALUES-REVIEW | Validate codes locally; reject unknown values; no default | Canonical package code |
| IEX_CHOICE_05 | ExecutionTimeUom | Conditional | When ExecutionTimeUom is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_execution_time_uom | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_06 | OptionWaitTimeUom | Conditional | When OptionWaitTimeUom is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_option_wait_time_uom | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_07 | OptionalYn | Conditional | When OptionalYn is supplied or changed | Satisfied | Reviewed closed source code set | resolve_strategy_task_optional_yn | No external identity resolution for closed codes; SRC-CODE-LOOKUP-VALUES-REVIEW | Validate codes locally; reject unknown values; no default | Canonical package code |
| IEX_CHOICE_08 | ScheduleUom | Conditional | When ScheduleUom is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_schedule_uom | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_09 | TemplateName | Conditional | When TemplateName is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_template_name | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_10 | WorkType | Conditional | When WorkType is supplied or changed | Blocked | Reviewed target lookup selection; exact code and context | resolve_strategy_task_work_type | Require a candidate-design-bound target selection receipt; supported UI or read-only evidence; source seeds and task exports alone do not prove availability | Ask for the missing exact target lookup evidence; preserve unresolved material inputs and all approval gates | Canonical code with operation.lookupEvidence receipt |
| IEX_CHOICE_11 | TrxLevelFlag | Conditional | When TrxLevelFlag is supplied or changed | Satisfied | Reviewed closed source code set | resolve_strategy_task_trx_level_flag | No external identity resolution for closed codes; SRC-CODE-LOOKUP-VALUES-REVIEW | Validate codes locally; reject unknown values; no default | Canonical package code |
| IEX_CHOICE_12 | ExecutionConditionCode | Conditional | When ExecutionConditionCode is supplied or changed | Satisfied | Reviewed closed source code set | resolve_strategy_task_execution_condition_code | No external identity resolution for closed codes; SRC-CODE-LOOKUP-VALUES-REVIEW | Validate codes locally; reject unknown values; no default | Canonical package code |
| IEX_CHOICE_13 | ExecutionConditionOperator | Conditional | When ExecutionConditionOperator is supplied or changed | Satisfied | Reviewed closed source code set | resolve_strategy_task_execution_condition_operator | No external identity resolution for closed codes; SRC-CODE-LOOKUP-VALUES-REVIEW | Validate codes locally; reject unknown values; no default | Canonical package code |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact required value and authoritative context are evidenced | Read-only lookup only if supported path is established; all writes through active core.data-loader |
| Blocked | Import/resolver contract remains unresolved or target value is unverified | No automatic resolver or mutation based on invented behavior |
| Application validation | Implementor explicitly accepts a disclosed evidence-unresolved field/candidate through normal governance | No bypass of package identity, key/audit, known-invalid rules or candidate-specific approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX_TASK_DEPENDENCIES | step | 3 | resolve_dependency | success->IEX_TASK_DEFAULTS;failure->IEX_TASK_RETURN_ISSUES | IEX_TASK_LOOKUPS | stop | Selected exact task before candidate preparation |

<!-- E2E-DISCOVERY:COLLECTIONS-ACCEPTED-TRANSLATION-RECONCILIATION -->
## Accepted translation snapshot identity

Translation reconciliation matches exported parent Name reference plus Language within the same environment, release and compatible language scope. Source declares physical WorkItemTempId/Language linkage; accepted manual US/KO round trip validates snapshot matching and preservation. This is not a hidden-ID import key, a new independent child operation, cross-environment remapping verification or a translation mutation contract. Reject duplicate/blank snapshot keys and orphan parent references. Parent Description is translated: the registered VL view selects TL.DESCRIPTION for the session language. A controlled Description-only FSM import changed both US and KO Description values when both SourceLang values were US and both original Descriptions matched the parent. This observation does not establish a universal propagation algorithm. Before such an update, disclose and confirm every evidence-backed expected translation effect, bound to the exact parent, Language, original Description, requested resulting Description and unchanged SourceLang. Do not silently infer or ignore a translation effect. Reconcile each declared effect exactly and preserve all remaining translation business values and unrelated rows. Unknown language/source-language or independently translated-value behavior requires bounded clarification and authoritative target evidence; no independent translation write or new field mutability is granted. Source: SRC-ACCEPTED-TRANSLATION-SNAPSHOT-20261028.

## Optional create contract

Optional create permission for the release-bound wait/unit/TemplateName fields does not satisfy prerequisite lookups or downstream task existence. Require the existing target receipts and fresh persisted export before Strategies/Assignments use newly created tasks. Other correspondence bindings remain unresolved.

## Correspondence binding scope

For a reviewed TemplateName correspondence design, FulfilTempId/FulfilTempName/XdoTemplateId are not dependencies and their unresolved independent-write contracts must not block it. Target reportContext/TemplateName evidence remains mandatory. Explicit requests to modify those other fields require separate clarification/evidence.
