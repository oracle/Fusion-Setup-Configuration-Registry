# Manage Invoice Formats Dependency Readiness

## Required Dependency Order
| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Routed context | Bind one project and environment. |
| 2 | Current task data and schema | Obtain a complete current format baseline and a task-bound native template. A verified header-only data export is sufficient baseline evidence for Create. |
| 3 | Reference choices | Resolve Format Type, Grouping Option, and Grouping Column. |
| 4 | Package validation | Validate FSM+CSV package and references. |
| 5 | Approved execution | Delegate immutable package to core.data-loader. |

## Dependency Rules
| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJBIF.CONTEXT | Routed project and target context | Yes | Every request | Verify | FSCR routed workflow | | Binds all reads and package work | Select project and environment | Project and environment |
| PJBIF.CURRENT_DATA | Current format baseline and native template | Yes | Create or update | Lookup | shared.setup-export.task-level-export | resolve_existing_invoice_format | Check name availability on Create and exact saved identity on Update | Accept a verified header-only data export for Create; require an exact existing header and its details for Update | Current format state and native schema |
| PJBIF.REFERENCES | Format, group, and column choices | Yes | Create or update | Lookup | Approved reference read, assisted selector, or qualified product seed fallback | resolve_invoice_group_column | Prevents cross-group selection | Resolve the exact reference choices independently of format rows | Exact native names and applicable codes |

## Dependency Classification
| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| MISSING_CONTEXT | Project or target is absent | No |
| REFERENCE_UNAVAILABLE | Current export/read cannot be obtained | No |
| REFERENCE_AMBIGUOUS | Exact match is not unique | No |
| READY_FOR_PACKAGE | Inputs and references resolve exactly once | Yes |

## Task Nodes
| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBIF.DEPENDENCIES | step | 20 | resolve_dependency | ready->PJBIF.FORMAT_TYPE;blocked->PJBIF.ISSUES | PJBIF.VALIDATE | stop | Valid request |
