# Performance obligation templates: reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_item | Item assignment | OrganizationCode; ItemNumber | Routed evidence only; public lookup endpoint unverified | OrganizationId; InventoryItemId | Resolve organization code first, then organization ID and item number | Use verified reference only | Block zero, ambiguous or unverified matches |
| resolve_memo | Memo-line assignment | SetCode; MemoLineName | Routed evidence only; public lookup endpoint unverified | SetId; MemoLineSeqId | Resolve set code first, then memo-line name and set ID | Use verified reference only | Block zero, ambiguous or unverified matches; the import hook reads the first result |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POT.LOOKUPS | step | 20 | evaluate_result | success->POT.DEPENDENCIES;failure->POT.RETURN_ISSUES | POT.INPUT | stop | always |
