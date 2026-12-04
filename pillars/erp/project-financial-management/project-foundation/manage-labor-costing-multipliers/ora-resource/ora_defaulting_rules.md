# Labor Costing Multiplier Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| From Date | Application view supplies session-local current date at midnight; entity defines current database date. Require explicit From Date and serialize YYYY/MM/DD for the FSM create branch | New application row omits date; never apply the application default to CSV | No | |
| To Date | Omitted on a new-name create means open-ended; emit an empty native CSV field, as in the target populated export | New create proposal lacks end | No | |
| Name and Multiplier | No established default; require supplied values | Create | No | |
| Existing-row omissions | No established import preservation, blank or null rule; retain change intent and hold | Any update, end-date or clear proposal | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCM.DEFAULTS | step | 2 | apply_default | recorded->LCM.DEPENDENCIES | LCM.INPUT | stop | Record precedence and open-ended intent without inventing import defaults |
