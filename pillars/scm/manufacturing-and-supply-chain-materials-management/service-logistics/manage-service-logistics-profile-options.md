---
task_code: "ORA_RCL_MANAGE_PROFILE_OPTIONS"
task_name: "Manage Service Logistics Profile Options"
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

# Manage Service Logistics Profile Options

## Setup Task Metadata

- Task name: `Manage Service Logistics Profile Options`
- Task code: `ORA_RCL_MANAGE_PROFILE_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Apps Common Profile Option Routing

Route profile-option definition reads, configured-value reads, effective-value
verification, and configured-value maintenance to
[Apps Common](../../../../core/fusion-api/apps-common/SKILL.md)
(`core.fusion-api.apps-common`). Apps Common selects its `profile-options`
child skill and its declared workflow.

Apply the core capability gate before authentication or dispatch. Currently only
current-session effective-value reads are enabled. Internal definition reads,
configured-value reads/verification and maintenance are blocked until the missing
approved source and reviewed adapter are supplied. Stop with a capability
diagnostic; do not probe disabled routes, request write approval, or substitute
another execution mechanism for an individual blocked profile operation.

Pass `fusion_environment_context`, `common_feature_request`, and
`execution_options` using the core input contract. In `common_feature_request`,
identify the feature as profile options and include the requested operation,
task context below, and each selected code as the exact `ProfileOptionName`.
Include the requested profile level, level target, and intended value when
supplied. Resolve missing or ambiguous write inputs through core before approval;
do not infer values or levels from a profile code or display label.

### Approved Profile Option Codes

The following exact codes are the developer-supplied scope for this task:

1. `RCL_DEF_WORK_ORDER_AREA`
2. `ORA_RCL_RECEIVE_PARTS_REDWOOD_ENABLED`
3. `ORA_RCL_LANDING_PAGE_REDWOOD_ENABLED`
4. `ORA_RCL_WIP_ACCOUNTING`
5. `ORA_RCL_ITEM_STRUCTURE`
6. `ORA_RCL_DEF_FS_FALLBK_ASSET`
7. `ORA_RCL_DEF_DEPOT_SAC_OSP`
8. `RCL_RETURN_ROUTING_ZONE_TYPE`
9. `ORA_RCL_DEF_ITEM_ESTIMATE_TYPE`
10. `RCL_DEF_DEPOT_SAC_ISSUE`
11. `RCL_DEF_DEPOT_SAC_RECOVER`
12. `ORA_RCL_DEF_COST_ORG`
13. `ORA_RCL_DEF_SAC_ESTIMATE_TYPE`
14. `ORA_RCL_DEPOT_REPAIR_REDWOOD_ENABLED`
15. `ORA_RCL_ESTIMATES_REDWOOD_ENABLED`
16. `ORA_RCL_FIELD_PARTS_INVENTORY_REDWOOD_ENABLED`
17. `ORA_RCL_PART_REQUIREMENTS_REDWOOD_ENABLED`
18. `ORA_RCL_WORK_ORDER_CHARGES_REDWOOD_ENABLED`
19. `ORA_RCL_DEF_MNT_SAC_ISSUE`
20. `ORA_RCL_DEF_MNT_SAC_RECOVER`
21. `RCL_DEF_DESTINATION_ORGANIZATION`
22. `RCL_DEF_EMPLOYEE_NAME`
23. `RCL_DEF_PARENT_RESOURCE`
24. `RCL_DEF_RETURN_ORGANIZATION`
25. `ORA_RCL_CUSTOM_RULE_PROCESSING`

Use the explicitly requested subset; for a task-wide read, pass all 25 codes in
the listed order. Validate the entire requested set before dispatch. An
out-of-scope code blocks dispatch rather than producing a partial request.
Report missing, ambiguous, or inaccessible definitions individually and do not
present partial results as a complete successful listing.

When its capability is enabled, core owns definition/current-value retrieval, supported-level validation,
target and resource identity, privileges, authentication, transport, and
approval immediately before each declared write. Use its effective-value
workflow for verification and its configured-value workflow for maintenance.
Follow its error handling, redaction, and no-automatic-mutation-retry rules.
Do not duplicate endpoints, payloads, or OAuth logic in this task file.

After a future enabled configured-value change, verify exact configured scope
separately from session-effective behavior. Ask the intended user to re-login
in the target application before effective verification. Never use the
administrator's session as proof of another user's effective result, or promise
that a site/product value overrides a higher-priority setting.

## Explicit CSV Export, Import, and Validation Workflow

For explicitly requested setup-task CSV exports or FSM imports, retain the
catalog-supported setup-data routes below. Individual profile-option operations
use Apps Common as the entry point described above.

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task context when invoking the selected core or setup-data workflow:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Service Logistics`
- Setup task name: `Manage Service Logistics Profile Options`
- Setup task code: `ORA_RCL_MANAGE_PROFILE_OPTIONS`




## Usage

Use this flat metadata file with the [Service Logistics skill](SKILL.md) for
planning and sequencing. Route profile-option operations through Apps Common
with the approved codes above.
