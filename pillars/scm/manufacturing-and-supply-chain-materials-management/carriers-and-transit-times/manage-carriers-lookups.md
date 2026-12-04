---
task_code: "ORA_RCS_MANAGE_SHIPPING_LOOKUPS"
task_name: "Manage Carriers Lookups"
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

# Manage Carriers Lookups

## Setup Task Metadata

- Task name: `Manage Carriers Lookups`
- Task code: `ORA_RCS_MANAGE_SHIPPING_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``
- Direct lookup route: `core.fusion-api.apps-common`

## Lookup Routing

Route individual lookup-type, lookup-code, and translation requests to
`core.fusion-api.apps-common`, which must select
`core.fusion-api.apps-common.lookups`. Reuse the core skill's lookup-view
selection, shared REST client, validation, approvals, and diagnostics.
Do not implement task-local authentication, transport, or endpoint execution.

Pass `fusion_environment_context`, the requested operation and exact lookup
type(s) in `common_feature_request`, and `execution_options`. Retain task code
`ORA_RCS_MANAGE_SHIPPING_LOOKUPS`, offering Manufacturing and Supply Chain
Materials Management, and functional area Carriers and Transit Times
(`ORA_RCS_CARRIERS_TRANSIT_TIMES`). The router passes the corresponding
`lookup_request` to its nested lookup skill. For code maintenance include the
exact `LookupCode` and proposed field values; for translation reads include
`Language` where required. These are handoff requirements, not a new
executable request schema.

### Allowed Lookup Types

Pass only the requested subset of these six types. For an explicit review of
all task lookups, pass all six in this order. Reject other types in this route.

```text
WSH_CARRIER_STATUS
WSH_MODE_OF_TRANSPORT
WSH_ORG_DEST_TYPE
WSH_SERVICE_LEVELS
WSH_TRACKING_METHODS
WSH_TRACKING_PARAMS
```

| Lookup type | Purpose | Evidence |
| --- | --- | --- |
| `WSH_CARRIER_STATUS` | Carrier status values | User-supplied scope and pasted lookup description; exact codes require environment verification. |
| `WSH_MODE_OF_TRANSPORT` | Modes used by carrier shipping methods | Oracle 26D Import Shipping Method identifies this type under Manage Carriers Lookups. |
| `WSH_ORG_DEST_TYPE` | Origin and destination location types for transit times | Oracle 26B transit-time REST documentation identifies this type under Manage Carriers Lookups. |
| `WSH_SERVICE_LEVELS` | Carrier service levels | User-supplied scope and pasted lookup description; Oracle's Find Lookup Codes and Carriers topic identifies this type under Manage Carriers Lookups (25D). |
| `WSH_TRACKING_METHODS` | Request methods for inbound tracking rules | Oracle 26C tracking-rule documentation identifies this type; examples are `G` for Get and `P` for Post. |
| `WSH_TRACKING_PARAMS` | Transaction attributes supplied to tracking URL parameters | Oracle 26C tracking-parameter documentation identifies this type; tracking number is an example attribute. |

### Read, Validate, and Maintain

1. Follow the active project workflow before any external request. Validate
   the target environment, privileges, operation, and allowed type.
2. Read the exact existing lookup and its codes through the selected core
   skill. If the caller has not specified a lookup view, follow the core
   discovery order: Common, Standard, Generic, then Set-Enabled. Stop at the
   first exact match and retain its view and identity. Stop on `401` or `403`;
   authorization failures are not evidence of absence.
3. Verify the returned type, module, meaning, and task applicability. Stop
   on missing or ambiguous matches; do not create a missing seeded type.
   Retrieve actual `LookupCode` values instead of using display meanings as
   stored codes. Examples above are not a complete seeded-code inventory.
4. Before code maintenance, read the existing code and validate the payload
   against the selected operation's metadata. Check meaning, description,
   enabled state, effective dates and their ordering, and display sequence
   where supported. Verify seeded customization restrictions; endpoint
   availability does not establish that a type or code can be changed.
5. Present the exact environment, resolved lookup view, type, code, operation,
   and payload. Obtain explicit approval immediately before each mutation
   through the core workflow, then read back the affected resource. A scope
   list does not approve writes to all six types. Use only translation
   operations documented by the selected core reference.
6. Follow `governance/error-handling-guidelines.md` and core retry rules. Do
   not automatically retry mutations. Preserve per-type outcomes and partial
   successes; persist redacted diagnostics through the active project workflow
   with stage, failure class, identity, and safe next action. Never expose
   credentials, tokens, or sensitive values in diagnostics.

## Public Documentation and Verification Limits

The linked Oracle documentation supports lookup usage and the core lookup
resource family. It does not establish a complete list of stored codes,
current enabled values, or customization permissions in the target environment.
Confirm those through the authorized core workflow. This task maintains lookup
configuration; carrier records, shipping methods, transit times, and inbound
tracking rule instances remain operations of their respective task workflows.

26D was the latest accessible Common Features REST release verified for this
update; its corresponding 27A page was unavailable. The 26D Import Shipping
Method topic was accessible. The 26D tracking-rule, tracking-parameter, and
transit-time REST pages were unavailable, so the references below use 26C for
tracking and 26B for transit times. The service-level lookup guidance uses
25D because the corresponding 26D Find Lookup Codes and Carriers topic was
unavailable. These release gaps require target-environment verification.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader` using the existing `FSM` mode.
4. Route individual lookup reads and approved code maintenance through
   `core.fusion-api.apps-common`; do not use Data Loader for individual
   lookup REST operations.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Carriers and Transit Times`
- Setup task name: `Manage Carriers Lookups`
- Setup task code: `ORA_RCS_MANAGE_SHIPPING_LOOKUPS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Carriers Lookups` under `Carriers and Transit Times`.


## Sources

- [Apps Common](../../../../core/fusion-api/apps-common/SKILL.md)
- [Apps Common Lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md)
- [Oracle 26D: Common Lookups REST Endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-common-lookups.html)
- [Oracle 26D: Import Shipping Method](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faiom/import-shipping-method.html)
- [Oracle 25D: Find Lookup Codes and Carriers](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/25d/oessc/find-lookup-codes-and-carriers.html)
- [Oracle 26B: Get all transit times](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26b/fasrp/op-transittimes-get.html)
- [Oracle 26C: Inbound tracking rule fields](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-carriers-carrierid-child-inboundtrackingrules-post.html)
- [Oracle 26C: Carrier tracking parameters](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-carriers-carrierid-child-inboundtrackingrules-trackingrulename-child-parameters-get.html)
