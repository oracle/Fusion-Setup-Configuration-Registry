# Staffing Status Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PSS.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->PSS.DEFAULTS;invalid->PSS.ISSUES | PSS.REFERENCES | stop | Evaluate the selected native source and applicable supported language reference |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native task identity/source | Bind the exact FSM task and parent/translation member contract |
| 2 | Translation language | Resolve each requested language through its supported common lookup |
| 3 | Core handoff | Let the owning Run Book/Data Loader contracts perform native source validation, immutable artifact and approval steps |

This is task-local readiness, not cross-task implementation sequencing.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PSS.LANGUAGE | Oracle language identity | Conditional | Translation requested | Lookup | Common Fusion languages LOV | resolve_status_language | Native language keys differ from arbitrary language display text | Supply the desired language in business wording | Canonical Language and SourceLang independently |

## Supplied Native Source

Current native definition rows, when supplied, are used as comparison and
preservation context for the exact ObjectType/StatusName tuple. Do not require
an additional current-definition service, export or receipt to enter the task.
The native FSM importer remains authoritative for its business validation.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Native source and applicable supported language choices are available | Selected language lookup only |
| Missing business input | Required status name or requested translation language/text is absent | Ask for that business choice |
| Proven conflict | Candidate rows, supplied native context or native validation positively establish a duplicate/protected action | Explain the actual rule and affected fields; no silent replacement |
