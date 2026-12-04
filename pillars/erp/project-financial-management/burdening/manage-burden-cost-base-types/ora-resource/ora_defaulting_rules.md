# Burden Cost Base Type Defaulting Rules

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCBT.DEFAULTS | step | 50 | apply_default | applied->PJFBCBT.DESIGN;not_applicable->PJFBCBT.DESIGN;issues->PJFBCBT.ISSUES | PJFBCBT.LOOKUP_DETAILS | stop | Every supported request; not_applicable when no default is needed |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y | REST create or prepare_create business input and field is omitted; never update/disable/end-date or supplied native package | No | |
| Description, StartDateActive, EndDateActive, DisplaySequence, Tag | blank | prepare_create business input and optional field is omitted; preserve explicit valid supplied values | No | |
| DFF values and context | No default | DFF omitted on create or update; preserve existing values on update without DFF discovery | No | |

Apply prepare_create defaults to business values before constructing the original
candidate through scripts/prepare_fsm.py at DESIGN. Record the rule, original
presence and resulting native value in mapping provenance. Accepted enabled
inputs and their native mapping are owned by the EnabledFlag rule in
ora_input_validation.md. Optional blanks remain
blank, never N, zero, today's date or another inferred value. The fixed parent
PJF_COST_BASE_TYPE comes from task scope, not a manual comparison export.

Do not rewrite an immutable import ZIP to add defaults. Missing mandatory
native values require a corrected candidate and renewed validation before preview.

Business decimal sequence conversion is a disclosed derivation, never a default.
Its accepted input profile is owned by ora_input_validation.md; current numeric
metadata resolution is owned by resolve_pjf_sequence_normalization in
ora_reference_lookups.md. Follow those rules without adding a numeric default.
Omitted sequence stays blank on create/preserved on update; zero is a value.

## Maintenance omission and defaults

Omission preserves the current field. No update default is applied. Merge date
deltas with current dates and validate the resulting range under the owning
input and design rules. A no-change result grants no PATCH.

Parent metadata has no defaults or clears. Context requests infer no defaults,
truncation or context clearing. A numeric conversion is a disclosed derivation,
never a default. Omitted fields skip their conditional reference discovery.

Explicit optional-field clearing is an update intent, never a default. It does
not change create blanks or omitted update values. The accepted field list is
owned by input validation; reference resolution binds current metadata.
