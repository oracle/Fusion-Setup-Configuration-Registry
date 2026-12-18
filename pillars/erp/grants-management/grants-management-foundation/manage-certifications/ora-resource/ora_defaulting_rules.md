# Certification Resulting Values

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Name | Exact supplied Name | Each definition | No | |
| From Date | No current-date default; require an explicit value for confirmed absent Name only when creation is permitted. With explicit update-only and confirmed absence, preserve the omitted value as unresolved and continue to the reconciliation restriction; do not prepare a creation row or request creation data | New definition when creation is permitted; explicit update-only absence proceeds to design restriction | No | |
| Description and To Date | Empty optional values when omitted | New definition | No | |
| Unrequested existing fields | Carry verified current Name, Description, From Date and To Date into the complete resulting parent row | Matched definition | No | find_certification_exact_name |
| Explicit optional clear | Empty Description or To Date only for an explicit user clear request | Matched definition with that clear requested | No | |
| Required From Date | Retain current value when omitted; an explicit empty/null is invalid | Matched definition | No | find_certification_exact_name |
| Language rows | Preserve saved child Names, descriptions, language codes and source links during supported updates | Matched definition | No | find_certification_exact_name |
| Creation language rows and audit values | FSM generates audit values. Use the qualified header-only strategy or a qualified single source row and verify saved languages and text | New definition | No | resolve_create_languages |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.DEFAULTS | decision | 40 | apply_default | complete->CRT.DESIGN;issues->CRT.ISSUES | CRT.DEPENDENCIES | stop | Inspection passes verified observations unchanged and creates no proposed values. For configuration, construct resulting values from explicit presence plus baseline. No missing operation input is invented. Confirmed absent Name needs explicit From Date only when creation is permitted. If explicit update-only forbids creation for that absent Name, preserve the omitted creation-only values and continue to CRT.DESIGN so its reconciliation restriction returns CRT.REFERENCE_NOT_FOUND before any creation row is prepared. Other missing required values produce CRT.MISSING_INPUT; never substitute today's date |
