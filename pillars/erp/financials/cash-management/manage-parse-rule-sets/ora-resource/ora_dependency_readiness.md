# Manage Parse Rule Sets Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Environment and executor | Bind target environment, release, approved executor and current effective FSM/task access evidence |
| 2 | Source packages | Obtain same-target exact-task fresh current export and template through shared.setup-export.task-level-export |
| 3 | Business design | Resolve parent/rule identity, choices and transaction-code prerequisite; preserve unrelated data |
| 4 | Run Book and loader | Require active Run Book and current core.data-loader validation, immutable preview and approval |
| 5 | Persistence verification | Require terminal import success, zero failed rows, no unresolved warnings and a fresh exact-task export |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| target_identity | Exact environment, task and release | Yes | Before source export or handoff | User Provided | Approved project context |  | Source release is not target-environment identity | Do not relabel a 27A export as 26.10 | Environment, task, release, evidence time |
| executor_access | Effective FSM and task access | Yes | Before export or handoff | User Provided | Authorized effective-access report or administrator attestation |  | Service success proves only that action; inherited access must be covered | Use the existing parent entitlement gate; no invented privilege identifier | Executor and current environment-bound access evidence |
| existing_identity | Exact parent/rule target | Yes | Update or duplicate-create check | Lookup | Fresh exact-task baseline | resolve_existing_identity | No business-unit or reference-data-set selector occurs in this package | Require one exact target for update and zero for create | Complete unchanged portable identity |
| transaction_code | Target-environment transaction code | Conditional | Nonblank TrxCode supplied | Lookup | Authorized target setup evidence; source-backed FSM resolver | resolve_transaction_code | A code from another environment is not prerequisite proof | Obtain exact target setup evidence when available; FSM remains authoritative | Portable TrxCode; service owns resolved numeric IDs |

A new rule set needs at least one child. An existing set is the parent prerequisite for adding child rules. Bank, bank account, BU and ledger creation are not implicit prerequisites for defining a parse rule set. Assignment to downstream bank-statement processing is a separate task. No related setup is silently created.

## Task Nodes

Lookup readiness is release-specific: table-column existence and a later-release export do not establish CE_PARSE_SOURCE_FIELD or CE_PARSE_TARGET_FIELD membership on 26.10. Use this package's separate 26.10 domains; unavailable enhancement choices stop before candidate generation. Lookup seeding is not a prerequisite operation authorized by this task. A future 27.01-maintenance or main (27.04) contribution requires release-matched seed evidence and regenerated domains, not an unconditional copy of either the 26.10 list or a later environment's list.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRS.DEPENDENCIES | decision | 20 | resolve_dependency | ready->PRS.DEFAULTS;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | PRS.INPUT | stop | After input validation |
