---
task_code: "RCV_MANAGE_RECEIVING_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Receiving Descriptive Flexfields"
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

# Manage Receiving Descriptive Flexfields

## Setup Task Metadata

- Task name: `Manage Receiving Descriptive Flexfields`
- Task code: `RCV_MANAGE_RECEIVING_DESCRIPTIVE_FLEXFIELDS`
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

- `RCV_DELIVERY_CARTS`
- `RCV_SHIPMENT_HEADERS`
- `RCV_SHIPMENT_LINES`
- `RCV_SUPPLIER_RETURN_LINES`
- `RCV_TRANSACTIONS`

The core workflow resolves task eligibility and routes export to
`shared.setup-export.task-level-export` and approved FSM CSV import to
`core.data-loader`. Validate setup data with
`shared.validation.setup-data-validator`. Follow the core workflow's DFF
validation and deployment approval gates; do not implement task-local transport.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Receiving`
- Setup task name: `Manage Receiving Descriptive Flexfields`
- Setup task code: `RCV_MANAGE_RECEIVING_DESCRIPTIVE_FLEXFIELDS`
- Positive task sequence and applicable flexfield code or codes

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Receiving Descriptive Flexfields` under `Receiving`.
