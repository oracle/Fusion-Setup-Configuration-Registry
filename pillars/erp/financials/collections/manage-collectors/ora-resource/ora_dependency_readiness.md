# Manage Collectors — dependency readiness

Source basis: reviewed CollectorEO, CollectorServiceAMImpl, CollectorService CollectorVO, actual UI CollectorVO and row implementation, shared setup seeds and user-supplied MigratorHelper. Source IDs below identify the bounded reviewed evidence; FSCORE_MAIN_GENERIC helper equivalence to a deployed release is unverified.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| COL.SET | Reference data set | Yes | All targets | Verify | Authoritative target Fusion configuration | resolve_collector_set | SetId is part of native alternate key | Supply exact existing SetCode; never invent numeric ID | SetId |
| COL.EMP | Existing employee | Conditional | ResourceType = RS_EMPLOYEE | Verify | Authoritative target Fusion person/email configuration | resolve_collector_employee | Native hook resolves email to existing person | If no supported HCM producer skill is available, use the manual handoff below; supply authoritative employee evidence and exact email with one native match | EmployeeId |
| COL.ORG | Existing organization | Conditional | ResourceType = RS_RESOURCE | Verify | Authoritative target Fusion organization configuration | resolve_collector_organization | Native hook resolves organization tuple | Supply complete tuple with one native match | ResourceId |
| COL.DFF | Deployed collector DFF | Conditional | DFF input requested | Outside current authoring scope | Authoritative deployed tenant context and segments |  | Storage columns do not define segment business meaning | Explain the deferred capability and stop candidate generation; preserve unrequested DFF values | No requested DFF write |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Blocked | Missing exact target reference or ambiguous match | Only the selected routed read-only lookup if declared; no prerequisite creation |
| Verify | Supplied business key still needs target authority | Use declared resolver contract; no exploratory endpoint substitution |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COL.DEPENDENCIES | step | 30 | resolve_dependency | success->COL.DEFAULTS;failure->COL.ISSUES | COL.REFERENCES | stop | All requests |

## Manual employee prerequisite preparation

When a supported HCM producer skill is unavailable, record preparation mode as Manual in the selected project or workflow evidence. The implementer or HCM administrator owns preparation or verification of the existing employee/person through the approved owning process. Record the target environment, verification date, intended employee identity and exact email, and a reference to the authoritative evidence. Keep employee and environment details in project evidence, outside reusable skill source; do not request credentials. An identity account by itself is not employee evidence.

Manual is a handoff mode, not a completed or waived readiness result. COL.EMP remains Verify until its existing resolver contract is satisfied. Missing or ambiguous evidence stays Blocked and prevents candidate generation; return the issue to the implementer or HCM administrator. Do not invent a lookup endpoint, infer uniqueness from a display name or shared email, or fill service-owned identifiers. Lookup mechanics remain owned by ora_reference_lookups.md, and native email matching remains application validation.

Resume the existing workflow only after the authoritative employee evidence satisfies the declared checks. Retain all candidate approvals, terminal-result checks and fresh-export reconciliation. Track producer-skill availability and ownership separately as a follow-up; a missing producer skill alone does not prevent delivery of this consumer skill or establish that its runtime prerequisites are ready.
