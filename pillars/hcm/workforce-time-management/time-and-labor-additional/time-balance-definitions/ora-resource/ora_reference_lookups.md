# Time Balance Definitions Reference Lookups

## Source Basis

- User-directed availability from release 27B and approved message wording, 3 November 2026.
- shared.baseline-assessment.topology-manager.environment-info and its references/evironment_info.md define the release-details retrieval contract.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_environment_release_support | A Time Balance Definitions request starts, before any task processing | Exact target environment selected by the active workflow | Use shared.baseline-assessment.topology-manager.environment-info to retrieve environment_version_details through its declared read-only clients and preflight | releaseVersion, releaseName, lastShippedReleaseVersion, and lastShippedReleaseName when available | Compare the returned current release to the fixed minimum 27B using comparable release evidence. Before 27B emits unsupported; 27B or later emits supported. Missing, conflicting, or uncomparable current-release evidence emits release_unavailable. Do not use lastShippedReleaseVersion or lastShippedReleaseName as the current release, or assume a mapping for an unrecognized version format. | Release support result and current-release evidence bound to the exact target environment | For unsupported, stop and display the exact Unsupported release message from ora_error_handling.md Disclosure Rules. For release_unavailable, stop with the Release unavailable guidance. Authentication, authorization, transport, or API lookup failures emit lookup_failure, never unsupported. |

## Release Gate Examples

| Current Release | Outcome | Next Action |
|---|---|---|
| 26D | unsupported | Display the exact Unsupported release message and stop |
| 27A | unsupported | Display the exact Unsupported release message and stop |
| 27B | supported | Return the Execution route unavailable blocker; release eligibility alone does not authorize configuration |
| 27C | supported | Return the Execution route unavailable blocker until a supported execution route is authored and verified |
| Missing, conflicting, or uncomparable | release_unavailable | Stop; do not infer support or show the unsupported-release message |

## Value Set Resolution Delegation

Source: developer routing directive, 5 November 2026.

| Situation | What Happens |
|---|---|
| A selected task step requires Value Set definition or allowed-value resolution | Delegate resolution to hcm.workforce-time-management.time-and-labor-common.manage-value-sets at pillars/hcm/workforce-time-management/time-and-labor-common/manage-value-sets/SKILL.md. The consuming task must not invoke the underlying core Value Set provider directly |
| The delegated resolution is prepared | Supply the exact source-backed ValueSetCode, requested read-only resolution scope and active target environment. Follow the common task's identifier resolution, supported operations, prerequisites and error handling; retain returned identity and evidence without deriving resource IDs from codes |
| Resolution is absent, ambiguous, unsupported or unavailable | Stop the dependent step and report the unresolved Value Set and safe next action. Do not invent a code, call a core provider or REST endpoint as a fallback, or create or change a Value Set to satisfy the dependency |
| No Value Set resolution is required, or a task has a distinct documented time-attribute data-source or ValuesList lookup | Do not add a generic Value Set prerequisite. Preserve the task-specific lookup and value mapping; do not redirect a time-attribute LOV merely because its metadata includes ValueSetId or ValueSetCode. Existing release, capability, execution-route and approval gates remain binding; this delegation does not enable a missing route or authorize a write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TBLDEF.CHECK_RELEASE_SUPPORT | step | 1 | reference_lookup | unsupported->TBLDEF.RETURN_UNSUPPORTED_RELEASE;supported->TBLDEF.RETURN_ROUTE_REQUIRED;release_unavailable->TBLDEF.RETURN_RELEASE_UNAVAILABLE;blocked->TBLDEF.HANDLE_ERROR;lookup_failure->TBLDEF.HANDLE_ERROR | none | stop | A Time Balance Definitions request begins; use resolve_environment_release_support before validation, task lookups, sample generation, approval, export, import, or configuration |
