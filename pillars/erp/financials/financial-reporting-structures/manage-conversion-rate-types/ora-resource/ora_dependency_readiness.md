# Manage Conversion Rate Types dependencies

Authoring source: manage-conversion-rate-types-fscr-resource-analysis.xlsx,
Dependencies!A6:D11 and User Inputs!A16:D16. The workbook identifies required
facts; it does not satisfy a new run's target, currency or Run Book checks.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.DEPENDENCIES | step | 40 | resolve_dependency | ready->CRT.DESIGN;blocked->CRT.ISSUES | CRT.DEFAULTS | stop | After values are resolved and defaulted |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target task baseline | Confirm the current target's populated task export and its original metadata |
| 2 | Currency definitions | Verify every pivot/contra selector with the declared resolver |
| 3 | Active project Run Book | The caller validates project, task, sequence and environment before Data Loader validation and submission |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CRT.BASELINE | Task format and current state | Yes | Always | Verify | Successful populated export in selected project | find_conversion_type_baseline | Establishes portable identity, duplicates and safe field preservation | Refresh through the selected FSCR exporter if missing or stale | Parent/children and immutable baseline reference |
| CRT.CURRENCIES | Existing monetary currencies | Conditional | Pivot/contra values supplied or retained | Verify | Current target REST currenciesLOV | resolve_conversion_currencies | Currency setup must exist and be eligible before conversion type setup | Correct the selected code/name or route currency setup separately; never create it inside this task | Eligible canonical codes and lookup receipt |
| CRT.RUNBOOK | Bound project task | Yes | Import will be submitted | Verify | Active project state and canonical task context validated by core.data-loader | verify_conversion_runbook_binding | Prevents importing under another environment or Run Book | Complete the routed project readiness choice and Run Book binding first | Active project/task context |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| READY | Required evidence exists for the selected environment and request | Declared read-only lookups only; creation still requires loader gates |
| MISSING | Required baseline, currency, task context or readiness handoff is absent | Resolve the declared prerequisite; no import |
| INVALID | Mismatched environment, ambiguous identity or failed lookup | No creation or endpoint fallback |

A ledger, chart of accounts, legal entity, accounting configuration review, daily rate row and ESS calculation run are not prerequisites for creating a conversion rate type. Do not inherit the DAS/ledger workflow. Daily-rate calculation is a separate task.
