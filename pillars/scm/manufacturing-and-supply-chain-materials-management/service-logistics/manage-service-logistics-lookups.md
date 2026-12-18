---
task_code: "ORA_RCL_MANAGE_LOOKUPS"
task_name: "Manage Service Logistics Lookups"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.service-logistics"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Service Logistics"
functional_area_code: "ORA_RCL"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Service Logistics Lookups

## Setup Task Metadata

- Task name: `Manage Service Logistics Lookups`
- Task code: `ORA_RCL_MANAGE_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Apps Common Lookup Routing

Route this task's lookup requests to
[Apps Common](../../../../core/fusion-api/apps-common/SKILL.md)
(`core.fusion-api.apps-common`). Apps Common selects its `lookups` child skill
and the appropriate Common, Standard, Generic, or Set-Enabled workflow.

Pass `fusion_environment_context`, `common_feature_request`, and
`execution_options` using the core skill's input contract. Include the following
in `common_feature_request`:

- Feature: lookups.
- `lookup_types`: the explicitly requested subset of the approved types below;
  for a task-wide lookup listing, pass all nine types in the listed order.
- Requested operation, lookup-code selectors, and supplied field changes.
- The offering, functional area, task name, and task code listed below.
- Validated lookup view and application or reference-data-set context, when
  available; otherwise let the selected core workflow resolve that context.

### Approved Lookup Types

The following exact identifiers are the task scope supplied in the screenshot:

1. `ORA_DOO_LINE_TYPES`
2. `ORA_DOO_RETURN_LINE_TYPES`
3. `ORA_RCL_WORK_AREA`
4. `ORA_RCL_REASON_STATUS`
5. `EGP_MATERIAL_BILLABLE_TYPE`
6. `ORA_RCL_SOURCE_DOC_TYPE`
7. `ORA_RCL_PART_SOURCING_CS`
8. `ORA_RCL_PART_SOURCING_FS`
9. `ORA_RCL_RETURN_DISP_CODE`

Validate the complete requested set against this list before dispatch. Stop on
an out-of-scope type rather than partially dispatching the request. Do not infer
lookup views or customization levels from these identifiers. Missing, ambiguous,
or inaccessible types must be reported individually; partial results must not
be reported as a complete successful listing.

The core workflow owns resource discovery, authentication, transport,
pagination, identity and privilege checks, live customization restrictions,
and explicit approval immediately before a mutation. Follow its declared error
handling and retry rules. This type list does not authorize writes or establish
that seeded lookup codes are extensible. Do not duplicate REST endpoints,
payload contracts, or mutation logic in this flat task file.

Before accepting a complete listing or preparing a write, require the selected
core lookup skill's collection-completeness and mutation-eligibility controls.
An incomplete scan cannot establish absence or uniqueness. A blocked or unresolved
customization decision must stop before requesting approval or dispatching a write.

## Explicit CSV Export, Import, and Validation Workflow

For explicitly requested task-level CSV exports or FSM imports, retain the
catalog-supported workflow below. Lookup operations use Apps Common as the
entry point described above.

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task context when invoking the selected core or setup-data workflow:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Service Logistics`
- Setup task name: `Manage Service Logistics Lookups`
- Setup task code: `ORA_RCL_MANAGE_LOOKUPS`




## Usage

Use this flat metadata file with the [Service Logistics skill](SKILL.md) for
planning and sequencing. Route lookup operations through Apps Common with the
approved lookup types above.
