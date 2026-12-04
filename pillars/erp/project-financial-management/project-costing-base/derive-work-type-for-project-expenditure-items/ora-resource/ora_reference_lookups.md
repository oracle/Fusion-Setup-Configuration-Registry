# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_pjc_work_type_profile | Before a view, update preview, or Site-value verification | Fixed ProfileOptionName=PJC_DERIVE_WORK_TYPE and Site key=SITE | GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DERIVE_WORK_TYPE; GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DERIVE_WORK_TYPE/child/profileOptionLevels; GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DERIVE_WORK_TYPE/child/siteProfileOptionValues/SITE through core.fusion-api.apps-common.profile-options | ProfileOptionName, ApplicationId, Site EnabledFlag, Site UpdateableFlag, LevelValue, ProfileOptionValue | Exactly one parent definition and SITE capability row; exact configured SITE value or explicit 404 absence. View reports flags/absence; enable/disable requires an existing value and both flags Y | Exact definition identity, Site flags, current value or verified absence | Stop on missing/ambiguous definition or level, duplicate identity, or failed/incomplete reads. View reports verified absence or flags N; enable/disable blocks absent value or flags not Y; never create a row |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A configured Site read fails | Classify the failure and stop before preview or mutation; never use seeded default N as current state |
| Site value is Y or N | Preserve it as current-state evidence; map only an explicit enable or disable request to the proposed value |
| A profile or level differs from the fixed contract | Stop and report catalog or metadata mismatch |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCWT.READ_PROFILE_OPTION | step | 2 | reference_lookup | resolved->PJCWT.DEPENDENCY_READINESS;unresolved->PJCWT.ERROR | PJCWT.VALIDATE_CONTEXT | stop | Before any current-state review or proposed Site update |
