---
skill_id: "erp.financials.transaction-tax.manage-tax-regimes"
name: "Manage Tax Regimes Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Tax Regimes under the Transaction Tax functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ZX_MANAGE_TAX_REGIMES"
task_name: "Manage Tax Regimes"
parent_skill_id: "erp.financials.transaction-tax"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.11"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-regimes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-regimes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges: []
---

# Manage Tax Regimes Setup Task Guidance

Before lookup, candidate preparation or import, apply the parent's
[security and execution boundary](../SKILL.md#security-and-execution-boundary).
Pass the selected environment properties explicitly, keep candidate files in one
selected project, and follow Data Loader's own preview and approval contract.


## LE subscriber and parent encoding

Keep the business subscriber/parent class LE, but the FSM FirstPtyPartyTypeCode,
ParentFirstPtyPartyTypeCode and dotted usage-key copies must use FIRST_PARTY for
the resolved legal-entity profile. Preserve each LegalEntityIdentifier carrier
and verify its own PTP. The builder rejects literal LE in these wire fields.
See the shared [owner mapping](../ora-resource/ora_tax_identity_and_duplicate_validation.md#fsm-legal-entity-owner-encoding).


## GCO, BU and Legal Entity ownership

Apply the shared [subscription owner mapping](../ora-resource/ora_tax_identity_and_duplicate_validation.md#subscription-owners-and-configurable-values).
GCO, BU/OU and LE/FIRST_PARTY are supported classes even without a historical
live test. Resolve each subscriber and parent by its own target identity; never
substitute a same-named BU for an LE. Use the current template's dedicated
LegalEntityIdentifier carriers for LE ownership and usage. Preserve supplied
subscription options, views, flags and dates; historical examples are not an
allowlist. Validate actual target identity, eligibility and fields; record
untested coverage separately from mapping/identity failures.

## Source values and defaults

Follow the functional-area rule in [`../SKILL.md#explicit-csv-values-and-validation-prompts`](../SKILL.md#explicit-csv-values-and-validation-prompts): documented or user-confirmed defaults fill blank or omitted cells only. Preserve a populated, supported source value even when it differs from a default; that difference alone is not an error, blocker, or reason to skip setup. If a specific validation or Fusion row error rejects a supplied value, identify the task, row, exact field, supplied value, evidence, and proposed replacement, then ask whether to override that field and continue. Do not silently change values or make skipping the object the default option. Preserve the system-controlled `RecordTypeCode=USER_DEFINED` exception and resolve target-owned identifiers only through the declared target lookup.

## Purpose

Prepare a user-input-based CSV ZIP candidate for `Manage Tax Regimes`, preserving the exact member names, headers, and metadata from the same-task FSM export template. The ZIP builder performs local file processing only. The assisted workflow may obtain read-only lookup data through `core.fusion-api.rest-api-client`; it never embeds credentials or makes lookup calls from the ZIP-building script. It does not import a candidate.

All BOSS reads in this workflow, including regime discovery and subscription readback, use the shared BOSS REST client with the configured `boss_scope` OAuth flow. Use the deployment-free `taxSetup/v1` path. Do not select the token-relay option or request a BOSS relay password from Keychain for these lookups. See `ora-resource/ora_reference_lookups.md` for the lookup/authentication contract.

## Task identity and routing

- Task code: `ZX_MANAGE_TAX_REGIMES`
- Offering: Financials
- Functional area: Transaction Tax (`FIN_APPLICABILITY_ZX`)
- Catalog flags: available `Y`; export/import `Y`; CSV export/import `Y`
- Data Loader mode: FSM
- Same-task template: the caller-supplied or active-project `Manage Tax Regimes` FSM template ZIP. Resolve it at runtime; do not embed environment-specific package paths in this reusable skill.

## Comments

- **BOSS views/objects:** Uses `taxRegimes/$views/taxRegimeDetail`, `taxRegimeSubscriptionDetails/$views/regimeSubscriptionDetail`, and `countryTaxDefaultControls` for regime, subscription, and available country-rounding lookups.
- **Fusion REST APIs:** Uses `currenciesLOV`, `territoriesLOV`, `geographiesLOV`, `subscriptionBusinessUnits`, `partyTaxProfiles`, `finBusinessUnitsLOV`, and `contractBusinessUnits` only for lookups declared by the workflow.
- **Import route:** Uses FSM through `core.data-loader`. Resolve the task context and template at runtime; do not infer or hardcode a Data Loader business object.
- **Additional details:** Supports country-level regime setup and the documented root-inclusive subscription package shape. BOSS and Fusion REST requests are read-only; no direct REST write route is defined.

## Input contract and supported operations

The supplied `Manage_Tax_Regimes_Skill_Guide.docx` describes Create, Search, and Update. Map Create to the task CSV root row as follows: regime code -> `ZX_TAX_REGIME.csv.TaxRegimeCode` (uppercase, max 30 characters); regime name -> `TaxRegimeName` (max 80); country name or two-letter code -> resolve to `CountryCode`; start date -> `EffectiveFrom` (valid Fusion date). Before proposing or creating a new regime, check for an existing relevant regime through the approved BOSS REST `taxRegimes` resource. For a supplied code, require a complete exact-code lookup. If the code is omitted, or the exact lookup returns no match while the country is known, complete a paginated REST discovery read, match `country.territoryCode` locally, and present every matching regime code/name and effective interval to the user. If no regime code was supplied, ask whether to use a listed existing regime or create one. If a code was supplied and its exact lookup returns no match, preserve that code and continue with creation when the request already authorizes it; do not substitute another country regime. Ask about creating the parent only when that operation was not included in the request. Only after the user chooses creation may the workflow propose `<COUNTRY_CODE>_Regime` and a corresponding readable name for confirmation. Continue independent geography and template planning while awaiting the decision; do not build a candidate or run code-dependent checks until the selected regime code is confirmed. Validate any confirmed new code against the documented uppercase/length rules; never silently uppercase, truncate, or replace it. If a confirmed code is supplied without a name, retain the task's documented exact-code name default. Preserve date input and validate it before serialization. For Create, fetch only the same-task template/spec package. Do not fetch populated setup data or use existing rows to derive candidate values; existence is checked through the approved BOSS read.

This skill supports **Country-level regimes only**. Zone-level regimes are a recognized product scope but are outside this skill's current tested release; do not build or submit a Zone-level candidate until its separate mapping and tests are approved. Every regime created by this skill must include exactly one GCO root subscription detail with both `FirstPtyOrgId=-99` and `ParentFirstPtyOrgId=-99`. `RecordTypeCode` is controlled metadata, not a user input: the task default is `USER_DEFINED` for every root or child CSV row that has this field, regardless of any value supplied in the input. If the request includes BU subscriptions, include each user-requested BU's usage, subscription, and required detail rows in the same package, honoring the user's supplied option, flags, views, dates, and other business values exactly. Derive `BusinessUnitId` and `PartyTaxProfileId` from the selected target through the approved lookup workflow; user-supplied IDs may be used only as lookup hints and must never be copied into the payload without target resolution. Resolve `EnterpriseId` from the approved target REST sources when available; if it remains unavailable, ask the user for the Business Group ID/EnterpriseId and record that it was user-provided. Missing or contradictory BU/PTP identity still blocks the affected candidate. A root-inclusive FSM package added BU subscription rows to an existing regime and passed BOSS readback; use that evidence only for the specific root-inclusive BU/LE subscription-addition pattern described below. It does not establish a child-only package or a general root-field update. Do not route updates to guessed REST calls.

For a user-requested BU/LE subscription addition on existing regimes, treat the operation as an Update package and include each exact existing `ZX_TAX_REGIME` root row with its requested GCO and owner usage/subscription/detail rows, following the verified root-inclusive FSM package shape. Resolve and verify each target root by exact regime code first; include the user-provided/source root values for the update, applying only explicit user-confirmed target transformations. Preserve all other root values from the authorized source. Do not use a populated setup export or copy unrelated existing rows. Include exact-root lookup results in the update validation so an absent or ambiguous regime blocks. A verified root-inclusive package supports this update pattern; it does not establish a child-only ZIP. Do not route the operation to guessed REST calls.

## Coordinated regime and BU subscription creation

When a user requests a BU-scoped setup, use any source-CSV regime code and subscription values as supplied, then validate exact regime identity and BU eligibility. If the exact supplied regime code is absent and creation is part of the request, create that regime with the supplied code/name and requested BU rows; do not offer other country codes as replacements. If the regime code is omitted, show exact country candidates and ask which one to use or whether to create a new one. Preserve valid CSV subscription options, flags, views, dates, and details without reconfirmation; ask only about a specific failed validation or a required value that is missing and has no supported default/resolver. Build the root regime, its mandatory GCO row (`FirstPtyOrgId=-99`, `ParentFirstPtyOrgId=-99`), and each requested BU's complete usage/subscription/detail row set in one `ZX_MANAGE_TAX_REGIMES` package/load. Resolve only target-specific identity fields through the approved REST chain. If the supplied business details are incomplete, contradictory, or cannot be mapped to the task's CSV contract, stop before package creation and identify the missing value or mapping. After the load, verify the regime, mandatory GCO row, and each requested BU subscription and effective dates before continuing to Manage Taxes.

An owner-specific `GCO_ONLY` row can coexist with `AllowSubscriptionFlag=N` and a `NONE` detail view; a verified nonproduction import and BOSS readback established this BU child shape. Preserve those supplied values and validate the complete owner usage, subscription, and detail row set. Do not silently map `GCO_ONLY` to Common Configuration with Party Overrides. For a `FIRST_PARTY` Legal Entity owner, resolve the target `LegalEntityIdentifier` and its Party Tax Profile through the exact Legal Entity lookup in `ora-resource/ora_reference_lookups.md`; the source Legal Entity ID and PTP ID are lookup hints only.

For country-level FSM Create, resolve the exact unique enabled/non-obsolete country through `territoriesLOV` using `core.fusion-api.rest-api-client`. A `geographiesLOV` COUNTRY/MASTER_REF row is not a local candidate prerequisite: an empty contextual LOV does not establish missing country setup. This correction applies to country-only FSM preparation; it does not remove separately documented geography prerequisites from rapid-implementation spreadsheet flows. Do not copy geography lookup attributes into the setup CSV. The supported country-level serialization is `CountryOrGroupCode=COUNTRY` and `CountryCode=<resolved code>`. Keep all `Geography*` CSV columns blank. Zone-level regimes are recognized as supported product functionality, but are excluded from this skill's current scope. State/city/ZIP/postal scope is also excluded. Stop before candidate creation for any non-country scope until its mapping and tests are separately approved.

For an explicitly requested country-geography lookup or diagnosis, use the ordered
[geography lookup and Address Geography fallback](ora-resource/ora_reference_lookups.md#country-geography-lookup-and-address-geography-fallback):
`geographiesLOV` first, then `addressGeographies` only after a successful,
complete no-match response. This is an assisted read-only check through the
shared REST client, not a mandatory country-only FSM creation prerequisite.
Do not interpret an empty primary LOV as missing master data or start an import.

## Explicit CSV values and validation prompts

### Precision and MAU derivation

Treat Tax Precision and Minimum Accountable Unit (MAU) as paired, separately validated currency fields. Precision is the number of decimal places; MAU is the smallest supported amount. Resolve the exact current target currency by code before applying this rule.

1. Preserve every populated CSV or user-provided value. Compare precision with currency precision and MAU with currency MAU when that value is returned. A supplied value greater than its corresponding currency value is invalid and blocks the row. A supplied value lower than its currency counterpart requires user confirmation; after confirmation, preserve it and record the override. Reuse an explicit confirmation already given for the same field/value and target currency without asking again.
2. If one source/user value is explicit and the other is blank, preserve the explicit value and derive its companion from that value using the paired rule: precision 2 pairs with MAU 0.01, precision 1 with 0.1, precision 0 with 1; conversely, derive precision from the number of decimal places needed to express MAU (for example, MAU 0.05 pairs with precision 2). Apply the same mapping to supported decimal-place values. Record this derivation as source-paired, not currency-sourced.
3. If both values are blank, use the exact currency pair returned by the target. If the response supplies only one member, derive its companion using the same paired rule. For example, currency Precision=2 with omitted MAU yields MAU=0.01. If neither currency member nor a valid pair value is available, ask. Never copy values from another tax, regime, export, or task.
4. Validate both final values against the exact currency pair, including a currency companion derived by this rule when the response omits it. A value above currency blocks; a lower value requires user confirmation, then is retained. Never rewrite an explicit value to force pair consistency. If deriving a companion from an explicit value makes it exceed the currency value, block the row and report the exact conflict; do not replace the user value or silently switch to the currency pair.

The pairing above is the user-confirmed Transaction Tax setup rule for deriving omitted values; it is not a claim that Oracle defines every currency's MAU solely from its precision. A target REST response that omits MAU does not mean MAU is null when the paired derivation is available.

Treat every populated business-data cell in a user-provided CSV as an explicit user value for that field. Preserve it in the matching task column, including codes, names, subscription options, flags, view rows, effective dates/end dates, language, precision, percentages, and other supplied business fields. Do not replace it with a screenshot value, task default, target default, recommendation, or value inferred from another field. Resolve target-owned identifiers and required serialization mappings only through this task's declared workflow; those lookups validate or map identity and do not authorize changing supplied business data. Apply a documented default only to a blank or omitted cell. `RecordTypeCode` is a hard-coded exception: always serialize `USER_DEFINED`, overwriting any prompt, CSV, export, or other source value on every applicable create or update row.

Ask the user about a supplied value only when a specific validation finds it missing where required, malformed, unsupported, ambiguous, conflicting, or incompatible with a documented task rule. State the file/row/column, supplied value, failed rule, and evidence, then ask only for the needed correction or disposition. Do not ask the user to reconfirm a valid CSV value because it differs from a default or target profile. Never silently coerce, discard, or substitute a supplied value. If a task permits a user-authorized validation override, preserve the value and record the override; otherwise block that field until corrected. Questions about adding a separate parent/setup object are scope decisions: when the requested CSV/operation already includes that object, do not ask again whether to include it or ask the user to repeat its values.

## Form-required values and visible selections

The supplied Create Tax Regime screenshot displays required markers for Tax Regime Code, Tax Regime Name, Regime Level, Country, and Start Date. It shows `Country` as the selected Regime Level, `Standard noninclusive handling` as the selected Tax Inclusion Method, and `Nearest` as the selected Rounding Rule. These are observations about this UI screenshot, not proof of FSM CSV requiredness, wire values, or importer defaults. The parent regime code and end date have no visible required marker in the screenshot.

Oracle's 26C and current 26D Implementing Tax guides list the regime defaults table as `None` for Tax Currency, Minimum Accountable Unit, Tax Precision, Tax Inclusion Method, Conversion Rate Type, Rounding Rule, rounding override, and authorities. Preserve any user-entered value. For blank `RoundingRuleCode`, first use a unique value returned by the user-specified BOSS object `/api/boss/data/objects/ora/erpCore/taxSetup/v1/countryTaxDefaultControls`; if it has no value, use the reviewed RI `create_regimes` default `NEAREST`. This fallback reflects the RI path and is not a claim that the UI or FSM importer uses a country-specific default. For blank `TaxCurrencyCode`, the workflow reads `/fscmRestApi/resources/11.13.18.05/currenciesLOV` through the shared REST client. The `IN` lookup returned INR, enabled and currency-flagged, precision 2, and no active-date bounds, but omitted MAU. Preserve user values. Derive a blank Precision or MAU from the exact currency pair under the Transaction Tax precision/MAU rule above; for example, the current exact currency Precision=2 supports MAU=0.01 when the currency response omits MAU. Ask only when both values are unavailable or the derivation fails validation.

An HTTP denial on `countryTaxDefaultControls` is not evidence that its rounding value is blank. In that case, obtain an explicit user rounding choice before building the candidate; do not apply the RI fallback based on denied access.

Treat the following as candidate UI inputs until their FSM import-column mappings and conditional rules are confirmed:

| UI field | Screenshot evidence | CSV mapping status |
|---|---|---|
| Tax Regime Code | Required; guide says already uppercase, max 30 | Header `TaxRegimeCode` exists in `ZX_TAX_REGIME.csv`; builder rejects lowercase and values over 30 characters. Do not transform user input. |
| Tax Regime Name | Required; max 80 | Preserve a supplied name. If the name is omitted and the documented exact-code name default applies, use the exact code without asking. Propose and ask about a code only when it is omitted and no supported default applies. Translation rows link by canonical `ZX_TAX_REGIME.TaxRegimeCode`; preserve supplied language/source-language codes and resolve only missing required values. Do not copy language rows from an existing regime. |
| Regime Level | Required; selected `Country` | For country input, set `CountryOrGroupCode=COUNTRY`. Do not infer or populate any `Geography*` CSV field from the selected level or lookup results. |
| Country | Required; exact country name or two-letter code, max 80 | Resolve exact unique enabled/non-obsolete country through `territoriesLOV`; do not require a master-geography LOV row for a country-only FSM candidate. Serialize only the resolved two-letter `CountryCode` and `CountryOrGroupCode=COUNTRY` for this mapping. Geography lookup values are validation evidence only; leave every `Geography*` column blank unless a reviewed task mapping explicitly requires a particular field. A more-specific geography selection needs its own confirmed field mapping before candidate generation. |
| Start Date | Required; valid target Fusion date | `EffectiveFrom` header exists. Serialize as the template's observed `YYYY/MM/DD` form after calendar validation; FSM requiredness/readback remains separate evidence. |
| End Date | Optional in screenshot | `EffectiveTo` header exists; blank imported and read back as null for the tested Canada Country/GCO create profile. Preserve the user's requested end-date choice; do not generalize this evidence to untested profiles. |
| Parent Regime Code | Optional in screenshot | `ParentRegimeCode` header exists; reporting/parent validation unresolved |
| Tax Inclusion Method | Selected `Standard noninclusive handling` | Candidate field `DefInclusiveTaxFlag` exists, but code mapping/value encoding unresolved |
| Rounding Rule | Selected `Nearest` | Candidate field `RoundingRuleCode` exists; encoded lookup value unresolved |

Do not infer a legal entity, BU, service subscription, country code, tax authority, validation type, conversion type, or checkbox value from screenshot UI selections. A user-supplied query-result screenshot or table may be used as mapping evidence only when the user identifies it as target data and the exact BU name/ID row is unambiguous. If REST name lookups return no BU, an unambiguous target query-result mapping may supply the BU ID; repeated identical rows may be collapsed, while one name mapping to multiple IDs requires user selection. The same evidence may supply BusinessGroupId when REST cannot derive EnterpriseId. Continue to derive PTP ID from the resolved BU through target REST. Record evidence provenance; do not copy target-specific IDs from one run into this reusable skill. For a new country regime, propose and ask about a code only when it is omitted and has no supported default. Use the documented exact-code name default when name is omitted. Preserve every supplied code/name without reconfirmation. Collect the country and start date if absent. For each requested BU subscription, honor the user's supplied option and business details; ask only for missing, conflicting, or unmapped required values. Derive `BusinessUnitId` and `PartyTaxProfileId` from target REST by exact BU name and the matching OU profile. Resolve `EnterpriseId`/`BusinessGroupId` through the approved chain; if no target source returns it, ask the user for the Business Group ID/EnterpriseId only, with the BU name and BU ID in the request, and record its user-provided provenance. Do not ask the user for BU ID or PTP ID when target REST can derive them. Do not replace a user's option, flags, details, or dates with a recommended profile. The mandatory GCO row remains in addition to any user-requested BU rows.

For Create, the template supplies CSV member names, headers, order, and metadata only. Build every row from the explicit user choices, the field-to-CSV mapping below, and approved read-only identity/LOV lookups. A populated setup-data export is not a create prerequisite. If a field's encoding or an option's child-row contract is not mapped, stop that branch and add source-backed guidance; do not copy a convenient existing row. A successful nonproduction import is evidence only for its recorded configuration; it does not establish defaults for other requests.

### Subscription entity and binding map

Use `ASM_SETUP_CSV_METADATA.xml` `XmlNodePath` values as the authoritative nesting map. The direct GCO default is a child of the root regime. Other user-entered details must be placed at their corresponding depth; a child row cannot be made valid by populating only the root code when its usage/subscription parent is missing.

| CSV member | Parent path in the task metadata | What the row represents | Required parent binding columns |
|---|---|---|---|
| `ORA_ZX_BU_GCO_TAX_SUB.csv` | `TaxRegimeVORow/GCOTaxConfigurationSubscriptionDetailVORow` | Root-level default GCO detail, plus any explicit additional GCO detail | `ZX_TAX_REGIME.TaxRegimeCode` |
| `ORA_ZX_BU_REGIME_USAGE.csv` | `TaxRegimeVORow/TaxRegimeUsageVORow` | First-party legal entity/BU regime usage | `ZX_TAX_REGIME.TaxRegimeCode` |
| `ZX_BU_REGIME_SUBSCRIPTION.csv` | `TaxRegimeVORow/TaxRegimeUsageVORow/TaxConfigurationSubscriptionVORow` | User-selected BU subscription option and flags | Root link plus `ORA_ZX_BU_REGIME_USAGE.*` usage-key columns |
| `ORA_ZX_BU_REGIME_SUB_DETAIL.csv` | Above BU subscription path plus `TaxConfigurationSubscriptionDetailVORow` | Party/BU/LE detail for a BU subscription | Root link, usage-key columns, and `ZX_BU_REGIME_SUBSCRIPTION.EffectiveFrom` / `EnabledFlag` |
| `ZX_TAX_REGIME_SUBSCRIPTION.csv` | `TaxRegimeVORow/TaxRegimeUsageVORow/TaxServiceSubscriptionVORow` | Tax service/provider subscription | Root link plus `ORA_ZX_BU_REGIME_USAGE.*` usage-key columns |
| `ORA_ZX_SERVICE_SUBSCRIPTION_EXCLUSION.csv` | Above tax-service path plus `TaxServiceSubscriptionExclusionVORow` | Excluded application/entity/event class | Root link, usage-key columns, and `ZX_TAX_REGIME_SUBSCRIPTION.EffectiveFrom` / `EnabledFlag` / `ProdFamilyGrpCode` |
| `ORA_ZX_BU_REGIME_TAX_PROFILE.csv` | `BusinessUnitTaxProfileVORow` | BU tax profile defaults and controls | Use the exact template identity columns and the confirmed BU profile mapping; do not fabricate a root link |

### Create row mapping

| Member / field group | Create value source | Validation |
|---|---|---|
| `ZX_TAX_REGIME.csv`: `TaxRegimeCode`, `TaxRegimeName`, `CountryOrGroupCode`, `CountryCode`, `EffectiveFrom` | Confirmed code/name; country choice maps to `COUNTRY`; exact country LOV; confirmed start date | Uppercase code, max 30; name max 80; unique enabled/non-obsolete territory; exact duplicate BOSS check |
| Root `TaxCurrencyCode`, `TaxPrecision`, `MinimumAccountableUnit`, `RoundingRuleCode` | Preserve explicit values; if one pair member is explicit derive its blank companion from that value; if both are blank derive from the exact currency pair; `NEAREST` only through the documented RI fallback | Record source per field; reject a supplied or derived value above its currency counterpart, and confirm lower values before preserving them |
| Root control fields named in `ora-resource/ora_defaulting_rules.md`, plus `RegimeTypeFlag` | For the explicitly selected reviewed country/GCO profile, the mapped defaults are `N` boolean controls, `IMMEDIATE` settlement, `B` exemption process, `L` bucket, and `I` regime type. Apply these only to blank cells when that profile is selected; preserve supplied values. `RecordTypeCode` is always set by the builder to the task-wide default `USER_DEFINED` and is never requested from or honored from user input. | Each configurable field must be supplied or have a source-backed rule for the chosen configuration |
| `ZX_TAX_REGIME_TRANSLATION.csv`: parent code, `Language`, `SourceLang`, `TaxRegimeName` | New root code, confirmed language/source-language codes, new root name | At least one complete translation row; no copied rows |
| `ORA_ZX_BU_GCO_TAX_SUB.csv`: root link, `TaxRegimeCode`, `EffectiveFrom`, GCO owner, view and option fields | New root code/start; `FirstPtyOrgId=-99` and `ParentFirstPtyOrgId=-99` are mandatory for every regime. `RecordTypeCode` is builder-defaulted to `USER_DEFINED`. Other GCO fields use the user-confirmed design or the explicitly selected, tested GCO mapping. | Exactly one GCO row per root; reject missing/incorrect `-99` IDs and unsupported other GCO fields |
| `ORA_ZX_BU_REGIME_USAGE.csv`: root link, owner type, BU/LE name and identity | New root code, selected BU/LE, freshly resolved target `BusinessUnitId` and matching OU `PartyTaxProfileId`; resolved or user-provided `EnterpriseId`/`BusinessGroupId` with provenance | Never copy or hardcode customer-specific BU/PTP IDs. Do not ask for BU/PTP IDs if REST can resolve them. If EnterpriseId cannot be derived, request only that value (or its BU query-result mapping) and record its source; never silently reuse an ID from another environment. |
| All root/child rows containing `RecordTypeCode` | Always serialize `USER_DEFINED`, the task-wide default. Ignore any input value for this field and record the defaulting in the builder diagnostic. | Never prompt for or preserve a user-supplied record type |
| `ZX_BU_REGIME_SUBSCRIPTION.csv` and `ORA_ZX_BU_REGIME_SUB_DETAIL.csv` | Preserve the user's supplied option, flags, views, and dates. Resolve BU identity freshly; bind usage, subscription, and every required detail row to the new root and to each other. Do not substitute the observed Party Overrides example when the user supplied another design. Builder sets any `RecordTypeCode` column to `USER_DEFINED`. | A BU-inclusive option needs a complete mapped child set. Block only when required values are missing/contradictory or the supplied shape cannot be mapped; report the exact gap |
| Service subscription, exclusion, and BU tax-profile members | Explicitly requested and separately mapped values | Leave header-only for the tested profile when not requested; block unsupported requested rows |

The dotted columns encode parent relationships. Bind each child to the newly supplied parent row and reject orphan or ambiguous matches. Resolve BU names, `BusinessUnitId`, and OU `PartyTaxProfileId` through the approved REST chain on every run. Resolve `EnterpriseId`/`BusinessGroupId` from the target when possible; otherwise request the value from the user for that exact BU and record its provenance. The builder never reads a populated task export. After Create, use only the approved REST readback. If it does not expose every CSV field, report that verification limit; do not run a populated data export as part of creation.

## Input and ZIP generation

Before each build, obtain the current same-task **template/spec** ZIP and refresh only the approved lookup snapshots needed for the selected target. Apply the create mapping above and `ora-resource/ora_defaulting_rules.md`; preserve explicit values. Do not request a populated FSM setup-data export. Record `--target-environment`, the template hash, lookup identity, and the source of every derived field. A missing mapping or required value blocks the affected candidate.

Use `scripts/create_regime_input_scaffold.py` with the exact template ZIP, then fill its CSV arrays from the mapping and confirmed choices. For an explicitly selected India standard country/GCO design, pass `--create-profile in-standard-gco`; the builder fills its reviewed root controls and GCO row from the mapping above. For another design, supply those mapped values explicitly and block any unsupported field contract. Always supply confirmed translation rows. The builder does not accept `--reference-export` or `--reference-regime`. Pass `--lookups <snapshot.json>` with the target environment, country defaults, currencies, and territories; geographies is optional. The ZIP metadata is copied byte-for-byte from the template.

The scaffold and ZIP builders accept input files only from the active project workspace or this task's `noship/tests/manage-tax-regimes/` tree. Persist outputs only beneath an active project's `artifacts/`, `exports/`, `baselines/`, `decisions/`, or `blueprints/` directory, or beneath this task's `noship/tests/manage-tax-regimes/` tree. The builders reject traversal, symlinked path components, and existing output files; output publication uses exclusive, no-follow creation.

Use read-only lookup routes through `core.fusion-api.rest-api-client`. The ZIP builder consumes local snapshots and does not make Fusion calls:

- Country rounding: `GET /api/boss/data/objects/ora/erpCore/taxSetup/v1/countryTaxDefaultControls` (user-provided BOSS BO path), filtered by exact country code. Preserve an explicit user value; otherwise use a unique country response value, then fall back to RI `create_regimes` `NEAREST` if the country response has none. Identify the source in the diagnostic.
- Currency: `GET /fscmRestApi/resources/11.13.18.05/currenciesLOV`; filter by issuing territory and inspect `EnabledFlag`, `CurrencyFlag`, `Precision`, `MinimumAccountableUnit`, `StartDateActive`, and `EndDateActive`. `ActiveDate` as a top-level query parameter returned HTTP 400 in the validated target environment. IN returned INR and precision 2, but no MAU; apply the user-confirmed paired derivation rather than treating the omitted MAU as unresolved.
- Country geography identity: `GET /fscmRestApi/resources/11.13.18.05/territoriesLOV/{CountryCode}`; require exact code and enabled/non-obsolete status. `TerritoryShortName` is lookup evidence and is not copied into `GeographyName`. For state, city, ZIP, postal, or other geography, require the exact user-selected type/name and a reviewed CSV field mapping before generation; lookup alone is not authorization to serialize it.
- Country-only FSM validation does not require `geographiesLOV`. An empty contextual LOV does not establish missing country setup and must not trigger a geography import. Validate the exact enabled/non-obsolete territory; keep all `Geography*` fields blank. Separately mapped finer geography scopes remain outside this task.

Example shape (replace placeholders with actual approved configuration values):

```json
{
  "ZX_TAX_REGIME.csv": [
    {
      "TaxRegimeCode": "<user value>",
      "EffectiveFrom": "<user value>",
      "CountryCode": "<value only after country mapping is confirmed>"
    }
  ],
  "ZX_TAX_REGIME_TRANSLATION.csv": [
    {
      "ZX_TAX_REGIME.TaxRegimeCode": "<same regime code>",
      "Language": "<confirmed language code>",
      "SourceLang": "<confirmed source language code>",
      "TaxRegimeName": "<user value>"
    }
  ],
  "ORA_ZX_BU_GCO_TAX_SUB.csv": [
    {
      "ZX_TAX_REGIME.TaxRegimeCode": "<same regime code>",
      "TaxRegimeCode": "<same regime code>",
      "EffectiveFrom": "<same start date>",
      "FirstPtyOrgId": "<mapped GCO owner>",
      "ParentFirstPtyOrgId": "<mapped GCO parent>",
      "ViewOptionsCode": "<mapped view>",
      "RecordTypeCode": "USER_DEFINED",
      "SubscriptionOptionId": "<mapped option ID>"
    }
  ]
}
```

The example omits the root controls for readability. Fill every root control named in the defaulting rules before invoking the builder.

The builder rejects unknown members/headers, malformed row widths, duplicate root codes, unresolved parent bindings, missing root controls, missing mapped GCO/translation rows, and nonblank unmapped `Geography*` values. For a user-authorized BU/LE subscription addition to an existing regime, use `--existing-regime-update` only with a complete exact regime lookup snapshot containing exactly one matching root and a matching effective start date. This flag permits local root-inclusive candidate generation; it does not authorize import or a general root-field update. The builder preserves template member order and metadata. For country-level rows, all `Geography*` columns remain blank by default; the deprecated `--omit-country-geography` option is retained only for command compatibility. Candidate structure does not prove Fusion acceptance; use governed Data Loader preview.

## Validation and import routing

1. Confirm project/environment, same-task template identity and hash, and the user's configuration decisions.
2. Run `scripts/build_regime_zip.py` locally with `--target-environment <active-environment-key>` and inspect its diagnostic JSON and archive hash. Stop before import unless the diagnostic target environment matches the active project, every mapped root control is nonblank, and each generated default has provenance. A blocker, missing field, stale/mismatched template, or conflicting source means the candidate is not ready for Data Loader.
3. Run `shared.validation.setup-data-validator` against the candidate when supported; treat its acceptance as a separate validation result.
4. Before import, require the active Run Book to have a Data Loader task bound to `ZX_MANAGE_TAX_REGIMES`; use `core.data-loader` for validation/import. Do not use direct REST, browser automation, or another loader path.
5. Before submission, require every requested `ZX_BU_REGIME_SUBSCRIPTION.csv` row to have the child-detail row set prescribed by the confirmed option mapping. Preserve every required view row for that option; do not assume a parent subscription row alone is sufficient. Reject orphan, missing, or ambiguous detail-parent bindings.
6. After a successful import, use the approved read-only BOSS subscription/regime GET and BU/Party Tax Profile REST identity chain. Resolve each BU by exact name through `subscriptionBusinessUnits`; only when there is no exact subscription row, use active `finBusinessUnitsLOV` as the BU-ID fallback. Require the sources to agree if both return a BU ID, then resolve exactly one matching OU profile through `partyTaxProfiles`. Derive EnterpriseId from subscription REST or `contractBusinessUnits.BusinessGroupId` under the confirmed mapping; if REST cannot derive it, request only EnterpriseId/BusinessGroupId from the user and record its provenance. Verify BOSS has subscription detail rows whose `firstPartyOrganization.id` equals the resolved `PartyTaxProfileId` for the requested effective interval. Compare the matched owner names and count with the requested BU list; a successful FSM process or aggregate loaded-object count does not prove that every requested subscription was created. If any requested BU is missing, classify the result as a mapping/persistence mismatch and do not report the setup as complete. Do not run a populated data export for post-create verification; report fields that the approved REST readback cannot verify.
7. For a test case executed under `pillars/erp/financials/transaction-tax/noship/tests/manage-tax-regimes/`, save the exact candidate ZIP as `input.zip` in that case's folder before Data Loader submission. Record its SHA-256, UCM Content ID, request/process IDs, sanitized result, and readback evidence beside it. Never reconstruct or reserialize the ZIP after submission. Negative cases blocked before ZIP creation record no ZIP and explain why. Keep test-only packages and evidence in this `noship/tests` tree; ordinary implementation artifacts remain under the active project workspace.
8. A user request to create a local candidate does not authorize a Fusion import. Follow the Data Loader and Run Book's own approval gate for any later external mutation.

## Evidence and limits

For the required user-facing outcome after any Regime or subscription import,
follow [Transaction Tax post-load result reporting](../ora-resource/ora_transaction_tax_result_reporting.md).

Reviewed RI implementation evidence confirms the `REGIME` create mapping, RI-specific defaults, translation handling, default GCO subscription detail, and usage/subscription-option handling. The root insert maps code from `program_name`, fixes regime level to `COUNTRY`, takes the country from the interface country value, uses interface effective dates, sets rounding to `NEAREST`, and hardcodes multiple control flags. This evidence applies only to that RI path and does not establish the FSM CSV contract. Separately, a nonproduction FSM import and BOSS REST readback established successful serialization and persistence for one tested country/BU profile. Do not generalize that result to untested geography levels, service subscriptions, BU tax-profile rows, or alternate subscription options.

The Oracle Financials 26D REST catalog was checked for a country-default read endpoint; no documented REST resource for `ZX_FC_COUNTRY_DEFAULTS` was found. Do not guess an endpoint or call an unverified URL. Use an authorized country-default UI inquiry/export or an exact REST contract if one becomes available; then pass the sanitized lookup rows to the local builder.

## Project artifacts

Persist ordinary implementation inputs, generated candidates, hashes, sanitized diagnostics, and validation evidence under the active project task artifact directory. The explicit Transaction Tax `noship/tests/<task-name>/` policy owns test-case ZIPs and evidence. Do not store credentials, tokens, or unrelated customer data. Record each run and estimated token usage under the project conventions.
