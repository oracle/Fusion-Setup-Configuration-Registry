# Sprint Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| SprintName, StartDate and EndDate | Require explicit values | plan_create or create | No | |
| SprintId | Fusion assigns the ID when a new sprint is saved | plan_create or create after scoped absence | No | |
| Description | Keep the requested field presence. Write an empty SprintDesc for an omitted or explicitly empty Description on a new sprint. | plan_create or create after scoped absence | No | |
| StartDate and EndDate | Use the verified saved value for each omitted date. Retain both dates in the effective record. | plan_update or update | No | read_sprint_by_id |
| Description | Carry the verified saved Description, including null, when omitted. Write saved null as an empty SprintDesc cell on import. An explicit empty string clears the field. | plan_update or update, or plan_create or create with an exact saved match | No | read_sprint_by_id |
| SprintId and SprintName | Retain the verified saved sprint identity | plan_update or update, or plan_create or create with an exact saved match | No | read_sprint_by_id |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.SPRINT.DEFAULTS | decision | 50 | apply_default | resolved->PJT.SPRINT.DESIGN;unverified->PJT.SPRINT.RETURN_ISSUES | PJT.SPRINT.TARGET | stop | Apply the Standard Defaults to each requested row after scoped absence or independent item verification. Preserve omitted fields on existing sprints and keep requested-field presence and the saved baseline separate from effective values. |
