# Cash transaction type mapping defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| CE_CASH_TRANSACTION_TYPE.ActiveFlag | Y | Create with missing or blank ActiveFlag | No |  | CODE-01; CODE-10 |

Source CODE-01/10: EO default and import hook fill missing/blank ActiveFlag with Y. For an update, retain the baseline identity flag; omission must not retarget an inactive record. Do not invent defaults for MappingType, TrxType, method, legislation or SeededFlag. History fields remain application-owned.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CTTM.DEFAULT | step | 20 | apply_default | pass->CTTM.DEPENDENCY;blocked->CTTM.STOP | CTTM.INPUT | stop | Applicable task request |
