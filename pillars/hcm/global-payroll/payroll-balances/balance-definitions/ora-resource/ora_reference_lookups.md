# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_target_environment_release | Before every Balance Definitions task operation | Exact target environment and its configured restBaseUrl | GET /api/fusion-common/topologymanager/v1/environmentInfo through core.fusion-api.rest-api-client using fusion_rest_client.py --service fusion-common and core.auth.fusion-oauth-authentication with fusion_common_scope | releaseVersion | Require a successful response from the exact configured target with one current releaseVersion containing five dot-separated numeric components; do not infer eligibility from releaseName, lastShippedReleaseVersion, an environment name, or a repository catalog | Verified current target releaseVersion and target identity | Stop on missing, malformed, ambiguous, or failed retrieval; do not perform task-specific reads, metadata requests, sample generation, export, validation, preparation, preview, or import |
| find_balance_by_exact_name | A balance name is supplied for duplicate assessment or existing-balance selection | BalanceName, target environment | /hcmRestApi/resources/11.13.18.05/payrollBalanceDefinitionsLOV?q=BalanceName%3D%27{BalanceName}%27 | BalanceTypeId, BalanceName, BaseBalanceName, LegislativeDataGroupName | Match the supplied BalanceName exactly; no match is valid for a new balance | BalanceId: BalanceTypeId, BalanceCode: BaseBalanceName, existing balance identity | No match: classify as no existing match and continue. Many matches: stop and request an unambiguous target selection. |
| find_ldg_by_exact_name | A target LDG display name is supplied | LegislativeDataGroupName, target environment | /hcmRestApi/resources/11.13.18.05/legislativeDataGroupsLOV?q=Name%3D%27{LegislativeDataGroupName}%27 | LegislativeDataGroupId, Name, LegislationCode, DefaultCurrencyCode | Match the supplied LegislativeDataGroupName exactly against Name | LegislativeDataGroupId, LegislativeDataGroupName: Name, legislation context, default currency | No match or many matches: stop and report the supplied LDG. |
| resolve_balance_metadata | Parent HDL structure must be verified | Target environment, PayrollBalanceDefinition.dat | Data Exchange > View Business Objects: Payroll Balance Definition, then Core Data Loader live schema validation | File discriminator, required parent attributes, supported operation, and data types | Require exact discriminator PayrollBalanceDefinition and a successful live schema validation result | Validated parent business-object contract | Missing or failed validation: stop before import. |
| resolve_balance_reference_values | A category, UOM, currency, dimension, classification, element, input value, or feed date is supplied | Target environment, target LDG, supplied business value and setup/as-of date | For category, use Generic Balance Category LOV below. For UOM, use Balance Unit of Measure LOV below. Other values require a separately confirmed contract | Category: BalanceCategoryId, BaseCategoryName, UserCategoryName, BaseBalanceCategoryId, LegislationCode, LegislativeDataGroupId. UOM: LookupType, LookupCode, Meaning, LegislationCode, Tag | Require exactly one exact category display-name/base-code match in target override scope, or one exact unit Meaning/LookupCode match from the UNITS lookup for the target legislation and as-of date | BalanceCategoryCode: BaseCategoryName; BalanceUOM: LookupCode; retain display names and scope evidence | No match or many matches: stop and report the supplied field and value. Missing contracts for other values remain blockers. |
| resolve_balance_source_system_reference | BalanceId(SourceSystemId) is proposed | SourceSystemOwner, SourceSystemId, target environment | PayrollBalanceDefinition parent record resolved through the target HDL source-system cross-reference | BalanceId and source-system cross-reference behavior | Resolve exactly one parent balance record | BalanceId | No match or many matches: stop and use direct BalanceId or correct the source-system identifiers. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Direct BalanceId is supplied for a child | Use it directly. Do not call a source-system lookup. |
| BalanceCode and LDG are supplied for a child | Use the documented alternate parent key. Do not require BalanceId or source-system identifiers. |
| A display name is supplied | Resolve exactly one target-LDG value before writing the HDL field that requires a code or ID. |
| A lookup contract is marked TBD | Treat it as a readiness blocker; do not invent a REST endpoint, response shape, or local authority. |
| A lookup fails | Stop before retry, classify the failure, and disclose sanitized diagnostics. |

## Generic Balance Category LOV

For Balance Category validation, use the existing developer-confirmed generic payroll category GET contract recorded in [Balance Groups reference lookups](../../balance-groups/ora-resource/ora_reference_lookups.md#category-request-for-restrictions-and-default-inclusions). This imports only the confirmed category query contract; Balance Definitions retains its own HDL mapping and task rules. Do not apply the Balance Groups FSM foreign-key mapping to HDL.

Use core/fusion-api/rest-api-client/scripts/fusion_rest_client.py with the configured Fusion host, OAuth cache, and REST-Framework-Version: 9. Obtain the target LegislativeDataGroupId and LegislationCode through find_ldg_by_exact_name first.

```text
GET /hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery
finder=findByWord;PayRestName=BalanceGroupUI_BalanceCategoryDVO,AdditionalViewCriteria=findByOverride,ParameterKeys=pLdgLegCode||pLegislationCode||pLegislativeDataGroupId,ParameterValues=<LegislationCode>||<LegislationCode>||<LegislativeDataGroupId>,DisplayAttributes=BalanceCategoryId||BaseCategoryName||UserCategoryName||BaseBalanceCategoryId||LegislationCode||LegislativeDataGroupId
limit=500
offset=0
onlyData=true
orderBy=UserCategoryName
```

Follow hasMore using the returned page size. Require exactly one exact display-name or supplied base-code match across all pages. The findByOverride criterion supplies target-LDG/legislation applicability, including applicable seeded/shared categories; retain the returned scope evidence. Do not require a seeded category to be owned by the target LDG, select a fuzzy match, or substitute another LDG's lookup. Map BaseCategoryName to HDL BalanceCategoryCode. Keep BalanceCategoryId and BaseBalanceCategoryId distinct.

## Balance Unit of Measure LOV

The target Data Loader attribute metadata identifies UNITS as the LookupName for PayrollBalanceDefinition.BalanceUOM. Use the documented [Common Lookups LOV contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-commonlookupslov-get.html) through the shared REST client with REST-Framework-Version: 9. Resolve the target LDG's LegislationCode first. Use the supplied setup/as-of date as ActiveDate; when no date is supplied, use the current date and record that assumption.

```text
GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV
finder=LegislationCodeFinder;LookupType=UNITS,LegislationCode=<LegislationCode>,ActiveDate=<YYYY-MM-DD>
fields=LookupType,LookupCode,Meaning,LegislationCode,Tag
limit=500
offset=0
onlyData=true
```

Follow hasMore using the returned page size. Require LookupType UNITS and exactly one exact Meaning match for a supplied display name, or exact LookupCode match for a supplied code. The finder applies legislation/date eligibility; retain returned global or legislation scope and Tag evidence. Do not substitute another lookup type, infer a code from a label, or put a display label into BalanceUOM. Map the returned LookupCode to HDL BalanceUOM before creating the final upload artifact; a changed source or archive restarts Data Loader and Task Hook validation.

## Oracle API Contract

The [Payroll Balance Definitions LOV collection contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-payrollbalancedefinitionslov-get.html) exposes BaseBalanceName as the balance's unique code. BalanceCode is the HDL attribute and is not a field on this LOV; do not include BalanceCode in its fields query parameter. Map a returned BaseBalanceName to BalanceCode only when preparing HDL or recording the existing balance identity.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BAL.LOOKUP_RELEASE | step | 1 | reference_lookup | resolved->BAL.CHECK_RELEASE;blocked->BAL.RELEASE_BLOCKED | none | stop | Every task operation; execute only find_target_environment_release, not task-specific balance, metadata, or reference lookups |
| BAL.LOOKUP_EXISTING | decision | 20 | reference_lookup | match_resolved->BAL.RESOLVE_DEPENDENCIES;no_match->BAL.RESOLVE_DEPENDENCIES;lookup_failed->BAL.HANDLE_LOOKUP_ERROR | BAL.VALIDATE_INPUT | stop | An existing-balance assessment is required |

## Minimum Release Lookup Source

- Developer instruction: all Payroll Balances tasks require 11.13.27.01.0 or later.
- Release-discovery contract: shared/baseline-assessment/topology-manager/environment-info/references/evironment_info.md. Use the declared core REST client directly for this preflight, without invoking the separately release-gated environment-info skill.
