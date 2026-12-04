---
task_code: "ORA_MANAGE_SHIPPING_PROFILE_OPTIONS"
task_name: "Manage Shipping Profile Options"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.shipping"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Shipping"
functional_area_code: "WSH_ENABLE_SHIPPING"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
depends_on:
  - "core.fusion-api.apps-common"
profile_option_codes:
  - "ORA_WSH_MOBILE_SHIP_GOODS_REDWOOD_ENABLED"
  - "ORA_WSH_OUTBOUND_SHIPMENTS_REDWOOD_ENABLED"
  - "ORA_WSH_PICK_RELEASE_ESS_DETAIL_LOGGING"
  - "ORA_WSH_PICK_WAVE_SHIPMENT_REQUEST_REDWOOD_PAGES_ENABLED"
  - "ORA_WSH_PURGE_BACKUP_RETENTION_DAYS"
  - "ORA_WSH_SHIPMENT_MESSAGE_INTERFACE_RECORDS_IN_SPREADSHEET_REDWOOD_ENABLED"
  - "ORA_WSH_SHIPPING_TRANSACTION_CORRECTION_RECORDS_IN_SPREADSHEET_REDWOOD_ENABLED"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Shipping Profile Options

## Setup Task Metadata

- Task name: `Manage Shipping Profile Options`
- Task code: `ORA_MANAGE_SHIPPING_PROFILE_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Application Common Profile Option Routing

Route Shipping Profile Options requests to `core.fusion-api.apps-common` as a
profile option request. The core router selects
`core.fusion-api.apps-common.profile-options` and owns profile resource access,
runtime validation, execution, and diagnostics.

Pass the following context:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area: `Shipping`
- Setup task: `Manage Shipping Profile Options`
- Task code: `ORA_MANAGE_SHIPPING_PROFILE_OPTIONS`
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
- Functional area / Setup Object: `Shipping`
- Setup task name: `Manage Shipping Profile Options`
- Setup task code: `ORA_MANAGE_SHIPPING_PROFILE_OPTIONS`

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Shipping Profile Options` under `Shipping`.
