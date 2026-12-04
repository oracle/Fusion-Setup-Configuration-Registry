---
task_code: "ORA_RCS_MANAGE_UOM_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Units of Measure Descriptive Flexfields"
parent_skill_id: "scm.product-management.items"
pillar: "SCM"
offering: "Product Management"
functional_area: "Items"
functional_area_code: "ORA_EGP_FA_ITEMS"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Units of Measure Descriptive Flexfields

## Setup Task Metadata

- Task name: `Manage Units of Measure Descriptive Flexfields`
- Task code: `ORA_RCS_MANAGE_UOM_DESCRIPTIVE_FLEXFIELDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`

## Application Common Descriptive Flexfield Routing

Route every request for this task through `core.fusion-api.apps-common` as a
Descriptive Flexfield request. The router must select
`core.fusion-api.apps-common.descriptive-flexfields`. Pass the requested subset
of these DFF codes with the exact task context for discovery, export, import,
and validation:

- `INV_UNITS_OF_MEASURE`
- `RCS_UNITS_OF_MEASURE`
- `INV_UOM_CLASSES`

Do not implement task-local OAuth, REST, CSV, or Data Loader transport.

`RCS_UNITS_OF_MEASURE` is the SCM Common UOM Global Flexfield. Oracle 26D
Units of Measure REST metadata identifies this code through
`GlobalAttributeCategory` and gives application ID `10108`. It is separate
from `INV_UNITS_OF_MEASURE`. This metadata reference does not establish that
its segments support customer configuration.

Confirm application identity, membership in this exact FSM task, and permitted
customization from the current task-scoped export and DFF metadata before
preparing a change. Do not apply `10108` to the other DFFs by inference. Stop
on missing or conflicting evidence, including an unavailable or noneditable
global DFF; do not substitute another task's archive or a transaction REST
update. Apply the core DFF defaulting rules and mandatory validations, preserve
unrelated rows, and use Data Loader's FSM CSV Import approval lifecycle.
After successful import, follow the core DFF deployment workflow and its
separate deployment approval gate. Do not deploy after an incomplete import.

For configuration changes, use the core skill's read-before-write, preview,
and explicit-approval gates.

## CSV Export, Import, and Validation Workflow

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

## Usage

Use this metadata file when planning or validating `Manage Units of Measure
Descriptive Flexfields` under `Items`.

## Sources and Verification Limits

- [Core DFF workflow](../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md)
- [Oracle 26D: Units of Measure REST metadata](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/fasrp/op-unitsofmeasure-get.html)

26D was the latest accessible version verified for this metadata; the
corresponding 27A page was unavailable. The task-to-DFF mapping remains subject
to verification through the core workflow in the target environment.
