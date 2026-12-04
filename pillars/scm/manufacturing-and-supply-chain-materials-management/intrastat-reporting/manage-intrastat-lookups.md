---
task_code: "JMF_MANAGE_INTRASTAT_LOOKUPS"
task_name: "Manage Intrastat Lookups"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.intrastat-reporting"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Intrastat Reporting"
functional_area_code: "JMF_INTRASTAT"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Intrastat Lookups

## Setup Task Metadata

- Task name: `Manage Intrastat Lookups`
- Task code: `JMF_MANAGE_INTRASTAT_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Lookup Management Routing

Route all lookup reads and approved lookup-code maintenance for this task through
`core.fusion-api.apps-common`, selecting its
`core.fusion-api.apps-common.lookups` workflow. That workflow owns OAuth,
lookup-category discovery, Fusion REST transport, and the read-before-write
approval gate. Do not construct a task-local REST request.

Use the following lookup types as the task allowlist. Preserve this list when
passing a lookup request to Apps Common:

```text
JMF_IN_AFFILIATION_REFERENCE
JMF_IN_ATTRIBUTE_CODE
JMF_IN_DECIMAL_ROUND_METHOD
JMF_IN_DELIVERY_TERM
JMF_IN_FLOW_INDICATOR
JMF_IN_KIT_METHOD
JMF_IN_MOVEMENT_STATUS
JMF_IN_MOVEMENT_TYPE
JMF_IN_OIL_REFERENCE
JMF_IN_PORT
JMF_IN_PREFERENCE_CODE
JMF_IN_REGION_CODE
JMF_IN_REPORT_MODE
JMF_IN_RESET_OPTION
JMF_IN_RETURNS_PROCESS_METHOD
JMF_IN_RULE_TYPE
JMF_IN_SOURCE_DOCUMENT
JMF_IN_SUPPLY_REFERENCE
JMF_IN_TARIC_CODE
JMF_IN_TRADING_PARTNER_TYPE
JMF_IN_TRANSPORT_CONTAINER
JMF_IN_TRANSPORT_MODE
JMF_IN_TRIANGULATION_MODE
ORA_JMF_EXCL_DISPATCH_ARRIVAL
```

For each requested lookup type, Apps Common must use its read-only discovery
order to identify the exact lookup category. A `401` or `403` stops routing as
an authorization failure. Any create, update, or delete requires a current
read and explicit approval immediately before execution.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.
4. Route allowlisted lookup reads and approved lookup-code maintenance through
   `core.fusion-api.apps-common`, selecting its Lookups workflow. Do not use
   `core.data-loader` for direct lookup REST operations.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Intrastat Reporting`
- Setup task name: `Manage Intrastat Lookups`
- Setup task code: `JMF_MANAGE_INTRASTAT_LOOKUPS`

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Intrastat Lookups` under `Intrastat Reporting`.
