# Performance obligation identification rules â€” defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Existing grouping attributes and translations | Preserve verified current values | Existing rule comparison | No | |
| Header import mapping ID | Assign a unique positive source ID for a new header and preserve the exported ID for an update. The import hook parses PerfObligationGroupRuleId before remapping by Name. | Header supplied | No user override | |
| Target database identifiers | Leave creation to the import service | New rule | No | |
| Priority and satisfaction method | Ask for business intent when missing | New rule | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POIR.DEFAULTS | step | 40 | apply_default | success->POIR.DESIGN;failure->POIR.RETURN_ISSUES | POIR.DEPENDENCIES | stop | always |
