# Employee matching workbook validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Code identity | Existing Lookup Code | Stop with row number | Select a code from the target environment | Each populated row | |
| Update details | Meaning, Description, Display Sequence | Stop with row number | Supply at least one update field | Each update row | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Workbook structure | Require the expected worksheet and exact headers. Reject formula cells in the input range, unexpected fields, and duplicate codes. | Workbook intake | |
| Sequence | Require a whole number if supplied. | When Display Sequence is supplied | |
| Code handling | Read lookup codes as text to preserve leading zeros. | Each populated row | |
| Supported updates | Accept Meaning, Description, and Display Sequence for review. Reject entries in New Lookup Code, Enabled, Start Date, End Date, and Tag in older workbooks. | Each populated row at configuration level S, E, or U | read_employee_matching_type |

For FSM package preparation, bind Meaning, Description, and Display Sequence to the existing lookup-code record. Compare the complete baseline translation rows when reconciling any update.

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::Meaning -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EMP_MATCH_INPUT | step | 1 | validate_input | success->EMP_MATCH_DEPENDENCY | none | stop | Always |
