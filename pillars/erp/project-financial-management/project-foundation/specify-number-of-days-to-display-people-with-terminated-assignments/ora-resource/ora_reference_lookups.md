# Reference Lookups

## Provider Delegation

All reads below are Codex-directed invocations of
core.fusion-api.apps-common.profile-options and its documented shared REST
workflow. This task does not own a REST client or credentials. Read only the
fixed profile and selected target. Do not import internal framework functions,
obtain tokens directly, or modify framework files. A path below is a declared
read contract, not an instruction to create a separate client.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_terminated_assignment_profile_schema | First read; repeat on a changed schema or before an update | Selected configured environment; fixed profile resource | Core provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/describe | Advertised profile definition, profileOptionLevels child and LevelName/EnabledFlag/UpdateableFlag fields; siteProfileOptionValues child and LevelValue/ProfileOptionValue fields; item methods and field mutability | Confirm children and fields from the returned schema before invoking them. Retain the actual advertised method/field capability; describing an update is not proof of user authorization | Schema-confirmed child/field mapping and observed Site update support | Stop on unreadable, missing, ambiguous or incompatible child/field metadata; report the exact provider capability gap, not a missing user privilege |
| resolve_terminated_assignment_days_profile | After schema confirmation; refresh before a write and during verification | Fixed ProfileOptionName=PJF_TERMINATED_EMPLOYEE_DAYS | Core provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TERMINATED_EMPLOYEE_DAYS | ProfileOptionName, ApplicationShortName, StartDateActive, EndDateActive, advertised child links and any exposed parent capability aliases | Exact case-sensitive profile identity and ApplicationShortName=PJF; validate links against configured HTTPS origin and exact fixed resource; retain activation facts | Exact definition identity, activation state and baseline | Stop on missing, wrong, ambiguous or unreadable definition; never select another profile |
| resolve_terminated_assignment_profile_levels | After exact definition; refresh before a write and during verification | Fixed profile; schema-confirmed profileOptionLevels child | Core provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TERMINATED_EMPLOYEE_DAYS/child/profileOptionLevels | LevelName, EnabledFlag, UpdateableFlag, count, hasMore, limit, offset | Complete all pages; require one exact SITE row, unique level identities and valid Y/N flags. Retain complete level evidence. When parent capability aliases are exposed, require agreement; absent aliases do not fail the child mapping | Site enabled/updatable flags, other returned level capabilities and mapping source=profileOptionLevels | Stop on duplicate/missing SITE, invalid flags, conflicting aliases, incomplete pagination or failed reads; do not assume Y or infer authorization |
| resolve_terminated_assignment_site_rows | After level read; refresh before a write and during verification | Fixed profile; Site value collection | Core provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TERMINATED_EMPLOYEE_DAYS/child/siteProfileOptionValues | LevelValue, ProfileOptionValue, item links, count, hasMore, limit, offset | Complete all pages; require exactly one row with LevelValue=SITE. Preserve the raw current value, including a blank or null observation; validate any item link against the exact fixed Site item and configured origin | Existing Site row identity, collection cardinality and current stored value | Stop on zero/multiple rows, wrong key, failed or partial reads; do not create or clear |
| resolve_terminated_assignment_site_value | After collection; refresh immediately before a write and independently after provider acceptance | Fixed profile and existing Site key SITE | Core provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TERMINATED_EMPLOYEE_DAYS/child/siteProfileOptionValues/SITE | LevelValue, ProfileOptionValue and returned resource identity | Exact SITE item must agree with the completed collection. After update, independent fresh reads must show the approved canonical days and preserved definition/level business metadata | Item baseline or independently verified persisted value | Stop on missing/wrong/ambiguous item, collection mismatch, changed baseline or failed readback; never report update success from acceptance alone |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Child route discovery | Use only the selected provider workflow and the schema-confirmed fixed child paths above. If the provider cannot perform the declared mapping, report that provider dependency; do not substitute another client or another task's live evidence |
| Parent convenience flags absent | Map the schema-confirmed profileOptionLevels fields. Absence of SiteLevelEnabled/SiteLevelUpdatable alone neither proves disabled capability nor supplies it |
| Pagination | Use supported offset/limit or validated same-origin next links until hasMore=false; reject non-progressing, inconsistent or incomplete pagination. Never interpret a failed read as absence |
| Read stages | Execute schema, definition, levels, Site collection and Site item in that order. Keep each stage's evidence and exact failure stage |
| Before a changed-value write | Refresh schema/definition/levels/collection/item evidence through the same provider. A material baseline or capability change invalidates the preview and approval |
| Exact no-op | Compare the requested canonical digits with the actual stored Site value without substituting defaults or coercing blank/null. Equality returns a read-only no-op; it does not establish write permission |
| Independent readback | Rerun the declared definition, level, collection and item reads after one accepted provider update; compare business fields and the approved value. Server-managed audit fields may change |
| Authorization | Level flags, HTTP 200 reads and advertised PATCH support do not prove write authorization. REST update delegates authorization to the Profile Options provider; Fusion enforces the privilege on the approved write without a separate privilege lookup. FSM uses Data Loader's own authorization checks |
| Route-specific schema capability | Child/field read mappings apply to every route. Retain observed methods, but require advertised PATCH and field mutability only for REST update; their absence must not block FSM import |
| Raw evidence | Persist only sanitized mapped facts and correlation references in the selected project's prescribed artifacts; never include tokens, credentials, headers or raw responses |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTERM.READ_SCHEMA | step | 2 | reference_lookup | resolved->PJFTERM.READ_PROFILE;failure->PJFTERM.HANDLE_ERROR | PJFTERM.VALIDATE_INPUT | stop | Execute resolve_terminated_assignment_profile_schema |
| PJFTERM.READ_PROFILE | step | 3 | reference_lookup | resolved->PJFTERM.READ_LEVELS;failure->PJFTERM.HANDLE_ERROR | PJFTERM.READ_SCHEMA | stop | Execute resolve_terminated_assignment_days_profile |
| PJFTERM.READ_LEVELS | step | 4 | reference_lookup | resolved->PJFTERM.READ_SITE_ROWS;failure->PJFTERM.HANDLE_ERROR | PJFTERM.READ_PROFILE | stop | Execute resolve_terminated_assignment_profile_levels |
| PJFTERM.READ_SITE_ROWS | step | 5 | reference_lookup | resolved->PJFTERM.READ_SITE_VALUE;failure->PJFTERM.HANDLE_ERROR | PJFTERM.READ_LEVELS | stop | Execute resolve_terminated_assignment_site_rows |
| PJFTERM.READ_SITE_VALUE | step | 6 | reference_lookup | resolved->PJFTERM.CHECK_READINESS;failure->PJFTERM.HANDLE_ERROR | PJFTERM.READ_SITE_ROWS | stop | Execute resolve_terminated_assignment_site_value |
