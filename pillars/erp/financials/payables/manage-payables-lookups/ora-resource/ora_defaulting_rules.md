# Payables lookup REST defaults

Scope: AP_MANAGE_PAYABLES_LOOKUPS, Financials / Payables.
The [Generic POST contracts](../references/generic-lookup-writes.md)
document the operation-specific create defaults below.
These JSON-body defaults apply only to the REST route. For FSM code creation,
use the current task CSV contract; do not assume REST defaults or null semantics
apply to CSV cells.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y, shown explicitly in the preview and POST body | Code create when omitted from the request | No; preserve a valid supplied Y or N | |
| CustomizationLevel | U, shown explicitly in the preview and POST body | Type create when omitted from the request | No; a supplied different value is evaluated by type-create policy, not silently replaced | |
| Unrequested update fields | Omit from PATCH | Type update | No | |
| Dates, sequence, module, view, set and language | No task default | Any request | No | |

An explicit null is a requested clear subject to the REST field's nullable contract.
An empty string is not an omission. Do not copy an entire GET response into a write body.
Preserve system-managed audit values by leaving them out of the body.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.DEFAULTS | step | 40 | apply_default | resolved->APLKP.DESIGN;unresolved->APLKP.ERROR | APLKP.DEPENDENCIES | stop | Apply only the selected type/code create default; keep type updates minimal |
