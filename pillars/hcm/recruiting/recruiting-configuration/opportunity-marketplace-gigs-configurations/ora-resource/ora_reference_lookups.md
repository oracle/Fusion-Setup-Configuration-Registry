# Opportunity Marketplace Gigs Configurations Reference Lookups

Source: Opportunity Marketplace Gigs Configurations SKILL.md and FSCR — Opportunity Marketplace Gigs Configuration. Live lookups are read-only.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_fresh_gig_configuration_export | A new Gig Configuration has passed input validation | Fresh FSM export for task ORA_IRC_MP_SITE_GIG_CONFIGURATION | Require a fresh export with exactly one ASM_SETUP_CSV_METADATA.xml member and the documented Gig Configuration CSV member layout | Current SiteCode values, assigned EligibilityName values, used SequenceOrder values, member order, and parent-child references | Missing, stale, or structurally invalid export: stop before reference validation or package generation |
| derive_copy_identity_and_filters | A copy request identifies one source configuration | Source row, optional SiteCode and SiteName, and availability-context rows from the fresh export | Require exactly one source configuration. When both identity fields are omitted, derive `<source_code>_copy` and `<source_name>_copy`, state that Configuration code, Configuration name, and eligibility profile are mandatory, display `Since Configuration code and Configuration name values are not provided. Configuration code, Configuration name, and eligibility profile are mandatory to create a Gig configuration. I am proposing the following values: <source_code>_copy and <source_name>_copy.`, and require approval or both replacement values; otherwise use the supplied code and name. Retain only location, organization, job-family, and job-function business values | Confirmed or supplied code and name; copied business filters | Missing or ambiguous source: stop. Omitted identity fields without approval: stop after displaying the missing-identity proposal. Missing user-supplied EligibilityName: list unused eligible profiles for selection. |
| find_existing_gig_configuration_by_site_code | The retained SiteCode is ready for identity validation | Retained SiteCode and current Gig Configuration export rows | Compare SiteCode using the target configuration service or UI comparison behavior represented by the fresh export | Matching configuration identity or no match | One or more matches: stop and show This configuration code : <code> already exists. Enter a unique value. No match: continue |
| find_gig_configuration_by_eligibility_profile | EligibilityName has resolved successfully | Resolved EligibilityName and current Gig Configuration export rows | Compare EligibilityName with every current configuration row | Conflicting configuration identity or no match | One or more matches: stop and require an unused eligibility profile. No match: continue |
| derive_next_gig_configuration_sequence | A new Gig Configuration is ready for identity validation | Current numeric SequenceOrder values from the fresh Gig Configuration export | After validating the fresh export and root member ORA_IRC_MP_SITE_GIG_CONFIG_FILTER.csv, use SequenceOrder = 1 when that member has valid headers and zero data rows; otherwise determine the highest current numeric SequenceOrder for this configuration type and add one. Ignore any copied or supplied SequenceOrder. | Derived SequenceOrder | Stop before package generation for a failed, missing, stale, incomplete, or malformed export, or when the maximum cannot be established from populated configuration rows. Never treat an invalid export as empty. |
| generate_new_gig_availability_context_identifiers | A new availability context or supplied child filter row is added | Secure 16-byte random values | Generate exactly 32 uppercase hexadecimal characters per parent or supplied child row; retain only the new parent ObjectCxtCode in child relationship columns | ObjectCxtCode and applicable ObjectCxtLocCode, ObjectCxtJobFamCode, ObjectCxtJobFuncCode, and ObjectCxtOrgCode | Any blank, duplicate, malformed, copied, or incorrectly linked identifier: stop before preview. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_active_opp_marketplace_eligibility_profile | EligibilityName is supplied | EligibilityName | GET /hcmRestApi/resources/{version}/eligibilityProfilesLOV | Name, StatCd, BnftCagrPrtnCd | Exact Name with StatCd=A and BnftCagrPrtnCd=ORA_OPP_MARKET_PLACE; require exactly one result | EligibilityName | Stop and show Eligibility profile: <provided_eligibility_profile_name> is invalid. Enter an active Opportunity Marketplace eligibility profile. |
| list_active_unused_opp_marketplace_eligibility_profiles | EligibilityName is omitted or already assigned in the fresh Gig export | Fresh Gig export assigned EligibilityName values | GET /hcmRestApi/resources/{version}/eligibilityProfilesLOV through core.fusion-api.rest-api-client with fields=Name,StatCd,BnftCagrPrtnCd, limit=500, and offset pagination until hasMore is false | Name, StatCd, BnftCagrPrtnCd, hasMore, offset | Retain only rows with StatCd=A and BnftCagrPrtnCd=ORA_OPP_MARKET_PLACE whose Name is nonblank and absent from the fresh Gig export's assigned EligibilityName values; preserve service response order | Active unused EligibilityName options | Empty result: stop and report no unused active Opportunity Marketplace eligibility profile is available. HTTP, authorization, malformed response, or pagination failure: stop with that failure class. |
| resolve_recruiting_location | A location is supplied or copied | Location name, optional hierarchy qualifiers, and fresh same-environment Geography Hierarchies export | GET /hcmRestApi/resources/{version}/recruitingGeographyHierarchyLocationsLOV through core.fusion-api.rest-api-client | GeographyName, GeographyNodeId, GeographyId, HierarchyId, CountryCode; complete pagination | Resolve one exact node after hierarchy qualification using location FSM mapping below. Retain IDs as strings. | Validated location, every populated element value/language preference, and node/export provenance | Stop on missing or ambiguous LOV/node/ancestor/identifier evidence; do not infer language from CountryCode. |
| resolve_recruiting_organization | An organization is supplied | Name | GET /hcmRestApi/resources/{version}/recruitingOrganizationsLOV using findByWord | Name, OrganizationId | Use the finder in Recruiting scope, retain exact Name and OrganizationId, and require exactly one result | Validated organization identity; then run resolve_organization_fsm_keys | Stop and show Organization: <provided_organization_value> is invalid. Enter a valid organization value. |
| resolve_active_job_family | A job family is supplied | JobFamilyName or JobFamilyCode | GET /hcmRestApi/resources/{version}/jobFamiliesLov | JobFamilyName, JobFamilyCode, active status, effective dates | Exact JobFamilyName or exact JobFamilyCode; require exactly one active, effective result | Validated job family and its exact ISO `EffectiveStartDate` for `JobFamEffectiveStartDate` | Stop and show Job family: <provided_job_family_value> is invalid. Enter a valid active job family. |
| resolve_active_job_function | A job function is supplied | LookupCode | GET /fscmRestApi/resources/{version}/commonLookupsLOV using LookupTypeFinder;LookupType=JOB_FUNCTION_CODE | LookupCode, active status, effective dates | Exact LookupCode; require exactly one active, effective result | Validated job function | Stop and show Job function: <provided_job_function_value> is invalid. Enter a valid active job function. |

## Location FSM Mapping

Run within `GC.VALIDATE_REFERENCES` after `GC.EXPORT_CURRENT` has obtained
both exports. This is reference discovery only. Do not import or modify a
geography hierarchy, require hierarchy-creation inputs, or add its CSV members
to the Gig Configuration archive. Country, state/province, city, and qualified
leaf-to-country paths use the same exported hierarchy contract as Jobs.

1. Use [Geography Hierarchies](../../../recruiting-foundation/geography-hierarchies/SKILL.md)
   and its shared task exporter for `ORA_IRC_GEO_HRCHY`, Offering `Recruiting`,
   Functional Area `Recruiting Foundation`, with `--data`, the active project,
   and core-managed authentication. Reuse the newest completed export in the
   active project when its `ProcessEnv` matches the target, its `ProcessRelease`
   matches the current Gig export, and its `ProcessEndDate` is within 24 hours.
   Otherwise run one new export and reuse it for all supplied locations. Always
   refresh when the user requests geography-mapping refresh. At
   `GC.EXPORT_CURRENT`, skip this additional export only when no locations are
   supplied or copied. Do not reuse a template, cross-environment,
   release-mismatched, expired, or malformed export.
2. Verify the export completed successfully, metadata identifies
   `ORA_IRC_GEO_HRCHY` and the configured environment, exactly one metadata
   member exists, and CSV headers/row widths are valid. Require
   `ORA_GEOGRAPHY_HIERARCHY.csv`, `ORA_IRC_GEO_HRCHY_FIRST_LEVEL.csv`,
   and `ORA_IRC_GEO_HRCHY_IDEN.csv`; preserve all other node members as evidence.
3. Resolve exactly one complete LOV result per input. Match its
   `GeographyNodeId` to `GeoNodeCode` across the exported node members, then
   retain the unique row and its `HierarchyName`. Same-environment node IDs
   establish the join; names alone or `GeographyId = GeoNodeCode` do not.
   Require an active hierarchy row with that exact name. If the node is absent
   or duplicated, stop with a mapping error.
4. For qualified input, validate country, leaf, and any supplied intermediate
   components against the complete exported `GeographyElement1` through `10`
   path. For a single name, require its LOV result to identify the exported leaf.
   Retain exactly one candidate; never choose the first ambiguous result.
5. Follow the selected node's `ParentGeoNodeCode` chain in the same hierarchy.
   Require one row per parent, no cycles, decreasing node level, a root with
   blank parents, and parent master-element vectors that prefix the child path.
6. For every populated element position, resolve primary active identifier
   evidence from the selected node or its verified ancestors with a matching
   path prefix and exact geography name. Require one distinct nonblank language
   per position. If a position after element 1 has no language evidence, it may
   inherit the immediately preceding resolved element language; conflicting
   nonblank languages block creation. Never default element 1 or use a hardcoded
   language or CountryCode.
7. Set every populated `GeographyElement{i}IdentifierValue` to the exact
   exported value and its resolved or documented inherited language. Leave
   trailing element pairs blank. Preserve Gig CSV headers and generate normal
   new context/location identifiers. A header-only Gig location CSV is allowed.
8. Retain the source export/process/environment, LOV node/geography/hierarchy
   IDs, selected node and parent chain, position-level identifier evidence, and
   each fallback decision. Reject incomplete or ambiguous evidence; do not
   submit a partial path.

### Product source basis and boundary

Verified against the 26.10 product source

- `GeographyHierarchyNodeMigrationVO` (source: `fusionapps/hcm/components/hcmRecruiting/setup/migrationService/src/oracle/apps/hcm/recruiting/setup/migrationService/view/GeographyHierarchyNodeMigrationVO.xml#201`)
  exports `GeoNodeCode` as the string form of `GeographyNodeId` and obtains
  the master-geography elements through `GeographyHiringMigrationVA`.
- `GeographyHiringMigrationVO` (source: `fusionapps/hcm/components/hcmRecruiting/setup/migrationService/src/oracle/apps/hcm/recruiting/setup/migrationService/view/GeographyHiringMigrationVO.xml#9`)
  reads those element values from `HZ_GEOGRAPHIES`.
- `AvailabilityContextGeographyIdentifierImportVO` (source: `fusionapps/hcm/components/hcmRecruiting/setup/migrationService/src/oracle/apps/hcm/recruiting/setup/migrationService/view/AvailabilityContextGeographyIdentifierImportVO.xml#30`)
  matches the identifier value among primary `STANDARD_NAME` identifiers.
  Its language bind is used for ranking, not an equality filter. This permits
  the observed hierarchy identifier language to serve as the import preference;
  it does not establish equality between hierarchy and master language fields.

For sub-country paths, apply the prefix and identifier checks to every populated
element; do not introduce an unconditional `US` default. If the target release
changes these import semantics, revalidate the product contract before using
this mapping.

## Organization FSM Key Resolution

`resolve_organization_fsm_keys` is part of `GC.VALIDATE_REFERENCES`, after
`resolve_recruiting_organization`, for every supplied or copied organization.
Execute these read-only GETs through
`core/fusion-api/rest-api-client/scripts/fusion_rest_client.py`, with core auth
and `REST-Framework-Version: 9`.

1. Query `/hcmRestApi/resources/{version}/organizations` with
   `q=OrganizationId=<resolved OrganizationId>` and `expand=extraInformation`.
   Keep links in this response. Require one active, effective organization
   matching the resolved ID and retain its `OrganizationCode` and
   `EffectiveStartDate`. The organization resource's short `Name` need not
   equal the Recruiting LOV's full hierarchy display name. Do not select by
   the short name or substitute `OrgCode` for `OrganizationCode`.
2. For each applicable `extraInformation` item, follow its returned `self`
   link with `expand=all` and `onlyData=true`. Inspect the returned information
   child records for `OrganizationId` and `BusinessGroupId`. Follow returned
   child/next links as needed to complete pagination; a partial or failed read
   is not proof of a unique value. Follow only links on the configured Fusion
   origin and organization resource. Do not construct composite item keys or
   guess flexfield child names.
3. Retain nonblank positive integer `BusinessGroupId` values only from child
   records whose `OrganizationId` equals the resolved organization ID and
   whose effective dates, when supplied, include the lookup date. Multiple
   matching records are acceptable when they agree on one distinct value.
   Ignore empty child collections. Conflicting values block serialization.
   The enterprise `PER_ENTERPRISE_INFO` context and department contexts can
   expose this field; do not require an enterprise-only child for a department.
4. Map `OrganizationCode` to `OrgUnitOrganizationCode`, `EffectiveStartDate`
   to `OrgUnitEffectiveStartDate` using the fresh FSM date format, and the
   verified `BusinessGroupId` to `OrgUnitBusinessGroupId`. Retain the selected
   organization ID, response/link provenance, lookup date, and matching context
   names as validation evidence in the active workflow's permitted storage.
5. If successful complete REST reads contain no qualifying business-group
   value, the fresh same-environment Gigs organization CSV for task
   `ORA_IRC_MP_SITE_GIG_CONFIGURATION` may supply it
   only when its `OrgUnitOrganizationCode` and normalized effective start date
   exactly match the resolved REST organization. Require one distinct nonblank
   business-group value across matching rows. If REST and matching export
   evidence disagree, stop for reconciliation. Never infer this value from a
   hierarchy name suffix, a shared tree code, another organization's row, or
   equality with `OrganizationId`; never hardcode a tenant's ID.
6. If the required keys remain missing or ambiguous, stop before package
   generation and identify the unresolved key and source. Distinguish an
   invalid organization from unavailable serialization mapping and from an
   auth/transport/API failure. Do not omit an organization filter or send a
   blank key to work around the failure.

The Organizations and Extra Information resources are documented in
[Oracle's Departments REST endpoints](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-departments.html)
and [organization extensible flexfield response schemas](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-organizations-organizationsuniqid-child-extrainformation-extrainformationuniqid-get.html).
Availability of populated extra-information contexts varies by organization;
this route does not guarantee every organization exposes `BusinessGroupId`.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A supplied reference has no exact eligible match or has multiple matches | Stop; do not choose a value automatically. |
| EligibilityName is omitted or already assigned | Run list_active_unused_opp_marketplace_eligibility_profiles, show all returned names, and require the user to select one before package generation. |
| No optional availability-context value is supplied | Do not run that optional lookup. |
| The current export is stale, incomplete, or missing its required metadata member | Stop; generate a fresh export before proceeding. |
| A location is supplied | Use location FSM mapping above. Resolve one node using all supplied qualifiers; preserve every exported element and prove each language preference using that node and its verified ancestors. A header-only Gig location CSV is allowed; incomplete reference evidence is not. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GC.VALIDATE_REFERENCES | decision | 30 | reference_lookup | resolved->GC.VALIDATE_IDENTITY;not_applicable->GC.VALIDATE_IDENTITY;invalid->GC.RETURN_ISSUES;ambiguous->GC.RETURN_ISSUES;unavailable->GC.RETURN_ISSUES | GC.EXPORT_CURRENT | stop | A new Gig Configuration has a fresh export and supplied reference values |
