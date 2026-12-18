---
task_code: "ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS"
task_name: "Associate Expired Lot Subinventories and Locators with Inventory Organizations"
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
depends_on:
  - "scm.manufacturing-and-supply-chain-materials-management.facilities.manage-inventory-organizations"
---

# Associate Expired Lot Subinventories and Locators with Inventory Organizations

## Setup Task Metadata

- Task name: `Associate Expired Lot Subinventories and Locators with Inventory Organizations`
- Task code: `ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Inventory Organization Skill Routing

For expired-lot subinventory and locator association requests and explicit inventory-organization
creation requests made through this task, delegate to
[Manage Inventory Organizations](../facilities/manage-inventory-organizations/SKILL.md)
(`scm.manufacturing-and-supply-chain-materials-management.facilities.manage-inventory-organizations`).
This FSM task opens the Manage Inventory Organizations setup UI, as confirmed
by the task owner. Reuse the existing skill's workflow and task resources.

Pass the original FSM task name and code, Inventory Management functional-area
context, target environment, requested operation, target inventory organization,
expired-lot subinventories and locators when applicable, and supplied artifacts. For an association
request, limit changes to the requested association. For an explicit creation
request, use the destination skill's inventory-organization creation workflow
and the supplied organization settings; do not require a separate association
change or a switch to another Run Book task. Preserve the original FSM task identity in
planning, audit, and verification records; do not replace it with
`INV_MANAGE_INVENTORY_ORGANIZATIONS`.

The destination skill owns supported operations, reference checks, Data Loader
business-object selection, validation, approvals, and verification. If its
workflow cannot handle the requested operation, report that capability gap;
do not infer an endpoint or payload from the shared UI.

For creation, resolve the destination skill's registered `inventoryOrganizations`
Data Loader business object and apply its creation rules, duplicate checks,
reference checks, and design validation. Keep the originating task identity for
the Run Book and audit records while using the destination skill for execution
guidance. The FSM metadata below describes task-level setup-data operations;
it does not restrict this delegated creation workflow to FSM import.

The existing Task Validator loads this task's exact code and name from the
[shared task-scoped registry](ora-resource/ora_rule_registry.json). Evaluate only
the resource rows scoped to this task; keep its identity through preview and approval.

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
- Functional area / Setup Object: `Inventory Management`
- Setup task name: `Associate Expired Lot Subinventories and Locators with Inventory Organizations`
- Setup task code: `ORA_RCS_ASSOCIATE_EXPIRED_LOT_SUBINVLOC_WITH_INVENTORY_ORGANIZATIONS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Associate Expired Lot Subinventories and Locators with Inventory Organizations` under `Inventory Management`.
