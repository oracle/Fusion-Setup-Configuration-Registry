# Mapped Inventory Organization Tasks Defaulting Rules

Creation validation for the source-organization, customer, and expired-lot Inventory Management tasks mapped to Manage Inventory Organizations. Task Code and Task Name scope each row to its originating task. These rules retain the originating FSM task identity. The local input, defaulting, and design authority and the live lookup contracts are inherited from [the existing ora_defaulting_rules.md](../../facilities/manage-inventory-organizations/ora-resource/ora_defaulting_rules.md). Data Loader owns source capture, preview, approval, upload, and submission.

## Standard Defaults

| Task Code | Task Name | Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|---|---|
| ORA_RCS_ASSOCIATE_SOURCE_ORGANIZATION_WITH_INVENTORY_ORGANIZATION | Associate Source Organization with Inventory Organization | MasterOrganizationName | OrganizationName | Creating a new inventory organization, MasterOrganizationName is not provided, OrganizationName is provided, and MasterOrganizationCode equals the new OrganizationName | No |  |
| ORA_RCS_ASSOCIATE_SOURCE_ORGANIZATION_WITH_INVENTORY_ORGANIZATION | Associate Source Organization with Inventory Organization | InventoryFlag | true | Creating an inventory organization and InventoryFlag is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_SOURCE_ORGANIZATION_WITH_INVENTORY_ORGANIZATION | Associate Source Organization with Inventory Organization | Status | Active | Creating an inventory organization and Status is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_CUSTOMER_WITH_INVENTORY_ORGANIZATION | Associate Customer with Inventory Organization | MasterOrganizationName | OrganizationName | Creating a new inventory organization, MasterOrganizationName is not provided, OrganizationName is provided, and MasterOrganizationCode equals the new OrganizationName | No |  |
| ORA_RCS_ASSOCIATE_CUSTOMER_WITH_INVENTORY_ORGANIZATION | Associate Customer with Inventory Organization | InventoryFlag | true | Creating an inventory organization and InventoryFlag is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_CUSTOMER_WITH_INVENTORY_ORGANIZATION | Associate Customer with Inventory Organization | Status | Active | Creating an inventory organization and Status is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS | Associate Expired Lot Subinventories and Locators with Inventory Organizations | MasterOrganizationName | OrganizationName | Creating a new inventory organization, MasterOrganizationName is not provided, OrganizationName is provided, and MasterOrganizationCode equals the new OrganizationName | No |  |
| ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS | Associate Expired Lot Subinventories and Locators with Inventory Organizations | InventoryFlag | true | Creating an inventory organization and InventoryFlag is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS | Associate Expired Lot Subinventories and Locators with Inventory Organizations | Status | Active | Creating an inventory organization and Status is not explicitly supplied | No |  |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| ORA_RCS_ASSOCIATE_SOURCE_ORGANIZATION_WITH_INVENTORY_ORGANIZATION | Associate Source Organization with Inventory Organization | INVORG.APPLY_DEFAULTS | step | 5 | apply_default | defaulted->INVORG.VALIDATE_INPUT | none | stop | Before planning an inventory-organization create, copy, or parameter-update request; apply defaults only during creation, including copy-to-new and bulk creation, and continue without changes for existing-organization updates |
| ORA_RCS_ASSOCIATE_CUSTOMER_WITH_INVENTORY_ORGANIZATION | Associate Customer with Inventory Organization | CUSTINVORG.APPLY_DEFAULTS | step | 5 | apply_default | defaulted->CUSTINVORG.VALIDATE_INPUT | none | stop | Before planning an inventory-organization create, copy, or parameter-update request; apply defaults only during creation, including copy-to-new and bulk creation, and continue without changes for existing-organization updates |
| ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS | Associate Expired Lot Subinventories and Locators with Inventory Organizations | EXPLOTINVORG.APPLY_DEFAULTS | step | 5 | apply_default | defaulted->EXPLOTINVORG.VALIDATE_INPUT | none | stop | Before planning an inventory-organization create, copy, or parameter-update request; apply defaults only during creation, including copy-to-new and bulk creation, and continue without changes for existing-organization updates |
