# Product-code defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| FUN_APP_GENERIC_LOOKUP.EnabledFlag | Y | New code when omitted | No | | SRC-CODE-07 |
| FUN_APP_GENERIC_LOOKUP.ChangeSinceLastRefresh | N | New code when omitted | No | | SRC-CODE-07 |
| FUN_APP_GENERIC_LOOKUP.ModuleKey | EXM | New code task context | No | | SRC-CODE-00, SRC-CODE-04 |
| FUN_APP_GENERIC_LOOKUP.ModuleType | APPLICATION | New code task context | No | | SRC-CODE-00, SRC-CODE-04 |

Never default a reference set, an existing value, a business label, a lookup-type identity
or a start date from the current day. Derive module/view only from verified
destination context. Preserve owned translations and framework audit ownership.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPC_DEFAULT | step | 4 | apply_default | success->CPC_DESIGN | CPC_LOOKUP | stop | Apply only entity-owned create defaults; preserve blank updates |
