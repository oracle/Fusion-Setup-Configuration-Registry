# Maintenance Condition Reference Lookups

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC.LOOKUPS | step | 20 | reference_lookup | resolved->MCC.DEPENDENCIES;invalid->MCC.ISSUES | MCC.INPUT | stop | Applicable implemented reference lookups |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_condition_currency | Cost or bill currency supplied | Code/name/description, selected target and date | GET /fscmRestApi/resources/11.13.18.05/currenciesLOV?onlyData=true&limit=500 | CurrencyCode, Name, Description, EnabledFlag, StartDateActive, EndDateActive, CurrencyFlag and pagination | Fetch complete collection once per target/run/principal; resolve one distinct code, preserving availability attributes. Do not copy unrelated caller CurrencyFlag narrowing | BillRateCurrencyCode and CostRateCurrencyCode separately; never swap the rate associations | Complete authoritative zero/many uses MCC.REF_NOT_FOUND / MCC.REF_AMBIGUOUS; real acquisition failures retain their actual service/scope diagnosis |
| resolve_condition_role | Primary Project Role selected | Exact role business wording and applicable date | GET /fscmRestApi/resources/11.13.18.05/projectRolesLOV?onlyData=true&limit=500 | ProjectRoleId, ProjectRoleName, Description, StartDateActive, EndDateActive, RoleId, RoleName and pagination | One distinct ProjectRoleId for the selected ProjectRoleName after all pages; retain date applicability. RoleName is the enterprise role, not this project-role selector; no rate-schedule ID exclusions | ProjectRoleName = returned canonical ProjectRoleName; retain identity in reference context | Distinguish actual no-match/ambiguity from acquisition failure; native import evaluates additional task eligibility |
| resolve_condition_pool | Explicit resource pool selected | Pool name or explicit pool ID | GET /fscmRestApi/resources/11.13.18.05/projectResourcePools?onlyData=true&limit=500 | ResourcePoolId, ResourcePoolName, Description, ParentResourcePoolId, ParentResourcePoolName and pagination | Complete pages, deduplicate by ResourcePoolId and require one exact selected name/ID. Partial wording provides suggestions, never automatic first/closest selection | Native Name = ResourcePoolName; do not add a pool-ID column | Actual ambiguity requires only a missing business discriminator; distinguish real acquisition failures from reference absence |
| resolve_condition_job | JobBasedFlag=Y or job child supplied | JobName, optional independently supplied set/context and target date | GET /hcmRestApi/resources/11.13.18.05/jobsLov?onlyData=true&limit=500 | JobId, JobName, JobCode, SetId, SetCode, EffectiveStartDate, EffectiveEndDate, ActiveStatus and pagination | Resolve exact intended name/context across all pages to one distinct current JobId. Repeated history is not a distinct identity. Do not copy rate-schedule person-assignment eligibility rules | JobName plus the selected job's native EffectiveStartDate/EffectiveEndDate reference slice; JobId stays in lookup context | No-match/ambiguity is scoped to completed authority; report real failed acquisition separately and let native import apply its eligibility rules |
| resolve_condition_department | Organization/department criterion selected | Organization name, optional BU/set context and target current date | GET /hcmRestApi/resources/11.13.18.05/departmentsLov?onlyData=true&limit=500 | OrganizationId, Name, SetId, SetCode, EffectiveStartDate, EffectiveEndDate, Status and pagination | Complete collection; one distinct intended department with unambiguous current reference slice; retain scope/context. Do not add Project Unit or costing-override assignment requirements | Native Name1 = returned Name; parent EffectiveStartDate/EffectiveEndDate = department reference dates | Distinguish actual missing choice from real service/scope failures; native import validates the selected hierarchy |
| resolve_condition_business_unit | Business Unit criterion supplied | Exact intended business-unit name and target | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV?onlyData=true&limit=500 | BusinessUnitId, BusinessUnitName, ActiveFlag and pagination | Complete exact-name identity resolution; deduplicate by BusinessUnitId. This common identity contract does not prove all HCM condition-criterion eligibility | Native Name2 = canonical BusinessUnitName; identity retained internally | No-match/ambiguity requires completed authority; native import evaluates HCM condition applicability |
| resolve_condition_language | Translation Language or SourceLang supplied | Language code/meaning/description/tag and target | GET /fscmRestApi/resources/11.13.18.05/languagesLOV?onlyData=true&limit=500 | LanguageCode, Description, LanguageTag, InstalledFlag and pagination | Resolve each supplied language to one canonical LanguageCode across all pages; do not force Language=SourceLang or impose unverified installation filters | Translation Language and SourceLang separately | Report actual supported no-match/ambiguity distinctly; native import applies its language requirements |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Read-only acquisition | Use core.fusion-api.rest-api-client through the active workflow's selected lookup step; do not import sibling/core Python helpers |
| Common contract reuse | Reuse currency, role, pool, HCM job/department, BU and language identity contracts where applicable; task-specific eligibility is evaluated separately |
| Pagination/freshness | Complete hasMore pages using returned offset and limit; bind one run/target/principal and refresh on scope change. Missing/failed/nonadvancing pages are incomplete, not no-match |
| Business wording | Resolve field intent first; accept codes, names, descriptions, translations and unambiguous wording. Suggestions do not choose an identity |
| Supplied state | Existing authorized condition state may support comparison when already available; it is not an additional mandatory acquisition step |
| Native validation | Preserve supplied Calendar, hierarchy and other native field values without synthesizing identities/defaults; Fusion applies its native configuration and eligibility validation |
| Known invalidity | Report the evidenced static or eligibility rule and affected field; do not manufacture extra dependent failures |
| Missing real choice | Ask only for the absent business value/discriminator with business-readable candidates, not IDs or implementation repair |
| Error aggregation | Consolidate actual independent failures; deduplicate a shared acquisition cause and list affected fields without creating authoring-gap messages |

## Public Contracts and Release Basis

Task behavior uses the verified 26D guidance. The equivalent 27A task page was
unavailable; current native template metadata reports 11.13.27.01.0, which is not
proof of target-release parity. HCM identity references use the current
unversioned HCM REST guide where an exact 26D URL was unavailable.

- [Condition behavior, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/manage-maintenance-conditions-for-project-enterprise-labor.html)
- [Condition application and index handoff, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/set-up-conditions-and-import-hcm-person.html)
- [Project roles, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectroleslov-get.html)
- [Jobs LOV, current HCM guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-jobslov-get.html)
- [Departments LOV, current HCM guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-departmentslov-get.html)
- [Currency identity, accessible Common Features 26C](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-currencieslov-get.html)

The currency 26D/27A versions were unavailable in this authoring run; the linked
older contract is evidence for acquisition shape, not current-target parity.
