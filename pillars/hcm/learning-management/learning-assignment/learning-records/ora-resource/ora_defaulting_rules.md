# Assignment defaulting

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LearningRecordPurgeFlag | N | Logical lifecycle operation with omitted purge flag; native action stays MERGE | No |  |
| All other supplied fields | No inferred default | Preserve the captured user value; rely on exact documented target defaults only after review | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LR.APPLY_DEFAULTS | decision | 4 | apply_default | passed->LR.ENFORCE_DESIGN;blocked->LR.RETURN_ISSUES | LR.RESOLVE_REFERENCES | stop | Selected task request; apply only the documented operation and conditional rules |
