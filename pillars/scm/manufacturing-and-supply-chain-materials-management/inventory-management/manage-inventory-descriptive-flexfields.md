---
task_code: "INV_MANAGE_INVENTORY_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Inventory Descriptive Flexfields"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.inventory-management"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Inventory Management"
functional_area_code: "ORA_WSH_INVENTORY_MGMT"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Inventory Descriptive Flexfields

## Setup Task Metadata

- Task name: `Manage Inventory Descriptive Flexfields`
- Task code: `INV_MANAGE_INVENTORY_DESCRIPTIVE_FLEXFIELDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

Route all requests for this task through `core.fusion-api.apps-common`, selecting
its Descriptive Flexfields workflow. Pass the task context and the applicable
flexfield code or codes from the following inventory:

- `INV_ABC_ASSIGNMENT_GROUPS`
- `INV_ABC_COMPILE_HEADERS`
- `INV_ACTIONS`
- `INV_ADVANCED_INV_PARAMS`
- `INV_BARCODE_FORMAT_HEADERS`
- `INV_BARCODE_FORMAT_LINES`
- `INV_CYCLE_COUNT_ENTRIES`
- `INV_CYCLE_COUNT_HEADERS`
- `INV_GENERIC_DISPOSITIONS`
- `INV_GRADES`
- `INV_INTERORG_PARAMETERS`
- `INV_INTERSUB_PARAMETERS`
- `INV_ITEM_LOCATIONS`
- `INV_ITEM_SUB_INVENTORIES`
- `INV_LICENSE_PLATE_NUMBERS`
- `INV_LOT_ATTRIBUTES`
- `INV_LOT_NUMBERS`
- `INV_MATERIAL_TXNS`
- `INV_ORG_PARAMETERS`
- `INV_PHYSICAL_INVENTORIES`
- `INV_PHYSICAL_INVENTORY_TAGS`
- `INV_PICK_GROUPING_RULES`
- `INV_PRINT_LABEL_LN_KEYS_DFF`
- `INV_REPLENISH_REQUEST`
- `INV_RESERVATIONS`
- `INV_SECONDARY_INVENTORIES`
- `INV_SERIAL_ATTRIBUTES`
- `INV_SERIAL_NUMBERS`
- `INV_STRIPING_ATTRIBUTES`
- `INV_TRANSACTIONS_INTERFACE`
- `INV_TRANSACTION_REASONS`
- `INV_TRANSACTION_SOURCES`
- `INV_TRANSACTION_TYPES`
- `INV_TRANSFER_ORDER_DISTRIBS`
- `INV_TRANSFER_ORDER_HEADERS`
- `INV_TRANSFER_ORDER_LINES`
- `INV_TXN_FLOW_HEADERS_DFF`
- `INV_TXN_FLOW_LINES_DFF`
- `INV_TXN_REQUEST_HEADERS`
- `INV_TXN_REQUEST_LINES`
- `INV_TXN_SOURCE_TYPES`

The core workflow resolves task eligibility and routes export to
`shared.setup-export.task-level-export` and approved FSM CSV import to
`core.data-loader`. Validate setup data with
`shared.validation.setup-data-validator`. Follow the core workflow's DFF
validation and deployment approval gates; do not implement task-local transport.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Inventory Management`
- Setup task name: `Manage Inventory Descriptive Flexfields`
- Setup task code: `INV_MANAGE_INVENTORY_DESCRIPTIVE_FLEXFIELDS`
- Positive task sequence and applicable flexfield code or codes

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Inventory Descriptive Flexfields` under `Inventory Management`.
