# Payables lookup change rules

These rules apply to existing Oracle-seeded Payables lookup types in view application ID 200.
For every FSM code update, require the exact lookup type, code, view and reference
set in the current Manage Payables Lookups data export from the selected target.
Block the update if the export omits the code or `LastUpdatedBy` is unknown or
is `SEED_DATA_FROM_APPLICATION`. Tell the user to use the Manage Payables
Lookups UI for fields they can edit.

## Allowed changes

- **Lookup type Meaning and Description** can be edited at all three configuration levels.
- **New codes** can be added in Common Set under User and Extensible lookup types.
- **Lookup code Meaning, Description and Display Sequence** can be edited at all three configuration levels, subject to the FSM limit above.
- **Lookup code Enabled, Start Date and End Date** can be edited for User types and for Extensible types when the UI allows the edit.

For Extensible codes, verify editability in the current Manage Payables Lookups
UI for the exact code and reference set under the selected account.

Keep type identity and configuration level fixed. Preserve module, reference
group, REST access and other unrequested values. Preserve code identity and
set. The FSM workflow has no delete action.

For every proposed change, run the
[configuration checker](../scripts/check_configuration_context.py) with
qualified current evidence. Delegate the validated lookup-type text request
to Core Apps Common Lookups. For code changes, review the final CSV package
against the validated changes and baseline as part of the Task Hook. Enforce the same
rules for a supplied archive. Account for translated values, required retained
rows, keys, uniqueness, field and date constraints, and importer blank and
audit semantics. A successful import status alone cannot establish the
saved result.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.DESIGN | step | 50 | design_enforcement | satisfied->APLKP.GATE;blocked->APLKP.ERROR | APLKP.DEFAULTS | stop | Run the Payables lookup policy checker and validate the selected PATCH request or code ZIP |
