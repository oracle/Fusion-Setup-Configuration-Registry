# Revenue Category Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LookupType | PJF_REVENUE_CATEGORY | Fixed task scope; never user-selected | No | |
| EnabledFlag | Y | Absent only on new customer create; disclose in proposal | No | |
| Description, dates, DisplaySequence | No task default | Absent on create means empty new native cells; absent on update means preserve exact existing cells | No | |
| ViewApplicationId and SetId | 0 | Fixed model identity; not CSV inputs | No | |
| Tag | No task default | Omitted on create means empty native Tag cell; omitted on update retains the existing value; supplied content is not defaulted | No | |
| Parent/audit | No task default | Preserve genuine parent and existing update audit cells; new child audit cells empty; never create parent or accept audit input | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| REVCAT.DEFAULTS | step | 20 | apply_default | applied->REVCAT.PARENT;issues->REVCAT.ISSUES | REVCAT.INPUT | stop | Apply only disclosed new-row defaults; no update defaults |
