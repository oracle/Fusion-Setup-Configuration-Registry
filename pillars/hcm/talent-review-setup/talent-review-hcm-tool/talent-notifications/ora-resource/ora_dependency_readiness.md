# Dependency Readiness

Source: developer-selected existing FSM notification contract in pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/references/execution-contract.md and selection-review.md; developer-specified ProductCode HRR. This extension does not modify or delegate to the Profile provider. See ../references/execution-contract.md for the HRR execution contract.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TRN.TARGET | Configured environment, active Run Book/task binding, effective catalog and selected authenticated executor | Yes | Live modes | Verify | Task-local offline preflight and selected core/shared authentication contract | verify_notification_execution_prerequisites | Prevent cross-target dispatch; Fusion enforces authorization | Run the local preflight; authenticate only through the selected executor; do not require advance privilege attestation | Sanitized target and privilege evidence |
| TRN.EXPORT | Approved current-data FSM export and shared artifact validation | Yes | Inspection or implementation | Lookup | Fresh HRT_MANAGE_TALENT_NOTIFICATIONS export | resolve_notification_inventory | Authoritative HRR identity and state | Approve exact export request immediately before dispatch | Validated archive, SHA-256, job evidence |
| TRN.LOADER | core.data-loader FSM validation, preview, approval and status route | Yes | Changed implementation | Verify | Selected core.data-loader contract and completed preflight evidence | verify_notification_execution_prerequisites | Local preparation is not approval | Read its contract and pass immutable package/task context | Verified selected route and readiness evidence |
| TRN.READBACK | Successful recorded import and separately approved fresh export | Yes | Continuation verification | Lookup | Fresh same-target FSM export after successful import | resolve_notification_readback | Confirm actual state without replay | Resume existing request; approve readback export | Readback archive and status evidence |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TRN.DEPENDENCIES | decision | 2 | resolve_dependency | ready->TRN.INVENTORY;blocked->TRN.BLOCKED | TRN.INPUT | stop | Complete mode-specific target/catalog/privilege and export gates. |
