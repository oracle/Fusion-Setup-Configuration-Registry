# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_zero_quantity_nonbill_profile | Before view, update preview, create-repair preview, or readback | Fixed ProfileOptionName=PJC_ZERO_QTY_NONBILL and Site key=SITE | GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_ZERO_QTY_NONBILL; GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_ZERO_QTY_NONBILL/child/profileOptionLevels; GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_ZERO_QTY_NONBILL/child/siteProfileOptionValues/SITE through core.fusion-api.apps-common.profile-options | ProfileOptionName, ApplicationId, Site EnabledFlag, Site UpdateableFlag, LevelValue, ProfileOptionValue | Exactly one definition and SITE capability row; one configured SITE value or explicit 404 absence. View reports flags/absence; enable/disable requires both flags Y | Definition identity, Site capability, current Site value or missing-row state | Stop on missing/ambiguous definition or level, duplicate identity, or failed/incomplete reads. View reports verified absence or flags N; enable/disable blocks flags not Y; never infer current value |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Existing Site value is Y or N | Preserve it as current-state evidence and choose update only when it differs from requested value |
| Site row is verified absent | View reports absence without a write; only enable/disable may prepare a separately approved create-repair preview; never treat absence as N |
| Any profile or level differs from the fixed contract | Stop and report catalog or metadata mismatch |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZQ.READ_PROFILE_OPTION | step | 2 | reference_lookup | resolved->PJCZQ.DEPENDENCY_READINESS;unresolved->PJCZQ.ERROR | PJCZQ.VALIDATE_CONTEXT | stop | Before any current-state review or Site-value mutation |
