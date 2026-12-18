# Talent Pool Security Profile Reference Lookups

## Lookup Execution Handoff

Route every read-only Fusion lookup through core.fusion-api.rest-api-client
and its standard Fusion REST instructions. The client owns environment/auth
preflight, token refresh, bounded request retries and diagnostics. This task
supplies the exact target and lookup contract; it does not implement transport
or authorize POST, PATCH or DELETE through these lookup nodes. Load the task
error guidance before lookup execution; stop on incomplete or ambiguous results.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_existing_talent_pool_security_profile | A new profile name is supplied | Profile name | https://{fusion_environment_host}/hcmRestApi/resources/{version}/talentPoolSecurityProfiles?fields=Name%2CEnabledFlag%2CCreatedBy%2CCreationDate%2CPoolSecurityProfileId%2CLastUpdateDate%2CLastUpdatedBy%2CLastUpdateLogin%2CSecureByBusinessUnitFlag%2CSecureByDepartmentFlag%2CSecureByJobFamilyFlag%2CViewAllFlag%2CViewAllPublicPoolsFlag&onlyData=true&limit=25&offset=0 | Name, EnabledFlag, PoolSecurityProfileId, SecureByBusinessUnitFlag, SecureByDepartmentFlag, SecureByJobFamilyFlag, ViewAllFlag, ViewAllPublicPoolsFlag | Read all pages without an EnabledFlag filter and compare returned Name values to the requested profile name; an existing match is not unique regardless of its EnabledFlag | Existing-profile status and matching profile details | Zero matches permits the supplied name; one or more matches blocks creation and requires a different unique name |
| resolve_update_profile | An existing-profile update is requested | Exact current profile name | Same paginated talentPoolSecurityProfiles collection GET as resolve_existing_talent_pool_security_profile; use onlyData=false to retain server links | Same profile fields and server-provided links | Read all pages and require exactly one exact Name match, including disabled profiles; this is target resolution, not the creation uniqueness test | Current Name, PoolSecurityProfileId, enabled/access flags and server-provided item/child links | Zero or multiple exact matches blocks the update; never create a replacement |
| resolve_update_relationships | resolve_update_profile returned one exact profile | Selected profile item and child links | GET the same-origin item and child collection URLs returned by Fusion; follow pagination; never construct an unconfirmed child collection name | Current parent settings and Business Unit, Department and Job Family relationships including available IDs and names | Require complete current state for the selected parent; reject foreign-origin links, missing relationship collections, partial pagination or unresolved identity | Current baseline used to preserve unrelated access and detect a requested addition already present | Block preparation when the current state cannot be established |
| resolve_business_unit | Creating with SecureByBusinessUnit Y, or explicitly adding a Business Unit during an update | Business Unit name | https://{fusion_environment_host}/hcmRestApi/resources/{version}/hcmBusinessUnitsLOV?finder=findByWord%3BFilterAttributes%3DName%2CSearchTerms%3DABC&onlyData=true&fields=BusinessUnitId%2CName%2CStatus&limit=25&offset=0 | BusinessUnitId, Name, Status | Replace ABC with the supplied search term and present returned Name values for explicit selection; do not choose a result automatically | BusinessUnitId, Name, Status; map BusinessUnitId into ORA_TALENT_POOLS_SECURITY_PROFILE_BUSINESS_UNIT.BusinessUnitId | Stop on no result; require an explicit user selection when more than one result is returned |
| resolve_department | Creating with SecureByDepartment Y, or explicitly adding a Department during an update | Department name | https://{fusion_environment_host}/hcmRestApi/resources/{version}/departmentsLov?finder=findByWord%3BFilterAttributes%3DName%2CSearchTerms%3DABC&onlyData=true&fields=Name%2COrganizationId%2CStatus&limit=25&offset=0 | Name, OrganizationId, Status | Replace ABC with the supplied search term and present returned Name values for explicit selection; do not choose a result automatically | OrganizationId, Name, Status; map OrganizationId into ORA_TALENT_POOLS_SECURITY_PROFILE_DEPARTMENT.DepartmentId | Stop on no result; require an explicit user selection when more than one result is returned |
| resolve_job_family | Creating with SecureByJobFamily Y, or explicitly adding a Job Family during an update | Job Family name or code | https://{fusion_environment_host}/hcmRestApi/resources/{version}/jobFamiliesLov?finder=findByWord%3BFilterAttributes%3DJobFamilyName%20JobFamilyCode%2CSearchTerms%3DABC&onlyData=true&fields=ActiveStatus%2CJobFamilyId%2CJobFamilyName&limit=25&offset=0 | ActiveStatus, JobFamilyId, JobFamilyName | Replace ABC with the supplied search term and present returned JobFamilyName values for explicit selection; do not choose a result automatically | JobFamilyId, JobFamilyName, ActiveStatus; map JobFamilyId into ORA_TALENT_POOLS_SECURITY_PROFILE_JOB_FAMILY.JobFamilyId | Stop on no result; require an explicit user selection when more than one result is returned |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| An update is requested | Run resolve_update_profile and resolve_update_relationships; resolve each added scope value using its existing LOV resolver. An existing exact name is required, not a duplicate error. Do not infer a new profile from a missing target. |
| A new profile name is supplied | Search all Talent Pool Security Profiles without filtering by EnabledFlag; a matching enabled or disabled profile name is unavailable for a new profile |
| A scope dimension is not selected | Do not run a scope-value lookup |
| A Business Unit, Department, or Job Family search returns multiple values | Present the returned values and require an explicit selection; do not choose a value automatically |
| SecureByBusinessUnit is Y for FSM CSV import | Use the resolved BusinessUnitId in the Business Unit child CSV row; do not leave it blank or rely on BusinessUnitName alone |
| SecureByBusinessUnit is N for FSM CSV import | Do not run the Business Unit lookup and do not emit a Business Unit child CSV row |
| SecureByDepartment is Y for FSM CSV import | Use the resolved OrganizationId as DepartmentId in the Department child CSV row; do not leave it blank or rely on DepartmentName alone |
| SecureByDepartment is N for FSM CSV import | Do not run the Department lookup and do not emit a Department child CSV row |
| SecureByJobFamily is Y for FSM CSV import | Use the resolved JobFamilyId in the Job Family child CSV row; do not leave it blank or rely on JobFamilyName alone |
| SecureByJobFamily is N for FSM CSV import | Do not run the Job Family lookup and do not emit a Job Family child CSV row |
| A predefined profile is selected | Preserve the selected delivered profile and continue to the design gate |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPPSP.RESOLVE_SCOPE_VALUES | decision | 20 | reference_lookup | resolved_or_not_required->TPPSP.APPLY_CSV_RELATIONSHIP_DEFAULTS;unresolved->RETURN_ISSUES | TPPSP.VALIDATE_INPUTS | stop | A new profile is requested; resolve its name and selected scope values |
| TPPSP.RESOLVE_UPDATE_TARGET | decision | 21 | reference_lookup | resolved->TPPSP.ENFORCE_UPDATE_DESIGN;unresolved->RETURN_ISSUES | TPPSP.VALIDATE_INPUTS | stop | An existing-profile update is requested; resolve the exact target, complete current relationships and added scope values using resolve_update_profile, resolve_update_relationships and the applicable LOV resolvers |
