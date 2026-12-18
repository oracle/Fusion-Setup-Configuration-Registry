# Shipping Method Schedules Reference Lookups

Task: Shipping Method Schedules (ORA_RCL_SHIPPING_METHOD_SCHEDULE). Business Object: shippingMethodSchedules.

Authority: UI-PDF and SERVICE-PDF as indexed in ora_input_validation.md, plus the latest read-only REST authorization and retained Data Loader mutation and exact-target requirements. Fusion is authoritative for registration, current schedules and reference values. The PDFs establish lookup purposes and documented surface names; they do not supply current lookup results or a Data Loader adapter.

## Read Contract Status

The user explicitly authorized core.fusion-api.rest-api-client for GET and read-only lookups. Use its standard service, managed external token cache and selected environment's restBaseUrl. The existing fusion-rest node route is the selected read executor; no core extension is needed. Mutations remain in Data Loader. Do not use PDF test hosts, sample identifiers or direct mutation requests.

## Documented Endpoint Contracts

These selected requests are GET only. API version 11.13.18.05 is the version in the PDF acceptance tests, distinct from the documentation release label.

| Purpose | Request Path or URL | Selection and Source |
|---|---|---|
| Schedule metadata | /fscmRestApi/resources/11.13.18.05/shippingMethodSchedules/describe | Resource-specific describe without metadataMode; SERVICE-PDF page 1 object and METADATA-26D |
| Schedule collection | /fscmRestApi/resources/11.13.18.05/shippingMethodSchedules | All or supported filtered schedules; SERVICE-PDF pages 1, 3 and 5 |
| Current schedule item | /fscmRestApi/resources/11.13.18.05/shippingMethodSchedules/{ShippingMethodScheduleId} | Encode the exact current identifier as one path segment; SERVICE-PDF pages 2-3 and 5 |
| Service Logistics carriers | /fscmRestApi/resources/11.13.18.05/serviceLogisticsCarriersLOV | SERVICE-PDF page 5; exact response-field paths are supplied and verified through the runtime binding contract |
| Service Logistics methods | /fscmRestApi/resources/11.13.18.05/serviceLogisticsShippingMethodsLOV | SERVICE-PDF page 5; do not invent a carrier-filter parameter or finder |
| Lead-time UOMs | /fscmRestApi/resources/11.13.18.05/unitsOfMeasure | q=UOMClassCode=Time and orderBy=UOM; UI-PDF pages 3 and 5; verify current query support |
| Distance UOMs | /fscmRestApi/resources/11.13.18.05/unitsOfMeasure | q=UOMClassCode=Length and orderBy=UOM; UI-PDF pages 3 and 5; verify current query support |

The owning reference_lookup nodes below represent these read purposes. The UI-PDF also names /carriers and /carriers/{carriersUniqID}/child/shippingMethods; those are source references, not selected substitutes for the Service Logistics LOVs. The opaque carrier resource key must not be assumed equal to CarrierId.

## Reference Field Binding Contract

As requested on 2026-10-23, the carrier, method and UOM binding placeholders are removed. Exact response property names are required reviewed runtime inputs; the names below describe semantic roles and are not claimed Oracle attribute names.

| Resolver | Required Binding Roles | Verification | Values to Fill |
|---|---|---|---|
| resolve_shipping_schedule_carrier | carrier_identifier and carrier_label | Require explicit property paths for these roles, verified against actual items returned by serviceLogisticsCarriersLOV; no assumed CarrierId/CarrierName aliases | Use the bound identifier and label from the single matched carrier record |
| resolve_shipping_schedule_method | method_carrier_identifier, mode_code, mode_label, service_code, service_label and method_label | Require explicit property paths verified against serviceLogisticsShippingMethodsLOV items; compare the bound carrier identifier with the verified selected carrier | Use the bound codes/labels from the single carrier-specific method; do not split a display label to manufacture keys |
| resolve_shipping_schedule_units | unit_code, unit_label and unit_class | Require explicit property paths verified against unitsOfMeasure items; use the bound class to check Time versus Length | Use the bound unit code and class from the single matched unit; no conversion |

| Situation | What Happens |
|---|---|
| Binding input | Require an explicit reviewed mapping in the current request or retained reviewed task context for each applicable resolver. It names exact case-sensitive property paths and the resource/environment to which it applies; it supplies no lookup record values. |
| Response verification | Request the unprojected record fields and verify every bound path and expected scalar identity/label/code/class value in the actual response before matching or filling anything. A supplied mapping does not establish that a reference record exists. |
| Missing or conflicting binding | Return blocked and request only the missing or conflicting applicable mapping. Do not infer a binding from column order, a similar label, a schedule-side attribute or a first match. |
| Binding context changes | Revalidate mappings when environment, resource/version or response shape changes. Keep maps and raw reference responses transient in the owning workflow. |
| Inapplicable resolver | Do not require bindings or perform reads for an inapplicable resolver. |

## Source Lookup Evidence

| Source | Lookup Purpose | Documented Evidence | Remaining Contract Gap |
|---|---|---|---|
| SERVICE-PDF pages 1-3 and 5 | Current schedules | shippingMethodSchedules; ShippingMethodScheduleId and ObjectVersionNumber are shown; acceptance criteria include full collection and individual actions | Schedule collection/item paths and generic paging are resolved; runtime metadata comes from the declared describe read |
| UI-PDF pages 3-5; SERVICE-PDF page 5 | Carrier selection | UI references carriers; the service acceptance criterion names serviceLogisticsCarriersLOV | Carrier identity and label use explicit reviewed runtime mappings verified against the actual LOV response |
| UI-PDF pages 3-5; SERVICE-PDF pages 2 and 5 | Method selection | UI selects methods belonging to the chosen carrier; serviceLogisticsShippingMethodsLOV is named; SQL joins code meanings using WSH_MODE_OF_TRANSPORT and WSH_SERVICE_LEVELS | Retrieve all pages without an invented server filter; use verified runtime mappings for carrier association, mode/service codes, meanings and display label |
| UI-PDF pages 3 and 5 | Unit selection | unitsOfMeasure; UOMClassCode=Time for lead time and UOMClassCode=Length for distance; display ordering by UOM is shown | Documented class filters select Time/Length; exact code, label and class property paths use the verified runtime binding contract |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_shipping_schedule_access | Every requested operation | Selected environment; exact shippingMethodSchedules; requested operation and applicable LOV usage | /fscmRestApi/resources/11.13.18.05/shippingMethodSchedules/describe | Complete resource description: URI, attribute names/types/mandatory/updatable/queryable properties and supported actions | Require exact shippingMethodSchedules and GET capability in the selected environment; denied or malformed metadata blocks. Data Loader independently checks mutation registration and approval | Described read schema and supported read actions; sanitized access outcome | Block absent, denied, malformed or inconsistent metadata; do not substitute another object |
| resolve_existing_shipping_schedule | PATCH, DELETE or GET; not required for POST | Explicit ShippingMethodScheduleId or complete current carrier/mode/service criteria; single versus collection intent | /fscmRestApi/resources/11.13.18.05/shippingMethodSchedules; append /{ShippingMethodScheduleId} for an explicit current identifier | Unprojected item or collection items and paging fields; documented identity/comparison candidates are ShippingMethodScheduleId, ObjectVersionNumber, CarrierId, ModeOfTransport and ServiceLevel; require their current described schema | One exact current identifier or one complete exact current-tuple match for mutation/single GET; scan the scoped collection before asserting tuple uniqueness; explicit collection GET requires all pages | Current identity, comparison-only values, concurrency evidence and requested collection; retain transiently | Block zero or ambiguous single matches and incomplete collection; no first-match selection or upsert |
| resolve_shipping_schedule_carrier | POST or changing carrier on PATCH | Requested carrier identifier or reviewed exact label; explicit reviewed carrier role bindings for the selected resource/environment | /fscmRestApi/resources/11.13.18.05/serviceLogisticsCarriersLOV | Unprojected LOV item attributes; use the verified carrier_identifier and carrier_label property-path bindings defined in the Reference Field Binding Contract | Require exactly one reviewed carrier match; a supplied identifier must resolve, and supplied name/identifier must agree; no undocumented active-status predicate | Verified carrier identity and label only after explicit registered mapping | Block missing/unreviewed bindings, absent bound fields, conflicting identity or zero/multiple carrier matches; request the affected mapping/selection and create no carrier |
| resolve_shipping_schedule_method | POST or changing carrier, mode or service on PATCH | Verified selected carrier and requested method; explicit reviewed method role bindings; current record supplies omitted PATCH tuple parts for comparison only | /fscmRestApi/resources/11.13.18.05/serviceLogisticsShippingMethodsLOV; retrieve the paginated collection without an undocumented finder/filter, then match the selected carrier using confirmed response bindings | Unprojected LOV item attributes; use verified method_carrier_identifier, mode_code, mode_label, service_code, service_label and method_label bindings | One method belonging to the verified carrier; exact supplied codes and meanings must agree; do not assume the display label is an unambiguous delimiter-encoded key | Verified method codes and meanings only through reviewed registered mappings; do not expand the PATCH payload | Block missing/unreviewed bindings, absent bound fields, wrong-carrier, conflicting or ambiguous method matches; no substitution or creation |
| resolve_shipping_schedule_units | Supplied lead-time or distance UOM; also an existing UOM needed to evaluate a changed dependent value | Requested unit code or reviewed label and intended Time/Length role; explicit reviewed UOM role bindings; relevant existing PATCH UOM when needed | /fscmRestApi/resources/11.13.18.05/unitsOfMeasure; q=UOMClassCode=Time for lead time or UOMClassCode=Length for distance; orderBy=UOM | Unprojected UOM item attributes; use verified unit_code, unit_label and unit_class property-path bindings; apply no undocumented disable-date boundary | One exact code or reviewed label in Time for lead time or Length for distance; do not infer the class from the spelling of the code | Verified unit code/class evidence through explicit registered mapping; no conversion | Block missing/unreviewed bindings, absent bound fields, wrong-class or zero/multiple unit matches; request the affected mapping/selection |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Authorized read executor | Use core.fusion-api.rest-api-client and the existing fusion-rest route for GET only. The user's clarification resolves the route conflict; mutation execution remains in Data Loader |
| Lookup scope | Each reference_lookup node uses only its single named resolver in Applies When; a contract check supplies no live result |
| POST | Skip current-schedule selection; run applicable carrier/method/UOM read checks after contracts pass; do not add a uniqueness scan |
| PATCH by identifier | Select the current schedule by identifier; submitted carrier, mode and service values describe replacements |
| Partial PATCH | Use authoritative current tuple or UOM values only to evaluate omitted dependencies; preserve omission in the captured update |
| Inapplicable lookup | Return not_required without a call; this completes the node's prerequisite but does not assert that the dependency exists |
| Privilege evidence | SERVICE-PDF pages 6-7 name RCL_SHIPPING_METHOD_SCHEDULES_SERVICE_PRIV, RCL_CARRIERS_LOV_SERVICE_PRIV and RCL_SHIPPING_METHODS_LOV_SERVICE_PRIV and associate the Field Service Administrator job role; no role assignment, loader privilege or current access is assumed |
| GET | Use the selected core REST client and documented item or collection endpoint; return all requested pages; never submit a GET load row or return PDF examples as current results |
| Untrusted filters | Use only described queryable attributes and metadata-appropriate literal types. Double embedded apostrophes in ADF string literals, pass query values separately to the client and let it URL-encode once; never append untrusted query syntax |
| Evidence storage | Keep lookup rows and records transient; persist only sanitized outcomes through the owning workflow |

| Situation | What Happens |
|---|---|
| Collection pagination | Begin offset=0 with a supported limit and stable metadata-supported ordering. Retain filters; read items and hasMore. Continue through same-origin next links or returned offset plus count; stop on non-advancing/repeated pages, malformed envelopes or zero count with hasMore=true. Return a full collection only after hasMore=false; totalResults alone does not establish completeness. |
| Endpoint authority | Use standard OAuth service and token-cache=auto. The core client must validate the selected origin before token use and reject cross-origin continuation links or unexpected resources. |
| Confirmed rules and runtime prerequisites | The 2026-10-23 developer clarification resolves LeadTime and HH:MM validation. Carrier/method/UOM mappings are explicit required runtime inputs, verified against actual response fields before values are used. Missing mappings or failed verification block the current request. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SMS.LOOKUP_CONTRACT | decision | 20 | evaluate_result | complete->SMS.LOOKUP_ACCESS;blocked->SMS.ERROR | SMS.INPUT | stop | Check the selected core REST route, environment/authentication preflight, captured mutation schema and presence of reviewed bindings for applicable reference lookups; make no request and block missing evidence |
| SMS.LOOKUP_ACCESS | decision | 21 | reference_lookup | matched->SMS.LOOKUP_CURRENT;blocked->SMS.ERROR | SMS.LOOKUP_CONTRACT | stop | Every operation: verify_shipping_schedule_access only through the selected core REST metadata GET |
| SMS.LOOKUP_CURRENT | decision | 22 | reference_lookup | matched->SMS.LOOKUP_CARRIER;not_required->SMS.LOOKUP_CARRIER;blocked->SMS.ERROR | SMS.LOOKUP_ACCESS | stop | PATCH, DELETE and GET: resolve_existing_shipping_schedule only; POST returns not_required |
| SMS.LOOKUP_CARRIER | decision | 23 | reference_lookup | matched->SMS.LOOKUP_METHOD;not_required->SMS.LOOKUP_METHOD;blocked->SMS.ERROR | SMS.LOOKUP_CURRENT | stop | POST or changed carrier on PATCH: resolve_shipping_schedule_carrier only; otherwise return not_required |
| SMS.LOOKUP_METHOD | decision | 24 | reference_lookup | matched->SMS.LOOKUP_UNITS;not_required->SMS.LOOKUP_UNITS;blocked->SMS.ERROR | SMS.LOOKUP_CARRIER | stop | POST or changed carrier, mode or service on PATCH: resolve_shipping_schedule_method only; otherwise return not_required |
| SMS.LOOKUP_UNITS | decision | 25 | reference_lookup | matched->SMS.DEPENDENCIES;not_required->SMS.DEPENDENCIES;blocked->SMS.ERROR | SMS.LOOKUP_METHOD | stop | Supplied UOM or existing UOM needed for a changed dependent value: resolve_shipping_schedule_units only; otherwise return not_required |
