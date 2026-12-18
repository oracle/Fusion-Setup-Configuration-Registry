# Resolve profile identity, capability and duplicates

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| resolve_receivables_profile_definition | Every create | Exact code, selected environment and task | Delegate the definition and metadata reads in [Core Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#2-manage-configured-profile-option-values) | Profile code, available owning identity and effective dates, selected level capability and associated links | Require one exact parent and independent membership evidence from the current Receivables task or its exact-task export. Read an advertised level child if flags are absent from the parent. | Verified parent, application context and enabled/updatable pair | On service failure, qualify the exact current task definition and settings from operator evidence or fresh FSM export for duplicate diagnosis. If this evidence still leaves the identity or level unresolved, stop. |
| resolve_receivables_profile_scope | Every eligible Product or User create | Requested product short name or username and verified level | Delegate [Core Product scope](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#product-level-values) or [Core User identity](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#user-level-read-create-and-update) | Core product identity or exact username, and the create GUID for User preflight | Bind the read scope to the selected target, keeping the assignment user distinct from the acting account. Resolve the create GUID at Core preflight. | Read scope for duplicate checks and create identity for Core | Missing, ambiguous or ineligible target blocks creation. Use a separately verified identity for duplicate diagnosis if the configured service is unavailable. |
| read_receivables_configured_value | Duplicate read when the selected source is Core, mandatory Core preflight, and saved-state readback | Verified parent, exact level and canonical scope | Delegate the [level-specific configured child](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#level-specific-child-resources) | Item key, scope, configured value, paging and links | Confirm exact scope and complete authorized visibility. Use the Site key, Product application short name or User Name per the Core contract. | Present, confirmed absent or inconclusive with scope and provenance | A failed item read alone is insufficient. Obtain a complete collection result, or retain the failure and follow duplicate fallback when applicable. |

## Duplicate provider order

1. Select a documented, authorized BOSS collection GET or an eligible RODS
   extract when it exposes the exact configured child scope and complete
   coverage. Qualify the parent, level, scope key and target actor. Use the
   [Core BOSS REST route](../../../../../../core/fusion-api/rest-api-client/references/boss-rest-api.md)
   for BOSS GET. Reject runtime/session, list-of-values, aggregate and filtered
   sources for establishing absence. The reviewed 26D Receivables Setup BOSS
   object inventory did not expose a configured profile-value object. Select
   this branch only when applicable release metadata supplies a qualified source.
2. When no BOSS or RODS provider qualifies, use a public ADF configured-value
   read if it proves exact scope and coverage. Oracle's published Common
   Features `profileValues` resource returns the current session's effective
   values for secured categories, so this resource cannot establish configured
   row absence. Use the existing internally documented, authorized Core
   `profileOptions` child read when an eligible public read is unavailable.
   [Oracle Profile Values REST](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-profile-values.html)
3. If the selected API or extract fails, is incomplete, or no eligible read is
   available, request a new current data export for the exact task through
   [Task Level Export](../../../../../../shared/setup-export/task-level-export/SKILL.md).
   Results from the attached development export cannot establish current state.
   Track denied, failed, ambiguous and filtered results separately from zero.

Use the selected Core client's trusted HTTPS origin and approved context for
every page and child link. Supply the established actor to the read and write
workflow. Bind evidence to the selected profile, level and canonical scope.
Follow the shared client's redirect policy and retain coverage and timestamps.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| read_receivables_fsm_duplicate | Selected provider failed or no eligible read exists | Current exact-task export, matching target and scope, completed process receipt | Join FND_APP_PROFILE_VALUE to FND_APP_PROFILE_OPTION on both exported parent keys ProfileOptionName and ApplicationId, then match LevelName and its exact exported LevelValue. Compare SITE/SITE, or use an independently verified export representation for Product and User. An existing blank value also counts. | Existing assignment or qualified absence, digest and coverage | A positive exact match blocks. With no match, require proven visibility and exact scope representation before reporting absence. Otherwise report inconclusive. Core preflight remains required. |

Validate archive task metadata and use only entries belonging to the task.
Use the exact field names in the current target package. The reference shape
contains definitions, level settings and configured value rows in separate
CSV members. Definition and level rows can corroborate membership or settings,
while only a configured-value row can prove a duplicate. Do not replay the
reference package or use its sample records as customer defaults.

The Financials setup task seed passes search mode with the AR application
module. Establish membership from the scoped task or its current export.
Application ownership by itself cannot establish exact task membership.

The configured value table is `FND_PROFILE_OPTION_VALUES`. The published
key includes application, profile option, level name, level value, and
enterprise. The CSV package represents the parent using its profile code and
application ID and carries the scope in the value row. Use the target's service
metadata for input bounds. The table reference is from 26A because the
corresponding 26D table page was unavailable.
[Oracle FND_PROFILE_OPTION_VALUES](https://docs.oracle.com/en/cloud/saas/applications-common/26a/oedma/fndprofileoptionvalues-3272.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPROF.DEFINITION | decision | 30 | reference_lookup | resolved->ARPROF.BOSS;blocked->ARPROF.ERROR | ARPROF.DEFAULT | stop | Confirm Receivables membership, parent, level capabilities and canonical scope |
| ARPROF.BOSS | decision | 40 | evaluate_result | absent->ARPROF.CORE;duplicate->ARPROF.ERROR;unavailable->ARPROF.ADF;failed->ARPROF.EXPORT | ARPROF.DEFINITION | continue | Qualify and evaluate BOSS GET or RODS exact-scope evidence |
| ARPROF.ADF | decision | 50 | reference_lookup | absent->ARPROF.CORE;duplicate->ARPROF.ERROR;failed->ARPROF.EXPORT | ARPROF.BOSS | continue | Read a qualified public ADF configured child or the authorized Core configured service |
| ARPROF.EXPORT | decision | 60 | evaluate_result | absent->ARPROF.CORE;duplicate->ARPROF.ERROR;inconclusive->ARPROF.ERROR | ARPROF.DEFINITION | stop | Evaluate the exact current FSM task data for duplicate evidence and coverage |
