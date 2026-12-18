# Manage Tax Regimes input validation

## Defaults never replace supplied configuration

Treat defaults as fill-only values for blank or omitted fields. Preserve a supplied, supported value even when it differs from the default; do not classify the difference alone as a failure or skip the setup. If a specific task validation or Fusion error rejects the supplied value, name the exact field, show the supplied value and evidence, and ask whether to override that field with the proposed value and continue. Do not silently rewrite fields or make skipping the object the default option.


## Explicit CSV values and validation prompts

Treat every populated business-data cell in a user-provided CSV as an explicit user value for that field. Preserve it in the matching task column, including codes, names, subscription options, flags, view rows, effective dates/end dates, language, precision, percentages, and other supplied business fields. Do not replace it with a screenshot value, task default, target default, recommendation, or value inferred from another field. Resolve target-owned identifiers and required serialization mappings only through this task's declared workflow; those lookups validate or map identity and do not authorize changing supplied business data. Apply a documented default only to a blank or omitted cell.

Ask the user about a supplied value only when a specific validation finds it missing where required, malformed, unsupported, ambiguous, conflicting, or incompatible with a documented task rule. State the file/row/column, supplied value, failed rule, and evidence, then ask only for the needed correction or disposition. Do not ask the user to reconfirm a valid CSV value because it differs from a default or target profile. Never silently coerce, discard, or substitute a supplied value. If a task permits a user-authorized validation override, preserve the value and record the override; otherwise block that field until corrected. Questions about adding a separate parent/setup object are scope decisions: when the requested CSV/operation already includes that object, do not ask again whether to include it or ask the user to repeat its values.


The package has nine CSV members plus `ASM_SETUP_CSV_METADATA.xml`. `ZX_TAX_REGIME.csv` is the root regime entity; other CSVs represent translations, regime usage/subscriptions, BU tax profiles, GCO subscriptions, and service subscription details/exclusions. The template is an empty schema. Preserve exact member names, header order, metadata XML, and empty header-only members. The official [Tax Regimes guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/tax-regimes.html), [Rapid Implementation overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/overview-of-define-taxes-for-rapid-implementation.html), [Manage Tax Regimes example](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/example-of-creating-a-tax-regime-using-the-manage-tax-regimes.html), and [Tax Configuration Workbook](https://docs.oracle.com/en/cloud/saas/financials/26d/facsf/tax-configuration-workbook.html#s20034975) describe product behavior; exact import mappings still require source/loader evidence. [same-task template ZIP; `tax-regimes-source-evidence.json`]

## Supplied guide operation mapping

| Guide operation | Guide inputs | Candidate mapping | Current support |
|---|---|---|---|
| Create Tax Regime | Uppercase code (max 30), name (max 80), exact country name or two-letter code (max 80), valid start date | `TaxRegimeCode`, `TaxRegimeName`, resolved `CountryCode`, `EffectiveFrom` in `ZX_TAX_REGIME.csv` | Candidate generation supported; country lookup requires an enabled/non-obsolete territory snapshot; FSM acceptance still needs preview/import/readback |
| Search / select Tax Regime | At least one of country name or code; optional name and as-of date | Read the deployment-free base `taxRegimes` resource through the approved BOSS REST client. For a known code, filter by exact `code`; for country discovery, read the complete paginated resource and match `country.territoryCode` locally. Use returned name and effective dates for user choice. | REST candidate discovery is supported as a read-only workflow outside the ZIP builder. If the code is omitted, show every relevant exact-country regime and ask which to use or whether to create one. If a supplied code has no exact match, preserve it and continue with its creation when that is in scope; otherwise ask only whether to add that parent. Never use an export to prove existence/absence or substitute another code. The builder does not perform search. As-of-date inclusivity semantics still require confirmation. |
| General root-field Update Tax Regime | Code identifier, country name, end date | Candidate target: exact root row by `TaxRegimeCode`, validate country, set `EffectiveTo` | Not supported as a general root-field update; no field-level FSM allowlist or write REST operation is established. Do not mutate a populated export or guess an update route. The separately documented root-inclusive BU/LE subscription-addition pattern is limited to that operation. |

## Required groups

| Requirement | Evidence and handling | Status |
|---|---|---|
| Task identity | Metadata `ObjectShortName` must equal `ZX_MANAGE_TAX_REGIMES`; preserve template's metadata XML verbatim. | Confirmed |
| Root regime row | Require at least one user-provided `ZX_TAX_REGIME.csv` row to generate a candidate. This is a builder guard, not proof of Fusion importer requiredness. | Builder policy |
| UI required fields | Screenshot and supplied Manage Tax Regimes Skill Guide require code, name, country, and start date. Guide constraints: code is already uppercase and at most 30 characters; name at most 80; country is an exact name or two-letter code at most 80; start date must parse in the target Fusion date format. Repository policy defaults an omitted setup name to the exact code. Map root values to `TaxRegimeCode`, `TaxRegimeName`, `CountryCode`, and `EffectiveFrom`. Do not silently uppercase or truncate. | Mapping/import accepted for the tested country profile; retain per-candidate Data Loader preview |
| Dates | `EffectiveFrom` and `EffectiveTo` are root headers; serialize confirmed dates as `YYYY/MM/DD`. | Create mapping; validate the requested interval |
| Regime level / geography | Map a confirmed country regime to `CountryOrGroupCode=COUNTRY` and resolved `CountryCode`; validate country identity through the exact enabled/non-obsolete territory. Do not require a master-geography LOV row for country-only FSM preparation. Do not populate any `Geography*` CSV value from those lookup rows. Other levels need their own field-level mapping. | Country mapping supported; geography lookup values are validation-only |
| Display name and translation | Root `TaxRegimeName`; child `ZX_TAX_REGIME.TaxRegimeCode`, `Language`, `SourceLang`, `TaxRegimeName`. Require a confirmed language pair, never clone one. | Template and tested import establish the columns |
| Parent / grouping | `ParentRegimeCode` is optional. Resolve a supplied parent through the approved exact-key regime REST read; leave blank otherwise. Pass sanitized exact regime rows in the `regimes` array of the lookup snapshot when a parent is supplied. The builder requires one exact parent match, checks the child interval is within the parent's effective interval, and rejects a root code already present in that exact snapshot. | No data export |
| Root controls | Use the reviewed create profile mapping or explicit values for every root control named in `ora_defaulting_rules.md`. | Missing values block |
| Currency precision, MAU, and rounding | Resolve the exact current currency. Preserve explicit precision/MAU values; reject any supplied value greater than its corresponding currency value; confirm a lower supplied value, then preserve and record it. Derive omitted precision/MAU from the exact currency pair, including the paired rule when the response returns only one. If neither is available, ask. Derive rounding from an explicit value, unique country default, or reviewed RI fallback. | Do not copy precision/MAU from another regime or task |
| GCO and subscription details | Every Country-level regime requires one GCO row with `FirstPtyOrgId=-99` and `ParentFirstPtyOrgId=-99`. For BU scope, preserve user-supplied business values and include the corresponding usage, subscription, and required child detail rows. Resolve BU ID by exact name through `subscriptionBusinessUnits`, falling back to active `finBusinessUnitsLOV` only when no exact subscription row exists. If both REST lookups miss, accept an explicitly identified target query-result mapping only when exact BU name-to-ID mapping is unambiguous; collapse duplicate identical rows and stop on distinct IDs. Resolve PTP ID through the matching OU profile in `partyTaxProfiles`. Resolve EnterpriseId from subscription REST or `contractBusinessUnits.BusinessGroupId` when the confirmed mapping applies. If REST cannot derive EnterpriseId, use BusinessGroupId from the exact target query-result mapping when supplied; otherwise ask the user for EnterpriseId/BusinessGroupId only and record its source. Missing or ambiguous BU/PTP identity blocks the BU branch. | Incorrect GCO IDs, missing BU details, unresolved identity, or unmappable/contradictory user values block |
| Other subscription/profile rows | Include only when requested and covered by a separate field contract. | Otherwise header-only |

## Mandatory versus blank/default disposition

- Obtain only the same-task template/spec ZIP for creation. Fill rows from the create mapping in `../SKILL.md`, user-confirmed values, and approved read-only lookups. No populated setup-data export or reference regime is a create input.
- For country-only FSM rows, validate the selected country through `territoriesLOV`. Do not require `geographiesLOV` or treat its empty result as a missing-country finding. Serialize `CountryOrGroupCode=COUNTRY` and `CountryCode`; leave all `Geography*` columns blank. Reject nonblank unmapped `Geography*` input until a reviewed task mapping defines that field's requirement and value contract.
- Require confirmed code, name (or exact-code fallback), country, start date, root controls, a mapped GCO row, and translation language pair. A BU-scoped design additionally requires its complete mapped usage/subscription/detail set.
- Leave optional and unselected controls blank only when the documented mapping permits it. Do not turn screenshot selections into universal defaults.

## Field validation

| Check | Rule |
|---|---|
| Input shape | JSON member keys must be exact template CSV names; values must be row arrays; row keys must exactly match exported headers; scalar values only. Lookup snapshots require object arrays for `country_defaults`, `currencies`, and `territories`; optional `geographies` must also be an object array when supplied; optional `regimes` must also be an array of object rows. |
| Archive shape | Reject unsafe/duplicate template paths, wrong `ObjectShortName`, missing root CSV, malformed CSV, unknown headers/members, and overwrite conflicts. Preserve all template members/order and metadata bytes. |
| Row width | Emit rows in exported header order, filling omitted keys as empty strings; verify exact field count for every record. |
| Code and duplicate identity | Require user-supplied values; reject duplicate root codes after canonicalization. Child `ZX_TAX_REGIME.TaxRegimeCode` bindings must resolve to exactly one canonical root code. Preserve child `TaxRegimeCode` values independently. |
| UI default versus import default | Screenshot selected values are not applied automatically. Current Oracle guide's default table documents `None` for a number of regime controls; see `ora_defaulting_rules.md`. |
| Import readiness | FSM process success plus targeted REST readback confirms the regime, GCO default identity, and tested BU `VFC`/`VFR` detail rows. For Create, use only approved REST readback; disclose fields unavailable there rather than exporting populated setup data. Do not keep the tested mapping blocked solely because a fresh task export is unavailable. Resolved for the tested profile; broader row/field coverage remains conditional. |

## Reviewed RI-path checks (not an FSM CSV contract)

These checks belong to the reviewed RI implementation path and are recorded as evidence to guide later FSM mapping review; they must not be silently copied into FSM runtime enforcement.

| RI observation | Additional validation or mapping to consider | Boundary |
|---|---|---|
| `create_regimes` consumes `record_type=50`, `status='CREATE'`, and the loaded `last_update_version` around lines 5826–5853 | Require the selected RI run's expected record type, create status, and loaded-version context before processing | RI staging selection only; the FSM task CSV has no such interface row fields |
| Regime code is sourced from `int.program_name`; country is resolved through `FND_TERRITORIES_VL` using `territory_short_name = geography_name` around lines 5841–5850 | Resolve country from a unique valid geography label before an RI create; reject unresolved/ambiguous geography before relying on the resulting country code | The exact FSM mapping from Country / Geography fields to CSV columns remains unconfirmed |
| Root `MERGE` matches `reg.tax_regime_code = int.tax_regime_code`; a match updates effective end conditionally and partner attribute 15 around lines 5853–5862 | Treat code as the RI root identity and inspect duplicate/existing handling; do not generalize the update allowlist | RI merge semantics do not prove FSM update support |
| Translation `MERGE` uses regime id plus language, filters installed languages, and maps `program_name` to translation name around lines 5962–6005 | Validate language availability and translation linkage for an RI load | FSM translation row requirement and language behavior remain open |
| GCO detail `MERGE` matches party IDs, regime, `VFC`, and effective start around lines 6007–6058 | Preserve the child identity and effectivity when evaluating an RI duplicate/update | Not proven as the FSM entity key or update contract |
| RI adds usage only when none exists for the regime/content owner and seeds `OWN_GCO` options from usage around lines 6685–6776 | Consider whether a regime create with missing usage should produce a default owner usage and enabled subscription option | Not proven as a universal minimum FSM child set or FSM importer side effect |

No exact application error text or complete caller/UI/VO/EO validation chain was established by these excerpts. Do not present these bullets as exhaustive validation coverage.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTR.INPUT | step | 1 | validate_input | valid->MTR.PACKAGE;invalid->MTR.ERROR | none | stop | Collect regime intent and exact CSV values; distinguish screenshot UI requirements from confirmed CSV requirements. |
| MTR.PACKAGE | step | 2 | validate_input | valid->MTR.DEPENDENCIES;invalid->MTR.ERROR | MTR.INPUT | stop | Verify exact template members, headers, metadata identity, row widths, and safe output destination. |
