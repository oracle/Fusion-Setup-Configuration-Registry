# Manage Inventory Organizations Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| MasterOrganizationName | OrganizationName | Creating a new inventory organization, MasterOrganizationName is not provided, OrganizationName is provided, and MasterOrganizationCode equals the new OrganizationName | No |  |
| InventoryFlag | true | Creating an inventory organization and InventoryFlag is not explicitly supplied | No |  |
| Status | Active | Creating an inventory organization and Status is not explicitly supplied | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| INVORG.APPLY_DEFAULTS | step | 5 | apply_default | defaulted->INVORG.VALIDATE_INPUT | none | stop | Before planning an inventory-organization create, copy, or parameter-update request; apply defaults only during creation, including copy-to-new and bulk creation, and continue without changes for existing-organization updates |
