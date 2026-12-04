# Service Types Dependency Readiness

## Native FSM branch

Require active project-bound Run Book and exact task/target, genuine fresh
template and complete current-data exports through the shared exporter, actual
terminal logs and task-owned hash/project/run-bound receipts. Validate their
owning workflow provenance independently; a user-written receipt is not proof
of a live read. Require fixed existing parent and unambiguous child state.
Before write recheck the selected target/current-state baseline, exact guarded
updates and absence/conflict classification. Any drift holds the whole package.
Hand the exact original package and domain evidence to the installed Data Loader workflow; it owns source integrity and task validation.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.FSM_DEPENDENCIES | step | 3 | resolve_dependency | ready->PJFST.FSM_MAPPING;issues->PJFST.ISSUES | PJFST.FSM_VALIDATE | stop | Native source provenance, current references and target verified |

## Read-only Apps Common and local comparison rules

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| parent | Existing extensible standard lookup | Yes | Create/review | Lookup | Selected Apps Common capability | resolve_service_type_parent | Fixed parent must already exist | Resolve at PJFST.PARENT; never create a lookup type | Exact parent and access state |
| codes | Complete exact code state | Yes | Create/review | Lookup | Selected Apps Common capability | find_service_type_codes | No duplicate writes or partial-read absence | Resolve at PJFST.CODES before classification | Exact rows/absence and completeness |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Core workflow boundary | Selected project has active runbook and matching task context; owning capability has selected target and preflight. If missing, return issues without a live call |
| 2 | Input defaults | Apply documented omitted-create defaults before comparing desired state |
| 3 | Parent then codes | Following lookup nodes execute the named resolvers once; dependency node does not issue duplicate reads |
| 4 | Design and preview | All requested rows classified before write preview; preview readiness does not require already-granted approval |

Read-only Apps Common review and local comparison require no import approval.
They do not authorize creation: any write requires the separately selected
native FSM preparation and owning Data Loader workflow.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.DEPENDENCIES | step | 20 | resolve_dependency | ready->PJFST.DEFAULTS;issues->PJFST.ISSUES | PJFST.VALIDATE | stop | Supported request after core project/capability preflight; missing evidence is issues |
