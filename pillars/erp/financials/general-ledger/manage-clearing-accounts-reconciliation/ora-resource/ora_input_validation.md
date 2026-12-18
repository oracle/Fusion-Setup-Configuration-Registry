# Input validation for clearing accounts reconciliation

These field names describe business inputs. The selected task's native specification supplies the release-specific transport names. Ask only for information required by the requested operation.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent and context | Inspect, create, update or inactivate, selected environment, requested type or list scope | Clarify the operation and target | Keep a read-only request read-only. Route matching journal lines, reversals and process submission to their operational workflows | All operations | |
| Original identity | Exact existing name and scope, or verified stable identifier. A rename supplies the old and proposed names separately | Identify the original before building a change | Resolve one original record and retain its observed values. Require a verified way to address that same record after a rename | Inspect one, update or inactivate | find_reconciliation_type |
| New definition | Unique name, chart, explicit chart-level or ledger-level scope, matching rule, at least one filter criterion, reconciliation start date and active status | Request the missing field | A ledger-level request names a primary or secondary ledger. A chart-level request deliberately omits the ledger | Create | |
| Editable values | Name, description, manual amount tolerance, manual percentage tolerance, start date and active status | For an empty requested update, ask which business value should change | Distinguish an omitted field, an explicit value and a request to clear an optional field | Update or inactivate | |
| Task artifact | Current task specification and relevant current data, including scope and provenance | Return the missing evidence needed to prepare or compare the candidate | Obtain the native specification for this exact task and verify the intended operation. Leave the draft at planning if the mapping is unresolved | FSM candidate preparation | inspect_reconciliation_package |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Type name and description | Require a nonblank name of up to 60 characters. Allow an optional description up to 240 characters | Create or edit the corresponding value | |
| Matching rule | Accept one of the three business labels in the task skill. Resolve native values from the task specification before serializing | Create | |
| Account filter | Require a meaningful predicate on at least one segment. Preserve segment labels, operators, bounds and value strings such as 00120. Check the number of operands required by the chosen operator and reject a range with a missing bound | Create | |
| Dates and status | Require an unambiguous calendar date and an explicit active or inactive business value on create. Apply the selected native format during package preparation. The date of the last successful automatic reconciliation run is read-only | Create or edit these fields | |
| Manual tolerances | Accept finite decimals only. Amount must be at least zero. Percentage must be between 0 and 100 inclusive. Preserve the difference between zero, blank and omitted. Both blanks mean no tolerance | Create or edit tolerances | |
| Original and proposed identity | Carry an original selector separately from the proposed name. Preserve the supplied field list so the comparison can distinguish omission from a requested change | Update or inactivate | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAR.VALIDATE_INPUT | decision | 10 | validate_input | pass->CAR.RESOLVE_REFERENCES;blocked->CAR.HANDLE_ERROR | none | stop | Validate intent and supplied business fields, then pass original selectors and proposed values separately |
