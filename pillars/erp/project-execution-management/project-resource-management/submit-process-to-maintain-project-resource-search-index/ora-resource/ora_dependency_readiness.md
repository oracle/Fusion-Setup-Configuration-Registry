# Search Index ESS Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIDX.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->SIDX.DEFAULTS;invalid->SIDX.RETURN_ISSUES | SIDX.REFERENCES | stop | Evaluate supplied known-request facts and fixed process scope |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Upstream saved state | The owning workflow sequences resource/profile/pool changes before refresh; this task does not reimplement those setup tasks |
| 2 | Known automatic refresh | Reuse and verify a known covering dependent request before proposing another standalone run |
| 3 | Index process | Review actual job-set and returned child outcomes |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SIDX.REQUEST | Known index request | Conditional | Resume or actual covering parent-linked request supplied | Verify | Retained request receipt and selected ESS workflow | inspect_index_request | Prevent duplicate/unknown submissions and distinguish parent from child completion | Reuse the returned request identity; no invented replacement | Actual known request outcome and diagnostic references |
| SIDX.SCOPE | Fixed process scope | Yes | New submission preparation | Satisfied | Fixed job contract | | Caller supplies no resource/pool/BU/qualification business filter | Review refresh purpose and current process scope without asking for nonexistent parameters | Fixed parameterless request |
| SIDX.UPSTREAM | Resource-maintenance sequencing | Conditional | Parent workflow provides a preceding resource-maintenance run | Satisfied | Active workflow sequencing and actual saved-state/receipt context | | Labor-resource maintenance can launch indexing automatically | Do not require an additional standalone refresh by default | Existing known dependent request when provided |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required request shape or actual supplied dependency facts are established | Only selected read-only inspection or approved ESS handoff |
| Needs input | A genuinely required target, known-request selection or business choice is missing | Ask only for that business choice |
| Conflict | Known request identity/target or requested operation conflicts | Resolve the established conflict before acting on it |
