# Design Enforcement

Component Group Rules is a legacy entry point. This task records only a task-local redirect decision. After the declared read-only environment-release preflight passes, it does not execute the destination skill or encode a cross-task transition.

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by CGR.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at CGR.RELEASE_BLOCKED before task input validation, calculation-card or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Recognize legacy entry point | Treat every request selected as Component Group Rules as a redirect request. |
| 2 | Stop legacy execution | Except for the declared read-only environment-release preflight, do not use the legacy CSV export, CSV import, Data Loader, Fusion API, browser, or generated legacy workflow. |
| 3 | Build routing handoff | Preserve only the normalized implementation objective and return the exact requested-task, target-task, target-skill, and router identities. |
| 4 | End the current task | Transition to CGR.REDIRECTED and return the handoff to the invoking Implementation Router so it can start a fresh Payroll Components task run. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Always | Blocker |  | The current task attempts to process Component Group Rules locally, invoke Payroll Components directly, encode a cross-task transition, reuse legacy execution state, or claim one-to-one feature parity | End this task as REDIRECTED and return the exact Payroll Components handoff to router.implementation-router | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CGR.CHECK_RELEASE | decision | 2 | design_enforcement | supported->CGR.REDIRECT;unsupported->CGR.RELEASE_BLOCKED;blocked->CGR.RELEASE_BLOCKED | CGR.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later calculation design rules |
| CGR.REDIRECT | step | 3 | design_enforcement | redirected->CGR.REDIRECTED | CGR.CHECK_RELEASE | stop | Always |

## Minimum Release Enforcement Source

- Developer instruction: all Calculation Cards and Calculation Values tasks must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
