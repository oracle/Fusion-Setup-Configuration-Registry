# Bank Statement Transaction Code Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CE_BANK_TRANSACTION_CODE.SeededFlag | N | Create only, when omitted | No; honor an explicit valid value | |

Source: SRC-PRIMARY-EO declares SeededFlag DefaultValue=N. Serialize this approved create default explicitly; do not depend on a blank CSV having the same meaning. No other business default is evidenced. Never invent a description, transaction type, ISO value or business code. On update, copy unrequested business fields from the selected baseline, including a blank or nondefault flag; that is preservation, not create defaulting.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BTCC.APPLY_DEFAULTS | step | 40 | apply_default | applied->BTCC.ENFORCE_DESIGN;not_required->BTCC.ENFORCE_DESIGN | BTCC.CHECK_DEPENDENCIES | stop | Apply only the documented omitted-create-field default |
