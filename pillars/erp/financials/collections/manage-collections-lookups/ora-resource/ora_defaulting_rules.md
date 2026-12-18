# Collections Lookups defaults

Run Book owns business input/orchestration and core.data-loader owns immutable package processing, preview, approvals and every Fusion mutation. These rules do not authorize a direct write. Source IDs resolve in ora_input_validation.md.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| FUN_APP_GENERIC_LOOKUP.EnabledFlag | Y | Create when omitted; serialize explicitly and disclose | No |  | SRC-CODE-EO, SRC-GENERIC-ITEM |
| FUN_APP_GENERIC_LOOKUP.ChangeSinceLastRefresh | N | Create when omitted; serialize and disclose technical flag | No |  | SRC-CLOOK-REFRESH-CREATE-CONTRACT |
| FUN_APP_GENERIC_LOOKUP_TRANSLATION.ChangeSinceLastRefresh | N | Create when omitted; serialize and disclose technical flag | No |  | SRC-CLOOK-REFRESH-CREATE-CONTRACT |

No default type, view, reference set, language, source language, start/end date,
module or DFF context is inferred. Preserve omitted update fields. EO defaults
do not prove import timing; the enabled and create refresh-flag defaults are explicitly serialized.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLOOK_DEFAULTS | step | 4 | apply_default | success->CLOOK_DESIGN;failure->CLOOK_ISSUES | CLOOK_DEPENDENCIES | stop | Create enabled and fixed-N refresh defaults; preserve omitted updates |
