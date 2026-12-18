> **BOSS execution route:** Use the [existing common-core client procedure](../../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

> **Required policy:** Apply [Transaction Tax Identity and Duplicate Validation](../../ora-resource/ora_tax_identity_and_duplicate_validation.md) first. It supersedes any older statement in this file that waives Tax existence checks or defers exact-key duplicate detection to import. Stop when the relevant endpoint or key mapping is unverified.

# Manage Tax Statuses input validation

## Defaults never replace supplied configuration

Treat defaults as fill-only values for blank or omitted fields. Preserve a supplied, supported value even when it differs from the default; do not classify the difference alone as a failure or skip the setup. If a specific task validation or Fusion error rejects the supplied value, name the exact field, show the supplied value and evidence, and ask whether to override that field with the proposed value and continue. Do not silently rewrite fields or make skipping the object the default option.


## Explicit CSV values and validation prompts

Treat every populated business-data cell in a user-provided CSV as an explicit user value for that field. Preserve it in the matching task column, including codes, names, subscription options, flags, view rows, effective dates/end dates, language, precision, percentages, and other supplied business fields. Do not replace it with a screenshot value, task default, target default, recommendation, or value inferred from another field. Resolve target-owned identifiers and required serialization mappings only through this task's declared workflow; those lookups validate or map identity and do not authorize changing supplied business data. Apply a documented default only to a blank or omitted cell.

Ask the user about a supplied value only when a specific validation finds it missing where required, malformed, unsupported, ambiguous, conflicting, or incompatible with a documented task rule. State the file/row/column, supplied value, failed rule, and evidence, then ask only for the needed correction or disposition. Do not ask the user to reconfirm a valid CSV value because it differs from a default or target profile. Never silently coerce, discard, or substitute a supplied value. If a task permits a user-authorized validation override, preserve the value and record the override; otherwise block that field until corrected. Questions about adding a separate parent/setup object are scope decisions: when the requested CSV/operation already includes that object, do not ask again whether to include it or ask the user to repeat its values.


Build a candidate from the current same-task FSM template. The template is an empty schema, not a set of values to import. Each populated CSV record must have exactly the exported header count, including trailing empty columns. Preserve the exact member names and `ASM_SETUP_CSV_METADATA.xml`; validate ZIP integrity, member order/identity, CSV headers, quoting, and row width before handing the immutable archive to `core.data-loader`. The task code is `ZX_MANAGE_TAX_STATUSES`; use the metadata `ObjectShortName` for archive identity. [SRC-FSM-PACKAGE]

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver | Evidence |
|---|---|---|---|---|---|---|
| Tax regime code and effectivity | `TaxRegimeCode`, regime dates, requested status period | Stop candidate build | Use the existing BOSS REST client for separate `boss_scope` GETs for regime, subscription, parent Tax, and status; retain fresh receipts under one workflow run and validate the full requested period against regime and subscription dates | Every create | lookup_tax_regime_by_code | SRC-BOSS-TAX-REGIMES; SRC-BOSS-TAX-STATUSES |
| BOSS OAuth readiness | Target environment and configured `boss_scope` | Stop regime lookup | Use the shared Fusion OAuth configuration and BOSS REST client; do not request a BOSS relay username or password | Every BOSS lookup | lookup_tax_regime_by_code | core.auth.fusion-oauth-authentication; core.fusion-api.rest-api-client |
| Status identity | Confirmed `TaxRegimeCode`, `Tax`, `TaxStatusCode`, configuration owner | Continue independent preparation; hold only code-dependent lookup and candidate build until confirmation | When a required code is missing, propose a readable value from the confirmed tax context and requested meaning, and ask the user to confirm or edit it. Then verify the exact parent Tax under the requested regime and content owner before status lookup; the Status lookup checks the separate status unique key. | Create | lookup_tax_status_by_composite | User direction; SRC-BOSS-TAX-STATUSES |
| Status name and start | `EffectiveFrom`; `TaxStatusName` is optional when `TaxStatusCode` is supplied | Stop candidate build only if the date is missing | Use the exact user-supplied `TaxStatusName` when provided; otherwise default it to the exact `TaxStatusCode`. Ask only for a missing effective start date. | Create |  | User direction; SRC-CODE-STATUS-EO; SRC-FSM-PACKAGE |
| Owner route and regime subscription | Owner type and identifier; BU name when applicable | Stop candidate build if owner is not permitted by effective subscription | For GCO, leave BU/Party owner fields empty and require one effective GCO root row with `FIRST_PTY_ORG_ID=-99` and `PARENT_FIRST_PTY_ORG_ID=-99`; the target view may not return configuration type. For BU/Party, require explicit configuration type, resolve the exact BU first-party profile ID, and compare with BOSS `FIRST_PTY_ORG_ID`. Common permits GCO only; Common with Party Overrides permits GCO or subscribed BU/Party; Party-Specific permits subscribed BU/Party only and rejects GCO. | Create | lookup_regime_subscription_for_owner | User-provided rules; target-pod subscription view; live GCO test |
| Translation linkage | Parent status business key; `TaxStatusName` follows the status-name rule above; `Language` and `SourceLang` are optional | Do not create a translation row unless `language` or `source_lang` is requested; when requested, the builder links it through the exact template parent-key columns and defaults either omitted language value to `US` | Preserve user-supplied `Language` and `SourceLang`; for GCO leave translation `PartyNumber` blank and use the serialized status name. Translation generation currently supports GCO only. | When a create translation is requested |  | User direction; same-task template and metadata; builder; governed Data Loader preview and target readback |

## Field Validation

| Check | What Happens | Applies When | Resolver | Evidence |
|---|---|---|---|---|
| Same-run regime, subscription, and status checks | Require exact regime with effective dates, effective allowed subscription, and fully paginated exact status composite as separate instance-resolved BOSS contract reads in one workflow run. Resolve the exact Tax through current TaxSetup assisted OpenAPI metadata procedure and verify regime plus owner. | Every create | lookup_tax_regime_by_code | User-provided BOSS view contracts |
| BOSS OAuth readiness | Stop lookup when the configured `boss_scope` OAuth flow or existing BOSS REST client is unavailable or unauthorized; do not use the token relay | Every BOSS lookup | lookup_tax_regime_by_code | core.auth.fusion-oauth-authentication; core.fusion-api.rest-api-client |
| Composite key | Reject a blank regime, tax, owner, or status code; prevent duplicate requested keys in the candidate | Every create row |  | SRC-CODE-STATUS-EO |
| Status name and effective start | Default an omitted `TaxStatusName` to `TaxStatusCode`; reject a missing `EffectiveFrom` | Create |  | SRC-CODE-STATUS-EO |
| Default status flag period | On create, preserve explicit `DefaultStatusFlag` or default it to `N`. If its resolved value is `Y`, preserve supplied `DefaultFlgEffectiveFrom`/`DefaultFlgEffectiveTo` and default either omitted value from the corresponding status `EffectiveFrom`/`EffectiveTo`; if `N`, leave omitted default-flag dates blank. | Create |  | User direction; same-task CSV template |
| Date order and regime/subscription period | Reject `EffectiveTo` before `EffectiveFrom`; require the complete requested status period within both regime and subscription effective intervals and show allowed/requested dates on mismatch | Every create | lookup_tax_regime_by_code | User direction; BOSS regime/subscription views |
| Exact package shape | Reject missing/extra/reordered headers, malformed quoting, unequal row widths, unsafe ZIP paths, and a task mismatch | Every candidate |  | SRC-FSM-PACKAGE |
| Derived and audit columns | Do not populate IDs, audit columns, or VO-derived fields by guessing; use source-backed import mapping or leave empty | Every candidate |  | SRC-CODE-STATUS-VO; SRC-CODE-STATUS-AMIMPL |
| Optional controls and flags | Preserve supplied values unchanged except `RecordTypeCode`, which is always hard-coded to `USER_DEFINED` and overwrites any supplied value. Apply the defined create default `DefaultStatusFlag=N` only when omitted. No other optional control defaults are allowed. Let governed Data Loader validation confirm importer acceptance. | Create or optional controls supplied |  | User direction; SRC-FSM-PACKAGE; SRC-CODE-STATUS-EO |
| Update field contract | If exactly one status matches the regime, tax, status code, and owner composite key, permit changes only to `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; preserve every other value. | One exact existing status match | lookup_tax_status_by_composite | User direction; SRC-CODE-STATUS-AMIMPL |
| Existing name preservation | Require the matched row's nonblank `TaxStatusName` from the same-run complete status lookup; serialize that exact value unchanged. Do not default it to `TaxStatusCode` or accept a caller-supplied replacement. Missing or unmappable value blocks ZIP creation and import. | Update | lookup_tax_status_by_composite | Same-run exact status lookup; update allowlist |

`ZX_TAX_STATUS.csv` has 44 columns and `ZX_TAX_STATUS_TRANSLATION.csv` has 13. The exported package has 31 CSV members; preserve all 31 with their exact headers, even when only the status member contains a new row. The import hook resolves owner and performs alternate-key matching before `MigratorHelper.readXML`. It may reject or skip a row when owner dependencies cannot be resolved. [SRC-FSM-PACKAGE; SRC-CODE-STATUS-AMIMPL]

Exact parent-Tax existence under the requested regime and selected content owner is a pre-ZIP gate. Regime/subscription owner eligibility and their effective dates are also pre-ZIP gates; the requested status period must fit both date intervals. If Tax, date, owner, or subscription evidence is unavailable, report the specific missing or mismatched value and stop.

An exact composite-key match routes to an update, not a duplicate create. Update only `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; do not change `TaxStatusName`, `EffectiveFrom`, owner, or other status attributes. Zero exact matches routes to create. Ambiguous or multiple matches block.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTS.INPUT | step | 1 | validate_input | valid->MTS.REGIME_LOOKUP;invalid->MTS.ERROR | none | stop | Validate identity, name, date, owner route, exact template members/headers, and row widths; require same-run regime, subscription/owner, and status BOSS checks before candidate construction. Resolve the exact parent Tax under regime and owner before Status lookup. |

## LE owner serialization

The shared owner mapping applies to this task. Resolve exact LE name through
legalEntitiesLOV and the matching FIRST_PARTY partyTaxProfiles identity.
Serialize `ContentOwnerPartyTypeCode=FIRST_PARTY` and the current template's
`LegalEntityIdentifier`; leave BuName/EnterpriseId and party-number carriers
blank unless independently requested and mapped. Keep LE ownership on child
rows; do not turn it into GCO or OU to fit a tested example. Validate the actual
current template and parent-prefixed LE key columns before packaging. This
supports the mapped LE class without claiming a live import has been tested.
