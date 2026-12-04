---
task_code: "ORA_INV_MANAGE_INVENTORY_VALUE_SETS"
task_name: "Manage Inventory Value Sets"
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

# Manage Inventory Value Sets

## Setup Task Metadata

- Task name: `Manage Inventory Value Sets`
- Task code: `ORA_INV_MANAGE_INVENTORY_VALUE_SETS`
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

For a request covering the Inventory value sets identified below, pass the
requested exact codes as value-set identities in the Apps Common request. For
a request covering all of these identified sets, pass all 11 codes; for a
request naming individual sets, pass only the requested codes. Keep each code
unchanged, including capitalization and spaces. Resolve and process each set
independently under the selected core workflow.

- `ORA_INV_COMMON_CHAR_150`
- `ORA_INV_COMMON_TRUE_OR_FALSE`
- `ORA_INV_COUNTRIES_OF_ORIGIN_VS`
- `ORA_INV_ITEM_EXP_DATE_VS`
- `ORA_INV_ITEM_GRADES_VS`
- `ORA_INV_PART_CONDITIONS_VS`
- `ORA_INV_PRINT_LABEL_TYPES_VAL_SET`
- `ORA_INV_PROJECTS_VS`
- `ORA_INV_TASKS_VS`
- `ORA_INV_UNIT_NUMBERS_VS`
- `ORA_Inventory Locator VS 10`

These are value-set codes identified in the `aasarasw_6nov_r13` view's
Inventory `ValueSetSD.xml` files, including subdirectories. They are not
profile-option codes or an exhaustive allowlist. Other user-supplied exact
value-set codes remain eligible for the same route. This source list does not
establish that a code exists or is accessible in the target environment.

## CSV Export, Import, and Validation Workflow

Use the following routes only for task-level CSV setup-data activities;
value-set requests use the Apps Common route above.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Inventory Management`
- Setup task name: `Manage Inventory Value Sets`
- Setup task code: `ORA_INV_MANAGE_INVENTORY_VALUE_SETS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Inventory Value Sets` under `Inventory Management`.
