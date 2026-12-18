# Resource Management Options Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRMIO.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->PRMIO.DEFAULTS;conflict->PRMIO.ISSUES | PRMIO.REFERENCES | stop | Native source and represented option choices available |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native context | Bind exact task, target and enterprise identity from existing source/context |
| 2 | Requested option domains | Resolve business wording where needed and retain explicit native codes |
| 3 | Coordinated impact | Preserve unrelated enterprise target and apply the core owner's artifact/approval rules |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PRMIO.DOMAIN | Option code domain | Conditional | Requested business wording needs native code resolution | Lookup | Applicable standard lookup type or explicitly supplied native representation | resolve_option_domain | A label must map to one native column/code; no arbitrary first match | Supply only a genuinely missing or conflicting business choice | Canonical requested option code |
| PRMIO.CARRIER | Native carrier context | Yes | Package preparation | Satisfied | Existing source metadata, supplied target-bound enterprise identity and verified current values when available | | The native package supplies identity and unchanged fields without requiring an extra reader | Retain source fields and ask only for genuinely required missing business/source content | Enterprise key and requested/preserved settings |
| PRMIO.TARGET | Enterprise target coordination | Conditional | EnterprisePercentage explicitly changed | Satisfied | Explicit coordinated target-utilization intent and existing source value | | The percentage is shared with target utilization | Preserve it for unrelated changes; coordinate an explicit target request once | Reviewed target percentage with other fields retained |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Needed native representation and source context are available | Declared read-only lookup only where needed |
| Needs input | Genuinely missing or conflicting business choice or mandatory source field | Ask once for that concrete value; do not invent it |
