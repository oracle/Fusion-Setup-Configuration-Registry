# Defaulting Rules

Source IDs resolve in ../references/source-register.json.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| TaxMethodCode | EBTAX | Create and field omitted | No | derive_create_defaults |
| UseTaxClassificationFlag | Y | Create and field omitted | No | derive_create_defaults |
| RecordTypeCode | USER_DEFINED | Create and field omitted | No | derive_create_defaults |

Source: SRC-ATO-EO Attribute DefaultValue; operation timing is new EO creation. The field-contract.json create_default entries retain the Source IDs independently of resolver names.

The adapter obtains these defaults from source-backed create_default contracts. Existing rows are never updated by this skill. Preserve all their business values. No default for EnterpriseId, event/entity codes, WhtTaxFlag, currency, precision, MAU, rounding rule, hierarchy or classification. OrgId=-99 is a source sentinel, never a target identity. ProductOptionsId and history columns are server managed. UI MOAC default BU does not supply an FSM portable key. Application default in UI AM is commented out.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ATO.DEFAULTS | step | 4 | apply_default | done->ATO.DESIGN | ATO.LOOKUPS | stop | Omitted create inputs only; no update defaults |
