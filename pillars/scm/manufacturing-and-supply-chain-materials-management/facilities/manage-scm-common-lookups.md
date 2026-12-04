---
task_code: "ORA_RCS_MANAGE_SCM_COMMON_LOOKUPS"
task_name: "Manage SCM Common Lookups"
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

# Manage SCM Common Lookups

## Setup Task Metadata

- Task name: `Manage SCM Common Lookups`
- Task code: `ORA_RCS_MANAGE_SCM_COMMON_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``
- Direct lookup route: `core.fusion-api.apps-common`

## Lookup Routing

Route lookup-type, lookup-code, and translation requests to
`core.fusion-api.apps-common`, which must select
`core.fusion-api.apps-common.lookups` and its common-lookup guidance. Reuse
the core workflow and shared REST client; do not add task-local authentication,
transport, or direct endpoint execution.

Pass the target `fusion_environment_context`, the requested operation and exact
lookup type(s) in `common_feature_request`, and the caller's
`execution_options`. The selected nested skill receives the corresponding
`lookup_request`. Include the task code `ORA_RCS_MANAGE_SCM_COMMON_LOOKUPS`
and Facilities context. For a code operation, also pass the exact `LookupCode`
and proposed field values; for a translation read, include `Language`.
These are handoff requirements, not a new executable API schema.

### Allowed Lookup Types

Pass only the requested subset of these lookup types, preserving their
identifiers exactly. For an explicit request to review all task lookups, pass
the types in the order below. Reject other types in this task route.

```text
ORA_RCS_ALLOW_BF_QTY_CHG
ORA_RCS_BF_LOT_SELECTION
ORA_RCS_COPY_ORG_ADDL_INFO
ORA_RCS_COPY_ORG_JOB_STATUS
ORA_RCS_COPY_ORG_STATUS
ORA_RCS_DEFAULT_LOT_NUM
ORA_RCS_DEFAULT_WORK_METHODS
ORA_RCS_DEF_TRANS_MODE
ORA_RCS_DEF_TRANS_QTY
ORA_RCS_INSPECTION_PLANS
ORA_RCS_INTEGRATED_SYSTEMS
ORA_RCS_ITEM_GROUPING_BHVR
ORA_RCS_MP_SUPPLY_TYPES_PLAN
ORA_RCS_MTL_REPORTING_LVL
ORA_RCS_PHTM_OPR_INHERIT
ORA_RCS_PIM_UPDATE_STATUS
ORA_RCS_PUR_REQ_CREATE_PROC
ORA_RCS_PUR_REQ_CREATE_TIME
ORA_RCS_STARTSTOP_CAPTURELVL
RCS_LOCATION_CONTROL
RCS_ORGANIZATION_USAGE
ORA_RCS_EXCEPTION_APPTS
ORA_RCS_EXCEPTION_TYPE
ORA_RCS_EXC_SCHEDULE_DISPLAY
ORA_RCS_PACKAGING_STRING_FIELD
ORA_RCS_PACKAGING_STRING_ORDER
ORA_RCS_QS_DEFAULTS
ORA_RCS_QS_ORG_ADDL_USAGE
ORA_RCS_QS_WKEND_DAYS
ORA_RCS_SCM_TXN_TYPES
ORA_RCS_SR_DAYS_OF_WEEK
RCS_INCO_TERMS
WSH_CARRIER_STATUS
WSH_MODE_OF_TRANSPORT
WSH_ORG_DEST_TYPE
WSH_SERVICE_LEVELS
WSH_TRACKING_METHODS
WSH_TRACKING_PARAMS
```

### Read, Validate, and Maintain

1. Follow the active project workflow before any external request. Validate
   the target environment, requested operation, privileges, and exact allowed
   lookup type. Reject an unlisted type in this task route.
2. Through the selected core skill, retrieve the existing lookup by
   `LookupType` and its lookup codes. The core workflow must validate the
   applicable Oracle lookup view before preparing a change. Verify the returned
   identity, meaning, description, and module. Do not create a missing seeded
   lookup type. For a missing or ambiguous match, stop and report the type and
   required discovery action. Do not infer a lookup view from its identifier.
3. For code maintenance, read the existing code and validate the intended
   `LookupCode`, `Meaning`, `Description`, `EnabledFlag`, `StartDateActive`,
   `EndDateActive`, and `DisplaySequence` as applicable against the selected
   operation's metadata. Check date ordering and the lookup's permitted
   customization. API availability alone does not establish that a seeded
   lookup or code can be changed. Do not infer valid codes or defaults from
   the type name.
4. Present the exact environment, lookup type, code, operation, and payload;
   obtain explicit approval immediately before each mutation through the core
   workflow. An approved scope list does not approve writes to every type.
   After an approved mutation, read back the affected resource and report
   the verified result. Translation operations follow the core skill's
   documented read endpoints; do not invent translation write support.
5. Classify failures using `governance/error-handling-guidelines.md`. Stop on
   authentication or privilege failures; a `401` or `403` does not mean the
   lookup is absent. Do not automatically retry mutations. Preserve per-type
   results and partial successes, and persist redacted diagnostics and the
   selected route through the active project workflow.

## Public Documentation and Verification Limits

Oracle 26D documents that lookup types are exposed through lookup views,
including Standard and Common Lookups. Lookup code metadata includes meaning,
description, enabled state, effective dates, and display sequence. These
details support the core route; they do not verify the existence, purpose,
values, editability, or lookup view of every type in the user-supplied scope
above. Obtain those details from the exact lookup returned by the authorized
core workflow.

26D was the latest accessible Common Features REST documentation verified
for the routing update; the corresponding 27A page was unavailable.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.
4. Individual lookup reads and approved code maintenance route through
   `core.fusion-api.apps-common` as described above. Retain `FSM` for task-level
   setup-data imports; do not use Data Loader for individual lookup REST calls.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Facilities`
- Setup task name: `Manage SCM Common Lookups`
- Setup task code: `ORA_RCS_MANAGE_SCM_COMMON_LOOKUPS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage SCM Common Lookups` under `Facilities`.

## Sources

- [Apps Common](../../../../core/fusion-api/apps-common/SKILL.md)
- [Apps Common Lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md)
- [Core common-lookup guidance](../../../../core/fusion-api/apps-common/lookups/references/common-lookups.md)
- [Oracle 26D: Work With Lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Work_with_Lookups.html)
