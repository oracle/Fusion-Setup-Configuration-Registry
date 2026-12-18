# Defaulting and preservation for clearing accounts reconciliation

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Ledger | Leave absent for an explicitly chart-level definition. Collect a specific ledger for ledger-level scope | Create | No | |
| Name, chart, matching rule, filter, start date, active status | Collect the business value. Derive segment roles only from the selected chart | Create | No | |
| Optional description and manual tolerances | A new type can omit them. Blank amount and percentage give no tolerance. Preserve an explicitly supplied zero | Create | No | |
| Editable properties outside the request | Carry forward the observed values of the unique original record | Update or inactivate | No | find_reconciliation_type |
| Explicitly cleared description or tolerance | Carry the clear request separately from omission. Require confirmed native clear semantics before building a candidate | Update | No | inspect_reconciliation_package |
| Active status | Change only status for a request to inactivate. Preserve identity, scope, matching rule, filter and other editable fields | Inactivate | No | find_reconciliation_type |
| Last successful automatic reconciliation run | Display when returned by the authorized read. Exclude from the setup candidate and no-change comparison | Inspect or compare | No | |

For manual matching, the amount is expressed in the ledger currency. A percentage applies to the larger of grouped debits or credits. When both tolerances are set, the smaller resulting amount governs. For example, grouped debits of 1,000 and credits of 996 with a percentage of 1 and an amount of 3 give limits of 10 and 3. The difference of 4 exceeds the applicable limit of 3.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAR.PRESERVE_VALUES | step | 40 | apply_default | pass->CAR.COMPARE;blocked->CAR.HANDLE_ERROR | CAR.CHECK_DEPENDENCIES | stop | Construct the proposed business state while preserving every unrequested original value |
