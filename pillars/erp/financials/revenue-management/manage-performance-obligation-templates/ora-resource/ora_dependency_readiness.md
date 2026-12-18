# Performance obligation templates: dependency readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| POT.ITEM | Inventory item in organization | Conditional | Item assignment | Lookup | Target environment | resolve_item | An item number may occur in several organizations | Require OrganizationCode and ItemNumber with a unique verified match | Verified organization and item references |
| POT.MEMO | Memo line in set | Conditional | Memo-line assignment | Lookup | Target environment | resolve_memo | Names can repeat across sets | Require SetCode and MemoLineName with a unique verified match | Verified set and memo line references |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POT.DEPENDENCIES | step | 30 | resolve_dependency | success->POT.DEFAULTS;failure->POT.RETURN_ISSUES | POT.LOOKUPS | stop | always |
