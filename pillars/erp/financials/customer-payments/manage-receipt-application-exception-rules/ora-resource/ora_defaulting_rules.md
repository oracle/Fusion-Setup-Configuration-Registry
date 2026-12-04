# Receipt Application Exception Rule Defaults

Defaults below come from the live create screen on 2026-11-18 or explicitly
identified package derivation. None is a statistical default from existing data.
Omission and explicit blank are different; never overwrite a supplied value.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ActiveFlag | Y | CREATE and omitted; explain that an active rule still needs effective dates and downstream assignment. For an explicitly requested test use the user's inactive choice | No | |
| StartDate | Current day established for the target application, captured once for the run | CREATE and omitted or requested as today; establish the target day/timezone through declared workflow evidence, or ask for an explicit calendar date with the remaining intake questions; keep the value pending until resolved | No | |
| Description | Blank | CREATE and omitted | No | |
| EndDate | Blank | CREATE and omitted | No | |
| UserReviewReqdFlag | N | New detail and omitted; disclose automatic versus reviewed processing; apply the claim-specific design gate separately | No | |
| SequenceNumber | 1-based position in the user's declared row order | New detail sequence omitted; unique per parent; packaging convention, not a visible UI field or proven processing priority | No | |
| AR_APP_EXCEPTION_RULES.Name and AR_APP_EXCEPTION_RULES.SetCode child links | Exact selected parent values | After header identity is resolved; derive links, never ask users to repeat them | No | |
| Detail SetCode | Canonical header SetCode | New child after target set resolution | No | resolve_exception_reference_set |
| SetCode, Name, Condition, Amount, Percent, Action | No default; ask for the business choice | Omitted business input | No | |
| ReceivablesTrxName and BUName | Blank only when the current create template permits and the UI-equivalent new rule does not expose a per-row activity | New UI-equivalent details; otherwise block for the separate activity contract | No | |
| CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy | Omit the columns from both CREATE CSVs; values are maintained by the importing session | CREATE serialization only; explicit user-supplied audit values are rejected, not overwritten; preserve every other template column | No | verify_exception_create_audit |

The historical export's common thresholds, start dates, activity names, set
choices and seeded rule do not establish global defaults. Percent 100 and Amount
100 in Oracle's underpayment example are scenario values, not task-wide defaults.

A workstation or chat date alone does not establish the target application's
day. Preserve an explicit user date; show a pending relative date as provisional.
Record the resolved date and its source in the design and approval preview.
Use only declared evidence routes; this rule adds no browser or API shortcut.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RAER.APPLY_DEFAULTS | step | 10 | apply_default | applied->RAER.VALIDATE_INPUT;missing->RAER.HANDLE_ERROR;failure->RAER.HANDLE_ERROR | none | stop | Fill only omitted eligible fields and record every applied default; set-dependent derivations remain pending until reference resolution |
