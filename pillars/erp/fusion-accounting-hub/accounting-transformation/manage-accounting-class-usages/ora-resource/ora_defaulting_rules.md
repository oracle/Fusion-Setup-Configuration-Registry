# Accounting Class Usages Defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Existing fields | Preserve captured storage including null | Omitted update | No | resolve_acu_assignments |
| ProgramOwnerCode and AssignmentOwnerCode | Use the ownership established by the native session | Create/copy | No | resolve_acu_owner_context |
| EnabledFlag | Use the requested status or a documented target FSM default | New assignment | No | resolve_acu_fsm_contract |
| Ledger | No guessed ledger; retain validated ledger/global intent | Create/update | No | resolve_acu_ledger |
| AssignmentCode | Use the intended usage short name | Create/copy | No | resolve_acu_fsm_contract |
| IDs, audit and versions | No client-generated defaults; native migration resolves references/keys | All requests | No | resolve_acu_fsm_contract |

Explicit blank never receives a default. For a copy, use a distinct usage key
and revalidate ownership, ledger, enabled state and accounting classes.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACU.APPLY_DEFAULTS | step | 40 | apply_default | resolved->ACU.ENFORCE_DESIGN;blocked->ACU.HANDLE_ERROR | ACU.CHECK_DEPENDENCIES | stop | Preserve omitted storage and clear intent without inventing required values |
