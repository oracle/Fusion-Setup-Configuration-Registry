# Lookup readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| reversal_reason | Enabled Receivables reason | Yes | Every mapping | Lookup | Selected target lookup evidence | resolve_reversal_choices | The reason is the mapping's unique business key | Select an existing enabled reason or arrange separate lookup setup | ReversalReasonCode |
| reversal_category | Enabled Receivables category | Yes | Every mapping | Lookup | Selected target lookup evidence | resolve_reversal_choices | The category assigns the reversal classification | Select one displayed category or its confirmed code | ReversalCategory |

## Required Dependency Order

Resolve both choices and check canonical reason uniqueness across the entire request before the mapping collection read. Distinct display inputs may resolve to the same code. Reject repeated keys even when every other field agrees. Ask for a single intended row for each conflicting key. A disabled *mapping* still occupies its reason, independently of the lookup's enabled status.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RMAP.CHOICES | decision | 30 | resolve_dependency | ready->RMAP.BOSS;blocked->RMAP.ERROR | RMAP.LOV | stop | Verify the resolved choices for both lists, report all invalid choices, and reject duplicate canonical reason codes within the batch |
