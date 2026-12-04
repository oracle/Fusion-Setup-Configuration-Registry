# Manage Collections Strategies defaults and omission

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Business input | No invented business default; do not copy create-UI defaults | Any omitted new business value | No |  |
| Omitted existing writable value | Exact fresh-baseline value | Same-identity update with field omitted from business request | No |  |
| New nullable scalar without a declared model default | Blank/null when not requested; distinguish from missing mandatory input | Create of a selected entity | No |  |
| CreatedBy and LastUpdatedBy | Entity history context; service VO marks both read-only and XML reader skips supplied columns | Create/update; retain canonical headers | No |  |
| Generated primary IDs and parent FK mappings | Migration helper target-key mapping or globally unique ID generation | Create/upsert through native import | No |  |

## Source and execution boundary

Source contracts: exact-task FSM metadata/template, task import AM/VO/EO, declared view links, migration helper and ADF XML/entity lifecycle. Source-level support is distinct from a successful live import. Run Book and the selected Data Loader own processing, approval and writes. These rules do not create a separate execution route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STRATEGY_APPLY_DEFAULTS | step | 40 | apply_default | pass->STRATEGY_CHECK_DESIGN;missing->STRATEGY_RETURN_ISSUES;failed->STRATEGY_RETURN_ISSUES | STRATEGY_CHECK_DEPENDENCIES | stop | When this task is selected |
