# Accounting Class Usages Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native contract | Establish requested operation and evidence coverage |
| 2 | Process/references | Resolve process, application, ownership and applicable ledger/class domains |
| 3 | Assignment/children | Resolve relationships and check enabled usages in the affected ledger |

This is task-local validation order, not cross-task migration ordering.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ACU_DEP_CONTRACT | Native FSM support | Yes | All operations | Verify | Captured target evidence | resolve_acu_fsm_contract | Flags do not define payloads/null/delete semantics | Acquire specification through owning workflow | Native contract |
| ACU_DEP_PROGRAM | Process/application | Yes | Process/descendant work | Verify | Captured target evidence | resolve_acu_program | Destination references must resolve | Supply business names if not established | Process/application |
| ACU_DEP_ASSIGNMENT | Parent/sibling state | Conditional | Assignment/child mutation | Verify | Captured target evidence | resolve_acu_assignments | Prevent orphans and incomplete conflict checks | Acquire the baseline for the affected process, usage and ledger | Assignment, children, siblings |
| ACU_DEP_LEDGER | Destination ledger | Conditional | Nonblank ledger/scope change | Verify | Target reference evidence | resolve_acu_ledger | Native resolves LedgerName | Resolve desired destination ledger | Target ledger/global bucket |
| ACU_DEP_DOMAIN | Class/enabled domains | Conditional | Class/enabled input | Verify | Target class lookup and native usage status contract | resolve_acu_domains | Resolve class identity or status | Record the target class match and effective dates for a new membership | Class/flag |
| ACU_DEP_OWNER | Customer creation context | Conditional | Create/copy | Verify | Native workflow/session evidence | resolve_acu_owner_context | Owner is session-derived | Establish native customer ownership without profile manipulation | Creation ownership |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Evidence complete/consistent | Local resolution only |
| Blocked | Missing, stale, ambiguous or unsupported dependency | No mutation; selected producer acquires evidence |
| Not Applicable | Conditional dependency absent | No lookup/create |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACU.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | resolved->ACU.APPLY_DEFAULTS;blocked->ACU.HANDLE_ERROR | ACU.VALIDATE_INPUT | stop | Resolve applicable dependencies without creating missing reference setup |
