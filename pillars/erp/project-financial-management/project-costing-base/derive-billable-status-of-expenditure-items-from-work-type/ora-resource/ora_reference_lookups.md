# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_work_type_billability_profiles | Before view, change preview, or verification | Fixed profile names PJC_DERIVE_BILL_WORK_TYPE and PJC_DERIVE_WORK_TYPE; Site key=SITE | GET each profile definition, child/profileOptionLevels, and child/siteProfileOptionValues/SITE through core.fusion-api.apps-common.profile-options | ProfileOptionName, ApplicationId, Site EnabledFlag, Site UpdateableFlag, LevelValue, ProfileOptionValue | One exact billability definition and SITE capability row; exact configured values or explicit 404 absence. View reports values/absence and flags. Enable/disable requires existing writable billability Site value; enable also requires prerequisite Y | Billability Site capability/current value and prerequisite current value | Stop on ambiguous identity or failed/incomplete required reads. View reports verified absence or capability limitations; enable/disable blocks absent billability value or non-writable Site, and enable blocks unknown/non-Y prerequisite; never infer N or create a row |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Billability value is Y or N | Preserve as current-state evidence and use only an explicit mapped desired value |
| Prerequisite is Y | Enable request can proceed to preview |
| Prerequisite is not Y or cannot be read | Enable request is blocked; disable remains separately eligible |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCBILL.READ_PROFILES | step | 2 | reference_lookup | resolved->PJCBILL.DEPENDENCY_READINESS;unresolved->PJCBILL.ERROR | PJCBILL.VALIDATE_CONTEXT | stop | Before any current-state review or Site-value mutation |
