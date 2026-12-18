# Opportunity Marketplace Jobs Configurations Reference Lookups

Source: Opportunity Marketplace Jobs Configurations SKILL.md, adapted from the approved Gig Configuration create and copy contract. Live lookups are read-only.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_fresh_job_configuration_export | A new Job Configuration has passed input validation | Fresh FSM export for task ORA_IRC_MP_SITE_CONFIGURATION | Require a fresh export with exactly one ASM_SETUP_CSV_METADATA.xml member and the documented Jobs Configuration CSV member layout | Current SiteCode values, assigned EligibilityName values, used SequenceOrder values, member order, and parent-child references | Missing, stale, or structurally invalid export: stop before reference validation or package generation |
| derive_copy_identity_and_filters | A copy request identifies one source configuration | Source row, optional SiteCode and SiteName, and availability-context rows from the fresh export | Require exactly one source configuration. When both identity fields are omitted, display the mandatory-values proposal for `<source_code>_copy` and `<source_name>_copy` and require approval or both replacement values; otherwise use the supplied code and name. Retain only location, organization, job-family, job-function, and Recruiting-Type business values | Confirmed or supplied code and name; copied business filters | Missing or ambiguous source: stop. Omitted identity fields without approval: stop and show the mandatory-values proposal. Missing EligibilityName: list active unused Opportunity Marketplace profiles and require a selection. |
| find_existing_job_configuration_by_site_code | The retained SiteCode is ready for identity validation | Retained SiteCode and current Job Configuration export rows | Compare SiteCode only against the fresh FSM export rows | Matching configuration identity or no match | One or more matches: stop and show This configuration code : <code> already exists. Enter a unique value. No match: continue |
| find_job_configuration_by_eligibility_profile | EligibilityName has resolved successfully | Resolved EligibilityName and current Job Configuration export rows | Compare EligibilityName with every current configuration row | Conflicting configuration identity or no match | One or more matches: stop and require an unused eligibility profile. No match: continue |
| derive_next_job_configuration_sequence | A new Job Configuration is ready for identity validation | Current numeric SequenceOrder values from the fresh Job Configuration export | After validating the fresh export and root member ORA_IRC_MP_SITE_CONFIG_FILTER.csv, use SequenceOrder = 1 when that member has valid headers and zero data rows; otherwise determine the highest current numeric SequenceOrder for this configuration type and add one. Ignore any copied or supplied SequenceOrder. | Derived SequenceOrder | Stop before package generation for a failed, missing, stale, incomplete, or malformed export, or when the maximum cannot be established from populated configuration rows. Never treat an invalid export as empty. |
| generate_new_job_availability_context_identifiers | A new availability context or supplied child filter row is added | Secure 16-byte random values | Generate exactly 32 uppercase hexadecimal characters per parent or supplied child row; retain only the new parent ObjectCxtCode in child relationship columns | ObjectCxtCode and applicable ObjectCxtLocCode, ObjectCxtJobFamCode, ObjectCxtJobFuncCode, ObjectCxtOrgCode, and ObjectCxtRecTypeCode | Any blank, duplicate, malformed, copied, or incorrectly linked identifier: stop before preview. |
| derive_recruiting_type_default_flag | A new Recruiting Type child row is prepared | ORA_IRC_MP_SITE_CONFIG_AVAIL_CXT_REC_TYPE.csv from the validated fresh ORA_IRC_MP_SITE_CONFIGURATION export, before candidate rows are added | Validate the member, headers, DefaultFlag column, and CSV shape; count source child data rows. For one or more rows, derive and reuse the unambiguous established DefaultFlag from that package contract. For zero rows, select the approved bootstrap value N | DefaultFlag, source child-row count, derivation branch, fresh export reference/fingerprint, and source-row evidence when populated | Zero rows in a structurally valid fresh member: bootstrap, not a missing-source blocker. Missing or stale export, missing member or column, malformed rows, or populated rows without an unambiguous established value: stop for package-contract correction; never request DefaultFlag from the user |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_active_opp_marketplace_eligibility_profile | EligibilityName is supplied | EligibilityName | GET /hcmRestApi/resources/{version}/eligibilityProfilesLOV | Name, StatCd, BnftCagrPrtnCd | Exact Name with StatCd=A and BnftCagrPrtnCd=ORA_OPP_MARKET_PLACE; require exactly one result | EligibilityName | Stop and show Eligibility profile: <provided_eligibility_profile_name> is invalid. Enter an active Opportunity Marketplace eligibility profile. |
| list_active_unused_opp_marketplace_eligibility_profiles | EligibilityName is omitted or already assigned in the fresh Job export | Fresh Job export assigned EligibilityName values | GET /hcmRestApi/resources/{version}/eligibilityProfilesLOV through core.fusion-api.rest-api-client with fields=Name,StatCd,BnftCagrPrtnCd, limit=500, and offset pagination until hasMore is false | Name, StatCd, BnftCagrPrtnCd, hasMore, offset | Retain only rows with StatCd=A and BnftCagrPrtnCd=ORA_OPP_MARKET_PLACE whose Name is nonblank and absent from the fresh Job export assigned EligibilityName values; preserve service response order | Active unused EligibilityName options | Empty result: stop and report no unused active Opportunity Marketplace eligibility profile is available. HTTP, authorization, malformed response, or pagination failure: stop with that failure class. |
| resolve_recruiting_location | A location is supplied or copied | Location name, optional hierarchy qualifiers, and fresh same-environment Geography Hierarchies export | GET /hcmRestApi/resources/{version}/recruitingGeographyHierarchyLocationsLOV through core.fusion-api.rest-api-client | GeographyName, GeographyNodeId, GeographyId, HierarchyId, CountryCode; complete pagination | Resolve one exact node after hierarchy qualification using location FSM mapping below. Retain IDs as strings. | Validated location, every populated element value/language preference, and node/export provenance | Stop on missing or ambiguous LOV/node/ancestor/identifier evidence; do not infer language from CountryCode. |
| resolve_recruiting_organization | An organization is supplied | Name | GET /hcmRestApi/resources/{version}/recruitingOrganizationsLOV using findByWord | Name, OrganizationId | Use the finder in Recruiting scope, retain exact Name and OrganizationId, and require exactly one result | Validated organization identity; then run resolve_organization_fsm_keys | Stop and show Organization: <provided_organization_value> is invalid. Enter a valid organization value. |
| resolve_active_job_family | A job family is supplied | JobFamilyName or JobFamilyCode | GET /hcmRestApi/resources/{version}/jobFamiliesLov | JobFamilyName, JobFamilyCode, active status, effective dates | Exact JobFamilyName or exact JobFamilyCode; require exactly one active, effective result | Validated job family and its exact ISO `EffectiveStartDate` for `JobFamEffectiveStartDate` | Stop and show Job family: <provided_job_family_value> is invalid. Enter a valid active job family. |
| resolve_active_job_function | A Job function display value is supplied | Meaning | GET /fscmRestApi/resources/{version}/commonLookupsLOV using LookupTypeFinder;LookupType=JOB_FUNCTION_CODE | Meaning, LookupCode, active status, effective dates | Exact Meaning; require exactly one active, effective result | Validated Job function Meaning for preview and its LookupCode for the FSM child row | Stop and show Job function: <provided_job_function_value> is invalid. Enter a valid active Job function display value. |
| resolve_recruiting_type | A Recruiting Type display value is supplied | Meaning | GET /fscmRestApi/resources/{version}/commonLookupsLOV using LookupTypeFinder;LookupType=ORA_IRC_RECRUITING_TYPE | Meaning, LookupCode | Exact Meaning; require exactly one result | Validated Recruiting Type Meaning for preview and its LookupCode for the FSM child row | Stop and request a valid Recruiting Type display value. |

## Location FSM Mapping

Run within `JC.VALIDATE_REFERENCES` after `JC.EXPORT_CURRENT` has obtained the
current Jobs export. This is reference discovery only. Keep Geography Hierarchies CSVs
out of the Jobs import archive and do not create or modify geographies.

1. Use [Geography Hierarchies](../../../recruiting-foundation/geography-hierarchies/SKILL.md)
   and its shared task exporter for `ORA_IRC_GEO_HRCHY`, Offering `Recruiting`,
   Functional Area `Recruiting Foundation`, with `--data`, the active project,
   and core-managed authentication. Reuse the newest completed export already
   under the active project's Geography Hierarchies export location when its
   `ProcessEnv` matches the current environment, its `ProcessRelease` matches
   the current Jobs export, and its `ProcessEndDate` is no more than 24 hours
   old. Otherwise run one new export and reuse it for all supplied locations.
   Always refresh when the user asks to refresh geography mappings. Skip only
   when no locations are supplied/copied. Require one metadata member, correct
   task code, valid CSV headers and widths, `ORA_GEOGRAPHY_HIERARCHY.csv`,
   `ORA_IRC_GEO_HRCHY_IDEN.csv`, and the exported node-level members. A
   malformed, cross-environment, release-mismatched, expired, or template
   export cannot be reused.
2. Keep separately supplied locations separate. For a single name, query the
   Recruiting location LOV with an exact `GeographyName` filter. For qualified
   input, first try the complete exact display value. If it has no exact match,
   query the most specific name, retaining all exact-name matches and complete
   pagination. Interpret an unambiguous `city, state, country` input as leaf and
   ancestor qualifiers, trimming separator whitespace only; labeled input uses
   its explicit values. If commas belong to a place name or the input cannot
   be parsed unambiguously, request labeled components. Escape Fusion query
   literals using the shared REST client. Never interpolate unescaped input.
3. Join each LOV candidate's string `GeographyNodeId` to `GeoNodeCode` across
   all exported node members. Require one node row and one active hierarchy
   with its exact `HierarchyName`. Do not equate master `GeographyId` with
   `GeoNodeCode`. Read the node's `GeographyElement1` through `10` as its
   authoritative country-to-leaf path; require a nonblank element 1 and no
   internal gaps. Recruiting `NodeLevel` is not the count of master elements.
4. Check supplied qualifiers against this exported path, even when the complete
   LOV display name matched. Country must equal element 1; the most specific
   name must equal the last populated element. Supplied intermediate names
   must match intermediate elements in leaf-to-country order. Unspecified
   intermediate levels may remain in the export, and repeated names may occur
   at adjacent levels. Do not collapse or reorder the exported path to resemble
   the input. Compare exact names, allowing only input separator whitespace
   trimming; no fuzzy matching or country-code substitutions. For a single
   name, require the exact LOV name to identify its exported leaf. Retain exactly
   one candidate after these checks. Zero matches are invalid; multiple matches
   require the user to choose a complete path/node. Never choose the first.
5. Follow the selected node's `ParentGeoNodeCode` chain within that same
   `HierarchyName`. Require one row for each referenced parent, no cycles,
   decreasing Recruiting NodeLevel, and a root with blank parent fields.
   Require each parent's master-element vector to be a prefix of its child's
   and consistent with the child's populated `ParentGeographyElement1..10`.
   Missing parents, mixed hierarchies, or inconsistent paths block mapping.
6. For each populated element position i of the selected node, inspect primary
   identifier rows for that node and its verified ancestors only. An eligible
   evidence node must have the same master-path prefix through position i and
   the same element i value. Its identifier must have matching `GeoNodeCode`
   and `HierarchyName`, active `HierarchyStatus`, `PrimaryFlag=Y`, nonblank
   `LanguageCode`, and `GeographyName` exactly equal to the element value.
   Require one distinct `(GeographyName, LanguageCode)` pair across eligible
   evidence. Other translated names are ignored; conflicting nonblank languages
   block that position. If no qualifying nonblank language is available, apply
   the parent-language fallback below. Do not search unrelated nodes by name
   or use a hardcoded US, en, or CountryCode default. When a node exports repeated names at multiple positions, its
   matching identifier may establish the language preference for each of those
   positions separately; retain the position and prefix evidence for each.
7. Set each `GeographyElement{i}IdentifierValue` to that exact exported value
   and `GeographyElement{i}LanguageCode` to its directly resolved preference
   or documented parent-language fallback. Leave
   both fields blank for trailing empty elements. The preference is not proof
   of the master identifier's stored language or master ID. Preserve the Jobs
   CSV headers and generate the normal new context/location identifiers. A
   header-only Jobs location CSV does not block reference resolution.
8. Retain source/process/environment, LOV node/geography/hierarchy IDs, selected
   node and parent chain, per-position identifier evidence, and chosen pairs
   under the active workflow's persistence rules. Continue normal package
   validation and Data Loader approval; reference validation is not import
   success. If any position is unresolved, report that position/value and the
   missing or conflicting evidence; do not submit a partial path.

Example: when a uniquely resolved `Ahmedabad, Gujarat, India` node exports
`India / Gujarat / Ahmedabad / Ahmedabad`, retain all four positions. Resolve
India's preference from its country node, Gujarat's from its state node, and
both Ahmedabad positions from the matching primary identifier of the selected
node when the prefix checks pass. These are observed export values, not a
hardcoded template; another environment may have a different valid path.

### Parent-language fallback

Within `JC.VALIDATE_REFERENCES`, process populated master elements from country
to leaf. When a multi-level location has an exact validated node, complete
exported element values, and a consistent parent chain, a missing language
preference at position i > 1 may inherit the resolved language of position i-1.
This includes a master level without a separate Recruiting node/identifier row,
such as FULTON in Atlanta's path. The parent here is the immediately preceding
master element, not necessarily the Recruiting parent node.

Apply this only to missing language evidence, never conflicting nonblank
languages. Keep a directly resolved child language even if it differs from the
parent. Never default element 1, fill a missing identifier value, bridge a gap,
change a path, or inherit from another location. A parent resolved by this same
rule may supply the next missing level; retain the complete inheritance chain
back to a directly evidenced ancestor. If that chain cannot be established,
stop before preview. Single-level locations still require direct evidence.

Retain each fallback's element index/value, parent index/value, chosen language,
original missing-evidence finding, and original evidenced ancestor in the
in-memory validation results. Explain the default in the progress update before
the normal core Data Loader approval preview. This is a user-approved language
preference policy, not evidence of the master identifier's stored language.

Example: `United States / GA / FULTON / ATLANTA` with direct preferences
`US / US / missing / US` becomes `US / US / US / US`: FULTON inherits GA's
resolved preference; its identifier value and all four positions stay intact.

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
element; do not introduce an unconditional `US` default. The product-source
contract supports this mapping as a trial, but sub-country import success still
requires target-environment verification. If the target release changes these
semantics, revalidate the product contract before using this mapping.

## Organization FSM Key Resolution

`resolve_organization_fsm_keys` is part of `JC.VALIDATE_REFERENCES`, after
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
   value, the fresh same-environment, same-task organization CSV may supply it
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
| No optional availability-context value is supplied | Do not run that optional lookup. |
| The current export is stale, incomplete, or missing its required metadata member | Stop; generate a fresh export before proceeding. |
| A location is supplied | Use location FSM mapping above. Resolve one node using all supplied qualifiers; preserve every exported element and prove each language preference using that node and its verified ancestors. A header-only Jobs location CSV is allowed; incomplete reference evidence is not. |
| EligibilityName is omitted or already assigned | Run list_active_unused_opp_marketplace_eligibility_profiles, show all returned names, and require the user to select one before package generation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JC.VALIDATE_REFERENCES | decision | 30 | reference_lookup | resolved->JC.VALIDATE_IDENTITY;not_applicable->JC.VALIDATE_IDENTITY;invalid->JC.RETURN_ISSUES;ambiguous->JC.RETURN_ISSUES;unavailable->JC.RETURN_ISSUES | JC.EXPORT_CURRENT | stop | A new Job Configuration has a fresh export and supplied reference values |
