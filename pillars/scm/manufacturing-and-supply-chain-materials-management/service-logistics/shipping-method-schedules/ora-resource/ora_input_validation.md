# Shipping Method Schedules Input Validation

Task: Shipping Method Schedules (ORA_RCL_SHIPPING_METHOD_SCHEDULE). Business Object: shippingMethodSchedules. Scope: POST, PATCH and DELETE through Data Loader; GET and read-only lookups through core.fusion-api.rest-api-client, as explicitly authorized in this session.

## Source Authority

Reviewed on 2026-10-22 from the two developer-supplied PDF exports. All six UI PDF pages and eight service-story pages were rendered and inspected; the final UI page is blank. These exports replace the earlier unavailable-source status. They are design evidence, not tenant metadata or authorization to execute examples. The UI screenshots and service security table identify 26C; this is not a claim of current-release or SILVER_UNLOCKED runtime verification. The public product entry was checked on 2026-10-22 and resolves to 26D; its SCM REST API link still targets 26C. Common REST 26D metadata and collection documentation supplies generic describe/query/paging contracts, while these PDFs supply the task-specific endpoints. No live Fusion request was performed.

| Source ID | Source | Evidence and Limits |
|---|---|---|
| UI-PDF | Shipping Method Schedule UI STORY PAGE.pdf; | Pages 1-2: purpose, search and displayed attributes; pages 3-4: create fields, LOV concepts and defaults; pages 4-5: edit fields. UI requirements do not establish Data Loader requiredness. |
| SERVICE-PDF | Story_Shipping Method Schedules REST STORY DOC.pdf; | Pages 1-2: object, actions and code/meaning joins; page 3: earlier response example; pages 4-5: create/update examples, deletion and Service Logistics LOVs; pages 6-7: privileges. Examples are not a complete writable schema. |
| DEVELOPER | User instructions in this session | Latest clarification authorizes GET and read-only REST lookups through the existing core client; mutations remain in Data Loader. Preserve exact targets, omission and original input, allow repeated tuples in task preflight, and leave SKILL.md, common files and other tasks unchanged. |
| FRAMEWORK | core/data-loader/references/session-protocol.md; core/fusion-api/rest-api-client/SKILL.md | Loader owns captured mutation schema, validation, preview, later approval and submission. The existing fusion-rest route now matches the selected read policy; no Data Loader reader extension is needed. |

| Source ID | Source | Evidence and Limits |
|---|---|---|
| METADATA-26D | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html | Resource-specific GET /describe supplies attribute properties, resource paths and supported actions; it does not establish current tenant values until the declared read runs. |
| PAGING-26D | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Manage_Collections.html | Use described queryable attributes and supported collection pagination. Task-specific LOV field/filter schemas still require source evidence. |
| RELEASE-CHECK | https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/api.html | The current 26D product page links the SCM REST guide at 26C; no task-specific 26D public schema was established. |

## Developer Clarification

On 2026-10-23 the developer confirmed that lead time cannot be null, must be a whole positive number, and cannot contain fractions or decimals. Pick-up and delivery clock values must use HH:MM. These explicit task rules supersede contradictory or less specific PDF examples. The developer also requested removal of the three reference-field-binding placeholders; applicable bindings are now mandatory reviewed runtime inputs under ora_reference_lookups.md, rather than assumed static Oracle attribute names.

Source examples, screenshot values, test hosts, object identifiers, names and dates are not defaults or execution instructions. No defaulting resource is generated: the UI current-date default is documented below, but this task's Data Loader mutation workflow has no approved automatic default.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | Explicit POST, PATCH, GET or DELETE intent; mutations require the matching RestAction | Block validation | Obtain explicit action; GET is a read, not an import row | Every request |  |
| Registered input contract | Exact shippingMethodSchedules and current mutation schema captured by the owning core.data-loader session; read attributes/actions come from verify_shipping_schedule_access | Block schema-dependent validation | Require the loader's existing schema preflight and the declared metadata read; never substitute PDF example fields for registered attributes | Every request | verify_shipping_schedule_access |
| Access evidence | RCL_SHIPPING_METHOD_SCHEDULES_SERVICE_PRIV and applicable documented LOV service privileges; Data Loader owns its mutation-access preflight | Block without verified operation access | Use the access resolver for the declared read capability; failures block. Successful metadata or record access is not mutation approval | Every request | verify_shipping_schedule_access |
| Carrier and configured method | UI-PDF pages 3-5 require carrier and method; documented selection candidates include CarrierId, ShippingMethod, ModeOfTransport and ServiceLevel; actual create-required attributes come from captured loader metadata | Request missing business selection | Resolve the carrier and its method, then confirm the accepted loader attributes | POST; supplied replacement selection on PATCH | resolve_shipping_schedule_method |
| Current identity | ShippingMethodScheduleId from SERVICE-PDF pages 2-3 identifies the item read; mutations also require a supported current-key mapping in captured loader metadata | Block exact selection | Resolve one current schedule through the item or collection GET; block a mutation without a supported key mapping | PATCH, DELETE and single-record GET | resolve_existing_shipping_schedule |
| Collection scope | Explicit all-schedules request or a defined filter in one selected environment | Request scope | Require the collection resolver's complete result | Collection GET | resolve_existing_shipping_schedule |
| UI-required business values | POST requires non-null LeadTime under the developer clarification, in addition to other captured-schema requirements. Supplied PATCH LeadTime follows the same value rule while omission is preserved; other fields retain their registered requiredness/nullability | Missing POST LeadTime blocks; omitted PATCH LeadTime is left unchanged; other missing values follow the captured operation contract | Apply the developer's explicit LeadTime rule even if a descriptor marks the attribute optional; do not infer additional requirements from UI examples | Create or supplied update values | verify_shipping_schedule_access |

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Reference field binding inputs | Explicit reviewed role-to-property-path mappings for each applicable carrier, method or UOM resolver; actual fields remain authoritative in the returned Fusion records | Block the affected resolver before using its values | Obtain only the missing applicable mapping; use the binding contract owned by ora_reference_lookups.md and verify it against the actual response | An applicable carrier, method or UOM lookup is needed |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Intent and row action | Match RestAction to POST, PATCH or DELETE; reject unsupported mixed actions; never create a GET import row | Every request |  |
| Registered schema | Use type, mandatory, writable and queryable evidence from the owning captured mutation schema and described read contract; enforce limits when documented and block missing, inconsistent or unsupported metadata rather than guessing from examples | Registered attributes | verify_shipping_schedule_access |
| Reviewed mappings | Accept only current registered target names after explicit mapping; reject unknown columns, duplicate target mappings and silent text conversion | Every load | verify_shipping_schedule_access |
| Pickup representations | The earlier response uses MondayPickup through SundayPickup with Y values; create/update examples use Boolean MondayPickupFlag through SundayPickupFlag. Use exact captured mutation headers and explicitly reviewed Y/N-to-Boolean mappings; preserve read-response names and values | Supplied pickup days | verify_shipping_schedule_access |
| Unit representations | Response examples use LeadTimeUomCode and DistanceUomCode; mutation examples use LeadTimeUOMCode and DistanceUOMCode. Match exact captured mutation headers and reviewed aliases; write meanings only if the registered operation allows them | Supplied UOM fields | verify_shipping_schedule_access |
| Lead time | Require a non-null positive integer greater than zero. Reject blank/null, zero, negatives, Boolean values, nonnumeric text and decimal or fractional notation, including 1.0, 1.5 and 1/2. Do not round, truncate or silently coerce source text; also honor registered numeric bounds | POST requires LeadTime; PATCH validates LeadTime only when supplied and rejects an explicit null |  |
| Distance shape | UI-PDF page 3 permits zero or a positive number for optional distance on create; reject a negative create value. Confirm the update range and exact loader numeric type and precision through the registered schema check | POST Distance supplied; PATCH uses the confirmed registered range |  |
| Clock notation | For each non-null clock value require exactly two ASCII hour digits, a colon and two ASCII minute digits: HH:MM, hours 00-23 and minutes 00-59. Reject seconds, fractions, AM/PM, timezone suffixes, one-digit components and out-of-range values; do not pad or convert input silently. Optional absence/null remains subject to the registered contract | PickupTime or DeliveryTime supplied |  |
| Date representation | The service story documents YYYY-MM-DD request start text and optional null EndDate; earlier timestamp-like text is a response example. Preserve registered ADF_REST strings and explicit null versus omission; validate the loader contract without using a response UTC suffix as input-format authority | StartDate or EndDate supplied or required | verify_shipping_schedule_access |
| Display and audit attributes | Treat ShippingMethod, CarrierName, code meanings, ObjectVersionNumber, EnabledFlag and audit attributes according to registered operation metadata. Presence in a response or acceptance example does not establish writable status | Candidate non-key attributes | verify_shipping_schedule_access |
| Explicit exclusions | PartyNumber and ConflictId require file-specific exclusion consent or a supported mapping; preserve the original source | These unregistered columns occur in a new load |  |
| Missing action column | Mapping edits cannot invent a constant RestAction; require corrected source and fresh validation | Mutation source lacks RestAction |  |
| PATCH input shape | Preserve omission and distinguish explicit null from absence. An explicit null LeadTime is always invalid under the developer rule; other supplied nulls remain subject to the registered contract | PATCH | verify_shipping_schedule_access |
| No example defaults | Do not fill action, dates, days, lead time, UOMs, distance or enabled status from a sample. UI-PDF page 4's current-date UI default does not authorize injecting a Data Loader StartDate | Every load |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SMS.INPUT | decision | 10 | validate_input | valid->SMS.LOOKUP_CONTRACT;missing->SMS.ERROR;invalid->SMS.ERROR | none | stop | Validate requested input, the developer's positive-integer LeadTime and HH:MM rules, explicit mappings and applicable reference-binding input presence; actual lookup facts must come from Fusion |
