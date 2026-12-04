# Reference Lookups

All requests are GETs delegated to core.fusion-api.apps-common.profile-options
and its shared REST client. Use only the registered target. Each Task Node runs
the resolver named in its Applies When cell; other resolver rows are contracts,
not permission to run additional operations.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_task_manager_profile | Every request | Registered Fusion target and fixed PJF_TM_PROJ_MEMBER | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TM_PROJ_MEMBER | ProfileOptionName, ApplicationShortName, UserProfileOptionName, StartDateActive, EndDateActive, SqlValidation, child links | Exact ProfileOptionName=PJF_TM_PROJ_MEMBER and ApplicationShortName=PJF; active definition; configured-origin links only | Profile identity, definition baseline and available child resources | Block on absent, wrong or inactive definition; failed request is not absence |
| resolve_task_manager_profile_levels | After exact definition read | Fixed PJF_TM_PROJ_MEMBER | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TM_PROJ_MEMBER/child/profileOptionLevels | LevelName, EnabledFlag, UpdateableFlag, count, hasMore, limit, offset | Complete pagination; exactly one SITE capability; target must not contradict the task's Site-only scope | Site enabled/updatable flags and complete level baseline | Block missing/duplicate/inconsistent capability; never enable another level |
| resolve_task_manager_site_collection | After level read | Fixed PJF_TM_PROJ_MEMBER | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TM_PROJ_MEMBER/child/siteProfileOptionValues | LevelValue, ProfileOptionValue, count, hasMore, limit, offset | Complete pagination; exactly one row, LevelValue=SITE and value Y or N | Configured Site baseline and cardinality | Block zero, multiple, non-SITE or invalid-value rows; no automatic creation or default reset |
| resolve_task_manager_site_value | After Site collection; again before dispatch and for independent readback | Fixed PJF_TM_PROJ_MEMBER and SITE | /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TM_PROJ_MEMBER/child/siteProfileOptionValues/SITE | LevelValue, ProfileOptionValue and server audit fields for comparison in protected scratch | Exact SITE item agrees with collection; Y or N; no conflicting identity | Exact current or read-back Site value | Block a missing item, mismatch, ambiguity or failed read; reconcile uncertain earlier write before proceeding |
| resolve_task_manager_profile_capabilities | Set request only | Registered target and fixed Site child resource | /fscmRestApi/resources/11.13.18.05/profileOptions/describe | Resources.profileOptions item actions, children.siteProfileOptionValues item actions and ProfileOptionValue attributes | Parent definition is read-only; Site item advertises PATCH; ProfileOptionValue is writable | Current advertised PATCH and field capability | Block absent/inconsistent operation metadata; a GET alone does not establish write support |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Collection hasMore=true | Advance offset using the returned page size/count until complete; reject non-progressing or inconsistent pagination |
| Definition active dates | Check returned dates against the execution date; do not accept an inactive profile or alter its dates |
| Item or collection read fails | Report auth/authz, transport or API failure distinctly; never interpret a failed read as a missing row |
| Target returns level flags in child resource | Use profileOptionLevels rows; do not require nonexistent parent-level flag attributes |
| Pre-submit refresh | Rerun definition, levels and exact Site resolver and recheck cardinality before dispatch; material drift invalidates approval |
| Independent update verification | Rerun Site item, collection, definition and levels after the single provider PATCH; compare business fields and allow normal server audit changes |
| View request reaches capability node | Record not_required and proceed without describe; no update capability is needed to view readable state |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTM.READ_PROFILE | step | 2 | reference_lookup | resolved->PJFTM.READ_LEVELS;failure->PJFTM.HANDLE_ERROR | PJFTM.VALIDATE_INPUT | stop | Execute resolve_task_manager_profile |
| PJFTM.READ_LEVELS | step | 3 | reference_lookup | resolved->PJFTM.READ_SITE_COLLECTION;failure->PJFTM.HANDLE_ERROR | PJFTM.READ_PROFILE | stop | Execute resolve_task_manager_profile_levels |
| PJFTM.READ_SITE_COLLECTION | step | 4 | reference_lookup | resolved->PJFTM.READ_SITE_ITEM;failure->PJFTM.HANDLE_ERROR | PJFTM.READ_LEVELS | stop | Execute resolve_task_manager_site_collection |
| PJFTM.READ_SITE_ITEM | step | 5 | reference_lookup | resolved->PJFTM.READ_CAPABILITIES;failure->PJFTM.HANDLE_ERROR | PJFTM.READ_SITE_COLLECTION | stop | Execute resolve_task_manager_site_value |
| PJFTM.READ_CAPABILITIES | step | 6 | reference_lookup | resolved->PJFTM.CHECK_DEPENDENCIES;not_required->PJFTM.CHECK_DEPENDENCIES;failure->PJFTM.HANDLE_ERROR | PJFTM.READ_SITE_ITEM | stop | Execute resolve_task_manager_profile_capabilities for set; view records not_required without a request |
