# Funds capture payment method defaults

Source authority: reviewed exact-task FSM metadata, ADF service/EO contracts and Oracle documentation identified below. Validation of supplied values and package structure uses those explicit contracts. Live values require the named read-only resolver; cached examples are not target authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCPM_DEFAULT | step | 40 | apply_default | passed->FCPM_DESIGN;failed->FCPM_STOP | FCPM_LOOKUP | stop | Selected task request; apply only the conditional source rows relevant to the request |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| IBY_FC_PAYMENT_METHOD.InstrumentType | BANKACCOUNT | Create with no supplied instrument type; resolve active canonical value | No | resolve_instrument_type |
| IBY_FC_PAYMENT_METHOD.SeededFlag | N | Create customer-defined method; preserve existing marker on update | No |  |
| IBY_FC_PAYMENT_METHOD.EndDate | 4712-12-31 | Create with no end date; explicit request to remove existing end date | No |  |
| ORA_IBY_FC_PAYMENT_METH_ATTR.PaymentFlow | FUNDS_CAPTURE | Create applicability row for selected funds capture method | No |  |


Derive IBY_FC_PAYMENT_METHOD.Code from the exact PaymentChannelCode on both create and update. It is not an independent business input. EO defaults StartDate to current date, but serialize the explicitly reviewed business date for deterministic preparation. Omitted update values preserve baseline; omission never requests clearing. Do not default child rows or translation language based on another entity. Sources: SRC-CODE-04/05/18, SRC-DEEP-ADF-XML, SRC-EDM-B.
