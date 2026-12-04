# Expenditure Type Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CostRateFlag | N | New type and flag omitted; apply before final required-value validation | No; preserve a supplied valid Y/N subject to the currency compatibility gate | |
| ProceedsFlag | N | New type and flag omitted | No; preserve supplied valid Y/N | |
| Class StartDateActive | Explicit parent StartDateActive | New class start omitted | No; preserve supplied valid class date | |
| PjfUomIndicator | Y | Resolved Projects UOM is HOURS or DOLLARS | Derived field, not a caller override; resolve meaning/code first | resolve_expenditure_type_references |
| UnitOfMeasure1 | Current target meaning from ResolvedUomMeaning | Native preparation after resolving Projects HOURS/DOLLARS | No guessed display meaning or internal code in the meaning column | resolve_expenditure_type_references |
| StartDateActive | No automatic FSM date | Parent start omitted | Ask for an explicit date; do not reuse a UI-only current-date expression as an importer default | |
| New Description and EndDateActive | Unset | Optional value omitted or blank | No; preserve valid supplied text/date | |

No default is supplied for identity, category, revenue category, class, set, tax, translations or DFF values. COMMON is an explicit selected set, not a universal default. Never apply create defaults to an existing record. Show original and normalized values in preview; explicit blank/null flags are invalid rather than defaulted.

For a single create-record handoff, `scripts/normalize_create_defaults.py` applies
the omitted `cost_rate`, `proceeds` and primary `class_start` defaults while
rejecting explicitly blank or null values. It preserves the original object and
explicit valid selections. Run it only after required-input validation and
current reference resolution; its output is not a complete input, reference,
date-containment, dependency or approval check. Multi-class batches must apply
the class-date rule independently to every child.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETYPE.DEFAULTS | step | 50 | apply_default | applied->ETYPE.DEPENDENCIES;issues->ETYPE.ISSUES | ETYPE.REFERENCES | stop | Normalize omitted flags/class start and native UOM mapping after current reference resolution |
