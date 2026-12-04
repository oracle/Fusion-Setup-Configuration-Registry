---
task_code: "ORA_RCS_MANAGE_DEFAULT_EXPENDITURE_TYPES_LOOKUPS"
task_name: "Manage Default Expenditure Types Lookups"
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
---

# Manage Default Expenditure Types Lookups

## Setup Task Metadata

- Task name: `Manage Default Expenditure Types Lookups`
- Task code: `ORA_RCS_MANAGE_DEFAULT_EXPENDITURE_TYPES_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``
- Direct lookup route: `core.fusion-api.apps-common`

## Lookup Routing

Route individual lookup-type, lookup-code, and translation requests to
`core.fusion-api.apps-common`. The core router must select
`core.fusion-api.apps-common.lookups`; follow that skill's lookup-view selection,
shared REST client, validation, and approval rules. Do not add task-local
OAuth, transport, or direct endpoint execution.

Pass `fusion_environment_context`, `common_feature_request`, and
`execution_options` to the core entry point. The request must retain:

- Task code: `ORA_RCS_MANAGE_DEFAULT_EXPENDITURE_TYPES_LOOKUPS`.
- Offering: Manufacturing and Supply Chain Materials Management.
- Functional area: Facilities (`ORA_RCS_FACILITIES`).
- Lookup type: `ORA_RCS_SCM_TXN_TYPES`, and the requested operation.
- Lookup category: Project Integration LBA (user-confirmed task scope).
- Exact `LookupCode` and proposed field values for code maintenance; `Language`
  for a translation read where required by the selected core reference.

The router passes the corresponding `lookup_request` to its nested lookup
skill. These are handoff requirements, not a new executable request schema.
Pass only `ORA_RCS_SCM_TXN_TYPES` for this task. Reject any other lookup type
rather than expanding the request to the SCM Common Lookups scope.

### Allowed Lookup Type

| Lookup type | Meaning | Category |
| --- | --- | --- |
| `ORA_RCS_SCM_TXN_TYPES` | Supply Chain Transaction Types | Project Integration LBA |

This user-confirmed task scope covers supply chain transaction types requiring
a default expenditure type for project tracking. Retrieve the existing lookup
codes through the core route before preparing code maintenance.

### Execution Requirements

1. Follow the active project workflow before external requests. Validate the
   target environment, privileges, requested operation, and exact allowed type.
   Reject types outside this task's declared scope.
2. Through the core lookup skill, read the exact existing type and its codes.
   If the caller has not specified a lookup view, use the core skill's read-only
   discovery order: Common, Standard, Generic, then Set-Enabled; stop at the
   first exact match. Retain the resolved view and resource identity for the
   subsequent operation. Stop on `401` or `403`; do not interpret an authorization
   failure as a missing lookup or continue category discovery after it.
3. Verify returned type, module, meaning, and task applicability. Stop with a
   catalog-mismatch diagnostic if the type is absent, ambiguous, or unrelated
   to the requested task. Do not create a missing seeded lookup type or switch
   to an unrelated expenditure-default resource as a fallback.
4. Retrieve actual `LookupCode` values rather than treating display meanings
   as stored codes. Validate proposed fields against the selected operation's
   metadata, including meaning, description, enabled state, effective dates,
   and display sequence where supported. Check date ordering and permitted
   customization of seeded types and codes. Do not infer codes, defaults, or
   write permission from the type name or the existence of a REST endpoint.
5. Present the exact environment, resolved view, type, code, operation, and
   payload. Obtain explicit approval immediately before each mutation through
   the core workflow, then read back the affected resource to verify the result.
   Use only translation operations documented by the selected core reference.
6. Follow `governance/error-handling-guidelines.md` and the core failure rules.
   Do not automatically retry mutations. Return per-type results and partial
   successes; persist redacted diagnostics through the active project workflow
   with stage, failure class, safe next action, and resource identity. Never
   expose credentials, tokens, or sensitive values in diagnostics.

## Oracle Documentation and Scope Limits

Oracle 26D Common Features REST documentation describes common lookup types,
child lookup codes, and translation reads. Use the selected core lookup
reference for the applicable resource and supported operations.

Oracle 26D separately documents **Manage Default Expenditure Types** under
Facilities for selecting expenditure defaults used by project-driven supply
chain transactions. Its 26D Redwood guidance describes defaults for labor,
materials, nonlabor resources, and work order headers. The mapping of
`ORA_RCS_SCM_TXN_TYPES` to this task and the Project Integration LBA category
is user-confirmed scope; these public sources do not independently establish
that mapping or the lookup's editability. Validate the returned identity and
permitted customization before execution. This task route maintains the
lookup and its codes; expenditure-default assignments use their own task route.

26D was the latest accessible Common Features REST release verified for this
update; the equivalent 27A common-lookups page was unavailable.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader` using the existing `FSM` mode.
4. Route individual lookup reads and approved code maintenance through
   `core.fusion-api.apps-common`; do not use Data Loader for those individual
   REST operations.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Facilities`
- Setup task name: `Manage Default Expenditure Types Lookups`
- Setup task code: `ORA_RCS_MANAGE_DEFAULT_EXPENDITURE_TYPES_LOOKUPS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Default Expenditure Types Lookups` under `Facilities`.


## Sources

- [Apps Common](../../../../core/fusion-api/apps-common/SKILL.md)
- [Apps Common Lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md)
- [Common lookup reference](../../../../core/fusion-api/apps-common/lookups/references/common-lookups.md)
- [Oracle 26D: Common Lookups REST Endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-common-lookups.html)
- [Oracle 26D: Set Up Project-Driven Supply Chain](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faims/how-you-set-up-project-driven-supply-chain.html)
- [Oracle 26D: Project-Driven Supply Chain Defaults](https://docs.oracle.com/en/cloud/saas/readiness/scm/26d/mfg26d/26D-mfg-wn-f51078.htm)
