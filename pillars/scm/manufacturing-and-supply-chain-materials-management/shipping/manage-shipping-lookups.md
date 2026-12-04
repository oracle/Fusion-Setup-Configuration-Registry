---
task_code: "WSH_MANAGE_SHIPPING_LOOKUPS"
task_name: "Manage Shipping Lookups"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.shipping"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Shipping"
functional_area_code: "WSH_ENABLE_SHIPPING"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Shipping Lookups

## Setup Task Metadata

- Task name: `Manage Shipping Lookups`
- Task code: `WSH_MANAGE_SHIPPING_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Lookup Management Routing

Route all lookup reads and approved lookup-code maintenance for this task through
`core.fusion-api.apps-common`, selecting its
`core.fusion-api.apps-common.lookups` workflow. That workflow owns OAuth,
lookup-category discovery, Fusion REST transport, and the read-before-write
approval gate. Do not construct a task-local REST request.

Use the following lookup types as the task allowlist. Preserve this list when
passing a lookup request to Apps Common:

```text
ORA_SCM_WSH_COA_STATUS
ORA_WSH_ACTION_STATUS_REF_TYP
ORA_WSH_ACT_SHIP_DATE_OPTION
ORA_WSH_ASN_STATUS
ORA_WSH_COA_PROCESSING_MODE
ORA_WSH_CREDIT_CHECK_STATUS
ORA_WSH_CREDIT_RELEASE_REASON
ORA_WSH_DOC_ORIENTATION
ORA_WSH_DOC_PRINT_SIDE_TYPE
ORA_WSH_DOC_STATUS
ORA_WSH_DUE_DATE_BUCKET
ORA_WSH_HIST_DOC_TYPES
ORA_WSH_HIST_ENTITY_TYPES
ORA_WSH_INIT_SHIP_DATE_OPTION
ORA_WSH_ORDER_LINE_RETURN_TYPE
ORA_WSH_ORDER_LINE_TYPE
ORA_WSH_ORDR_TYP_EXCL_BOL_SIGN
ORA_WSH_ORDR_TYP_EXCL_CI_SIGN
ORA_WSH_ORDR_TYP_EXCL_PS_SIGN
ORA_WSH_OUTBOUND_LOAD_STATUS
ORA_WSH_PACK_ATT
ORA_WSH_PACK_STATUS
ORA_WSH_PURGE_EXCEPTION_STATUS
ORA_WSH_PURGE_INT_DOC_TYPE
ORA_WSH_PURGE_INT_TXN_STATUS
ORA_WSH_REQ_DATE_TYPE
ORA_WSH_RSV_WMS_BEHAVIOR
ORA_WSH_RULES_PROCESS_TYPE
ORA_WSH_SCHD_SHP_DATE_OPTION
ORA_WSH_SHP_TOL_BEHAVIORS
ORA_WSH_TRANSPORT_REASON
ORA_WSH_TRAN_PLAN_STATUS
ORA_WSH_TRD_COMP_SCRN_MTHD
ORA_WSH_TRD_COMP_STATUS
ORA_WSH_VALIDATION_STATUS
ORA_WSH_WA_TASK_TYPE
WSH_AC_DEL_CRITERIA
WSH_ADV_SEARCH_ENTITIES
WSH_APPENDING_LIMIT
WSH_ASSG_OR_NOT
WSH_BACKORDERS_FLAG
WSH_CARRIER_STATUS
WSH_DATE_FROM_QUALIFIER
WSH_DATE_TO_QUALIFIER
WSH_DELIVERY_GRAPH
WSH_DELIVERY_LINE_ASSIGNED
WSH_DELIVERY_SEARCH
WSH_DELIVERY_STATUS
WSH_DESTINATION_TYPE_CODE
WSH_DUE_DATE_FILTER_CRITERIA
WSH_EXCEPTION_BEHAVIOR
WSH_EXCEPTION_LEVEL
WSH_EXCEPTION_STATUS
WSH_EXCEPTION_TYPE
WSH_FREIGHT_CHARGE_TERMS
WSH_FREIGHT_COST_TYPE
WSH_INCLUDE_EXCEPTIONS
WSH_INCLUDE_LPN
WSH_INTERFACE_MODES
WSH_ITEM_DISPLAY
WSH_LINES_LOADING_ORDER
WSH_LINE_OR_LPN
WSH_LINE_STATUS
WSH_LOGGING_ENTITY
WSH_MODE_OF_TRANSPORT
WSH_MSG_DIR_LKUP
WSH_MSG_HIST_LKUP
WSH_ORG_DEST_TYPE
WSH_PACK_SORT
WSH_PD_DEL_LINE_STATUS
WSH_PERCENT_FILL_FLAG
WSH_PICK_SEQUENCE_RULE_SORT
WSH_PICK_SEQUENCE_RULE_TYPE
WSH_PICK_STATUS
WSH_PICK_STATUS_SRCH
WSH_PICK_WAVE_STATUS
WSH_PRINT_PICK_SLIP
WSH_REL_DATE_FILTER_CRITERIA
WSH_SA_MESSAGE_TYPE_ESS
WSH_SCHEDULE_USAGE
WSH_SCR_SHIP_QTY
WSH_SCR_SHIP_UNSPEC_QTY
WSH_SERVICE_LEVELS
WSH_SHIPPING_PRIORITY
WSH_SHIP_DATE_CRITERIA
WSH_TRACKING_METHODS
WSH_TRACKING_PARAMS
WSH_TRADING_PARTNER_TYPE
WSH_TXN_ACTION_TYPE
WSH_TXN_STATUS
```

For each requested lookup type, Apps Common must use its read-only discovery
order to identify the exact lookup category. A `401` or `403` stops routing as
an authorization failure. Any create, update, or delete requires a current
read and explicit approval immediately before execution.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.
4. Route allowlisted lookup reads and approved lookup-code maintenance through
   `core.fusion-api.apps-common`, selecting its Lookups workflow. Do not use
   `core.data-loader` for direct lookup REST operations.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Shipping`
- Setup task name: `Manage Shipping Lookups`
- Setup task code: `WSH_MANAGE_SHIPPING_LOOKUPS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Shipping Lookups` under `Shipping`.
