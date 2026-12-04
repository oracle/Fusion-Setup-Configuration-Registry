# Merchant code defaults

## Default Rules

| Business Value | Default | When to Use | Can User Override? | Why This Default Is Safe |
|---|---|---|---|---|
| Enabled | Yes / Y | New code only when omitted | Yes, explicit No | LookupGenericEO DefaultValue=Y; never apply to an omitted edit |
| ChangeSinceLastRefresh | N | New code serialization only | No | EO requires one character and declares N; explicit CSV blank overrides the EO default |
| Existing values | Retain exact baseline value | Omitted edit field | Yes, supported explicit value | Workbook blank is unchanged, not CSV null |
| ViewApplicationId and SetId | No literal default | Every row | No | Derive from fresh exact destination matches |
| Start and End Date | No inferred dates | New code with omitted date | Yes | Neither business intent nor current date is guessed |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC_DEFAULT | step | 4 | apply_default | success->MCC_DESIGN | MCC_LOOKUP | stop | Apply only verified new-record defaults; preserve edits |
