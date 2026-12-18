> **BOSS execution route:** Use the [existing common-core client procedure](../../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

> **Required policy:** Apply [Transaction Tax Identity and Duplicate Validation](../../ora-resource/ora_tax_identity_and_duplicate_validation.md) first. It supersedes any older statement in this file that waives Tax existence checks or defers exact-key duplicate detection to import. Stop when the relevant endpoint or key mapping is unverified.

# Manage Tax Statuses reference lookups

## Instance-resolved identity reads

For every create/update preflight, apply the parent Transaction Tax identity
policy's live assisted OpenAPI metadata procedure before the deployment-pinned examples
below. In one bounded assisted BOSS read pass, resolve these semantic resources from
the current `ora/erpCore/taxSetup` module and paginate every data response:

| Identity | Ordered resource candidates | Required logical-to-response fields | Exact server filter |
| --- | --- | --- | --- |
| Regime | `taxRegimes`, `taxRegimesView` | `regime_code: code`, `regime_id: id`, `start: effectiveFrom`, `end: effectiveTo` | Regime code |
| Subscription | `taxRegimeSubscriptionDetailsView`, then `taxRegimeSubscriptionDetails` only if its current schema provides all required fields | `regime_code: taxRegimeCode`, `subscriber: firstPartyOrganizationId`, `parent: parentFirstPartyOrganization.id`, `view: viewOptionsCode`, `start: effectiveFrom`, `end: effectiveTo` | Exact searchable regime code; compare owner locally |
| BU subscription option | `taxRegimeSubscriptionOptionsView` | `option_id: id`, `option_code: subscriptionOptionCode`, `enabled: enabledFlag`, `start: effectiveFrom`, `end: effectiveTo` | Exact nonzero option ID from the BU subscription |
| Parent Tax | `transactionTaxesView`, `transactionTaxes` | View: `tax_code: tax`, `regime_code: taxRegimeCode`, `owner_id: contentOwnerId`, `start: effectiveFrom`, `end: effectiveTo`; full collection uses `taxRegime.code` and `contentOwner.id` for regime/owner | Exact Tax code; compare regime/owner locally |
| Status identity | `taxStatusesView`, then `taxStatuses` when its live schema supplies all required key fields | `status_code: code`, `regime_code: taxRegimeCode`, `tax_code: tax`, `owner_id: contentOwnerId`, `start: effectiveFrom`, `end: effectiveTo`, `default_flag: defaultStatusFlag`, `default_start: defaultFlagEffectiveFrom` | Exact searchable Status code; compare regime, Tax, and owner locally |

Resolve each resource, GET path, response fields, and searchable filter through current target OpenAPI on every run. Resource candidates are ordered alternatives, not assumed equivalents: reject any candidate whose metadata lacks a required key or does not mark the exact filter field searchable. Do not infer absence from an incomplete page or missing identity field. Preserve owner, option, effectivity, and create/update rules below; historical deployment and view paths are not portable runtime inputs.

## CSV value precedence

Apply the task's [Explicit CSV values and validation prompts](../SKILL.md#explicit-csv-values-and-validation-prompts) rule. Preserve populated CSV business fields; use lookups to validate or derive only task-controlled identity/mapping fields, and apply defaults only to blank cells. Ask only about a specific failed validation or missing required value, with its row, field, supplied value, and evidence. Do not ask to reconfirm valid CSV data.


The FSM import hook, not a task-local REST write, resolves owner references. For an OU, it matches `BuName` and `EnterpriseId` against `BusinessUnitPVO` `BuAltKeyByName`. For a legal entity, it matches `LegalEntityIdentifier` against `LegalEntityP1` `LegalEntityAlternateKey`. It then resolves `ContentOwnerPartyId` plus `ContentOwnerPartyTypeCode` to `PartyTaxProfileId` through `PartyTaxProfileGenericPVO` `AltKey`. Missing BU or legal entity produces a row warning and skips that status row. [SRC-CODE-STATUS-AMIMPL, lines 818-950]

The BOSS Tax Regimes Business Object path, `code` filter, and `$limit` parameter below are from the user-provided API contract. Invoke each read-only BOSS GET through the existing `boss-rest_client.py` using the configured `boss_scope` OAuth flow and token cache. Do not depend on token reuse across separate calls. Never use the token relay or require a relay username/password, and never print, persist, or manually pass a bearer. [SRC-BOSS-TAX-REGIMES]

## Instance-resolved BOSS contracts for the identity chain

Use the existing common-core client call chain in the assisted metadata procedure with the selected module `ora/erpCore/taxSetup`. Resolve these semantic resources from live metadata before reading business rows:

| Identity | Ordered resource candidates | Exact searchable key | Required fields |
|---|---|---|---|
| Regime | `taxRegimes`, `taxRegimesView` | `code` | `code`, `effectiveFrom`, `effectiveTo` |
| Regime subscription | `taxRegimeSubscriptionDetailsView`, then `taxRegimeSubscriptionDetails` only if its schema carries the complete owner and regime identity | Regime code | `taxRegimeCode`, first-party organization ID, `parentFirstPartyOrganization.id`, view/subscription option, effective dates |
| Parent Tax | `transactionTaxesView`, `transactionTaxes` | Exact `tax` | `tax`, `taxRegime.code`, `contentOwner.id`, effective dates |
| Existing Status | `taxStatusesView`, `taxStatuses` | Exact `code` | `code`, `taxRegimeCode`, `tax`, `contentOwnerId`, effective dates and update fields as needed |

Declare logical-to-field mappings and exact-key conditions in the contract. The agent must verify the advertised GET route, local schema references, field availability, filter searchability, and pagination parameters before sending the request. Paginate every data result fully. If no candidate satisfies the contract, stop before ZIP creation and record the missing capability; do not use an inferred or deployment-pinned route as fallback. Use the same workflow run for regime, subscription, parent Tax, and Status receipts. Sanitize receipts to retain only contract metadata, row counts, exact identity outcomes, owner IDs, and dates needed for validation. Do not persist bearer tokens or unrelated business rows.

For this setup, compare the complete Status identity locally after filtering by exact code: Tax Regime Code + Tax + Tax Status Code + content owner. Zero exact composite matches selects create; one selects the restricted update path; multiple matches, incomplete pagination, or missing identity fields block before candidate creation. For GCO, confirm `contentOwner.id=-99` on the parent Tax and an effective regime-subscription root with both first-party IDs `-99`. The subscription detail view may omit configuration type; do not infer it from `viewOptionsCode` alone.

## Regime Subscription and BU Owner Validation

Resolve the regime-subscription resource through the current TaxSetup OpenAPI contract in the same BOSS read pass. Confirm field mappings for regime, first-party organization ID, parent ID, subscription option, view option, and effective dates. Match the exact regime and BU's resolved first-party organization/party tax profile ID to the subscription's first-party ID; require an effective subscription and supported option. Apply the user's owner rules: Common Configuration = GCO only; Common Configuration with Party Overrides = GCO or subscribed BU/Party; Party-Specific Configuration = subscribed BU/Party only. Reject mismatched BU/Party identities and disallowed GCO/BU/LE owners before load.

### Sanitized builder preflight receipt contract

`build_status_zip.py` requires `regime_subscription`, `tax_identity`, and `tax_status_search` objects in the same-run preflight receipt. `tax_identity` must include HTTP 200, `match_count: 1`, exact `query_code`, exact `regime_code`, `owner_type`, `owner_matches_request: true`, `identity_fields_verified: true`, `same_run_boss_reads: true`. The identity evidence must be derived from the verified parent-Tax resource selected by current assisted BOSS metadata procedure and match the subscription owner. Include only the minimum verification evidence (no token, authorization header, raw/full BOSS response, or unrelated customer records):

```json
{
  "verified": true,
  "environment_code": "<target environment code>",
  "workflow_run_id": "<current run id>",
  "source_id": "<sanitized BOSS receipt reference>",
  "regime_code": "<exact requested regime code>",
  "match_count": 1,
  "configuration_type": "COMMON | COMMON_WITH_PARTY_OVERRIDES | PARTY_SPECIFIC (required for OU/LE; optional for GCO with the exact verified -99/-99 root row)",
  "owner_type": "GCO | OU | LE",
  "owner_reference": "GCO or resolved owner profile identifier",
  "owner_allowed": true,
  "requested_date": "YYYY-MM-DD",
  "effective_from": "YYYY-MM-DD",
  "effective_to": "YYYY-MM-DD or empty for open-ended",
  "same_run_boss_reads": true,
  "first_party_org_id": "<matched BOSS subscriber profile ID; -99 for GCO>",
  "parent_first_party_org_id": "<matched BOSS parent profile ID; -99 for GCO>",
  "party_tax_profile_id": "<resolved profile ID, for Party owners>"
}
```

The top-level `regime` receipt must also include `effective_from` and `effective_to` (empty `effective_to` means open-ended). The requested status `effective_from`/`effective_to` period must be contained by both the regime and subscription intervals. An open-ended requested period is outside any finite regime/subscription end date. Tax is honored as user input; require an exact parent-Tax verification receipt. The status-code search runs only after this parent-Tax receipt passes and verifies the separate status unique key.

The builder rejects missing/unverified/ambiguous subscription evidence, a target or regime mismatch, a receipt from another workflow run, unsupported configuration types, an owner disallowed by the configuration, an ineffective subscription on the requested status date, and a Party profile ID that differs from the subscribed `FIRST_PTY_ORG_ID`. `COMMON` permits GCO only; `COMMON_WITH_PARTY_OVERRIDES` permits GCO/OU/LE; `PARTY_SPECIFIC` permits OU/LE. For OU, the `business_unit.party_tax_profile_id` must also equal the subscription's `first_party_org_id`.

The target-verified `taxRegimeSubscriptionDetailsView` contract may omit an explicit configuration-type field. When it does, a GCO request may proceed only if the same-run response contains exactly one effective root subscription with `FIRST_PTY_ORG_ID=-99` and `PARENT_FIRST_PTY_ORG_ID=-99`, and the sanitized receipt records `owner_type=GCO`, `owner_reference=GCO`, and `owner_allowed=true`. This is the path verified by the Manage Tax Statuses live GCO test. Do not infer GCO eligibility from `viewOptionsCode=VFC` alone. OU/LE requests still require an explicit supported configuration type and the matching first-party profile identity.

## Resolve BU Name to First-Party Organization ID

Use the BU identity chain rather than `PartyName`: resolve one exact BU name through `GET /crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits`, retaining `BusinessUnitId`, `FinancialsBusinessUnitId`, and `EnterpriseId`. In this target pod, `FinancialsBusinessUnitId` is null; query `GET /fscmRestApi/resources/11.13.18.05/partyTaxProfiles?q=PartyId=<BusinessUnitId>&fields=PartyId,PartyTaxProfileId,PartyTypeCode&onlyData=true`. Oracle's first-party organization view and target-pod responses confirm that the OU profile `PartyId` equals `BusinessUnitId` here. `PartyId` is queryable, while `PartyName` may be null for an OU. Require one exact profile where `PartyId` equals the resolved `BusinessUnitId`, `PartyTypeCode=OU`, and `PartyTaxProfileId` equals BOSS `FIRST_PTY_ORG_ID`. Treat `EnterpriseId` as the FSM owner value; it is not a substitute for `FIRST_PTY_ORG_ID`. Fail closed on missing `BusinessUnitId`, no/multiple profile rows, wrong party type, or unequal IDs, and confirm these identifier relationships in the target pod. [Oracle Business Units REST API](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-subscriptionbusinessunits-businessunitid-get.html), [Oracle Party Tax Profiles REST API](https://docs.oracle.com/en/cloud/saas/financials/25d/farfa/op-partytaxprofiles-get.html), [Oracle first-party organization view](https://docs.oracle.com/en/cloud/saas/financials/26b/oedmf/zxfirstpartyorgsmoacv-4203.html)

## Local Lookups

| Resolver | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|
| resolve_fsm_tax_status_owner | `ContentOwnerPartyTypeCode`; OU `BuName`,`EnterpriseId`; legal entity `LegalEntityIdentifier` | `TaxStatusServiceAMImpl.importData`, not a public endpoint | `BusinessUnitId`, `PartyId`, `PartyTaxProfileId` | Exact alternate-key lookup in the relevant PVO; GCO falls back to owner ID `-99` | `ContentOwnerId` internally | A missing BU or legal entity skips the row with a warning; resolve exact BU ownership before import and stop on any collision |

## Live Lookups

| Resolver | Runs When | Lookup Source Values | Service Path or URL | Query or Match Rule | Fields to Request | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| lookup_tax_regime_by_code | Every status candidate before ZIP creation | Exact user-supplied `TaxRegimeCode`; target environment | assisted BOSS metadata procedure with resource candidates `taxRegimes` then `taxRegimesView` | Resolve the current target’s advertised GET path, exact searchable `code` filter, required effective-date fields, and complete pagination. Record the sanitized result in the same workflow run as other reads. | Exact regime identity and effective interval | Verified regime and interval; no candidate field is changed | Missing, mismatched, ambiguous, malformed, unauthorized, unavailable, or date-incompatible result blocks ZIP construction. Never create the regime or substitute another code. |
| lookup_tax_status_by_composite | Before every status candidate ZIP | Exact Status code, regime code, Tax code, target environment, owner | assisted BOSS metadata procedure with resource candidates `taxStatusesView` then `taxStatuses` | Resolve the exact searchable code field and all identity fields from current OpenAPI; paginate every page, then compare regime + Tax + Status code + owner locally. Keep the same-run contract receipt. | Status code and returned regime, Tax, and owner keys | Exact composite disposition: create when absent; update when exactly one match exists | Zero composite matches routes to create after complete pagination; one exact match routes to update only the four permitted fields above; multiple matches, incomplete pages, missing identity fields, auth/transport failure, or malformed output block. |
| validate_status_translation_template | When creating GCO Status translations | Same-task Status template, exact Tax/Status composite, Language and SourceLang | Exact same-task `ZX_TAX_STATUS_TRANSLATION.csv` member and package metadata | Validate all 13 headers, exact parent key linkage, one translation per Status, and Language/SourceLang values before preview. | Serialized translation rows linked to the eight candidate Status rows | Passed local structure and linkage validation | Stop before preview on missing member, header mismatch, duplicate/orphan translation, or inconsistent parent key. |
| honor_user_supplied_tax | Every status candidate | User-supplied Tax code | assisted BOSS metadata procedure with resource candidates `transactionTaxesView` then `transactionTaxes` | Resolve the exact searchable Tax field and the returned regime/owner fields from live OpenAPI; complete pagination, then verify exact Tax, `taxRegime.code`, and `contentOwner.id`. | User exact Tax value | Candidate `Tax` value | Block ZIP creation unless exactly one parent Tax is verified for the requested regime and owner. |
| lookup_regime_subscription_for_owner | Every status candidate for a regime setup | Exact regime, owner class, BU name when BU is subscriber | assisted BOSS metadata procedure with resource candidate `taxRegimeSubscriptionDetailsView`; permit the root collection only if its live schema contains every required identity field | Resolve exact searchable regime filter, first-party and parent identity, view/option, and effective dates; paginate fully. GCO is first-party `-99` and parent first-party `-99`. Apply the approved Common, Common with Party Overrides, and Party-Specific owner rules. | Effective subscription and owner eligibility | Required `regime_subscription` object in sanitized preflight receipt | Stop before ZIP creation on absent/incomplete receipt, no match, wrong BU/Party, disallowed owner, ambiguous option, wrong workflow run/target/regime, or ineffective subscription. |
| lookup_first_party_org_id_by_bu_name | Whenever a BU/Party is the selected owner or subscriber | Exact BU name and `BusinessUnitId` from the exact `subscriptionBusinessUnits` row | `GET /crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits` then `GET /fscmRestApi/resources/11.13.18.05/partyTaxProfiles?q=PartyId=<BusinessUnitId>&fields=PartyId,PartyTaxProfileId,PartyTypeCode&onlyData=true` | Require exactly one BU; require one PTP row with `PartyId=BusinessUnitId`, `PartyTypeCode=OU`, and `PartyTaxProfileId=FIRST_PTY_ORG_ID` from BOSS. Do not match by `PartyName`, which may be null. | Verified BU name, EnterpriseId, and first-party profile ID | Resolved profile ID plus sanitized lookup evidence | Block on missing/mismatched BusinessUnitId, no/multiple profile rows, wrong type, ID mismatch, or unconfirmed target-pod mapping. |
| lookup_enterprise_id_business_unit | Every new or updated status whose owner is a business unit/OU | Exact BU name; target Fusion environment; Financials BU ID when available | `GET /crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits` using the shared Fusion OAuth client | Query exact `Name`; require exactly one exact-name row. If `FinancialsBusinessUnitId` is available, compare it with the known Financials BU ID. Compare any user-supplied EnterpriseId with the returned value. | `BusinessUnitId`, `Name`, `EnterpriseId`, `FinancialsBusinessUnitId` | `Name` -> `BuName`; `EnterpriseId` -> `EnterpriseId`; retain the CRM BU ID and Financials BU ID only as verification evidence | Stop if no exact match, multiple matches, missing EnterpriseId, a supplied ID mismatch, or a known Financials BU ID mismatch. Ask the user to disambiguate or resolve access; never substitute `BusinessUnitId`. |

Oracle documents `EnterpriseId` as a read-only, queryable field on `subscriptionBusinessUnits`, and `FinancialsBusinessUnitId` as the field linking the record to its Financials BU. The Financials `finBusinessUnitsLOV` resource does not expose EnterpriseId in its documented response. This live lookup resolves owner metadata only; it does not validate tax-status import acceptance. [SRC-REST-SUBSCRIPTION-BU; SRC-REST-FIN-BU-LOV]

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTS.REGIME_LOOKUP | step | 2 | reference_lookup | found->MTS.SUBSCRIPTION;not_found->MTS.ERROR;blocked->MTS.ERROR | MTS.INPUT | stop | Resolve the regime resource and exact searchable `code` field through current TaxSetup OpenAPI using the shared BOSS contract client; require one exact match, retain its interval, and complete pagination in the same workflow run as dependent reads. |
| MTS.PARENT_TAX | step | 4 | reference_lookup | found->MTS.STATUS_LOOKUP;missing->MTS.ERROR;mismatch->MTS.ERROR;ambiguous->MTS.ERROR | MTS.SUBSCRIPTION | stop | Resolve the parent Tax by its exact searchable code through current TaxSetup OpenAPI; verify returned `taxRegime.code` and `contentOwner.id` against the requested regime and selected owner before Status lookup. |
| MTS.STATUS_LOOKUP | step | 5 | reference_lookup | absent->MTS.BU_LOOKUP;exists->MTS.BU_LOOKUP;ambiguous->MTS.ERROR;incomplete->MTS.ERROR | MTS.PARENT_TAX | stop | Search exact status key and paginate fully. Absence selects create; one exact existing match selects the restricted update path. Continue through the owner check before defaults; GCO takes its not-applicable outcome. Multiple matches or unresolved response mapping block. |
| MTS.SUBSCRIPTION | step | 3 | reference_lookup | allowed->MTS.PARENT_TAX;unresolved->MTS.ERROR;missing->MTS.ERROR;mismatch->MTS.ERROR | MTS.REGIME_LOOKUP | stop | Resolve the subscription resource and required owner/date fields through current TaxSetup OpenAPI in the same assisted BOSS metadata read pass; verify subscription, owner eligibility, and date containment with complete pagination. |
| MTS.BU_LOOKUP | step | 6 | reference_lookup | found->MTS.DEFAULT;not_applicable->MTS.DEFAULT;blocked->MTS.ERROR | MTS.SUBSCRIPTION | stop | For OU/BU ownership, resolve EnterpriseId and first-party profile ID using the exact BU name via approved REST lookup; never substitute BusinessUnitId. For GCO, keep BU/party owner fields empty; apply the subscription's global-owner mapping. |
