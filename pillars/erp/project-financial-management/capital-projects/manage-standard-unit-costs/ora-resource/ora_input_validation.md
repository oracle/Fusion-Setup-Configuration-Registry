# Manage Standard Unit Costs input validation

## Field Validation

| Field | Input | Applies When | Validation |
| --- | --- | --- | --- |
| Book code and category | Exact Asset Book Code and the target-rendered category segment value | Create, update or readback | Book code is required and at most 30 characters. Blank or null identity holds the proposal. |
| Standard Unit Cost | Exact decimal amount in the ledger currency of the selected book | Create or explicit update | Require a finite positive decimal. Hold zero, negative, blank or null. Reject duplicate submitted pairs. |
| Target-derived fields | Category structure number, resolved category and book ledger currency | Each verified proposal | Use values from target evidence. Do not guess internal IDs or accept an ID copied from another environment. |

Name the exact operation and target. Hold implicit clear, delete and rename requests. Collect independent malformed or missing fields together.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SUC.INPUT | decision | 1 | validate_input | valid->SUC.DEPENDENCIES;invalid->SUC.HOLD | none | stop | Every local proposal |
