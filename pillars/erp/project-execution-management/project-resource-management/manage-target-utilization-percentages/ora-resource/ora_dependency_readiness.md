# Target Utilization Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TUP.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->TUP.DEFAULTS;issues->TUP.RETURN_ISSUES | TUP.LOOKUPS | stop | Applicable concrete job reference and native source requirements |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Supported scope | Separate job-override member from enterprise percentage intent |
| 2 | Reference context | Use supplied native job reference values or resolve the intended job and its dates through jobsLov |
| 3 | Native source | Preserve exact task/member metadata, requested values and any supplied existing-state carrier |
| 4 | Owning execution | Route job FSM import through core.data-loader; coordinate enterprise changes through the implementation-options owner |

This is task-local evaluation, not a substitute for project-wide orchestration.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TUP.JOB | Current HCM job identity | Conditional | Any job override row | Lookup | HCM jobs LOV under target-current context | resolve_target_job | Same-name rows can represent different identities; dates describe HCM job slice | Supply intended job business name/code if genuinely absent; technical lookup gaps remain implementation-owned | JobName, EffectiveStartDate and EffectiveEndDate; retain identity privately in lookup evidence |
| TUP.ENTERPRISE_OWNER | Enterprise percentage transport | Conditional | Explicit enterprise target change | Satisfied | Project Resource Management Implementation Options owner and native package | | The job member has no enterprise percentage column; the options package owns its carrier | Coordinate only the explicitly requested EnterprisePercentage change through core.runbook and the options task; preserve other options | Enterprise change intent and reviewed options-package handoff |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required business identity/value evidence verified in scope | Declared read-only lookup only |
| Needs input | A genuinely missing business choice remains | Ask once with business-readable choices, never request an internal ID or API implementation |
| Established issue | Verified ambiguity, ineligibility or malformed source | Report the exact rule/evidence and owner next action; do not substitute another identity |
