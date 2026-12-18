# Collections Profile Lookups

Authority: unchanged Core Profile Options and the task SKILL.md workflow. These task rules constrain the consumer; they do not add product behavior or bypass Core approval.

All requests use the local actor guard around unchanged Core. Failure is not absence. User GUID resolution runs only when fresh state selects User creation; otherwise record the skip. Select update for one matching item, create for confirmed absence, and no-op when equal, preserving explicit create/update restrictions. No SQL execution or exploratory transport. Core supplies endpoint and response interpretation; normalized task state is not a native Fusion field contract.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_collections_profile_definition | Profile request | Exact eligible profile | Core profileOptions/{ProfileOptionName}, expanded profileOptionLevels | ProfileOptionName, ApplicationShortName, profileOptionLevels | Exact requested ProfileOptionName with ApplicationShortName IEX and selected task membership; retain actual level-row provenance; no name-prefix or static-code allowlist | Definition and enabled/updateable level evidence | Stop; never invent missing aliases |
| read_collections_profile_assignment | Configured request | Exact level and scope | Core level-specific child resource selected by its reference | Native identity and ProfileOptionValue plus pagination | Successful complete exact-scope read; zero or one item | Normalized complete state; for USER preserve native LevelValue as state.item_key and exact UserName; require state.item_endpoint from the Core-validated fresh item self link for the selected origin, profile and canonically encoded UserName | Zero means absence only after a successful complete read; many means ambiguity |
| resolve_collections_profile_user | User creation only | Exact UserName | Core profileUsers/{UserName} | UserName and Core user GUID | Exactly one resolved requested account | Create UserName from the exact selected scope and LevelValue from Core-resolved GUID | Stop; never substitute display name or username for GUID |
| read_collections_profile_effective | Requested effective check | Authenticated session, exact profile | Core profileValues resource | Core effective resource identity and value | Inspect only the requested eligible profile in memory | Session observation separately from configured state | Unavailable is not absence or another user effective value |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICP.LOOKUPS | step | 2 | reference_lookup | resolved->ICP.DEPENDENCIES;unresolved->ICP.ERROR | ICP.INPUT | stop | Core reads applicable definition, complete scoped state, conditional create identity and requested effective evidence |
