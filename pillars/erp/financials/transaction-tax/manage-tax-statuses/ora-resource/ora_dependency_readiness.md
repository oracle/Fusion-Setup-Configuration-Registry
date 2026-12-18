> **BOSS execution route:** Use the [existing common-core client procedure](../../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

> **Required policy:** Apply [Transaction Tax Identity and Duplicate Validation](../../ora-resource/ora_tax_identity_and_duplicate_validation.md) first. It supersedes any older statement in this file that waives Tax existence checks or defers exact-key duplicate detection to import. Stop when the relevant endpoint or key mapping is unverified.

# Manage Tax Statuses dependency readiness

## CSV value precedence

Apply the task's [Explicit CSV values and validation prompts](../SKILL.md#explicit-csv-values-and-validation-prompts) rule. Preserve populated CSV business fields; use lookups to validate or derive only task-controlled identity/mapping fields, and apply defaults only to blank cells. Ask only about a specific failed validation or missing required value, with its row, field, supplied value, and evidence. Do not ask to reconfirm valid CSV data.


For each candidate ZIP, resolve exact regime, regime-subscription, parent-Tax, and Status BOSS reads through the shared client's assisted instance-metadata procedure. Use the configured `boss_scope`; resolve resource paths, exact searchable fields, and response mappings from current target OpenAPI. Complete pagination and record sanitized fresh results under one workflow run. Do not use the token relay, an inferred route, or a historical receipt to skip a read. Verify exact Tax regime and owner before Status lookup.

First verify the exact parent Tax under regime and owner and require one match. Then require the requested status effective period to fit within both the matched regime and regime-subscription effective intervals. The FSM importer resolves owner using `ContentOwnerPartyTypeCode`, business unit or legal entity identifiers, `PartyTaxProfileGenericPVO`, then updates `ContentOwnerId`. For GCO with no resolved owner ID, it supplies `-99`. It then applies the status alternate key and reads the row into `TaxStatusVO`. [SRC-CODE-STATUS-AMIMPL; SRC-CODE-STATUS-AM; SRC-CODE-STATUS-EOIMPL]

## Dependencies

| Dependency | Applies When | Resolver | Value Source | Values to Fill | If Missing | Evidence |
|---|---|---|---|---|---|---|
| Tax regime code and effective interval | Every candidate, before ZIP construction | lookup_tax_regime_by_code | Exact-code match and effective dates from target environment's BOSS tax-regime detail view | Verified existence and effective interval of requested `TaxRegimeCode` | Stop on missing/mismatched/ambiguous result or when the requested status period exceeds the regime dates | SRC-BOSS-TAX-REGIMES |
| Status composite key | Every status candidate | lookup_tax_status_by_composite | Search exact status code and compare regime, user-supplied Tax, and owner identity across all returned pages; perform each GET separately through the existing BOSS REST client and record every read under the same workflow run | Exact composite disposition for `(regime, user-supplied Tax, code, owner)` | Zero exact matches routes to create; one exact match routes to update only `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`. Stop if response fields, paging, or owner identity cannot be verified; multiple matches block. Resolve and verify the parent Tax before performing this separate status lookup. | User direction; BOSS status endpoint; Oracle 26D TaxStatus BO key description |
| Regime subscription and owner | Every status, before ZIP construction | lookup_regime_subscription_for_owner | Effective regime-subscription view plus resolved BU first-party profile where applicable | Exact regime, allowed owner class, and effective interval | Stop on absent/ambiguous subscription, owner mismatch, or status period outside its dates. | User-provided BOSS view and owner rules |
| Configuration owner | Every status | lookup_enterprise_id_business_unit | GCO, exact BU name, or legal entity identifier supplied/confirmed by user; live `subscriptionBusinessUnits` result for EnterpriseId | `ContentOwnerPartyTypeCode`, exact `BuName`+verified `EnterpriseId` for OU, or `LegalEntityIdentifier` for legal entity | Stop on absent/ambiguous owner or failed lookup; import may skip a dependent row | SRC-REST-SUBSCRIPTION-BU; SRC-CODE-STATUS-AMIMPL |
| Translation | When `language` or `source_lang` is requested for a create | validate_status_translation_template | The candidate builder links the row with `ZX_TAX_STATUS.TaxStatusCode`, Tax, regime, PartyNumber, and owner type; it uses the serialized status name and defaults an omitted language field to `US`. Current supported translation ownership is GCO, with PartyNumber blank. | Preserve supplied values; validate the translation member and exact parent linkage in the candidate. Governed Data Loader preview and post-load readback establish target acceptance. | Stop if the translation member, headers, parent keys, or GCO linkage cannot be verified. Do not claim accepted translation until target readback. | User direction; same-task template and metadata; `build_status_zip.py` |

Require a `tax_identity` receipt proving the exact Tax exists under the requested regime and selected owner. Validate status dates against regime and subscription intervals; report the exact boundary and dates when they do not fit.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTS.DEPENDENCY | step | 9 | resolve_dependency | ready->MTS.GATE;blocked->MTS.ERROR | MTS.DESIGN | stop | Confirm exact regime, status composite, regime subscription, allowed GCO/BU/LE owner, and date containment within regime and subscription intervals. Require fresh regime/status/subscription reads with the same workflow run ID and first-party BU ID mapping before candidate construction; otherwise return a specific blocker. |
