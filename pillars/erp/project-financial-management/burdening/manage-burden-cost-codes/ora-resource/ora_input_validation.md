# Burden Cost Code Input Validation

Validate create/compare/update input locally; native execution and target evidence are
separate gates. Use the six native field names. A business table may order
expenditure type before dates: map labels, never positional cells.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Code identity | IndCostCode | Ask for the explicit code | No generated name; preserve exact identity | Create, compare or update | |
| Create date | Supplied StartDateActive, or omitted start with confirmed workflow business IANA timezone and one aware batch capture | Ask for missing timezone context or an explicit date, together with missing code | Supplied dates must be unambiguous; explicit null, empty, clear and invalid starts cannot default; the default resource owns the business-date policy | Create | resolve_burden_code_start |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Code | Nonblank string, at most 30 characters; preserve case and spacing | Every row | |
| Description | Optional string, at most 250 characters; create missing/empty/null is allowed; update omission is preserve intent and explicit empty/typed null is clear intent for the design gate | Create or update | |
| Dates | Parse nonempty YYYY-MM-DD or YYYY/MM/DD values; supplied start must be real and nonblank; create end may be absent/empty/null; update end omission is preserve intent and explicit empty/typed null is clear intent; final interval is checked after overlay | Create or update | |
| Reporting | Accept exact Y/N; create omission or empty input gets explicit N at defaulting; update omission preserves the saved value, while update empty is invalid; reject explicit null, booleans and other values | Create or update | |
| Expenditure type | Optional string; retain a nonempty exact name; create absent/empty/null is allowed; update omission is preserve intent and explicit empty/typed null is clear intent for the design gate | Create or update | |
| Fields | Reject unknown native CSV columns, internal-ID columns and action columns; retain a separately requested business DFF extension outside the six native columns and pass it to the design gate; do not silently drop it | Every row | |
| CSV shape | Exact six-column header and row width; standard CSV quoting, UTF-8 with optional BOM; reject malformed quoting | Native CSV | |
| Batch | Require at least one row; reject exact duplicates and normalized code collisions in a source before any handoff; validate all rows and report every row issue | Multiple requested codes of any supported operation | |
| Operation | Require explicit operation intent and code; distinguish create, compare, unchanged-code update, rename and delete; retain DFF extensions separately; operation capability is decided by the design gate, not inferred from valid input shape | Every request | |

The optional offline helper validates already resolved create cells and CSV structure only; it is not the runtime intake, date-default or update evaluator. Complete snapshot authority,
references and package validation remain mandatory. Bulk native processing may
retain successful rows when others fail; local validation does not claim atomicity
or a numeric batch maximum.

## Operation and field presence

Keep operation, original field presence, existing code, desired changes and evidence
in the task invocation; do not add operation, old-code, IDs or DFF columns to CSV.
Codex evaluates these rules directly through the selected runtime rule plan.

- Create requires a new exact code. An existing code is ALREADY_EXISTS even if all
  fields match. Never convert explicit create into update or no-op.
- Compare performs no mutation. Return ALREADY_MATCHES only for complete equality;
  otherwise return the exact differences. Neither result authorizes a load.
- Update requires one exact existing code, at least one explicit requested change
  and all six known baseline fields, including known blanks. Missing baseline
  fields are unknown. Missing target is TARGET_NOT_FOUND, not create permission.
- On update, retain three distinct field intents: omission means preserve;
  explicit nonempty value means replace; explicit empty string or structured
  null means clear only for Description, EndDateActive and ExpenditureTypeName.
  An explicit business request to remove/unset one of these fields is clear
  intent. Whitespace and the literal string null are not clearing markers;
  preserve exact supplied strings and never trim them into another intent.
  Null/empty code, start or reporting is invalid. Do not apply create defaults.
- A well-formed clear request is not malformed business input. Carry its field
  presence to ora_design_enforcement.md, which alone owns permission to execute.
  Input acceptance does not authorize native packaging or a write.
- Reject unknown base fields without dropping them. Retain a business DFF request
  as a separate extension for the design gate, not as an extra CSV column or a
  spelling error. The design owner decides whether the complete request can run.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BCC.INPUTS | step | 10 | validate_input | valid->BCC.REFERENCES;invalid->BCC.ISSUES | none | stop | Create, compare or update request |
