---
task_code: "INV_MANAGE_INVENTORY_ACCOUNT_ALIAS_KEY_FLEXFIELD"
task_name: "Manage Inventory Account Alias Key Flexfield"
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
depends_on:
  - "core.fusion-api.apps-common"
flexfield_code: "MDSP"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Inventory Account Alias Key Flexfield

## Setup Task Metadata

- Task name: `Manage Inventory Account Alias Key Flexfield`
- Task code: `INV_MANAGE_INVENTORY_ACCOUNT_ALIAS_KEY_FLEXFIELD`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Application Common KFF Routing

Route requests for this task to `core.fusion-api.apps-common` as a Key
Flexfield request. The core router selects
`core.fusion-api.apps-common.key-flexfields` and its KFF setup-task guidance.

Pass the following context:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area: `Inventory Management`
- Setup task: `Manage Inventory Account Alias Key Flexfield`
- Task code: `INV_MANAGE_INVENTORY_ACCOUNT_ALIAS_KEY_FLEXFIELD`
- Flexfield code: `MDSP`, from `flexfield_code` above
- Catalog flags: `ExportImportSupportedFlag=Y` and
  `CSVExportImportSupportedFlag=Y`
- Confirmed target Fusion environment, requested operation, project context,
  and a positive task sequence resolved from the active workflow
- For import, the exact task-specific FSM CSV ZIP artifact
- For deployment or status, the confirmed `application_id` and the same
  `flexfield_code`; obtain the application identifier through the selected core
  workflow rather than inferring it from another KFF

Keep this task's KFF context fixed to `MDSP`. If a request supplies a different
flexfield code or conflicting task identity, stop preparation and ask for the
correct task context. The core skill owns eligibility checks, resource access,
execution, diagnostics, and operation-specific approval gates.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. Enter the Apps Common KFF workflow for
all setup-data requests and let it select the supported operation:

1. For export, the core KFF workflow delegates to
   `shared.setup-export.task-level-export`, checks task eligibility, and returns
   the project export artifact reference and process diagnostics. Request a
   template only when the user explicitly asks for one.
2. For import, the core KFF workflow verifies the task-specific nonempty FSM
   ZIP, including `ASM_SETUP_CSV_METADATA.xml` and its task CSV files, and
   delegates only to `core.data-loader` with
   `requested_operation: "FSM CSV Import"`. Preserve the reviewed archive
   bytes and pass the exact task context and positive sequence.
3. Data Loader owns its validation, Task Hook, immutable preview, approval,
   submission, and completion workflow. Return its result and diagnostics to
   the active project workflow.
4. Follow the core KFF workflow's post-import deployment step only after a
   successful import. Pass `MDSP` and the confirmed application identifier;
   retain the separate explicit approval immediately before deployment.
   Deployment and status use the core KFF workflow's declared REST client.
   Failed or incomplete imports must not proceed to deployment.

For a deployment-only or status request, follow the core KFF workflow's
prerequisites and identifier checks. Let the core skill handle its documented
`forceDeployment` default, bounded status polling when requested, retry
boundaries, redaction, and persisted result references.

Do not bypass Apps Common with direct Fusion calls, route FSM imports through
`shared.setup-import.task-level-import`, or duplicate export/import transport,
authentication, Task Hook validation, or approval handling in this task file.

## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Inventory Account Alias Key Flexfield` under `Inventory Management`.
