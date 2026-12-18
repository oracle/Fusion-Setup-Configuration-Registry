# Manage Tax Regimes defaulting rules

## Default precedence

Use [the parent precedence rule](../SKILL.md#source-values-and-defaults) and
[the functional-area rule](../../SKILL.md#explicit-csv-values-and-validation-prompts):
retain supplied values first; derive an omitted value from other supplied
inputs when a supported mapping uniquely resolves it; use a documented,
applicable fallback only if neither source resolves the field. A tested
profile does not override supplied or derived values. Record each source.

Every default in this file is fill-only: use it only when the corresponding source or user-provided field is blank or omitted. Preserve a populated supported value, including `N`, even when it differs from the listed default. A difference from a default is not itself a validation failure and must not block or skip creation. If an independent task/import validation rejects the supplied value, show the exact field, source value, evidence, and proposed replacement, then ask whether to override that field and continue. Never silently replace source configuration. Keep target-owned ID resolution and system-controlled `RecordTypeCode=USER_DEFINED` behavior as documented exceptions.

## Explicit CSV values and validation prompts

Treat every populated business-data cell in a user-provided CSV as an explicit user value for that field. Preserve it in the matching task column, including codes, names, subscription options, flags, view rows, effective dates/end dates, language, precision, percentages, and other supplied business fields. Do not replace it with a screenshot value, task default, target default, recommendation, or value inferred from another field. Resolve target-owned identifiers and required serialization mappings only through this task's declared workflow; those lookups validate or map identity and do not authorize changing supplied business data. Apply a documented default only to a blank or omitted cell.

Ask the user about a supplied value only when a specific validation finds it missing where required, malformed, unsupported, ambiguous, conflicting, or incompatible with a documented task rule. State the file/row/column, supplied value, failed rule, and evidence, then ask only for the needed correction or disposition. Do not ask the user to reconfirm a valid CSV value because it differs from a default or target profile. Never silently coerce, discard, or substitute a supplied value. If a task permits a user-authorized validation override, preserve the value and record the override; otherwise block that field until corrected. Questions about adding a separate parent/setup object are scope decisions: when the requested CSV/operation already includes that object, do not ask again whether to include it or ask the user to repeat its values.


### Precision and MAU derivation

Treat Tax Precision and Minimum Accountable Unit (MAU) as paired, separately validated currency fields. Precision is the number of decimal places; MAU is the smallest supported amount. Resolve the exact current target currency by code before applying this rule.

1. Preserve every populated CSV or user-provided value. Compare precision with currency precision and MAU with currency MAU when that value is returned. A supplied value greater than its corresponding currency value is invalid and blocks the row. A supplied value lower than its currency counterpart requires user confirmation; after confirmation, preserve it and record the override. Reuse an explicit confirmation already given for the same field/value and target currency without asking again.
2. If one source/user value is explicit and its companion blank, preserve the explicit value and derive the companion from it using the paired rule: precision 2 pairs with MAU 0.01, precision 1 with 0.1, precision 0 with 1; conversely, derive precision from MAU's required decimal places. Record the derivation as source-paired.
3. If both source/user values are blank, derive both from the exact target currency pair; when the response omits one currency member, derive it from the returned member using the same paired rule. For example, currency Precision=2 with omitted MAU yields MAU=0.01. Ask if the currency pair and valid derivations provide neither value. Do not copy values from another tax, regime, export, or task.
4. If one source/user value is explicit and the other is blank, preserve the explicit value and derive its companion from that value using the paired rule. Compare both final values with the exact currency pair, deriving an omitted currency companion for comparison when needed. A higher value blocks; a lower value requires confirmation and then is retained. If the companion derived from an explicit value exceeds currency, report the exact conflict and block; do not replace the explicit value or silently switch to the currency pair.

The pairing above is the user-confirmed Transaction Tax setup rule for deriving omitted values; it is not a claim that Oracle defines every currency's MAU solely from its precision. A target REST response that omits MAU does not mean MAU is null when the paired derivation is available.

## Create mapping and defaults

Create uses the exact same-task **template/spec** ZIP for schema only. No populated setup-data export or reference regime is required or allowed as a source of create values. The root/child field map is in `../SKILL.md#create-row-mapping`. Preserve every mapped user value. Country territory lookups validate country identity; they do not populate CSV fields by themselves. For country-level create, serialize `CountryOrGroupCode=COUNTRY` and `CountryCode` only; leave all `Geography*` columns blank unless a reviewed field-level task mapping requires them. Derive a missing Precision/MAU companion from the exact currency value returned under the Transaction Tax precision/MAU rule; if the currency omits MAU but returns Precision=2, derive MAU=0.01. Do not copy it from another regime. `RoundingRuleCode=NEAREST` is the reviewed RI fallback when country defaults have no unique value, not a generic UI default.

The root control columns are `HasSubRegimeFlag`, `TaxStatusRuleFlag`, `ApplicabilityRuleFlag`, `PlaceOfSupplyRuleFlag`, `TaxCalcRuleFlag`, `TaxableBasisThrshldFlag`, `TaxRateThrshldFlag`, `TaxAmtThrshldFlag`, `TaxRateRuleFlag`, `TaxableBasisRuleFlag`, `DefInclusiveTaxFlag`, `HasOtherJurisdictionsFlag`, `AllowRoundingOverrideFlag`, `AllowExemptionsFlag`, `AllowExceptionsFlag`, `AllowRecoverabilityFlag`, `AutoPrvnFlag`, `HasTaxDetDateRuleFlag`, `HasExchRateDateRuleFlag`, `HasTaxPointDateRuleFlag`, `UseLegalMsgFlag`, `RegnNumSameAsLeFlag`, `DefRecSettlementOptionCode`, `RegistrationTypeRuleFlag`, `TaxInclusiveOverrideFlag`, `CrossRegimeCompoundingFlag`, `ExemptionProcessFlag`, `BucketLevelFlag`, `RecordTypeCode`, and `RegimeTypeFlag`. Preserve configurable controls supplied in the CSV and validate their documented codes/format. Use a reviewed configuration mapping only for blank cells; source values do not need a second approval. `RecordTypeCode` is not configurable: the builder sets it to `USER_DEFINED` on every root or child CSV row that contains the field and ignores any supplied input. For the explicitly selected reviewed country/GCO profile, the mapped defaults are boolean controls `N`, `DefRecSettlementOptionCode=IMMEDIATE`, `ExemptionProcessFlag=B`, `BucketLevelFlag=L`, and `RegimeTypeFlag=I`. Apply these values only to blank cells when that profile is selected; preserve supplied values. For any other design, require a design-specific mapping or explicit values instead of inferring these defaults.

| Field/group | Create rule | When unresolved |
|---|---|---|
| Code/name, country, start | Confirm business values; name defaults to exact confirmed code when omitted; `CountryOrGroupCode=COUNTRY` for a country regime | Stop before ZIP |
| Geography lookup results | Use the exact enabled/non-obsolete territory to validate country identity; a master-geography LOV row is not a country-only FSM gate; do not serialize lookup attributes into `Geography*` columns for country-level create | Keep `Geography*` fields blank; block any nonblank unmapped value |
| Currency, precision, and MAU | Unique enabled exact country currency; preserve explicit values and derive blank precision/MAU from its returned pair, using the approved companion derivation when one field is omitted | Stop on ambiguity, a higher-than-currency supplied value, or when neither value is available |
| Minimum Accountable Unit | Exact currency MAU when returned; otherwise derive from its exact currency precision (for example, precision 2 -> 0.01) under the user-confirmed pair rule | Ask only when neither value is available; no existing-row fallback |
| Rounding rule | Explicit value, unique country default, then reviewed RI `NEAREST` fallback | Record provenance |
| Root control columns | Preserve supplied configurable controls; use a reviewed profile mapping only for omitted configurable controls. `RecordTypeCode` is the hard-coded exception: always overwrite it with `USER_DEFINED` on every applicable row, regardless of input. | Stop for unresolved configurable controls; no existing-row fallback |
| Translation language pair | Confirmed language and source-language codes | Stop; do not clone translations |
| GCO and BU/LE child rows | Selected configuration mapping plus fresh BU/PTP identity lookups; EnterpriseId from REST or user input with provenance | Stop missing/ambiguous BU/PTP; ask only for unresolved EnterpriseId; stop unsupported option/child shape |

Oracle 26D describes regime defaults as `None` for multiple controls. A tested import is evidence for one serialized profile, not permission to silently assign that profile to every new regime.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| MTR.DEFAULTS | step | 4 | apply_default | reviewed->MTR.DESIGN;blocked->MTR.ERROR | MTR.DEPENDENCIES | stop | Preserve explicit values. Use the template plus the reviewed create field map and target-environment lookups. Resolve BU ID by exact-name subscription REST with active `finBusinessUnitsLOV` fallback; resolve matching OU PTP ID from `partyTaxProfiles`, using an unambiguous identified target query-result mapping only as BU-ID fallback after REST misses; derive EnterpriseId from subscription/contract-BU REST or target query-result BusinessGroupId, then request only EnterpriseId from the user with provenance if still unavailable. Resolve LE subscribers/parents by exact legalEntitiesLOV and FIRST_PARTY PTP identity; map LegalEntityIdentifier rather than a BU name. Require mapped GCO/BU/LE subscription rows and explicit control values; prior test coverage is not an eligibility gate. Block missing mappings or values; never derive create rows from a populated setup-data export. |
