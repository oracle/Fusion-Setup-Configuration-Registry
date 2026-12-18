# Manage Capitalized Interest Rate Schedules design enforcement

## Design Rules

| Rule | Condition | Required Behavior |
| --- | --- | --- |
| Exact business keys | Schedule name is global. A version belongs to its schedule. A multiplier is keyed by version, organization and rate. | Create only an absent identity. Mark an existing row for explicit update or no change. |
| Version dates | Changing one version can change an adjacent boundary to one day before or after it. | Show every adjacent effect and hold an update when the adjacent state is incomplete. |
| Hierarchy with multipliers | A populated version already has multipliers. | Hold an in-place hierarchy or start-organization change. |
| Build | A build can commit setup and materialize effective rates. Eligible new or changed versions require a multiplier and cannot be held. | Treat Build as a separate human action. Reopen the saved setup and confirm intended version status and resolved multiplier values after Build. A completion banner is insufficient. |

Require exact target and approved business intent for any downstream operation. The proposal describes existing and intended rows and their dependencies. It cannot release an import or confirm saved state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIRS.DESIGN | decision | 4 | design_enforcement | planned->CIRS.PROPOSAL;blocked->CIRS.HOLD | CIRS.DEFAULTS | stop | Check exact identities, intended changes, preserved state and applicable side effects |
