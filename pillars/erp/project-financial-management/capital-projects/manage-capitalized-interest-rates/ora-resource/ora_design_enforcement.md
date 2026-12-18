# Manage Capitalized Interest Rates design enforcement

## Design Rules

| Rule | Condition | Required Behavior |
| --- | --- | --- |
| Exact business keys | Rate name identifies the header, business unit identifies its detail, and expenditure type identifies an exclusion within that detail. | Preserve other business units and omissions. Add only explicitly requested new exclusions. |
| Effective dates | An applicable accounting period is associated with a rate. | Preserve its coverage. Start must not move after its start or end before its end. |
| References to rates | Entered and built schedule multipliers may reference a rate. | Hold deletion, rename, explicit clearing and replacement of the exclusion collection. |
| Budget basis | The plan type is required for Budget in the setup UI. | Hold Budget and automatic plan-type clearing until the exact target behavior is verified. |

Require exact target and approved business intent for any downstream operation. The proposal describes existing and intended rows and their dependencies. It cannot release an import or confirm saved state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.DESIGN | decision | 4 | design_enforcement | planned->CIR.PROPOSAL;blocked->CIR.HOLD | CIR.DEFAULTS | stop | Check exact identities, intended changes, preserved state and applicable side effects |
