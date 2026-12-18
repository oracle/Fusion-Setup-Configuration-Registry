# Mapped Facilities Organization Tasks Defaulting Rules

Creation validation for the fixed asset book and contract manufacturing supplier Facilities tasks mapped to Manage Inventory Organizations, following the existing source-organization task pattern. Task Code and Task Name scope each row to its originating task. The local input, defaulting, and design authority and the live lookup contracts are inherited from [the existing ora_defaulting_rules.md](../manage-inventory-organizations/ora-resource/ora_defaulting_rules.md). Data Loader owns source capture, preview, approval, upload, and submission. These generic organization checks do not establish association-specific validation or read-back evidence; the task routing guides retain those requirements.

## Standard Defaults

| Task Code | Task Name | Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|---|---|
| ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION | Associate Fixed Asset Books with Inventory Organizations | MasterOrganizationName | OrganizationName | Creating a new inventory organization, MasterOrganizationName is not provided, OrganizationName is provided, and MasterOrganizationCode equals the new OrganizationName | No |  |
| ORA_RCS_ASSOCIATE_SUPPLIER_W_MFG_ORG | Associate Supplier with Contract Manufacturing Plant | MasterOrganizationName | OrganizationName | Creating a new inventory organization, MasterOrganizationName is not provided, OrganizationName is provided, and MasterOrganizationCode equals the new OrganizationName | No |  |
| ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION | Associate Fixed Asset Books with Inventory Organizations | InventoryFlag | true | Creating an inventory organization and InventoryFlag is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_SUPPLIER_W_MFG_ORG | Associate Supplier with Contract Manufacturing Plant | InventoryFlag | true | Creating an inventory organization and InventoryFlag is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION | Associate Fixed Asset Books with Inventory Organizations | Status | Active | Creating an inventory organization and Status is not explicitly supplied | No |  |
| ORA_RCS_ASSOCIATE_SUPPLIER_W_MFG_ORG | Associate Supplier with Contract Manufacturing Plant | Status | Active | Creating an inventory organization and Status is not explicitly supplied | No |  |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION | Associate Fixed Asset Books with Inventory Organizations | FABOOKINVORG.APPLY_DEFAULTS | step | 5 | apply_default | defaulted->FABOOKINVORG.VALIDATE_INPUT | none | stop | Before planning an inventory-organization create, copy, or parameter-update request; apply defaults only during creation, including copy-to-new and bulk creation, and continue without changes for existing-organization updates |
| ORA_RCS_ASSOCIATE_SUPPLIER_W_MFG_ORG | Associate Supplier with Contract Manufacturing Plant | SUPPMFGORG.APPLY_DEFAULTS | step | 5 | apply_default | defaulted->SUPPMFGORG.VALIDATE_INPUT | none | stop | Before planning an inventory-organization create, copy, or parameter-update request; apply defaults only during creation, including copy-to-new and bulk creation, and continue without changes for existing-organization updates |
