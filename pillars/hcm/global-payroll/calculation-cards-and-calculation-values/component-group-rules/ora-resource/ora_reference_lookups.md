# Component Group Rules Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_target_environment_release | Before every Component Group Rules task operation | Exact target environment and its configured restBaseUrl | GET /api/fusion-common/topologymanager/v1/environmentInfo through core.fusion-api.rest-api-client using fusion_rest_client.py --service fusion-common and core.auth.fusion-oauth-authentication with fusion_common_scope | releaseVersion | Require a successful response from the exact configured target with one current releaseVersion containing five dot-separated numeric components; do not infer eligibility from releaseName, lastShippedReleaseVersion, an environment name, or a repository catalog | Verified current target releaseVersion and target identity | Stop on missing, malformed, ambiguous, or failed retrieval; do not perform task-specific reads, metadata requests, sample generation, export, validation, preparation, preview, or import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGR.LOOKUP_RELEASE | step | 1 | reference_lookup | resolved->CGR.CHECK_RELEASE;blocked->CGR.RELEASE_BLOCKED | none | stop | Every task operation; execute only find_target_environment_release, not task-specific calculation, metadata, or reference lookups |

## Minimum Release Lookup Source

- Developer instruction: all Calculation Cards and Calculation Values tasks require 11.13.27.01.0 or later.
- Release-discovery contract: shared/baseline-assessment/topology-manager/environment-info/references/evironment_info.md. Use the declared core REST client directly for this preflight, without invoking the separately release-gated environment-info skill.

## Redirect Scope

The release preflight above is this legacy task's only live lookup. After
CGR.CHECK_RELEASE succeeds, CGR.REDIRECT returns the Payroll Components handoff
to the invoking router, as defined in ora_design_enforcement.md. The destination
workflow owns its current environment, metadata, business-reference lookups, and
approval requirements; the legacy task does not perform those lookups itself.
