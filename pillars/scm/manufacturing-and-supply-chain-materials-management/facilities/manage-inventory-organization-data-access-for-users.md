---
task_code: "ORA_FUN_MANAGE_INVENTORY_ORGANIZATION_DATA_ACCESS_FOR_USERS"
task_name: "Manage Inventory Organization Data Access for Users"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.facilities"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Facilities"
functional_area_code: "ORA_RCS_FACILITIES"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Inventory Organization Data Access for Users

## Setup Task Metadata

- Task name: `Manage Inventory Organization Data Access for Users`
- Task code: `ORA_FUN_MANAGE_INVENTORY_ORGANIZATION_DATA_ACCESS_FOR_USERS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: unspecified; delegate resolution to the ERP skill when required.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review.


## ERP Data Access Execution Handoff

Delegate execution to [Manage Data Access for Users](../../../erp/financials/users-and-security/manage-data-access-for-users/SKILL.md) with the supported `Inventory Organization` security context, preserving supplied context values exactly.

Retain this originating task's identity (`ORA_FUN_MANAGE_INVENTORY_ORGANIZATION_DATA_ACCESS_FOR_USERS`, SCM / Manufacturing and Supply Chain Materials Management / Facilities) and use the ERP skill's declared execution scope (ERP / Financials / Users and Security, `ORA_FUN_MANAGE_DATA_ACCESS_FOR_USERS`). Follow its method selection, validation, approval, and result-handling rules, including sample preparation when its workflow requires it, without changing this task's catalog flags.

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Inventory Organization Data Access for Users` under `Facilities`.
