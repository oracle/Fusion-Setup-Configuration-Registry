# Maintain Labor Resources Dependencies

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLR.DEPENDENCIES | step | 50 | resolve_dependency | assessed->MLR.DESIGN;invalid->MLR.ISSUES | MLR.LOOKUPS | stop | Fixed submission contract and any actually requested status/result reads |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Process choices | Normalize all four choices and disclose native defaults and broad impact |
| 2 | Submission context | Use exact task/target/job and any already supplied business context; do not add a condition-population acquisition prerequisite |
| 3 | ESS handoff | Bind the exact request and the normal current runtime approval |
| 4 | Actual result | Track the accepted request/report and any observed index work; use identity reads only when requested |

This is task-local dependency reasoning. The native process owns condition
application, HCM eligibility and condition-assigned resource attributes.
A new submission requires no condition export, worker lookup or reference-reader
completion before the four scheduler options can be prepared and approved.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MLR.EXISTING_REQUEST | Accepted ESS request | Conditional | Status, resume or reconciliation of an actual prior attempt | Verify | Core ESS status and actual acceptance receipt | resolve_maintenance_request | A prior accepted request must not become another submission | Track the same request/job/target receipt | Actual request status and recovery context |
| MLR.RESULT | Resource identity | Conditional | User requests identity verification for a resource in current request/result context | Verify | Implemented enterprise-resource identity GET | resolve_resource_identity | A resource name alone can be ambiguous; returned identity fields have defined scope | Compare supplied selectors with actual returned identities | ResourceId, PersonId, name, email and primary project role only |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Assessed | Fixed task/options are correct and any required runtime approval is current | Supported core ESS workflow only after approval |
| Not required | New submission has no existing-request or requested resource-read work | Continue request preparation without making an external read |
| Runtime read issue | An actually requested supported read fails or has conflicting results | Report the actual error/ambiguity and do not infer absent resources or failed submission |
| Needs business choice | A genuinely required target/choice or actual scoped discriminator is missing | Request only that business choice with readable options |
