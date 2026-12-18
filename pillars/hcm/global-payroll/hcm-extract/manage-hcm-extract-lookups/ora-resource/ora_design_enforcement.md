# Manage HCM Extract Lookups Design Enforcement

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by HCM_EXT_LOOKUPS.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at HCM_EXT_LOOKUPS.RELEASE_BLOCKED before task input validation, extract or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HCM_EXT_LOOKUPS.CHECK_RELEASE | decision | 2 | design_enforcement | supported->HCM_EXT_LOOKUPS.RELEASE_ELIGIBLE;unsupported->HCM_EXT_LOOKUPS.RELEASE_BLOCKED;blocked->HCM_EXT_LOOKUPS.RELEASE_BLOCKED | HCM_EXT_LOOKUPS.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later extract design rules |

## Minimum Release Enforcement Source

- Developer instruction: all HCM Extract tasks must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
