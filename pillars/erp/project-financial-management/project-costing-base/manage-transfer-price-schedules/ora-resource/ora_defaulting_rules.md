# Transfer Price Schedule Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Header StartDateActive | No automation default; require a supplied calendar date | New header missing start; the product's database-date initialization is not a workstation-date substitution | No | |
| Line StartDateActive | Parent header StartDateActive, explicitly serialized | New line omits start | No; valid supplied date wins | |
| DefaultFlag | N | New line omits default choice | No; supplied Y is checked for uniqueness | |
| LaborPercentageApplied | 100 | New line omits labor percentage | No; supplied valid value wins | |
| NlPercentageApplied | 100 | New line omits nonlabor percentage | No; supplied valid value wins | |
| TpAmtTypeCode | COST_TRANSFER, after current-target verification | New line omits amount type | No; supplied verified code wins | resolve_transfer_price_schedule_amount_type |
| EndDateActive and Description | Disclosed no value on the new record, represented by the native route's optional cell format | New header or line omits an optional end; new header omits Description | No | |
| Organization and rule references | No invented name or ID; optional unselected slot has a disclosed no value | Optional new-record reference omitted | No | |
| DFF and joined technical fields | No customer DFF values; derive technical reference context only through the selected native contract | New package | No | |

These defaults apply to new records only. Materialize the approved input into one complete working payload before preview. Do not copy defaults into existing Fusion records or treat raw customer file omissions as normalization instructions.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPS.DEFAULTS | step | 2 | apply_default | defaulted->TPS.LOOKUPS;invalid->TPS.ISSUES | TPS.INPUT | stop | Apply only disclosed new-record defaults while preserving supplied valid values |
