# Manage HCM Extract Lookups Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_target_environment_release | Before every Manage HCM Extract Lookups task operation | Exact target environment and its configured restBaseUrl | GET /api/fusion-common/topologymanager/v1/environmentInfo through core.fusion-api.rest-api-client using fusion_rest_client.py --service fusion-common and core.auth.fusion-oauth-authentication with fusion_common_scope | releaseVersion | Require a successful response from the exact configured target with one current releaseVersion containing five dot-separated numeric components; do not infer eligibility from releaseName, lastShippedReleaseVersion, an environment name, or a repository catalog | Verified current target releaseVersion and target identity | Stop on missing, malformed, ambiguous, or failed retrieval; do not perform task-specific reads, metadata requests, sample generation, export, validation, preparation, preview, or import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HCM_EXT_LOOKUPS.LOOKUP_RELEASE | step | 1 | reference_lookup | resolved->HCM_EXT_LOOKUPS.CHECK_RELEASE;blocked->HCM_EXT_LOOKUPS.RELEASE_BLOCKED | none | stop | Every task operation; execute only find_target_environment_release, not task-specific extract, metadata, or reference lookups |

## Minimum Release Lookup Source

- Developer instruction: all HCM Extract tasks require 11.13.27.01.0 or later.
- Release-discovery contract: shared/baseline-assessment/topology-manager/environment-info/references/evironment_info.md. Use the declared core REST client directly for this preflight, without invoking the separately release-gated environment-info skill.
