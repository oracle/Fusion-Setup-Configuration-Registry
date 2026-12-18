# Manage Standard Unit Costs design enforcement

## Design Rules

| Rule | Condition | Required Behavior |
| --- | --- | --- |
| Pair identity | Book and target category resolve uniquely. | Create only if the pair is absent. Compare existing and requested decimal amounts before proposing an amount update. |
| Blank versus omission | Amount is explicitly blank or null, or omitted on an existing pair. | Hold blank or null input. Omitted amount on an exact existing pair is no change. Do not serialize an empty cost cell. |
| Default discovery scope | The request does not identify a specific book or category and needs suggestions. | Prefer current corporate books and current enabled categories. Broaden suggestions if the user requests it. |
| Explicit reference choice | The user selects a specific book or category outside the default discovery scope. | Keep the explicit choice, show the observed class, enabled status or date finding, and apply the native contract. The default discovery filter does not block it. |
| Native import shape | The target must supply the current native headers and corresponding task metadata. | Hold package construction and submission while the current template, preservation and exact readback are unqualified. |

Require exact target and approved business intent for any downstream operation. The proposal describes existing and intended rows and their dependencies. It cannot release an import or confirm saved state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SUC.DESIGN | decision | 4 | design_enforcement | planned->SUC.PROPOSAL;blocked->SUC.HOLD | SUC.DEFAULTS | stop | Check exact identities, intended changes, preserved state and applicable side effects |
