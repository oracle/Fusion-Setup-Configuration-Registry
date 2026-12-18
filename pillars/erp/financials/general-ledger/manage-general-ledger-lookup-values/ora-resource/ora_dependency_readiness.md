# Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GLLOOKUP.DEPENDENCIES | decision | 2 | resolve_dependency | ready->GLLOOKUP.DESIGN;blocked->GLLOOKUP.STOP | GLLOOKUP.VALIDATE | stop | Validated exact-task input |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Lookup type and view application | Match the type and view application to one eligible parent. |
| 2 | Reference data set | Verify an existing reference set in the target environment and preserve the portable SetCode. |
| 3 | Translation parent | Resolve each translation to the exact type or code row using its complete link. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GLLOOKUP.TYPE | Lookup type and application context | Yes | Lookup code request | Verify | Exact current-task export and parent role | | Parent type defines the application partition and configuration level | Confirm one exact parent tuple | LookupType, ViewApplicationId |
| GLLOOKUP.SET | Reference data set | Yes | Lookup code request | Verify | Approved target-environment evidence | resolve_reference_data_set | Portable set code resolves to target identity | Confirm the intended set code and tenant context | SetCode |
| GLLOOKUP.TRANSLATION | Parent row and installed language | Conditional | Translation row | Verify | Exact current-task export and environment language settings | | Translation row is associated through the parent key | Confirm an exact parent and installed language before any preview | Parent link and Language |
