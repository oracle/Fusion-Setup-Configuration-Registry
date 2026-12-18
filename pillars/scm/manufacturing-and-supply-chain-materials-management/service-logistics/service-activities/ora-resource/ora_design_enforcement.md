# Service Activities Design Enforcement

Owns business policy and conditional applicability. Input shapes and lookup
mechanics have separate owners. The source's 27A labels do not imply the server's
release number; capability must be verified on the selected environment.

## Sources

| Source | Location | Use |
|---|---|---|
| TABLE-26D | https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/oedsc/rclsrvactivitybillingtypes-33004.html | Unique index RCL_SRV_ACTIVITY_BILLING_U2 on BILLING_TYPE_CODE, SERVICE_ACTIVITY_ID; reviewed 2026-11-01 against current 26D documentation. |


## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Establish state | Confirm exact target, input mappings, relevant describe capabilities and applicable lookup evidence. |
| 2 | Evaluate policy | Apply the following gates without silently changing business intent or clearing existing values. |
| 3 | Handoff | Return results to the selected workflow; Data Loader owns import preview, approval and writes. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or code change | Error | check_service_activity_code_unique | Another record has the proposed code or completeness is uncertain | Choose a unique code; exclude only the verified same target on edit | No automatic fix |
| Create or association change | Error | resolve_service_activity_billing_type | A proposed billing choice is unresolved or contradictory | Resolve one valid billing type per proposed association | No creation of related setup |
| Create or association change | Error | resolve_service_activity_billing_associations | Proposed rows repeat BillingTypeCode for one parent, or a new association repeats that code in the verified existing parent's associations; exclude only the same verified child on update | Retain one association per parent and billing code, matching TABLE-26D unique index RCL_SRV_ACTIVITY_BILLING_U2. For a new parent compare proposed rows; existing-state lookup is not applicable. Do not exclude disabled associations from duplicate checks. | No silent merge, deletion or replacement |
| Save resulting activity | Error | resolve_service_activity_billing_associations | No billing association in the proposed result, or existing state required to establish the result is missing | Provide a verified proposed association on create, or retain/resolve existing associations on edit | No inferred replacement or deletion |
| Category or process selection | Error | | Request creates a customer-defined category or business process | Use a choice returned by the authoritative seeded LOV | No automatic creation |
| Create Order unchecked | Error | | Request explicitly changes OrderTypeCode or OrderLineType while the story's controls are disabled | Correct business intent; preserve untouched existing state | No silent clearing |
| Resource mapping changed | Error | | Process is neither Field Service nor Depot Repair | Use an applicable process or omit the proposed change | No silent clearing |
| Update Cost changed | Error | | Process is not Field Service | Correct business intent; preserve untouched existing state | No automatic fix |
| Third-party orchestration or no sales orders intended | Error | | OmInterfaceFlag true | Clear only with explicit user intent through the selected load | No automatic business-intent change |
| Usage/return-transfer field or Maintenance Billing requested | Error | | Required attribute or requested LOV value absent from the selected target | Refresh capabilities or choose supported input; no silent field dropping | No automatic upgrade |
| UsageTypeCode changed | Error | resolve_service_activity_usage_type | Process is not Field Service or LineCategory is not ORDER | Supply an applicable combination | No automatic fix |
| CreateReturnTransferFlag changed | Error | | Process is not Field Service, or neither LineCategory RETURN nor ORDER with UsageTypeCode DOA/UNUSED | Supply an applicable combination | No automatic fix |
| Delete requested | Error | | Parent/child describe supplies no DELETE action and task has no selected delete route | Return unsupported; do not translate deletion into disable without user intent | No substitute operation |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| check_service_activity_code_unique | Create or code change | Complete exact conflict evidence | ora_reference_lookups.md |
| resolve_service_activity_billing_type | Proposed association gate | Verified proposed billing choices | ora_reference_lookups.md |
| resolve_service_activity_billing_associations | Existing/resulting association evaluation | Existing state when required; a create uses its verified proposed choices and records existing-state lookup not applicable | ora_reference_lookups.md |
| resolve_service_activity_usage_type | Applicable usage selection | Verified usage code and meaning | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SA.DESIGN | step | 120 | design_enforcement | success->SA.HANDOFF;failure->SA.ERROR | SA.DEPENDENCIES | stop | Apply business policy using verified proposed/current state and target capabilities. |
