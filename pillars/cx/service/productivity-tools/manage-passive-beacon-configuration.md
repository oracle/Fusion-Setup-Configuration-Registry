---
task_code: "ORA_SVC_MANAGE_PASSIVE_BEACON_CONFIGURATION"
task_name: "Manage Passive Beacon Configuration"
parent_skill_id: "cx.service.productivity-tools"
pillar: "CX"
offering: "Service"
functional_area: "Productivity Tools"
functional_area_code: "ORA_SVC_PRODUCTIVITY"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Passive Beacon Configuration

## Setup Task Metadata

- Task name: `Manage Passive Beacon Configuration`
- Task code: `ORA_SVC_MANAGE_PASSIVE_BEACON_CONFIGURATION`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `not selected`
- Business Object: ``


## Guard Rails

1. Require an authenticated Fusion user context before any Fusion operation; use `core.auth.fusion-oauth-authentication`.
2. Do not use `core.fusion-api.rest-api-client` to create, update, or delete records.
3. Do not use `shared.setup-import.task-level-import` to create, update, or delete records.
## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review.

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Passive Beacon Configuration` under `Productivity Tools`.
