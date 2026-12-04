# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_account_override_profile | Before view, Set, removal preview, or verification | Fixed ProfileOptionName=PJC_ALLOW_ACCOUNT_OVERRIDE; requested level SITE or USER | GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_ALLOW_ACCOUNT_OVERRIDE; GET child/profileOptionLevels; GET child/siteProfileOptionValues and child/userProfileOptionValues through core.fusion-api.apps-common.profile-options | Definition identity, ApplicationId, level EnabledFlag/UpdateableFlag, Site and requested User configured values | Exactly one definition and matching level; exact configured identity or explicit absence. View reports flags/absence; Set or deletion of an existing User override requires enabled/updatable level | Definition identity, level capability, Site value, requested User value/absence | Stop on missing/ambiguous definition or level, duplicate identity, or failed/incomplete read. View reports capability limitations; Set/existing-override deletion blocks disabled/non-updatable scope |
| resolve_target_profile_user | Before USER view, Set, or removal | Exact supplied target_user_name | GET /fscmRestApi/resources/11.13.18.05/profileUsers/{UserName} through core.fusion-api.apps-common.profile-options | UserName and UserGuid | One exact returned UserName matching supplied target; no prefix or display-name fallback | Exact UserName and target-environment UserGuid | Stop on no match, ambiguous result, mismatch, or failed read; do not guess/reuse a GUID |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| User override exists | Preserve its current Y/N as the User-level before state |
| User override is verified absent | View reports absence and Site fallback; Set can prepare an approved create; removal is a no-op without replacement value or mutation approval |
| User override differs from Site | Report expected precedence; do not treat it as Site verification failure |
| User identity cannot be resolved exactly | Stop before a preview or write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCAO.READ_PROFILE | step | 2 | reference_lookup | resolved->PJCAO.READ_USER;unresolved->PJCAO.ERROR | PJCAO.VALIDATE_CONTEXT | stop | Before Site/User state review or mutation |
| PJCAO.READ_USER | decision | 3 | reference_lookup | resolved->PJCAO.DEPENDENCY_READINESS;not_applicable->PJCAO.DEPENDENCY_READINESS;unresolved->PJCAO.ERROR | PJCAO.READ_PROFILE | stop | For USER operation; otherwise take not_applicable |
