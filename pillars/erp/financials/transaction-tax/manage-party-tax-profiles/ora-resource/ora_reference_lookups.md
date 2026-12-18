# Manage Party Tax Profiles — Reference Lookups

<!-- fscr-supported-operations: create -->

## Lookup Operations

BU and LE ownership are preflighted through the declared read-only Financials REST LOVs below; BU enterprise identity remains separate. BU/LE owner IDs still resolve inside FSM import. The declared third-party REST GET below checks profile existence/readback through the shared client. This resource exposes no database query, direct write or party-creation action.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_business_unit_at_import | Business Unit entity is imported | BuName and EnterpriseId | BusinessUnitP.BuAltKeyByName | Import-managed PartyId | No match: remove row, emit a MigratorRowStatus warning, and create no profile. More than one EnterpriseId for the adapter preflight BuName: do not choose automatically; block the row and ask the user to select or correct the exact owning-party identity, skip the row, or stop; then revalidate through the FSM workflow. |
| resolve_legal_entity_at_import | Legal Entity entity is imported | LegalEntityIdentifier | LegalEntityVO AltKey | Import-managed PartyId | No match: remove row, emit a MigratorRowStatus warning, and create no profile. More than one match for the adapter preflight Legal Entity Name: do not choose automatically; block the row and ask the user to select or correct the exact owning-party identity, skip the row, or stop; then revalidate through the FSM workflow. |
| preflight_business_unit_name_uniqueness | Before missing Business Unit CSV candidate construction | BuName and separate enterprise evidence | Use resolve_business_unit_rest below; reconcile all supplied/current identities and the independently verified enterprise association | Automatically selected unique BU and verified associated enterprise; user-confirmed BU selection when multiple BUs match | Multiple exact BU IDs: ask the user to confirm the intended BU, then use its verified enterprise. One exact BU: use it and its verified enterprise without confirmation. Conflicting enterprise evidence requires correction, skip or stop. A unique REST BU does not supply EnterpriseId. |
| preflight_legal_entity_name_uniqueness | Only when resolving a supplied name without an explicit LegalEntityIdentifier | Legal Entity Name | Use resolve_legal_entity_rest below; automatically use one exact LE and its returned identifier, or ask the user to select among multiple matches | Unique/ambiguous preflight decision | Duplicate or ambiguous name: do not infer LegalEntityIdentifier; block the row and ask the user to select or correct the exact owning-party identity, skip the row, or stop; then revalidate through the FSM workflow. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Live read requested | Use only the selected method's declared read contract and shared OAuth-backed client. No direct database or unreviewed endpoint is introduced. |
| Owning party is unresolved during import | Preserve the row warning, skip only that profile row, and do not retry automatically. |

Sources: SRC-CODE-BU-AMIMPL; SRC-CODE-LE-AMIMPL; SRC-CODE-BU-AMXML; SRC-CODE-LE-AMXML.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_business_unit_rest | Before preparing a missing BU profile | Exact BuName, any verified supporting BU ID and applicable as-of date | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV through core.fusion-api.rest-api-client; ../references/business-unit-rest-validation.md | BusinessUnitId,BusinessUnitName,ActiveFlag,LegalEntityId,PrimaryLedgerId; complete filtered pages and provenance | Exact BusinessUnitName and every supplied verified identity; one canonical ID; retain activity/date facts; independently establish EnterpriseId | Reference BusinessUnitId and canonical BuName only; no derived EnterpriseId, PartyId or PTP existence | Complete zero: no visible match; multiple/conflicting: ambiguous; forbidden/failed/incomplete: blocked. No UI/API bypass; no prerequisite creation. |
| resolve_legal_entity_rest | Before preparing a missing LE profile | Supplied LegalEntityIdentifier or exact Name; verify both if supplied | GET /fscmRestApi/resources/11.13.18.05/legalEntitiesLOV through core.fusion-api.rest-api-client; ../references/legal-entity-rest-validation.md | LegalEntityId,LegalEntityIdentifier,Name,PartyId,EffectiveFrom,EffectiveTo; all filtered pages | One exact LE automatically; multiple distinct matches require user selection; retain effective-date context | Canonical LegalEntityIdentifier; internal IDs for evidence only | Zero: no visible match; multiple: ask user to select; failed/forbidden/conflicting/incomplete: blocked. PTP existence remains separate. |
| resolve_le_profile_lookup | LE supplied nonblank rounding/inclusive inputs and effective rounding defaults | RoundingRuleCode: ZX_ROUNDING_RULE; RoundingLevelCode: ZX_ROUNDING_LEVEL; InclusiveTaxFlag: ZX_INCLUSIVE_TAX | core.fusion-api.apps-common.lookups read-only discovery/child reads via shared REST client; ../references/legal-entity-lookup-validation.md | LookupType,LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive and required context; complete pages | Exact code first or unique exact Meaning; enabled/date/language/set applicability | Canonical FSM lookup code only; no new default | Complete invalid/inactive: invalid; multiple/conflicting: ambiguous; denied/unavailable/incomplete: blocked. No hard-coded domains or UI fallback. |
| resolve_third_party_name | Name-only third-party owner or supporting parent resolution | Exact name and supplied identifiers; requested/verified role, otherwise ask customer/supplier/both | core.fusion-api.rest-api-client GET customerAccountSitesLOV or suppliers under /fscmRestApi/resources/11.13.18.05; hubOrganizations under /crmRestApi/resources/11.13.18.05; ../references/third-party-name-validation.md | Canonical name/party number, role identity and contextual IDs; all pages per declared projection | One distinct exact party automatically; multiple require selection; verify requested role and all supplied constraints | Verified PartyNumber and owner-role evidence; parent-only for site; no create IDs | Unknown needed role: ask; no visible match: coverage-aware unresolved; failed/denied/incomplete/conflicting: blocked; no bypass or prerequisite creation. |
| resolve_third_party_setting_lookup | Supplied nonblank THIRD_PARTY/SITE rounding, inclusive and tax-classification fields | RoundingRuleCode: ZX_ROUNDING_RULE; RoundingLevelCode: ZX_ROUNDING_LEVEL; InclusiveTaxFlag: ZX_INCLUSIVE_TAX; TaxClassificationCode: ZX_WEB_EXP_TAX_CLASSIFICATIONS, ZX_INPUT_CLASSIFICATIONS, ZX_OUTPUT_CLASSIFICATIONS | core.fusion-api.apps-common.lookups read-only discovery and child reads through shared REST client; ../references/third-party-lookup-validation.md | LookupType,LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive and required context; all pages and classification types | Exact code first or unique Meaning; enabled/date/context applicability; retain multi-type provenance and ask on unresolved conflicts | Canonical code plus verified inclusive boolean/DAT mapping; no defaults | Invalid/inactive: invalid; ambiguous: ask selection/context; denied/unavailable/incomplete: blocked. No UI fallback or coercion. |
| resolve_third_party_site_name | THIRD_PARTY_SITE supplied site/parent names, before helper assessment | Canonical parent PartyNumber/PartyId, supplied PartyName, PartySiteName and any PartySiteNumber | GET /crmRestApi/resources/11.13.18.05/hubOrganizations/{PartyNumber}/child/Address through shared REST client; ../references/third-party-site-name-validation.md | AddressId,AddressNumber,PartySiteName,PartyId,PartyNumber,PartyName,Status,address context; all filtered pages | Exact names/numbers under verified parent; one site automatic, multiple require selection; verify TCA mapping | Canonical TCA PartySiteNumber; names are validation context, not payload fields | No visible match: unresolved; multiple: ask selection; denied/incomplete/conflicting/unsupported mapping: blocked. No UI or alternate identity substitution. |
| find_third_party_profile | THIRD_PARTY/SITE before create and after completed load | Exact PartyTypeCode, canonical PartyNumber and PartySiteNumber for a site | GET /fscmRestApi/resources/11.13.18.05/partyTaxProfiles | PartyTaxProfileId,PartyId,PartyTypeCode,PartyNumber,PartyName,PartySiteNumber,CustomerFlag,SupplierFlag,SiteFlag and every requested setting | Exact type and party; site also matches exact TCA site and parent. Use shared query escaping, stable predicates/projection, all pages and authorized target scope. A site profile PartyId is the site ID, not parent party ID. | Existing profile identity or verified absence; after load, owner/site and requested-setting comparison | Existing: skip without update. Authorized complete zero match plus independently verified owner: prepare create. Multiple, failed, forbidden or incomplete retrieval: block or Creation unverified after submission. |

Use core.fusion-api.rest-api-client with REST-Framework-Version: 9 and the
selected environment's OAuth host. Retain filters, request/provenance, retrieval
time and complete results. Never concatenate unescaped user values into q.
Independently verify the owning party/site through the selected owner workflow
or supplied verified same-target evidence; no universal live owner endpoint is
claimed. Do not treat zero PTP rows as owner existence evidence. Validate supplied
code/country settings through supported current target metadata/LOV evidence;
an internal VO or lookup type is not a callable URL. Missing applicable lookup
contracts remain attribute-validation gaps rather than invented values.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXPROFILE.FIND_PROFILE | decision | 3 | reference_lookup | missing->TAXPROFILE.ENFORCE_CREATE_SCOPE;all_exist->TAXPROFILE.ALREADY_EXISTS;unknown->TAXPROFILE.BLOCKED | TAXPROFILE.CHECK_PREREQUISITE | stop | REST THIRD_PARTY/SITE only; retain existing-row skips and continue only missing rows |

Sources: SRC-REST-PTP-GET; SRC-CODE-REST-PTP-ROW; SRC-CODE-REST-PTP-AM;
see ../references/third-party-rest.md for version and source boundaries.

## EBS business-group/enterprise crosswalk

Within the selected identity-validation workflow, use [Map EBS BusinessGroupId to Fusion EnterpriseId](../SKILL.md#map-ebs-businessgroupid-to-fusion-enterpriseid). Derive source BusinessGroupId from the source row or the exact PARTY_ID-to-EBS-ORGANIZATION_ID join. Resolve the target EnterpriseId from verified target BU evidence or one reviewed enterprise-crosswalk match. Require agreement with the target BU's enterprise and preserve provenance; never copy source IDs or choose among ambiguous matches automatically. The intake helper consumes source group values as identity evidence, not as business settings or raw target IDs. No new live lookup endpoint or mutation route is introduced by this mapping.

Automatically apply one verified EBS BusinessGroupId-to-Fusion EnterpriseId match from the active project’s environment-scoped reviewed crosswalk before requesting manual input. Check the recorded source/target context; a confirmed mapping may be reused without repeated confirmation while applicable. Persist newly verified mappings with provenance. Missing, ambiguous or conflicting mappings block the row and require correction/selection, skip or stop.

For name-only intake, use resolve_legal_entity_rest when no applicable verified unique mapping is available; ask for selection on multiple matches or corrected identity/evidence if unresolved. Treat the row as awaiting_input, not a failed Fusion call. If the user supplies the identifier, skip name-only preflight and retain that exact identifier; owning-LE existence and PTP existence are separate checks. Do not treat a verified missing PTP as a missing owning-party prerequisite.

For exact-identifier LE creates with verified zero exported profile rows, apply [Verified zero-row LE creation](../SKILL.md#verified-zero-row-le-creation) and `scripts/prepare_le_create.py`. Accept the documented empty-result CSV omission; do not ask for a PTP that does not yet exist. Use the genuine matched template for schema, retain raw absence evidence and keep owning-LE resolution deferred to the source-backed FSM import resolver. Data Loader Task Hook and exact-candidate approval remain required.

## Target enterprise field aliases

Accept `EnterpriseId`/`enterpriseId` or `business_group_id`/`BUSINESS_GROUP_ID`/`BusinessGroupId` from verified **target Fusion BU evidence** as the enterprise value, normalizing the field name to FSM `EnterpriseId`. If both aliases are populated they must agree; otherwise block the conflicting identity. Preserve the value and target-BU/environment provenance. This alias rule does not turn an EBS source BusinessGroupId into a verified target enterprise; retain the source-to-target crosswalk requirement. No alias adds EnterpriseId to the finBusinessUnitsLOV response or resolves a value that was not supplied/retrieved.

## Ignored BU/LE later-added gross flag

For BU and LE profiles, ignore the later-added gross-amount input (`TaxGrossNetFlag` / `TAX_GROSS_NET_FLAG`). Do not validate its value, default it, require create-support evidence for it or populate it in new import rows. Keep the original supplied value and this standing user omission policy in evidence. Preserve genuine FSM headers/metadata and existing target records; a genuine gross-amount column remains blank in newly prepared create rows. This rule does not change the third-party/site REST `TaxGrossNetFlagCode` contract. USER-BU-LE-IGNORE-GROSS-20261115.
