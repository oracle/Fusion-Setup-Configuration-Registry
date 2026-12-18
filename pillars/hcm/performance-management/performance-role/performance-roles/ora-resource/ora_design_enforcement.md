# Performance Roles Design Enforcement

Sources: Performance Roles REST contract and Performance Roles Frontend Validations.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate writable fields | Validate names, dates, role type, status, conditional manager type, and matrix flag. |
| 2 | Resolve existing target | Resolve RoleId and current state for update or delete. |
| 3 | Enforce type-specific rules | Apply manager and participant field restrictions. |
| 4 | Enforce in-use restrictions | Reject protected-field changes for an in-use role. |
| 5 | Gate execution | Require exact validated identity, authorization, and current approval before mutation. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Participation or section-role design is supplied | Recommendation | | Optional advice does not block valid Keep or Skip choices; standalone role creation does not require a consuming template | Evaluate PMDOC05 below under the linked Product Recommendation contract; keep downstream associations with their owning task | Apply changes the displayed proposal only |
| Every create | Blocker | | RoleName, DateFrom, or DateTo is missing; the name exceeds 240 characters; or the date range is invalid. | Supply valid required values. | Yes |
| Every create | Blocker | | RoleType is neither MANAGER nor PARTICIPANT, or is WORKER. | Use MANAGER or PARTICIPANT. | Yes |
| Every create or update | Blocker | | Status is not a valid ACTIVE_INACTIVE lookup code. | Use a valid status code. | Yes |
| RoleType is MANAGER | Blocker | | ManagerType is absent or invalid, or MatrixManagerRoleFlag is supplied. | Supply a valid ManagerType and omit MatrixManagerRoleFlag. | Yes |
| RoleType is PARTICIPANT | Blocker | | ManagerType is supplied. | Omit ManagerType. | Yes |
| Update | Blocker | find_performance_role_by_id | RoleType change is requested. | Keep RoleType unchanged because it is insert-only. | No |
| In-use manager role update | Blocker | find_performance_role_by_id | DateFrom, DateTo, or ManagerType changes. | Do not change the protected field. | No |
| In-use participant role update | Blocker | find_performance_role_by_id | MatrixManagerRoleFlag changes. | Do not change MatrixManagerRoleFlag. | No |
| Any mutation | Blocker | | Authorization is missing or the REST entity returns HRC:::HRC_ATOM_NOAUTH. | Use an authorized caller. | Yes |
| Any mutation | Blocker | | Request includes RoleId, BusinessGroupId, ObjectVersionNumber, StatusMeaning, RoleTypeMeaning, or InUseFlag as a writable business field. | Remove read-only or hidden fields from the request. | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_performance_role_by_id | Updating or deleting a role, or checking in-use restrictions. | RoleId, RoleType, DateFrom, DateTo, ManagerType, MatrixManagerRoleFlag, InUseFlag. | ora_reference_lookups.md |

## Best-practice Recommendations

Use the shared [Product Recommendation contract](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#product-recommendation-contract)
for presentation, Apply/Keep/Skip, persistence and resume. Version 1.0-draft;
source review 2026-10-23; proposed practices await product-owner review. These
definitions do not grant application security or execute consumer associations.

| Recommendation ID | Applies When | Recommendation | User Decision | Resume Behavior |
|---|---|---|---|---|
| PMDOC05 | Configuring participation or section roles | Define contribution and access separately using PMDOC05 below | Apply; Keep as configured with reason; Skip | Recheck changed template roles, section access and identity visibility; preserve valid prior decisions |

### PMDOC05 — Contribution and access

Use when configuring participation or section roles. Product constraints:
Performance Roles do not replace application security; section access requires
the role in template participation and in the sections it needs. Include Worker
section access when workers must view results even without self-rating; reuse
the seeded worker role rather than creating a WORKER role through this task.
Optional with warning still permits completion without a rating/comment.
Configurable choices: record view, rate, comment and participant-identity
visibility independently for each role. Proposed implementation practice:
review that access matrix against the intended contribution and disclosure
policy, including view-only workers. Do not turn optional contribution into a
required field or automatically grant matrix-manager access. When feedback is
included, use [PMDOC09](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#pmdoc09--complete-feedback-configuration)
for its distinct feedback/identity checks.
Oracle source: [Defining processing roles](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-defining-processing-roles-for-performance.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PERFORMANCE_ROLES.ENFORCE | decision | 50 | design_enforcement | passed->PERFORMANCE_ROLES.EXECUTION_GATE;blocked->PERFORMANCE_ROLES.STOP_DESIGN | PERFORMANCE_ROLES.DEPENDENCIES | stop | The validated role request requires design and authorization enforcement. |
