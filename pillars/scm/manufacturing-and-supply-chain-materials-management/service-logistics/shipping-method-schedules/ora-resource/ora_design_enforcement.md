# Shipping Method Schedules Design Enforcement

Authority: UI-PDF pages 1-5, SERVICE-PDF pages 1-7, developer operation policies and repository execution discipline. Source IDs are defined in ora_input_validation.md. The PDF documents are reviewed design sources; they are not live tenant verification or authorization to execute their acceptance-test examples.

The developer's 2026-10-23 LeadTime and HH:MM clarification is enforced by ora_input_validation.md. Carrier/method/UOM bindings remain verified runtime requirements owned by ora_reference_lookups.md; removal of authoring placeholders does not authorize inferred mappings.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Input and authoritative dependency evidence | Consume the validation and lookup chain without changing current identity |
| 2 | Schedule semantics and operation policy | Check selected-method consistency, time-zone meaning, exact target, omission and approved repeated-combination policy |
| 3 | Selected execution handoff | Read-only GETs use the selected core REST route; mutation capture, preview, approval and submission remain with Data Loader |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| POST or method-changing PATCH | Blocking | resolve_shipping_schedule_method | Carrier and selected method disagree, or caller treats the display name as an independently chosen identity | Use the selected configured method for the carrier; code/meaning lookup mechanics stay in the owning resolver | No carrier or method substitution |
| PickupTime supplied | Blocking |  | Caller would apply the ship-to timezone to pickup, convert without instruction or persist a guessed timezone | UI-PDF pages 2-5 place pickup time in the source stocking location timezone; preserve that business meaning | No inferred timezone conversion |
| DeliveryTime supplied | Blocking |  | Caller would apply the source timezone to delivery or infer a time-of-day ordering across different zones | UI-PDF pages 2-5 place delivery time in the ship-to address timezone; do not require delivery clock text to be later than pickup clock text without a documented rule | No inferred cross-zone or cross-day adjustment |
| Reporting current enabled status | Blocking | resolve_existing_shipping_schedule | Caller would locally calculate an enabled flag from unestablished date boundaries/timezones or treat a sample flag as authoritative | Return the server-provided EnabledFlag when exposed in the verified current response. If absent, report the dates without claiming calculated status; do not derive a flag. Proposed mutations still require captured writable-field validation | No local enabled-state calculation or sample default |
| POST or PATCH | Policy |  | No blocker solely because carrier, mode and service repeat within input or existing schedules | Allow repeated combinations through task preflight as requested; these PDFs contain no explicit uniqueness constraint and this policy does not change Fusion enforcement | No automatic upsert, overwrite or deletion |
| PATCH or DELETE | Blocking | resolve_existing_shipping_schedule | Current target is absent or ambiguous, or an arbitrary match would be selected | Require exactly one current target; obtain an identifier when the current tuple is not unique | No arbitrary selection |
| PATCH with identifier | Blocking | resolve_existing_shipping_schedule | Replacement carrier, mode or service values are used to select the current record | Select the current identifier; evaluate replacements as proposed changes | No identity substitution |
| PATCH | Blocking |  | Omitted values would be filled from current evidence, a screenshot or a sample | Preserve the captured partial update; current dependency evidence is comparison-only | No expanded replacement |
| Requested concurrency condition | Blocking | resolve_existing_shipping_schedule | The loader cannot honor a supplied version or other required concurrency condition | SERVICE-PDF pages 2-3 expose ObjectVersionNumber; verify its current concurrency contract before use | Do not discard or invent a concurrency condition |
| DELETE | Blocking | resolve_existing_shipping_schedule | Explicit deletion intent or exact selection is absent | Require the exact deletion request and Data Loader approval; an expired end date alone is not consent | No inferred deletion |
| All operations and lookups | Blocking | verify_shipping_schedule_access | A read would bypass the selected core REST client or a mutation would bypass Data Loader | Use the explicitly authorized GET route and Data Loader-owned mutations; the earlier Data Loader-read-route restriction has been superseded | No unauthorized executor substitution |
| Mutation handoff | Blocking |  | Wrong-environment or inactive Run Book, missing sequence, unresolved mapping, failed rules or missing loader approval | Use the owning loader and project gates | Do not forge binding or approval |
| Rule-result reporting | Blocking |  | Passed mutation validation would be described as a committed change, or an incomplete GET would be described as a complete collection | GET may return the verified requested records only after its read contract completes. Mutations return rule evidence for the loader-owned execution and later result retrieval | No completed-write claim |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_shipping_schedule_method | POST or changed carrier, mode or service | Verified method relationship evidence only | ora_reference_lookups.md |
| resolve_existing_shipping_schedule | PATCH, DELETE, requested concurrency condition or reporting current enabled status | Verified current identity, supported concurrency evidence, and authoritative returned EnabledFlag if exposed; never calculate status from an undocumented boundary | ora_reference_lookups.md |
| verify_shipping_schedule_access | Every request | Exact described resource, supported read actions and selected core REST executor/access evidence; loader-owned mutation registration is independently required | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SMS.DESIGN | decision | 40 | design_enforcement | pass->SMS.GATE;blocked->SMS.ERROR | SMS.DEPENDENCIES | stop | Evaluate PDF-backed semantics and developer policies using current resolver evidence; report server-owned enabled status without inventing a local date formula; authorize no mutation |
