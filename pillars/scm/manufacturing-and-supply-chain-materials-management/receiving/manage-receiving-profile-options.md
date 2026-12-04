---
task_code: "RCV_MANAGE_RECEIVING_PROFILE_OPTIONS"
task_name: "Manage Receiving Profile Options"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.receiving"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Receiving"
functional_area_code: "WSH_ENABLE_RECEIVING"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
depends_on:
  - "core.fusion-api.apps-common"
profile_option_codes:
  - "ORA_RCV_ADVANCE_SHIPMENT_NOTICE_REDWOOD_ENABLED"
  - "ORA_RCV_ADVANCE_SHIPMENT_NOTICE_SUPPLIER_PORTAL_REDWOOD_ENABLED"
  - "ORA_RCV_ASN_ASBN_IN_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_RCV_ASN_ASBN_IN_SPREADSHEET_SUPPLIER_PORTAL_REDWOOD_ENABLED"
  - "ORA_RCV_ASN_CREATED_REDWOOD_NOTIF_MAX_LINES"
  - "ORA_RCV_AWAITING_PUTAWAY_REDWOOD_ENABLED"
  - "ORA_RCV_CONFIRM_RECEIPT_REDWOOD_NOTIF_MAX_LINES"
  - "ORA_RCV_CORRECT_RECEIPTS_REDWOOD_ENABLED"
  - "ORA_RCV_ENABLE_NOTIFICATION_TO_REQUESTER_USING_NUDGE"
  - "ORA_RCV_EXPECTED_SHIPMENTS_REDWOOD_ENABLED"
  - "ORA_RCV_EXP_TRANSACTION_MAX_BACK_DAYS"
  - "ORA_RCV_INBOUND_SHIPMENTS_REDWOOD_ENABLED"
  - "ORA_RCV_INBOUND_SHIPMENTS_SUPPLIER_PORTAL_REDWOOD_ENABLED"
  - "ORA_RCV_INSPECT_RECEIPT_LINES_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_ASSIGN_RECEIPT_DELIVERIES_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_DELIVER_GOODS_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_DOCK_LOGGING_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_INSPECT_GOODS_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_PUTAWAY_GOODS_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_RECEIPT_DELIVERY_REDWOOD_ENABLED"
  - "ORA_RCV_MOBILE_RECEIVE_GOODS_REDWOOD_ENABLED"
  - "ORA_RCV_PREVENT_CORRECTIONS_FOR_INVOICES"
  - "ORA_RCV_PREVENT_RETURNS_FOR_INVOICES"
  - "ORA_RCV_RECEIPTS_RETURNS_SUPPLIER_PORTAL_REDWOOD_ENABLED"
  - "ORA_RCV_RECEIVINGTXN_REST_API_PROC_MODE"
  - "ORA_RCV_RECEIVING_APPROVAL_NOTIF_MAX_LINES"
  - "ORA_RCV_RECEIVING_INTERFACE_RECORDS_IN_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_RCV_RECEIVING_RETURNS_REDWOOD_ENABLED"
  - "ORA_RCV_SELF_SERVICE_RECEIVING_APPROVAL_NOTIF_MAX_LINES"
  - "ORA_RCV_SELF_SERVICE_RECEIVING_REDWOOD_ENABLED"
  - "ORA_RCV_SSP_DISPLAY_ITEM_PRICE"
  - "ORA_RCV_SSR_ENABLE_MULTIPLE_LINE_RECEIVING"
  - "ORA_RCV_SSR_SEARCH_ACROSS_BU_ENABLED"
  - "ORA_RCV_SSR_VIEW_RESULTS_USING_TABLE_ENABLED"
  - "ORA_RCV_UNORDERED_RECEIPTS_REDWOOD_ENABLED"
  - "RCV_AGING_PERIOD"
  - "RCV_ALLOW_RATE_OVERRIDE_FOR_USER_RATE_TYPE"
  - "RCV_ERS_PREFIX"
  - "RCV_SSP_ALLOW_INV_DEST_RECEIPTS"
  - "RCV_SSP_INCLUDE_TO_FOR_CONFIRM_RECEIPT"
  - "RCV_SSP_NOTIF_INCLUDE_PAST_DUE_ORDERS"
  - "RCV_SSP_REQUIRE_BLIND_RECEIVING"
  - "RCV_TP_MODE"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Receiving Profile Options

## Setup Task Metadata

- Task name: `Manage Receiving Profile Options`
- Task code: `RCV_MANAGE_RECEIVING_PROFILE_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Application Common Profile Option Routing

Route Receiving Profile Options requests to `core.fusion-api.apps-common` as a
profile option request. The core router selects
`core.fusion-api.apps-common.profile-options` and owns profile resource access,
runtime validation, execution, and diagnostics.

Pass the following context:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area: `Receiving`
- Setup task: `Manage Receiving Profile Options`
- Task code: `RCV_MANAGE_RECEIVING_PROFILE_OPTIONS`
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
- Functional area / Setup Object: `Receiving`
- Setup task name: `Manage Receiving Profile Options`
- Setup task code: `RCV_MANAGE_RECEIVING_PROFILE_OPTIONS`

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Receiving Profile Options` under `Receiving`.
