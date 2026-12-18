# Manage Tax Regimes reference lookups

## CSV value precedence

Apply the task's [Explicit CSV values and validation prompts](../SKILL.md#explicit-csv-values-and-validation-prompts) rule. Preserve populated CSV business fields; use lookups to validate or derive only task-controlled identity/mapping fields, and apply defaults only to blank cells. Ask only about a specific failed validation or missing required value, with its row, field, supplied value, and evidence. Do not ask to reconfirm valid CSV data.


## BOSS authentication contract

Use the shared BOSS REST client for every BOSS lookup in this task:

```bash
python3 core/fusion-api/rest-api-client/scripts/boss-rest_client.py \
  '<BOSS endpoint under /api/boss>' \
  --query '<query-key>=<query-value>'
```

The BOSS client obtains its token through the shared OAuth configuration using `boss_scope` from `core/auth/fusionEnv.properties`, reusing the matching OAuth token cache or running the shared OAuth login when required. Do not pass `--token-relay-username` or use `/api/rwdtools/tokenrelay` for this workflow; its BOSS relay password/Keychain fallback is not needed for the approved lookups here. The shared client still enforces the configured target origin and BOSS path rules. Send exact, bounded GET lookups and paginate until `hasMore=false` whenever the lookup contract requires a complete result.

## Create lookup contract

The create builder consumes the same-task template/spec ZIP and sanitized target-environment lookup snapshots. It does not read a populated setup-data export. `--lookups` must identify the target environment and contain country defaults, currencies, and territories; geographies is an optional compatibility array. The routed read-only REST client obtains these snapshots; the local builder makes no Fusion calls.

Use `/api/boss/data/objects/ora/erpCore/taxSetup/v1/...` for the declared BOSS tax-setup reads. The deployment-free `v1` alias resolves in the configured instance; historical numeric deployment IDs do not transfer between instances. The selected instance's resource-level OpenAPI advertises `GET /taxRegimes`, exact-filter and pagination parameters, and a searchable `code` field with `name`, `country`, and effectivity fields. It does not advertise a `taxRegimeDetail` view through this alias. The same instance advertises a GET on the base `taxRegimeSubscriptionDetails` resource with regime code, owner, option, view, and effectivity fields; use that base resource for post-import readback. Use the base `taxRegimes` resource for the exact-code and country discovery checks. If the alias or a required resource is unavailable, record the target response and stop the dependent candidate. Preserve exact-code filters and complete pagination.

- Regime existence and country discovery: use the approved complete BOSS `taxRegimes` resource. Existing rows are for duplicate prevention and user choice, never as create-value templates.
- Country/geography: resolve exact enabled, non-obsolete country through `territoriesLOV`. Do not gate country-only FSM candidates on `geographiesLOV`; it can return no accessible rows without proving missing country setup. The territory lookup validates country identity; for country-level create, serialize only `CountryCode` and `CountryOrGroupCode=COUNTRY`. Keep `Geography*` CSV columns blank unless an approved field-level mapping explicitly requires them. A finer selected level needs its own confirmed mapping.
- Currency/precision/MAU: use one enabled exact currency for the confirmed country through `currenciesLOV`; preserve explicit user values, reject values above currency, and confirm lower values before preserving them. Derive an omitted member of the pair from the exact currency value returned and the user-confirmed pairing rule (Precision=2 -> MAU=0.01; MAU=0.05 -> Precision=2). If neither value is available, ask. No existing-regime fallback.
- Rounding: preserve an explicit user value. Otherwise use one returned `countryTaxDefaultControls` value, then the reviewed RI `NEAREST` fallback only when a successful read returns no rounding value. An access denial does not establish a blank country default; request an explicit rounding choice or stop.
- BU identity: resolve an exact BU name through `subscriptionBusinessUnits` first; if it has no exact row, use active `finBusinessUnitsLOV` as the BU-ID fallback. Resolve the OU `PartyTaxProfileId` from `partyTaxProfiles` using the resolved BU ID. Resolve EnterpriseId from the subscription response/item when available; otherwise use `contractBusinessUnits.BusinessGroupId` only under the confirmed BusinessGroupId=EnterpriseId mapping. If no REST source provides EnterpriseId, ask the user for that value only and record its provenance. Never ask for or copy user-supplied BU/PTP IDs. IDs are re-derived on every run and never embedded in reusable mappings.
- Legal Entity identity for a `FIRST_PARTY` owner: query `/fscmRestApi/resources/11.13.18.05/legalEntitiesLOV` through the shared Fusion REST client with `q=Name='<exact supplied LE name>'`, `fields=Name,LegalEntityId,LegalEntityIdentifier,PartyId,EffectiveFrom,EffectiveTo`, and `onlyData=true`. Follow pagination to completion. Require one exact-name, active Legal Entity with a nonblank `LegalEntityIdentifier` and `PartyId`; zero or multiple active matches block the row. Query `partyTaxProfiles` by that returned `PartyId` with `fields=PartyId,PartyTaxProfileId,PartyTypeCode` and `onlyData=true`; require one matching `FIRST_PARTY` profile. Bind the task CSV's `LegalEntityIdentifier` to the resolved target value and use the PTP ID only for identity reconciliation/readback. Do not copy the source Legal Entity ID or PTP ID. Oracle documents the [Legal Entity collection](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html) and [party tax profiles](https://docs.oracle.com/en/cloud/saas/financials/25d/farfa/op-partytaxprofiles-get.html). If the target lacks the exact Legal Entity or profile, stop; do not substitute a similarly named party.
- Translation language/source-language: use confirmed codes; do not copy language rows from another regime.
- Subscription options and child views: use the documented create mapping for the confirmed configuration. If a requested option lacks a field contract, stop that branch and add source-backed mapping. Do not fetch current setup data as a substitute.

Historical populated exports and nonproduction imports are evidence used to author mappings. They are not runtime creation prerequisites. Create verification uses approved REST readback and reports any unexposed fields; a populated data export is reserved for a supported Update.

## Legal Entity lookup verification (2026-11-04)

In a controlled nonproduction target, the exact-name `legalEntitiesLOV` query for the requested Legal Entity returned one active record with a nonblank `LegalEntityIdentifier` and `PartyId`; the subsequent `partyTaxProfiles` query by that PartyId returned one `FIRST_PARTY` profile. This verifies the read-only LE identity chain for this target and source name. The target identifiers belong in the live candidate mapping only, not in reusable guidance or persisted project diagnostics. The earlier exact-name `partyTaxProfiles` query alone returned unrelated third-party profiles, so resolve the LE PartyId first.

## REST lookup check (2026-10-23)

The user supplied the BOSS business-object path `/api/boss/data/objects/ora/erpCore/taxSetup/v1/countryTaxDefaultControls`. On 2026-10-23, the shared BOSS REST client returned HTTP 200 for the `IN` collection filter and its detail item. It returned `countryCode=IN`, territory IN, and catalog/id metadata, but no `roundingRuleCode`. This confirms the object is reachable, not that this object exposes the table's rounding value. If no country rounding value is exposed, the local builder uses the reviewed RI `create_regimes` fallback `NEAREST`; it labels that value as RI-sourced rather than country-specific.

The requested BOSS path was queried through the approved BOSS client; no guessed alternate path was used. A field-level source for the country-specific rounding value is still needed to override the RI fallback.

The user-specified `currenciesLOV` collection filtered to `IssuingTerritoryCode='IN'` and its INR detail returned one enabled INR currency with `Precision=2`, `CurrencyFlag=Y`, and no active-date bounds; the response omitted `MinimumAccountableUnit`. Under the user-confirmed paired derivation, Precision=2 yields MAU=0.01. This is a rule-derived value, not a value copied from another regime or task. `ActiveDate` as a top-level query parameter returned HTTP 400 (“cannot be used in this context”), so record that failure and use returned active-date fields rather than claiming an as-of filter. Territory detail returned `TerritoryCode=IN`, `TerritoryShortName=India`, `EnabledFlag=Y`, and `ObsoleteFlag=N`.

## Successful subscription readback (2026-10-26)

The successful FSM candidate contained a root regime, translations, one GCO default, the selected reference regime's first-party usage rows, one BU usage row, one BU subscription, and two nested BU detail rows. BOSS REST returned HTTP 200 and showed the regime plus the GCO default and both BU detail views. This was a root-inclusive import against an existing regime; it does not establish an independent subscription-only package contract. The BU view did not expose every CSV attribute, so disclose that post-create verification limit.

Use these approved read-only routes after a successful import:

- Regime: `GET /api/boss/data/objects/ora/erpCore/taxSetup/v1/taxRegimes`, filter exact `code`, limit one.
- Subscription details: `GET /api/boss/data/objects/ora/erpCore/taxSetup/v1/taxRegimeSubscriptionDetails`, filter exact `taxRegimeCode`; paginate until `hasMore=false`. Check the returned regime, first-party organization, parent first-party organization, view code, subscription option when present, and effective dates.
- BU identity resolver order: (1) query `GET /crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits` by exact BU `Name`; require one exact active match and retain `BusinessUnitId`, `EnterpriseId`, and `FinancialsBusinessUnitId` when returned ([Oracle collection](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-subscriptionbusinessunits-get.html), [item](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-subscriptionbusinessunits-businessunitid-get.html)); (2) only if there is no exact subscription row, query `GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV` by exact `BusinessUnitName`, require one active exact match, and use its returned `BusinessUnitId` ([Oracle LOV](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-finbusinessunitslov-get.html)); if both sources return a BU ID, require agreement. (3) If neither REST source returns an exact BU, an explicitly user-identified target query-result mapping containing BU name and BU ID may supply the BU ID; collapse duplicate identical rows, but stop if the same exact name maps to multiple distinct IDs. Record the query source and mapping provenance. (4) Query `GET /fscmRestApi/resources/11.13.18.05/partyTaxProfiles?q=PartyId=<BusinessUnitId>&fields=PartyId,PartyTaxProfileId,PartyTypeCode&onlyData=true`; require exactly one profile with matching PartyId and `PartyTypeCode=OU`, then reconcile its PTP ID with the BOSS BU-level first-party ID when available ([Oracle resource](https://docs.oracle.com/en/cloud/saas/financials/25d/farfa/op-partytaxprofiles-get.html)). (5) If EnterpriseId is absent from subscription collection/item, query `GET /fscmRestApi/resources/11.13.18.05/contractBusinessUnits` by exact `BuId`; use returned `BusinessGroupId` as EnterpriseId only under the confirmed mapping ([Oracle resource](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-contractbusinessunits-get.html)). If that value is still unavailable, use BusinessGroupId from an explicitly user-identified exact target query-result mapping for the resolved BU, if provided; otherwise ask the user for EnterpriseId/BusinessGroupId and record its provenance. Stop the BU branch if BU ID or OU PTP identity remains missing, ambiguous, inactive, or inconsistent.

These REST reads verify the regime and subscription relationships. If they do not expose all CSV values or child objects after Create, report those unverified fields rather than exporting populated setup data. Persist only sanitized evidence; never store authorization codes or tokens.

For local candidate preflight, sanitize exact regime results into the lookup snapshot's optional `regimes` array with `code`, `name`, `effective_from`, and `effective_to` fields, preserving null end dates. When `ParentRegimeCode` is supplied, the builder requires one exact parent row with a valid effective start and checks that the child interval falls inside the parent's interval. When a root code is already present in the exact snapshot, Create candidate generation stops before ZIP output. The explicit `--existing-regime-update` route requires a complete exact snapshot, exactly one matching root, and a matching effective start date; do not use it for general root-field updates. Do not use a partial or paginated discovery result as a complete exact lookup.

## Country geography lookup and Address Geography fallback

Use this ordered read-only resolver when the user requests a country-geography
check or diagnosis. Country-only FSM candidate preparation still validates the
country through `territoriesLOV`; it does not require either geography resource.
A failed or unresolved diagnostic must be reported separately and must not be
turned into a new country-only creation gate. Non-country regime scopes remain
unsupported by this task.

1. Resolve the exact enabled/non-obsolete territory and its country code/name.
   Use `core.fusion-api.rest-api-client/scripts/fusion_rest_client.py`, the selected
   environment properties and standard OAuth scope, with `REST-Framework-Version: 9`.
   Confirm the primary `geographiesLOV` filter/field contract in the target. Run
   its supported exact-name/country lookup and complete matching-scope pagination.
   A valid exact match completes the check without a fallback call. Only HTTP
   success with a complete valid response and no matching rows enters step 2.
   Auth/API/transport errors, ignored filters, incomplete pagination, conflicting
   identity or ambiguity are unresolved results, not permission to fall back.
2. Confirm `GET /crmRestApi/resources/11.13.18.05/addressGeographies/describe`
   in the same environment before first use. Require readable/queryable identity
   and name fields needed by the lookup; do not guess fields absent from Describe.
   Then call `GET /crmRestApi/resources/11.13.18.05/addressGeographies` with a
   target-supported exact `q` on `GeographyValue`, using the resolved country name.
   Request `GeographyId,GeographyIdentifierId,GeographyValue,GeographyType,CountryCode,IdentifierType,PrimaryGeographyFlag,StartDate,EndDate`,
   `onlyData=true`, bounded `limit` and `offset`; complete pagination until
   `hasMore=false`. Do not reuse the primary resource's date query parameters
   unless Address Geography metadata verifies them.
3. Compare returned `CountryCode` with the resolved territory, require actual
   `GeographyType=COUNTRY`, a primary NAME identifier, and validity covering the
   requested date under target-confirmed date semantics. Use `GeographyId` as
   geography identity; `GeographyIdentifierId` identifies the identifier row.
   Names are in `GeographyValue`, not `GeographyName`. Do not require the primary
   LOV's `GeographyUse=MASTER_REF` field on this different resource. Multiple
   valid candidates, contradictory identity/date fields, no match in both
   sources, malformed data or a failed request leave the diagnostic unresolved;
   report the evidence without selecting the first row or creating geography.
4. Record the chosen resource, filter, page completion and identity/date evidence
   in the active private project workspace. Keep all `Geography*` regime CSV
   fields blank; this lookup adds no import columns and changes no setup.

A read-only PNTIFCOQY check on 30 November 2026 confirmed both Describe and the
Address Geography query below returned HTTP 200. It returned one primary NAME
record with country US, type COUNTRY and validity covering 1 January 2001,
while the unfiltered `geographiesLOV` response was empty. This is target-specific
evidence; confirm metadata and results afresh in another instance.

```http
GET /crmRestApi/resources/11.13.18.05/addressGeographies?q=GeographyValue='United States'&onlyData=true&limit=100&offset=0
```

## Live Lookups

Country-only FSM preparation does not require a `geographiesLOV` request or row.
The following historical geography-date interpretation applies only when a separately
authorized, mapped geography workflow requires that resource; it is not a country-level gate.

For `geographiesLOV` activity checks, use `StartDate`/`EndDate` (or their
uppercase equivalents) as the geography validity interval. The returned
`EffectiveStartDate`/`EffectiveEndDate` describe the record's effective dates;
use them only when the corresponding geography validity bound is absent.
Do not replace source regime dates with later record-version dates. The
[current canonical Oracle resource documentation](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-geographieslov-get.html)
distinguishes these fields. Checked on 2026-11-24: the canonical topic was
available; explicit 26D and 27A URLs were inaccessible, so a release-specific
documentation version could not be confirmed for this topic.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| regime_existence_and_country_discovery | Before create | Code/country | BOSS `taxRegimes` | Code, name, country, effectivity | Complete exact-code or paginated country match | Duplicate check and user choice | Stop ambiguous/incomplete read |
| country_rounding_lookup | Rounding omitted | CountryCode | BOSS `countryTaxDefaultControls` | countryCode, roundingRuleCode | Unique exact country | RoundingRuleCode | Use reviewed RI `NEAREST` fallback |
| currency_details_lookup | Currency/precision/MAU omitted | CountryCode | `/fscmRestApi/resources/11.13.18.05/currenciesLOV` | Code, territory, enabled/currency flags, precision, MAU | One active country currency | Currency plus exact returned values and paired derivation for an omitted companion | Stop on ambiguity, higher-than-currency supplied values, or when neither pair member is available |
| geography_resolution | Country or finer geography selected | Country and selected level | `territoriesLOV` for country-only FSM; `geographiesLOV` only for a separately mapped geography scope | Country code and enabled/non-obsolete status | Unique exact territory match for country-level FSM | CountryCode and `CountryOrGroupCode=COUNTRY`; no Geography* values | Stop missing/ambiguous territory identity or unmapped finer level |
| resolve_bu_tax_profile_identity | BU-scoped create | Exact BU name | `subscriptionBusinessUnits`; fallback `finBusinessUnitsLOV`; `partyTaxProfiles`; `contractBusinessUnits` for BusinessGroupId; exact target query-result mapping only as BU-ID/BusinessGroupId fallback | BusinessUnitId, EnterpriseId/BusinessGroupId, PartyTaxProfileId, PartyTypeCode, active status | One exact active BU; matching OU profile; source IDs agree; mapping evidence unambiguous | Fresh BU/PTP IDs; EnterpriseId from REST or user input with provenance | Stop missing/ambiguous/inconsistent BU or PTP; ask user only for EnterpriseId when REST cannot derive it |
| resolve_le_tax_profile_identity | FIRST_PARTY LE-scoped create | Exact LE name | `legalEntitiesLOV` exact-name query, then `partyTaxProfiles` by returned PartyId | Name, LegalEntityId, LegalEntityIdentifier, PartyId, effective dates, PartyTaxProfileId, PartyTypeCode | One exact active LE and one matching FIRST_PARTY PTP | Fresh target LegalEntityIdentifier; PTP ID for reconciliation | Stop on zero/multiple active LEs, blank identifier, or absent/mismatched PTP |
| verify_regime_subscription | After import | Exact regime code | BOSS `taxRegimeSubscriptionDetails` | Owner, view, option, parent, dates | Complete exact regime read | Verified requested subscription | Stop on mismatch; no automatic retry |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| create_translation_mapping | New regime needs translations | Confirmed language pair and template | Require codes and bind new root | New name and language rows | Block missing language contract; no clone |
| create_subscription_mapping | New regime needs GCO/BU/LE rows | Documented create mapping and fresh BU identity | Exactly one GCO plus complete selected child set | New owner, option, views, bindings, dates | Block unsupported mapping; no clone |
| canonical_regime_root_key | Child row created | New candidate root | Match one canonical TaxRegimeCode | Parent binding | Block missing/ambiguous root |

## Complete subscriber and parent mapping

Use the shared subscription-owner table for GCO, OU/BU and FIRST_PARTY/LE.
Resolve parent and subscriber independently and copy all four usage-key columns,
including the LE identifier, into subscription/detail parent prefixes. LE detail
rows carry FirstPtyLegalEntityIdentifier and ParentPtyLegalEntityIdentifier;
FIRST_PARTY usage rows carry LegalEntityIdentifier. GCO goes to the mandatory
root detail rather than an invented BU. Never require a matching BU or BU
EnterpriseId for an LE. Eligibility and effective dates are checked against the
exact selected subscription, not historical test cases. The generic package
builder already binds LE usage keys; the local shared owner helper produces the
correct carriers for new rows. The 26D legalEntitiesLOV contract was verified on
2026-11-24; the 26D partyTaxProfiles documentation page was inaccessible, so the
older linked 25D reference remains an explicit documentation gap, not a ban on
LE mappings. Current-instance metadata must verify that resource before use.
