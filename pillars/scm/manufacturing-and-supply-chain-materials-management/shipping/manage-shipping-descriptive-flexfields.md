---
task_code: "WSH_MANAGE_SHIPPING_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Shipping Descriptive Flexfields"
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
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Shipping Descriptive Flexfields

## Setup Task Metadata

- Task name: `Manage Shipping Descriptive Flexfields`
- Task code: `WSH_MANAGE_SHIPPING_DESCRIPTIVE_FLEXFIELDS`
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

- `WSH_CALENDAR_ASSIGNMENTS`
- `WSH_CONTAINER_ITEMS`
- `WSH_DELIVERY_DETAILS`
- `WSH_EXCEPTIONS`
- `WSH_EXCEPTION_DEFINITIONS`
- `WSH_FREIGHT_COSTS`
- `WSH_FREIGHT_COST_TYPES`
- `WSH_NEW_DELIVERIES`
- `WSH_OUTBOUND_LOADS`
- `WSH_PICKING_BATCHES`
- `WSH_PICKING_RULES`
- `WSH_PICK_SEQUENCE_RULES`
- `WSH_SHIPPING_PARAMETERS`
- `WSHxShipmentGdf`

The core workflow resolves task eligibility and routes export to
`shared.setup-export.task-level-export` and approved FSM CSV import to
`core.data-loader`. Validate setup data with
`shared.validation.setup-data-validator`. Follow the core workflow's DFF
validation and deployment approval gates; do not implement task-local transport.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Shipping`
- Setup task name: `Manage Shipping Descriptive Flexfields`
- Setup task code: `WSH_MANAGE_SHIPPING_DESCRIPTIVE_FLEXFIELDS`
- Positive task sequence and applicable flexfield code or codes

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Shipping Descriptive Flexfields` under `Shipping`.
