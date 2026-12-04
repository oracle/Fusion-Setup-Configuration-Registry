# Manage Collectors — reference evidence

## Authority boundary

Use the existing Task Hook resource-evaluation contract. These local checks validate supplied reference evidence and business intent; they do not execute a live HCM lookup or certify that FSM has resolved a reference. Acquire missing evidence through an already declared supported owner workflow or ask the implementer for authoritative target evidence. Do not invent an endpoint, identifier or successful match. Do not start an export or provision a prerequisite from this resource.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_collector_set | Every create/update | Exact requested SetCode, same-target setup evidence and fresh exact-task export | Exact set code in authoritative target evidence; Name plus SetCode identifies the collector. An export proves only its recorded collector rows, not all possible sets. | Verified supplied SetCode and its evidence reference; never fabricate SetId | Ask for the exact existing set and target evidence; no candidate while the business reference remains ambiguous. |
| resolve_collector_employee | Employee create or requested employee/type change | Explicit RS_EMPLOYEE, exact EmailAddress and authoritative evidence of the existing target employee/person | Evidence must identify the intended existing person and exact supplied email. A user-account display or one exported collector occurrence alone does not prove unique native email matching. | Supplied EmailAddress and evidence reference only; EmployeeId remains native-owned | Ask for missing/distinguishing employee evidence. Disclose the native validation boundary before import; never substitute a person or claim zero/one/many native matches without evidence. |
| resolve_collector_organization | Group create or requested organization/type change | Explicit RS_RESOURCE and existing OrganizationName, EffectiveStartDate, EffectiveEndDate and ClassificationCode evidence | Exact complete organization tuple and target evidence; do not treat its dates as a collector lifecycle window. | Supplied tuple and evidence reference only; ResourceId remains native-owned | Ask for the complete target-valid tuple and stop candidate creation while missing or ambiguous; do not create an organization. |
| verify_collector_type | Explicit create type or requested type change | Explicit Employee or Group business intent and reviewed ResourceType mapping | Employee maps RS_EMPLOYEE; Group maps RS_RESOURCE. Preserve an unchanged baseline type; ask about any other requested type. | Explicit ResourceType code; no default | Ask for supported collector type; native lookup membership remains application validation. |
| verify_collector_status | Explicit create enabled intent or requested status change | Explicit enabled Yes/No and reviewed seed mapping | Yes maps A; No maps I. Preserve unchanged baseline status and never infer enabled intent. | Explicit Status code only | Ask about unknown codes or ambiguous intent; native profile-usage validation remains authoritative. |

## Conditional evidence boundaries

- DFF authoring is outside the current qualified task scope. AttributeCategory and Attribute1 through Attribute15 have no portable deployed-context/segment/value-set contract. If any DFF value is requested, explain the missing capability and generate no candidate. Existing unrequested DFF values must be preserved. This is an input/design restriction, not an executable resolver containing placeholder request paths.
- SysEffectiveDate has no reviewed safe business-override contract. Do not infer programmatic effective-date behavior or use it as a cleanup mechanism.
- For any requested reference, record whether evidence establishes the exact business reference or whether native matching remains unverified. Missing material evidence requires clarification before candidate generation.

## Native application validation boundary

The reviewed CollectorServiceAMImpl.importData resolves SetCode through SetIdSetPVO criteria, employee EmailAddress through Address1/AddressVOCriteria, and the organization tuple through OrganizationVO.findOrganizationId. CollectorEO validates ResourceType membership. Sources: COL-CODE-AMIMPL-01, COL-CODE-EO-01, COL-CODE-EMAIL-01 and COL-CODE-ORG-01. These source references are not callable preflight endpoints and do not establish deployed-release equivalence.

A passed local resource result means the declared evidence/intent policy was evaluated, not that native matching succeeded. State any remaining native validation boundary in ordinary informational preview issues supported by the existing core contract. Do not return a fabricated lookup result or require a custom nativeResolution/request-context framework extension. All writes and approvals remain owned by the existing Run Book/Data Loader route. Import acceptance is determined only by terminal status, row errors/warnings and fresh exact-task export reconciliation. Unknown outcome never authorizes resubmission.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COL.REFERENCES | step | 20 | evaluate_result | success->COL.DEPENDENCIES;failure->COL.ISSUES | COL.INPUT | stop | Check only applicable supplied reference evidence; unresolved material input stops preparation. Native matching is not a successful preflight read. |
