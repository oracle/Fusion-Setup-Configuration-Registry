---
task_code: "ORA_RCV_MANAGE_RECEIVING_VALUE_SETS"
task_name: "Manage Receiving Value Sets"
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
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Receiving Value Sets

## Setup Task Metadata

- Task name: `Manage Receiving Value Sets`
- Task code: `ORA_RCV_MANAGE_RECEIVING_VALUE_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Value Set Route

Route every value-set request for this task to
[`core.fusion-api.apps-common`](../../../../core/fusion-api/apps-common/SKILL.md),
which selects its `core.fusion-api.apps-common.value-sets` child skill.
Require the caller to provide the exact `value_set_code` before the handoff.
Do not derive it from this setup-task code or task name. Follow the selected
core skill's supported operations, preflight checks, and approval gates.

## CSV Export, Import, and Validation Workflow

Use the following routes only for task-level CSV setup-data activities;
value-set requests use the Apps Common route above.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Receiving`
- Setup task name: `Manage Receiving Value Sets`
- Setup task code: `ORA_RCV_MANAGE_RECEIVING_VALUE_SETS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Receiving Value Sets` under `Receiving`.
