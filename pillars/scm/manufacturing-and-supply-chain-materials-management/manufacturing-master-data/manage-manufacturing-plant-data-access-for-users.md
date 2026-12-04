---
task_code: "ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS"
task_name: "Manage Manufacturing Plant Data Access for Users"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.manufacturing-master-data"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Manufacturing Master Data"
functional_area_code: "ORA_WIS_COMMON_MFG_WORK_SETUP"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Manufacturing Plant Data Access for Users

## Setup Task Metadata

- Task name: `Manage Manufacturing Plant Data Access for Users`
- Task code: `ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS`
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

Delegate execution to [Manage Data Access for Users](../../../erp/financials/users-and-security/manage-data-access-for-users/SKILL.md) with the supported `Manufacturing Plant` security context, preserving supplied context values exactly.

Retain this originating task's identity (`ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS`, SCM / Manufacturing and Supply Chain Materials Management / Manufacturing Master Data) and use the ERP skill's declared execution scope (ERP / Financials / Users and Security, `ORA_FUN_MANAGE_DATA_ACCESS_FOR_USERS`). Follow its method selection, validation, approval, and result-handling rules, including sample preparation when its workflow requires it, without changing this task's catalog flags.

### Data Loader Task Hook

Use this task's generated SCM task context, name and sequence with the
maintenance Data Loader Task Hook. Preserve the original Run Book binding and
SCM task code; do not rewrite the context to impersonate the ERP task.

Task Hook selects this task's entry in
[the SCM registry](ora-resource/ora_rule_registry.json). Read its
[handoff input requirements](ora-resource/ora_input_validation.md) and
[mandatory ERP validation gate](ora-resource/ora_design_enforcement.md).
Complete ERP planning, then let core prepare the final immutable upload archive
and persisted preflight before Task Validation. Evaluate the owning ERP rules
against that exact artifact using workflow_stage=task_validation. Planning
success or a sample workbook alone does not satisfy the gate.

Return the evaluated findings through the ordered SCM ruleResults to
build-data-load-preview with finalData.archiveSha256. Missing or failed ERP
artifact validation blocks preview. After user approval, use Task Hook's
approve-data-load-preview and verify-approved-data-load-archive commands and
pass the returned taskValidationEnvelope unchanged to core. Follow the
[maintenance Task Hook contract](../../../../core/data-loader/task-hook/SKILL.md).

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Manufacturing Plant Data Access for Users` under `Manufacturing Master Data`.
