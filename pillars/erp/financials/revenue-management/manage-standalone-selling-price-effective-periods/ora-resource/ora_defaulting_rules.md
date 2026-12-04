# Effective period defaults

No product default is established for dates, names, flexfields, Language or SourceLang. Preserve explicit values and all unspecified existing values. Do not equate missing input with clearing a CSV cell. Framework blank/null/default semantics remain unqualified.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.DEFAULTS | step | 40 | apply_default | success->SSP_EFF_PRD.DESIGN;failure->SSP_EFF_PRD.RETURN_ISSUES | SSP_EFF_PRD.DEPENDENCIES | stop | always |
