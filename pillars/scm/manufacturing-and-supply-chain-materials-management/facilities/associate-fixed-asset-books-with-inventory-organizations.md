---
task_code: "ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION"
task_name: "Associate Fixed Asset Books with Inventory Organizations"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.facilities"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Facilities"
functional_area_code: "ORA_RCS_FACILITIES"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
depends_on:
  - "scm.manufacturing-and-supply-chain-materials-management.facilities.manage-inventory-organizations"
---

# Associate Fixed Asset Books with Inventory Organizations

## Setup Task Metadata

- Task name: `Associate Fixed Asset Books with Inventory Organizations`
- Task code: `ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Inventory Organization Skill Routing

For fixed asset book association requests and explicit inventory-organization
creation requests made through this task, delegate to
[Manage Inventory Organizations](manage-inventory-organizations/SKILL.md)
(`scm.manufacturing-and-supply-chain-materials-management.facilities.manage-inventory-organizations`).
Reuse the destination skill's existing workflow and task resources for supported operations.

Pass the original FSM task name and code, Facilities functional-area context,
target environment, requested operation, target inventory organizations, fixed asset books when applicable,
and supplied artifacts. For an association request, limit changes to the requested
association and preserve unrelated organization settings. For an explicit creation
request, use the destination skill's inventory-organization creation workflow
and supplied organization settings; do not require a separate association change
or a switch to another Run Book task. Preserve the original FSM task identity in
planning, audit, and verification records; do not replace it with
`INV_MANAGE_INVENTORY_ORGANIZATIONS`.

For creation, resolve the destination skill's registered `inventoryOrganizations`
Data Loader business object and apply its creation rules, duplicate checks,
reference checks, and design validation. Keep the originating task identity for
the Run Book and audit records while using the destination skill for execution
guidance. The FSM metadata below describes task-level setup-data operations;
it does not restrict this delegated creation workflow to FSM import.

The existing Task Validator loads this task's exact code and name from the
[shared task-scoped registry](ora-resource/ora_rule_registry.json). Evaluate only
the resource rows scoped to this task; keep its identity through preview and approval.

For association requests, confirm the selected fixed asset books and target organizations through the supported workflow; require association-specific validation and read-back evidence.
Generic organization create or copy checks do not establish this association.
The destination owns supported operations, reference checks, business-object
selection, validation, approvals, and verification. If the requested operation
or its association-specific checks are unavailable, stop with a capability gap;
do not infer an endpoint or payload or submit a load with skipped task checks.

Use the FSM metadata and CSV workflow below only for an explicit task-level
setup-data export, import, or validation request. They do not replace the
Inventory Organizations route for association configuration or explicit creation.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Facilities`
- Setup task name: `Associate Fixed Asset Books with Inventory Organizations`
- Setup task code: `ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Associate Fixed Asset Books with Inventory Organizations` under `Facilities`.
