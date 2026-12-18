# Service Activities Input Validation

Task: ORA_RCL_SERVICE_ACTIVITIES, Service Activities, Service Logistics.
Contracts verified on 2026-10-28. These are business/REST field bindings for task
validation and reads, not an authored payload or a native FSM-header schema.

## Sources

| Source | Location | Use |
|---|---|---|
| TABLE-26D | https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/oedsc/rclsrvactivitybillingtypes-33004.html | Billing association storage types and nullability; reviewed 2026-11-01 against current 26D documentation. Relationship mechanics are owned by ora_reference_lookups.md. |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Activity identity | ServiceActivityCode and Name | Stop for an empty business-required value | Supply values or preserve verified current values on edit | Create or resulting-state validation | |
| Processing selections | LineCategory and BusinessProcessCode | Apply the documented category proposal on create; request a process selection | Resolve authoritative choices after input preparation | Create or changed values | |
| Order line selection | OrderLineType | Stop when OmInterfaceFlag true | Supply a category-compatible choice | Order creation enabled | resolve_service_activity_order_line_type |
| Billing selection | Independently verified BillingTypeCode and BillingTypeId with evidence of the exact requested meaning | Stop for an unresolved proposed association; meaning alone is insufficient | Validate supplied authoritative evidence locally; no live billing selector is declared. Association-count policy belongs to design enforcement | New/changed association | resolve_service_activity_billing_type |
| Existing target | Verified ServiceActivityId or exact existing ServiceActivityCode | Stop | Resolve exactly one existing parent before modification | Update or disable | resolve_service_activity_target |
| Native import evidence | Data Loader's validated native FSM schema, captured records/nativeSources and explicit mapping of supplied columns to these business facts | Stop when the mapping or native operation semantics are unproven | Resolve through normal Data Loader validation before Task Hook; do not equate REST attribute names with FSM headers | FSM load preparation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Service Activity Code | ServiceActivityCode is a string of at most 30 characters with no spaces; the UI story requires a nonempty code even though REST metadata marks the attribute nonmandatory. Uniqueness is owned by design enforcement. | Supplied or resulting state | |
| Service Activity name | Name is a required string, at most 120 characters; REST inputRequired true and UI-required agree. | Supplied or resulting state | |
| Description | Optional string, at most 240 characters. | Supplied | |
| Category and process | LineCategory and BusinessProcessCode are strings, at most 30 characters. LineCategory is REST-required; the story also requires business process even though REST marks it nonmandatory. | Supplied or resulting state | |
| Other codes | OrderTypeCode, OrderLineType, ResourceActivityCode and UsageTypeCode are optional REST strings, each at most 30 characters; conditional business requirements remain applicable. | Supplied | |
| Flags | OmInterfaceFlag, CreateChargeFlag, ZeroChargeFlag, EnabledFlag, UpdateCostFlag and CreateReturnTransferFlag are REST booleans, not Y/N strings. EnabledFlag is REST-mandatory with default true. Native FSM encodings are validated by its own schema. | Supplied or mapped | |
| Business-label bindings | Create Order maps to OmInterfaceFlag; Zero Charge to ZeroChargeFlag; Update Cost to UpdateCostFlag; activity Enabled to EnabledFlag. CreateChargeFlag is a separate schema attribute and is not an alias for Create Order. | Business input normalized | |
| Parent identity | ServiceActivityId is an integer with precision 18, create-only, with a server default expression. Do not demand a caller-supplied generated ID on create or permit changing an existing ID. | Identity handling | |
| Child identity | ServiceActivityBillingTypeId is precision-18 integer, create-only, with a server default expression. Child ServiceActivityId is a create-only parent binding; BillingTypeId is precision-18 integer. Parent and child keys must remain distinct. | Billing association handling | |
| Billing fields | BillingTypeCode is at most 30 characters. Child EnabledFlag is a required boolean with default true; live metadata allows its update although the UI story's control is noneditable. Apply the selected transport's schema, not a blanket UI-only read-only prohibition. | Child values supplied | |
| Billing storage versus input schema | TABLE-26D defines the association key and activity/type IDs as NUMBER precision 18, BillingTypeCode storage as VARCHAR2 length 30, and EnabledFlag storage as VARCHAR2 length 1. The table permits null SERVICE_ACTIVITY_ID and BILLING_TYPE_ID; that storage nullability does not waive the selected child route's parent binding or the verified billing selection. Database not-null audit/version fields are not additional caller inputs; no unmapped OBJECT_VERSION_NUMBER field is introduced. | Billing source/schema validation | |
| Output-only attributes | Do not use audit fields or any describe attribute with allowChanges never/updatable false as write input. BillingTypeMeaning, BillingTypeDescription and parent meaning fields are read-only evidence; description precision 240 and meanings precision 80. | Input/output separation | |
| Unsupported attributes or methods | Reject an unrecognized attribute. Parent and child describe advertise GET, POST and PATCH but no DELETE; do not offer deletion through this contract. Mutations remain with the selected Data Loader route. | Request validation | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Business label supplied | Pending | Resolve its exact target code through the owning lookup, not a guessed alias. | |
| Edit omits a field or association | Pending | Preserve verified state for validation. Require the captured native schema/mapping to establish actual operation semantics; never infer child replacement or deletion from omission. | |
| REST metadata differs from native FSM columns | Pending | Use Data Loader's native schema and explicit mapping; require correction when mapping cannot be proved. A REST describe does not select a new import mode or registered Business Object. | |
| Task Hook proposes a correction/default | Pending | Report changes; the session cannot modify retained source data. Cancel and validate corrected inputs when source bytes must change. | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SA.INPUT | step | 10 | validate_input | success->SA.DEFAULTS;failure->SA.ERROR | none | stop | Validate captured/mapped input and required schema evidence; permit documented create defaults only during input preparation, never by changing frozen source records. |
