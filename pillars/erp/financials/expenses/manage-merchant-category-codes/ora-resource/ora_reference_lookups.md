# Destination reference checks

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_merchant_references | Before providing workbook and again before candidate preflight | Selected configured environment and exact task lookup | Core GET /fscmRestApi/resources/11.13.18.05/genericLookups with q=LookupType='EXM_MERCHANT_CATEGORY_CODE'; follow returned same-origin lookupCodes child with expand=lookupsDFF; core GET /fscmRestApi/resources/11.13.18.05/setIdSets; paginate each collection | LookupType, ViewApplicationId, CustomizationLevel, ModuleId; code Meaning, Description, EnabledFlag, dates, DisplaySequence, Tag, CreatedBy; expanded DFF identity LookupType/LookupCode/ViewApplicationId/SetId; SetCode/SetId/SetName; count/offset/hasMore | One exact type/view; all pages complete; one matching DFF identity per code; unique destination SetCode/SetId; no inferred IDs; snapshot no older than one hour | Fresh dropdowns, code existence, set and view identities, retained values | Missing type/set or multiple matches blocks; missing code permits create only after complete population evidence |

## Local Lookups

The same refresh operation also selects the existing core BOSS GET client for
`/api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage`.
Use configured `boss_scope`, `$limit`/`$offset` pagination and a complete I/B
installed population (including base), rather than an ACTIVE-only UI subset.
Reject malformed/duplicate identities and incomplete pages. Bind raw GET source
path/hash, environment, capture time and reviewed policy hash to
`translation_verification` in the snapshot. Missing or stale language evidence
blocks clean CREATE verification and export-backed text-update preparation;
no additional scope is guessed. For text updates, use installed identities to
check the complete retained language population and source-language ownership
under references/export-backed-text-updates.md.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_merchant_preflight | Before Data Loader preview | Core retained artifact, preflight and selected project state | Active Run Book, exact environment/task, captured native ZIP and passing ordered task rules | Retained core preview | Stop; never replace core checks with a task-generated approval file |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Workbook dropdowns | Fetch all current sets, including those with no selected-type codes; never use export usage as the allowed domain. Lookup Type dropdown contains the exact task-owned type only. Enabled Yes/No is a fixed EO enumeration, not an environment lookup |
| Source authority | SRC-IMPORT resolves SetCode using SetIdLookupVO over FND_SETID_SETS_VL. Missing set removes that row with a migration warning; this is why set validation occurs before candidate submission |
| Reference identity | Generic code responses omit SetId. Expanded lookupsDFF supplies identity only; it does not authorize DFF edits. Reject incomplete or ambiguous child results |
| Environment | Use refresh_references.py and core.fusion-api.rest-api-client, with explicit properties and environment; every returned link is checked against the configured HTTPS origin |
| Failure | Distinguish successful zero/multiple match from auth, transport or response-contract failure. The helper blocks workbook/candidate generation on unavailable evidence; do not label unavailable values invalid or silently substitute cached choices |
| Task Hook | Evaluate captured reference evidence and candidate only. Never recursively refresh, export, generate intake or submit from Task Hook |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC_LOOKUP | step | 3 | reference_lookup | success->MCC_DEFAULT | MCC_DEP | stop | Evaluate resolve_merchant_references against complete retained evidence |
