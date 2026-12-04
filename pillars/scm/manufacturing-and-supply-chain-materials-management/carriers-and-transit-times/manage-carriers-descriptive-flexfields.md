---
task_code: "ORA_RCS_MANAGE_SHIPPING_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Carriers Descriptive Flexfields"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.carriers-and-transit-times"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Carriers and Transit Times"
functional_area_code: "ORA_RCS_CARRIERS_TRANSIT_TIMES"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Carriers Descriptive Flexfields

## Setup Task Metadata

- Task name: `Manage Carriers Descriptive Flexfields`
- Task code: `ORA_RCS_MANAGE_SHIPPING_DESCRIPTIVE_FLEXFIELDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`

## Application Common Descriptive Flexfield Routing

Route every request for this task through `core.fusion-api.apps-common` as a
Descriptive Flexfield request. The router must select
`core.fusion-api.apps-common.descriptive-flexfields`. Pass the requested subset
of these DFF codes with the exact task context for discovery, export, import,
and validation:

- `WSH_CARRIERS`
- `CARRIER_ORGANIZATION`

Do not implement task-local OAuth, REST, CSV, or Data Loader transport.

`CARRIER_ORGANIZATION` covers carrier service organization assignments,
separately from carrier-level attributes in `WSH_CARRIERS`. Oracle's 26C
table reference maps it to `WSH_ORG_CARRIER_SERVICES`; Oracle's 26D BI
reference lists it under Shipping Real Time, Shipping Method.

Confirm the selected DFF's application ID and membership in this exact FSM
task from the current task-scoped export before preparing a change. Stop on a
missing or conflicting mapping; do not substitute another task's archive.
Apply the core DFF defaulting rules and mandatory validations, preserve
unrelated rows, and use Data Loader's FSM CSV Import approval lifecycle.
After successful import, follow the core DFF deployment workflow and its
separate deployment approval gate. Do not deploy after an incomplete import.

For configuration changes, use the core skill's read-before-write, preview,
and explicit-approval gates.

## CSV Export, Import, and Validation Workflow

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

## Usage

Use this metadata file when planning or validating `Manage Carriers
Descriptive Flexfields` under `Carriers and Transit Times`.

## Sources and Verification Limits

- [Core DFF workflow](../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md)
- [Oracle 26C: WSH_ORG_CARRIER_SERVICES](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/oedsc/wshorgcarrierservices-10852.html)
- [Oracle 26D: SCM DFFs for BI](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/fauca/scm-descriptive-flexfields-for-business-intelligence.html)

The table mapping uses 26C because a corresponding 26D table topic was not
located; the BI mapping was verified in 26D. These sources establish the DFF's
usage, not its exact FSM export membership or customer customization rights.
Verify those through the selected core workflow in the target environment.
