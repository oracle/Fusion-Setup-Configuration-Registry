---
task_code: "INV_MANAGE_INVENTORY_PROFILE_OPTIONS"
task_name: "Manage Inventory Profile Options"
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
depends_on:
  - "core.fusion-api.apps-common"
profile_option_codes:
  - "INV_ACCOUNT_ISSUE_TXN"
  - "INV_ALWAYS_SUFFIX_AP_INVOICE"
  - "INV_AUTO_PICK_CONFIRM_TXN"
  - "INV_BACKORDER_CACHE"
  - "INV_BATCH_SIZE"
  - "INV_DEFAULT_ORG_ID"
  - "INV_ENABLE_VBCS_MOBILE"
  - "INV_EXPENSE_TO_ASSET_TRANSFER"
  - "INV_FILL_KILL_MOVE_ORDER_FLAG"
  - "INV_IC_CURRENCY_CONV_TYPE"
  - "INV_INTER_ORG_SHIP_TXN"
  - "INV_MATERIAL_STATUS"
  - "INV_MINMAX_REORDER_APPROVED"
  - "INV_RESTRICT_RCPT_LOT"
  - "INV_RESTRICT_RCPT_SER"
  - "INV_SUBINV_TRANS_TXN"
  - "INV_TRANSACTION_DATE"
  - "INV_TRANSACTION_PROCESS_MODE"
  - "INV_TXN_MGR_WORKER_SIZE"
  - "INV_USE_AR_TAX_INTCOM"
  - "ORA_INV_APPROVE_PHYSICAL_INVENTORY_ADJUSTMENTS_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_INV_AVAIL_LOCK_RETRIES"
  - "ORA_INV_AVAIL_LOCK_TIMEOUT"
  - "ORA_INV_AVAIL_LOCK_WAIT"
  - "ORA_INV_CONFIRM_PICK_SLIPS_REDWOOD_ENABLED"
  - "ORA_INV_CONSIGNED_INVENTORY_REDWOOD_ENABLED"
  - "ORA_INV_CONSUMPTION_ADVICES_REDWOOD_ENABLED"
  - "ORA_INV_COUNT_INTERFACE_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_INV_CREATE_CYCLE_COUNT_REDWOOD_ENABLED"
  - "ORA_INV_CYCLE_COUNT_REDWOOD_ENABLED"
  - "ORA_INV_ENABLE_MRSL_FOR_INVENTORY"
  - "ORA_INV_INFOLET_ACTIVITY_DAYS"
  - "ORA_INV_INTERORGANIZATION_TRANSFER_REDWOOD_ENABLED"
  - "ORA_INV_INVENTORY_BALANCE_MESSAGES_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_INV_INVENTORY_MANAGEMENT_LANDING_PAGE_REDWOOD_ENABLED"
  - "ORA_INV_INVENTORY_TRANSACTIONS_REDWOOD_ENABLED"
  - "ORA_INV_ITEM_SUPPLY_AND_DEMAND_REDWOOD_ENABLED"
  - "ORA_INV_ITEM_TRANSACTION_DEFAULTS_REDWOOD_PAGES_ENABLED"
  - "ORA_INV_LOTS_AND_SERIAL_NUMBERS_REDWOOD_ENABLED"
  - "ORA_INV_LOT_SELECTOR_ENABLED"
  - "ORA_INV_MISCELLANEOUS_TRANSACTIONS_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_CONFIRM_PICK_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_CYCLE_COUNT_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_INTERORGANIZATION_TRANSFER_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_INVENTORY_MANAGEMENT_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_MISCELLANEOUS_TRANSACTIONS_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_PAR_COUNT_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_PHYSICAL_INVENTORY_TAGS_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_RECALL_COUNT_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_STOCKING_INQUIRY_REDWOOD_ENABLED"
  - "ORA_INV_MOBILE_SUBINVENTORY_TRANSFER_REDWOOD_ENABLED"
  - "ORA_INV_MOVEMENT_REQUESTS_REDWOOD_ENABLED"
  - "ORA_INV_MY_TASK_PERFORMANCE_REDWOOD_ENABLED"
  - "ORA_INV_OUTBOUND_ADVISOR_AUTONOMOUS_ENABLED"
  - "ORA_INV_PAR_COUNT_REORDER_APPROVAL"
  - "ORA_INV_PENDING_TRANSACTIONS_REDWOOD_ENABLED"
  - "ORA_INV_PERFORMANCE_AND_REWARD_PLANS_REDWOOD_ENABLED"
  - "ORA_INV_PHYSICAL_INVENTORIES_REDWOOD_ENABLED"
  - "ORA_INV_PHYSICAL_INVENTORY_APPROVALS_REDWOOD_ENABLED"
  - "ORA_INV_PHYSICAL_INVENTORY_TAGS_REDWOOD_ENABLED"
  - "ORA_INV_PHYSICAL_INVENTORY_TAGS_USING_VBCS_SPREADSHEET"
  - "ORA_INV_PROJECT_TRANSFER_REDWOOD_ENABLED"
  - "ORA_INV_RECORD_CYCLE_COUNTS_REDWOOD_ENABLED"
  - "ORA_INV_REPACK_LPN_REDWOOD_ENABLED"
  - "ORA_INV_REPLENISHMENT_REQUESTS_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_INV_RESERVATIONS_AND_PICKS_REDWOOD_ENABLED"
  - "ORA_INV_RESERVATIONS_INTERFACE_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_INV_RFID_REDWOOD_ENABLED"
  - "ORA_INV_SUBINVENTORY_TRANSFER_REDWOOD_ENABLED"
  - "ORA_INV_TASK_ASSIGNMENTS_AND_TASKS_REDWOOD_ENABLED"
  - "ORA_INV_TASK_PERFORMANCE_REDWOOD_ENABLED"
  - "ORA_INV_TRANSACTION_CREATION_DATE_VALIDATION"
  - "ORA_INV_TRANSFER_ORDERS_REDWOOD_ENABLED"
  - "ORA_INV_VIEW_ITEM_QUANTITIES_REDWOOD_ENABLED"
  - "ORA_INV_VIEW_ITEM_SHORTAGES_REDWOOD_ENABLED"
  - "ORA_INV_WAREHOUSE_OPERATIONS_WORKSPACE_ENABLED"
  - "ORA_INV_ZONES_AND_WORKER_ASSIGNMENTS_REDWOOD_ENABLED"
  - "ORA_INV_ZONE_TASK_PURGE_DURATION_DAYS"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Inventory Profile Options

## Setup Task Metadata

- Task name: `Manage Inventory Profile Options`
- Task code: `INV_MANAGE_INVENTORY_PROFILE_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Application Common Profile Option Routing

Route Inventory Profile Options requests to `core.fusion-api.apps-common` as a
profile option request. The core router selects
`core.fusion-api.apps-common.profile-options` and owns profile resource access,
runtime validation, execution, and diagnostics.

Pass the following context:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area: `Inventory Management`
- Setup task: `Manage Inventory Profile Options`
- Task code: `INV_MANAGE_INVENTORY_PROFILE_OPTIONS`
- Profile option codes: the complete ordered `profile_option_codes` list above,
  supplied by the user as this task's scope.
- Target Fusion environment, requested operation, and any explicitly requested
  subset of those codes; for configured-value changes, also pass the requested
  level, level context, and value for each selected code.

Keep discovery and execution within the supplied code list. An explicit subset
narrows that scope. Do not infer profile values, levels, defaults, or availability
from a code name. The selected core skill verifies definitions and supported
levels in the target environment, reads current values, obtains exact write
approval, and verifies the result. Follow its post-mutation re-login notification.
Do not call Fusion endpoints directly from this task guidance.

The FSM import mode and CSV flags below describe catalog-supported setup-data
routing. Use the Apps Common route for profile-option requests; use the CSV
workflow only for an explicit setup-data export/import/validation request.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Inventory Management`
- Setup task name: `Manage Inventory Profile Options`
- Setup task code: `INV_MANAGE_INVENTORY_PROFILE_OPTIONS`

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Inventory Profile Options` under `Inventory Management`.
