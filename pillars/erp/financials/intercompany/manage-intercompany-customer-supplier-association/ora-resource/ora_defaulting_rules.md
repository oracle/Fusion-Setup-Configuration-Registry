# Customer Supplier Association Default Handling

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Organization scope | None; explicit all-organizations or one organization required | New definition | No | |
| Omitted update fields | Preserve complete matched baseline values in supported fields | Update after physical contract verification | No | resolve_iccs_existing |
| Customer and supplier | No invented party, account, site or BU | Every definition | No | |
| IDs, audit and version | Native generated/template handling; no user default | Preparation | No | resolve_iccs_package |
| Blank, null and flags | No conversion, clearing or copied sibling flag default | Every definition | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICCS_DEFAULTS | step | 40 | apply_default | success->ICCS_DESIGN;failure->ICCS_ISSUES | ICCS_DEPENDENCIES | stop | Preserve explicit intent and verified omitted update values; never infer organization scope, flags or clearing |
