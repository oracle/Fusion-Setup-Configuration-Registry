# Rate Change Reason Defaulting

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RCR.DEFAULTS | step | 15 | apply_default | applied->RCR.PARENT;unchanged->RCR.PARENT;issues->RCR.ERROR | RCR.INPUT | stop | Apply only the documented intent default and explicitly materialize it in the native artifact; never reset existing state |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LookupType | PJB_DISCOUNT_REASON | Every request; fixed task scope, not a selectable default | No; another type is outside this task |  |
| EnabledFlag | Y | CREATE only when absent from intent. Native UI creation with Enabled omitted was observed to default to Y on the qualified target. Always materialize Y in the native CREATE artifact when absent from intent; do not depend on native omitted-flag default behavior | No; preserve explicit valid Y/N and every unchanged existing value |  |
| LookupCode and Meaning | No generated code or display text | User must supply required CREATE values; no code derivation from meaning | No |  |
| Description, Tag, dates and DisplaySequence | No fixed create default; preserve existing values when UPDATE intent omits them | No arbitrary blank/null/Tag/date/sequence generation. Omitted input is preservation, never an implicit clear. Explicit optional clears follow the field-specific clear_fields contract owned by design enforcement; no default fills a deliberate clear. Remaining source/readiness gates still apply | No |  |
| TRAINING seed example | Not a customer default | Delivered values, dates and labels remain protected; never reuse a predefined reason as a mutating fixture | No |  |
