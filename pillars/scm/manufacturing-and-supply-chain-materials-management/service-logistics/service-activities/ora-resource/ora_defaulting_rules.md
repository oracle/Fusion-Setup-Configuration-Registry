# Service Activities Defaulting Rules

Defaults describe business input preparation and verified server metadata.
During Task Hook they are validation/proposal results only: the Data Loader
session retains its original captured data. A needed source change requires
cancellation, corrected inputs and fresh validation.


## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LineCategory | ORDER, the verified code for UI default Order | Input preparation for create with no supplied category; still validate the choice | No | |
| BusinessProcessCode | No automatic selection; request this business-required value | Create and omitted process | No | |
| OrderLineType | No automatic selection; require an eligible choice when order creation enabled | Create and omitted value | No | |
| OrderTypeCode / ResourceActivityCode | No automatic selection | Create and omitted optional choice | No | |
| OmInterfaceFlag | true; REST defaultValue true and UI checked agree | Create and omitted flag, subject to native source semantics | No | |
| ZeroChargeFlag | false as the UI preparation default; REST describe states no literal default | Create input preparation only | No | |
| UpdateCostFlag | false as the UI preparation default; REST describe states no literal default | Create input preparation only | No | |
| EnabledFlag | true; REST defaultValue true and UI checked agree | Create and omitted activity flag, subject to native source semantics | No | |
| billingTypeMappings.EnabledFlag | true; REST defaultValue true and UI checked agree | New association only; never reset an existing one | No | |
| ServiceActivityId / ServiceActivityBillingTypeId | Server-generated default expression; never fabricate an ID | New parent or child | No | |
| UsageTypeCode / CreateReturnTransferFlag / CreateChargeFlag | No literal server default is asserted; do not fabricate a value | Optional omitted input | No | |

## Default Application Rules

| Situation | What Happens |
|---|---|
| Existing-record action | Preserve verified current values; do not apply create defaults. |
| Order Type source notation | Do not interpret the story's N default cell as an order-type code or a false checkbox. Omitted optional input selects no value. |
| Billing description | Read BillingTypeDescription from a verified child response. It is output-only, not a client-populated default or an input requirement. |
| Existing Field Service Update Cost | The story's upgrade script note does not change the create default or authorize an upgrade. |
| Frozen Data Loader source | Missing/defaulted business facts never license mutation of retained source records. Return the proposed correction and revalidate through the session when necessary. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SA.DEFAULTS | step | 15 | apply_default | success->SA.TARGET;failure->SA.ERROR | SA.INPUT | stop | Evaluate documented create defaults/proposals and preserve explicit/current values; never change captured load records. |
