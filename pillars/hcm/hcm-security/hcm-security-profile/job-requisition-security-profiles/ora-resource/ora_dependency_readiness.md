# Dependency Readiness

## Validation Phase

The task-node graph is the read-only pre-import validation invoked by core.data-loader before its approval step. Evaluate dependencies only in their stated phase. DEP-005 remains mandatory immediately before upload/submission, not during package preparation or pre-approval validation. DEP-006 is mandatory after submission and cannot be satisfied by a local validation result. Neither deferred check is waived: the authenticated core workflow owns approval/submission, and the caller owns completion/readback verification before reporting success.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---:|---|---|
| 1 | Catalog support | Confirm task-level CSV Export/Import remains enabled in the effective catalog. |
| 2 | Target comparison | Obtain a fresh unscoped target export before determining create or update behavior and before post-import readback. |
| 3 | Requested-row selection | Select only the requested profile parent rows and their child rows for the import ZIP. |
| 4 | Import ZIP validation | Validate the immutable, full-export-conforming ZIP before import. |
| 5 | Import approval | Require explicit approval bound to the exact ZIP checksum, target, and create/update/merge summary before import. Fusion authorization remains enforced by the authenticated core.data-loader workflow; do not request separate privilege evidence. |
| 6 | Import completion | Require import status COMPLETED and post-import readback before success is reported. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DEP-001 | Catalog CSV support | Yes | Always | Verify | Effective task catalog |  | Prevents substitution of an unsupported route. | Stop if CSV Export/Import support is not enabled. |  |
| DEP-002 | Fresh unscoped target export | Yes | Before create/update determination or post-import readback | Lookup | Task-level FSM export | export_job_requisition_security_profiles | Supplies target state for exact Name determination and post-import readback. | Stop when target state is unknown. | Existing profile names and child rows |
| DEP-003 | Requested-row subset | Yes | Before any CSV import | Verify | User-supplied requested profile Names and the full export baseline |  | The import ZIP must include only requested parent rows and child rows that belong to those parents. Omitted profiles remain unchanged. | Stop and rebuild the ZIP if it contains an unrequested profile or child row. | Selected Names; selected parent rows; selected child rows |
| DEP-004 | Conforming import ZIP | Yes | Before any CSV import | Verify | Immutable ZIP supplied for import | verify_fsm_task_csv_metadata | Ensures the package retains the task's full-export metadata and required CSV structure. | Stop if the ZIP is missing a required member, has duplicate metadata, or does not conform to the full-export contract. | ZIP checksum; validated package identity |
| DEP-005 | Import approval | Yes | Immediately before upload/submission, after pre-import task validation and preview | Verify | Approved implementation record |  | Approval must be bound to the exact ZIP checksum, target, and create/update/merge summary. Fusion remains responsible for enforcing IRC_MANAGE_RECRUITING_ADMINISTRATION_PRIV; this skill does not independently prove its assignment. | Stop before import if the exact approval record is unavailable or does not match the package and target. Do not ask for a separate privilege-evidence artifact or user attestation, and do not block solely because that evidence is unavailable. Authentication or access-denied failures remain blocking; follow ora_error_handling.md. | Target environment; ZIP checksum; create/update/merge summary; approval record |
| DEP-006 | Import completion and readback | Yes | After CSV import submission | Verify | Import status and unscoped post-import export |  | A submitted import is not successful until status is COMPLETED and readback matches the supplied ZIP. | Stop without retry on a failed status or readback mismatch. | Completed status; matching parent fields; supplied child rows present |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | The documented dependency is evidenced. | No |
| Lookup | Target state or an approved value must be resolved. | Lookup only |
| Verify | Security alignment or approval readiness must be checked. | No |
| Blocked | A mandatory dependency is missing, ambiguous, or unsupported. | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| JRSP.CHECK_DEPENDENCIES | step | 20 | resolve_dependency | ready->JRSP.RESOLVE_RESPONSIBILITY_TYPE;blocked->JRSP.HANDLE_ERROR | JRSP.VALIDATE_INPUT | stop | Always |
