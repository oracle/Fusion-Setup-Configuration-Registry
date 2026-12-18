# Manage Additional Intercompany Balancing and Clearing Options: defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Missing portable identifiers | Derive only from unique target reference evidence; no constant fallback | Required reference omitted but sufficient friendly selectors supplied | No | resolve_balancing_references |
| StartDate | Native entity uses DB transaction current time on creation; preserve native create semantics rather than inserting workstation today. If package blank suppresses native default, stop and use supported target creation metadata | Create; no date supplied | No |  |
| Optional creation fields | Leave to native importer; do not fill based on sample frequencies. ClearingOption null defaults to 4E in additional-options prepareForDML; no inferred default for BalanceByFlag or ManyToManyOption | Create only; verified target schema supports omission | No |  |
| Technical IDs and audit values | Generated/resolved by native service; never accept user override or copy source-environment numeric IDs | Create | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICBO.DERIVE_DEFAULTS | step | 20 | apply_default | applied->ICBO.CHECK_DEPENDENCIES;blocked->ICBO.ERROR | ICBO.RESOLVE_REFERENCES | stop | Every create request; applicable evidence must pass |
