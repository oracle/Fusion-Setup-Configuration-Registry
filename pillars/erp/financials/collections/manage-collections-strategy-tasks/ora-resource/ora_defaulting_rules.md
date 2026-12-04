# Collections Strategy Task defaults

## Authority and boundaries

Source IDs refer to the exact reviewed source register below. Package structure establishes serialization only. UI defaults and ListBindings establish UI behavior only. Unresolved import behavior remains TBD and cannot silently become a supported value, operation or default. Run Book owns input and orchestration; core.data-loader owns package processing, immutable preview, approval and writes.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_IEX_STRATEGY_TASK.CategoryType | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.ClosureTimeLimit | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.ClosureTimeUom | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.EnabledFlag | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.EscalateYn | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.ExecutionTimeUom | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.OptionWaitTime | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.OptionWaitTimeUom | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.OptionalYn | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.PostExecutionWait | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.PreExecutionWait | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.ScheduleUom | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.ScheduleWait | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.WorkType | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |
| ORA_IEX_STRATEGY_TASK.TrxLevelFlag | No automatic import default | For every create/update request: collect required values explicitly; preserve omitted update values; resolve material optional-create omission questions before candidate preparation | No |  |

No sample row, display label, typical business value or UI initialization may become an import default. EO UserHistory audit ownership is separate from business defaults. Source: SRC-CODE-UI-VO, SRC-CODE-IMPORT-VO, SRC-CODE-EO, SRC-UI-CREATE.

## UI initialization evidence

The following values are observed UI initialization behavior only. Actual FSM default/blank materialization remains unqualified. This skill does not assert that Fusion has no defaults and does not substitute UI values for explicit import inputs.

| Field | Observed UI initialization |
|---|---|
| ORA_IEX_STRATEGY_TASK.CategoryType | CALL (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.ClosureTimeLimit | 0 (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.ClosureTimeUom | DAY (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.EnabledFlag | Y (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.EscalateYn | N (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.ExecutionTimeUom | DAY (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.OptionWaitTime | 0 (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.OptionWaitTimeUom | DAY (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.OptionalYn | N (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.PostExecutionWait | 0 (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.PreExecutionWait | 0 (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.ScheduleUom | DAY (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.ScheduleWait | 0 (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.WorkType | MANUAL (UI-owned only, SRC-CODE-UI-VO) |
| ORA_IEX_STRATEGY_TASK.TrxLevelFlag | N (UI-owned only, SRC-CODE-UI-VO) |

Missing material input triggers a bounded follow-up; it is never silently filled. Source: SRC-CODE-UI-VO.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX_TASK_DEFAULTS | step | 4 | apply_default | success->IEX_TASK_DESIGN;failure->IEX_TASK_RETURN_ISSUES | IEX_TASK_DEPENDENCIES | stop | Selected exact task before candidate preparation |

## Optional create contract

The optional create fields in ora_input_validation.md add no defaults and are not mandatory. Preserve the four explicit mandatory inputs. Omit unspecified optional fields; explicit blank/default behavior is unqualified. A numeric zero is an explicit value, not an inferred default.

## Correspondence binding scope

Do not synthesize FulfilTempId, FulfilTempName or XdoTemplateId to accompany TemplateName. Their absence is not a missing default or prerequisite for the reviewed correspondence path. Neither ScheduleUom nor ExecutionTimeUom supplies an inferred value for the other.
