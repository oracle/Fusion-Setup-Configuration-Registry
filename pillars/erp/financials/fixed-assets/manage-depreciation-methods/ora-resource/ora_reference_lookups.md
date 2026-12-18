# Reference Lookups

## REST Verification Source

Use core.fusion-api.rest-api-client for declared method/reference-set BOSS reads.
Complete coverage and exact identity are required before absence is claimed.
The shared task exporter supplies the FSM contract and, only when explicitly
authorized, complete existing setup evidence. Use shared clients unchanged;
no local REST helpers, guessed endpoints, or per-record request loops.

### Read and Export Contracts

| Resolver | Declared source | Match / completion rule |
|---|---|---|
| resolve_method_reference_set | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets using target-supported filtering and complete pagination | setName, setCode, setId, items, hasMore and collection completeness evidence |
| resolve_method_export_metadata | Delegate to shared.setup-export.task-level-export in its default template/spec mode. Read the completed FileContent ZIP and ASM_SETUP_CSV_METADATA.xml through its declared artifact contract. | CSV Member Contract, XML Attribute Types, qualified parent keys, NodeSequence, BatchName, ImportSequence, ProcessRelease, task/environment/status, header bytes |
| resolve_existing_depreciation_method | GET /api/boss/data/objects/ora/erpCore/fixedAssetsSetup/v1/assetDepreciationMethodsView using only target-supported query parameters | methodCode, lifeInMonths, disabledFlag, setIdSet.setId, returned method identifier, and available parent/child fields |
| resolve_method_child_configuration | Delegate populated evidence to shared.setup-export.task-level-export with --data only after explicit setup-data authorization. Inspect the completed same-task ZIP using CSV Member Contract; use qualified child keys for flat/formula and unqualified code/life/set for the rate service. | Applicable parent CSVs; ORA_FA_DEPRECIATION_RATE_SERVICE.csv Year, PeriodPlacedInService, Rate, MethodCode, LifeInMonths, SetCode, ProratePeriodsPerYear, RateSourceRule; flat child BasicRate, AdjustingRate, AdjustedRate; formula child FormulaActual, FormulaDisplayed, FormulaParsed, OriginalRate, RevisedRate, GuaranteeRate |
| resolve_depreciable_basis_rule | Packaged Fixed Flat-Method Basis Rules below, supplied as fixed UI choices by the user | Validate the exact supplied label for Flat only; no live call and no numeric import identity returned |

## Import Interpretation Boundaries

A current same-task template/spec with required members, headers and
ASM_SETUP_CSV_METADATA.xml is valid schema evidence for the first definition.
Zero data rows are valid. This does not prove a requested method is absent:
require complete method-read coverage or authorized complete setup-data evidence.
Then construct the new requested subtype header/details from validated inputs,
explicit defaults, and intentional blanks. Do not require a donor method merely
because the template contains no data.

## Lookup Operations

Use only through core.fusion-api.rest-api-client after the active workflow's
input, target, and access checks. Use the declared read paths and current
same-task export contract. If the selected route is unavailable or incomplete,
follow its export fallback; do not choose an undeclared API.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_method_reference_set | A method is created or selected | Confirmed target and supplied or defaulted set name | Match the selected set name exactly; require one distinct name/code identity and numeric ID only when the selected BOSS join needs it. Any supplied code must resolve to this same set. | Validated business set name and exact SetCode; internal setId when required | Zero exact matches is missing setup only after complete successful retrieval. Multiple distinct identities, missing required fields, failed or partial reads block selection; never substitute another set if the selected set fails validation. |
| resolve_method_export_metadata | Before package preparation or immutable-artifact validation | Confirmed target; FA_MANAGE_DEPRECIATION_METHOD; current completed template/spec artifact | Require exact task/target, completed process and metadata, readable ZIP with passing CRC, exact header byte/order inventory, unique BO/member matches, XML attribute/type counts, and supported member-to-batch relationships. | Proven parent/child schema and artifact-integrity receipt; no target-state finding | Wrong task/target, missing member or metadata, mismatched types/headers, duplicate ZIP member, unsafe path, or incomplete export blocks preparation. Template-only rows do not prove existing configuration, rate units, or flag encodings. |
| resolve_existing_depreciation_method | Before proposing creation or confirming an existing match | Confirmed target, exact Method Code, resolved reference set, normalized life when applicable | Match exact code plus set and applicable life. A same-code record with a different life or set is a different identity. Use the completed same-task export for fields/children absent from this view. | Parent identity, Disabled value evaluated under Disabled State Verification, existence evidence, and fields actually returned | If hasMore is true, or lookup fails/is incomplete, use shared.setup-export.task-level-export and its declared gates for a complete same-target FA_MANAGE_DEPRECIATION_METHOD export; do not assume absence or invent further BOSS paging. Duplicate exact identities block. |
| resolve_method_child_configuration | Table, flat-rate, or formula configuration must be compared | Exact resolved method; resolve_method_export_metadata receipt; complete current same-target populated export when existing state is needed | Match parent MethodCode/LifeInMonths/SetCode exactly, preserving target-proven null-life representation. Flat and formula children must match their own qualified parent triple. Table rates must match their unqualified parent triple and unique Year/PeriodPlacedInService coordinates. Require complete exported scope. | Exact owned child rows and all supplied values for comparison; header/type and serialization mapping, with value-level rate/flag/formula gaps reported separately | A template, missing or orphan children, incomplete export, ambiguous key, or unresolved rate/formula interpretation blocks affected comparison; never Existing-Identical from header equality alone. |


## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_depreciable_basis_rule | Method Type is Flat-rate and a basis-rule name is supplied | Fixed Flat-Method Basis Rules table below; supplied label and method type | Match one listed label after case/whitespace normalization; no fuzzy matching. UI Flat is the client Flat-rate type. Do not infer a choice from Cost/NBV, method name, option order, or another method | Validated canonical business label and Flat-only applicability; numeric mapping belongs to resolve_depreciable_basis_rule_import_value | Unknown label: present the fixed choices and request correction. Non-Flat selection: report field not applicable; do not silently change method type or apply the rule |
| resolve_depreciable_basis_rule_import_value | A supplied Flat-rule name needs an import ID | Fixed Flat-Method Basis Rules table below | Match the name after case/whitespace normalization and check its listed type/basis compatibility. Map the ID internally; no existing method or additional lookup is required | DeprnBasisRuleId; show the business name to the customer | Unknown/ambiguous name, incompatible selection or explicit target conflict: report the issue without guessing an ID |
| resolve_method_formula_design | Formula create | Approved business formula, or eligible supplied exact bundle/reference; confirmed calculation examples when supplied or requested | Follow Business Formula Intake in ora_input_validation.md; FSCR prepares supported representations internally or preserves an eligible exact bundle unchanged. Verify current Formula parent/child mappings. Run resolve_formula_calculation for supplied/requested examples | Internal formula representations, conversion-profile or source provenance, separately labelled local calculation results; requested identity preserved | Unsupported conversion is a catalog_or_metadata_mismatch framework gap, not missing customer JSON. Preserve business input and stop affected packaging. A separate Fusion calculation-test receipt is not required |
| resolve_formula_calculation | Formula calculation validation is requested or calculation examples accompany Formula design | Approved business or actual expression, confirmed test inputs and expected decimal rates where provided | Execute Formula Calculation Checks below locally; compare each supplied expected result at ten decimal places | Per-example inputs, rate, comparison outcome, original formula fingerprint and local-only evidence | Request only missing business test inputs; report mismatches, numeric errors and unsupported cases separately. Never require parsed expressions or infer a Fusion Test Formula result from local execution |

<a id="business-formula-preparation"></a>

For formula inputs, validation and preparation requirements, use
[Business Formula Intake](ora_input_validation.md#business-formula-intake).

The helper prepares these two formulas, preserving the supplied business text:

| Profile | Business formula | Required method rates |
|---|---|---|
| `reciprocal-life-v1` | `1 / <Life>` | None |
| `guarantee-rate-switch-v1` | `Decode(Sign(Floor(<Cost>*<Guarantee Rate>)-Floor(<Begin NBV>*<Original Rate>)), 1, <Revised Rate>, <Original Rate>)` | Guarantee Rate, Original Rate, Revised Rate; explicit units |

For the switch, collect the three rates with explicit units and pass them through
`--rates` as decimal fractions (`0.02` = 2%). Use the returned `formula_rates`
in the Formula child row. Do not copy example rates or request sample asset values.
Example using synthetic rates:

```sh
python3 pillars/erp/financials/fixed-assets/manage-depreciation-methods/scripts/validate_formula.py \
  --prepare-formula 'Decode(Sign(Floor(<Cost>*<Guarantee Rate>)-Floor(<Begin NBV>*<Original Rate>)), 1, <Revised Rate>, <Original Rate>)' \
  --rates '{"GuaranteeRate":"0.01","OriginalRate":"0.02","RevisedRate":"0.03"}' \
  --dry-run
```

Retain the preparation receipt. Other formulas require supported conversion
evidence; do not rewrite them to fit these profiles. Preparation is local only;
the existing target-verification and import-approval workflow still applies.

### Life Normalization

Use [the local helper](../scripts/validate_formula.py) in `--normalize-life`
mode to validate life arithmetic before identity comparison and package design.
This mode is separate from formula evaluation and performs no Fusion calls or
depreciation expense calculation. It does not default a missing life amount.

```sh
python3 pillars/erp/financials/fixed-assets/manage-depreciation-methods/scripts/validate_formula.py \
  --normalize-life --years 5 --months 6 --dry-run
```

The preview returns `LifeInMonths: 66`, `UseLifeInPeriodsFlag: N`, and UI life
5 years / 6 months. Alternatively supply `--life-in-months 66`. When total
months and components are both supplied, they must agree. Components must be
nonnegative whole years and residual months 0 through 11; total life is positive.

For explicit Calculated life in periods, use `--normalize-life
--life-in-periods 24`: the stored `LifeInMonths` value is **24**, with
`UseLifeInPeriodsFlag: Y`; do not multiply it by 12 or display it as years/months.
Reject mixed period and month inputs. Remove `--dry-run` for a `normalized`
result; `ready` denotes a preview. Neither status means Fusion-tested or import-ready.
Keep target metadata, field limits, supported method type and current workflow
checks authoritative; this arithmetic helper creates no rows or ZIPs.

Source evidence: Fusion `depreciationSetup/methods/model`:
`DepreciationMethodEOImpl.java`, `get/setTransLifeInYears`,
`get/setTransLifeInMonths`, and `get/setTransLifeInPeriods` (inspected ADE
workspace: `vbalantr_bug_fixes`). The entity stores the period count in the same
life field when the flag is Y. This is repository source evidence, not public
Oracle API documentation or proof of the target environment's release.

### Formula Calculation Checks

Use [the local checker](../scripts/validate_formula.py) for the approved business
or actual expression. The business token `<Life>` maps to `LIFE_IN_YEARS` for
local evaluation only; the source fingerprint retains the original text. It
implements the numeric subset of the shared UI calculation logic,
including required-input checks and final rounding to ten decimal places. It
executes no SQL or Java. Calculation mode does not generate import expressions;
the separate preparation mode above supports only its maintained profile.
For a standalone local test, do not enter the create/import graph, require a Run
Book, authenticate or change a method. Formula creation uses this check through
resolve_method_formula_design when examples are supplied or testing is requested.

1. Recover the approved business formula or supplied actual expression and test values from the request. Use
   only inputs referenced by that expression. Reuse explicitly supplied method
   life in years for a life-based example; ask for other missing test inputs.
   Remaining Life 1/2 are years; Remaining Life in Months is a month count.
   Preserve the source expression unchanged, including constants and whitespace;
   the helper translates the supported business token internally for arithmetic.
2. Invoke the checker for each confirmed example. Expected rates are decimal
   fractions: convert an explicitly stated 40% to 0.4. Never use the checker's
   own output as its expected answer. From the repository root, for example:

   ```sh
   python3 pillars/erp/financials/fixed-assets/manage-depreciation-methods/scripts/validate_formula.py \
     --formula '1/<life>' --inputs '{"LIFE_IN_YEARS":"5"}' --expected-rate 0.2

   python3 pillars/erp/financials/fixed-assets/manage-depreciation-methods/scripts/validate_formula.py \
     --formula 'GREATEST(2 / LIFE_IN_YEARS, 1 / REMAINING_LIFE1)' \
     --inputs '{"LIFE_IN_YEARS":"5","REMAINING_LIFE1":"4"}' --expected-rate 0.4
   ```

3. Supply numeric input keys using the actual variable names: LIFE_IN_YEARS,
   SALVAGE_VALUE, PRODUCTION_CAPACITY, REMAINING_LIFE1, REMAINING_LIFE2,
   ORA_FA_SIMPLE_INTEREST_RATE or ORA_FA_REMAINING_LIFE_PERIOD. Simple interest
   uses the UI annual percentage convention. SHORT_FISCAL_YEAR_FLAG is YES/NO,
   defaulting to the unchecked NO when omitted. The helper lists missing business
   prompts. Do not infer values from the parsed expression or another method.
4. Report `passed` only for a matching supplied expected rate. `calculated`
   means a result without an expected comparison; `ready` is dry-run only.
   `failed`, `missing_input`, `invalid_input`, `invalid_formula`,
   `calculation_error` and `unsupported` are not passes. Missing/invalid samples
   do not by themselves prove the underlying formula is invalid. Retain each
   positive or negative sample separately; do not manufacture an overall pass.
5. Arithmetic, GREATEST/LEAST, DECODE, SIGN, FLOOR/CEIL, ABS, NVL, ROUND and
   bounded integer POWER are supported for numeric inputs. Database-context
   variables such as COST/BEGIN_NBV and compound-interest fractional powers
   are unsupported locally. Preserve this outcome without guessing an API or
   executing database SQL. The helper's numeric/complexity limits also return
   unverified cases rather than an assumed Oracle result.

Show only the business formula, sample inputs, expected/calculated rate and
`Local calculation` outcome. Persist JSON output, exact source/input references
and formula fingerprint in the active project's validation artifacts during a
runtime workflow; record token usage there. `fusion_test_status` stays `not_run`.
Local checking does not replace Fusion Test Formula evidence, approve import or
rewrite an immutable ZIP. Import-as-supplied creation and saved-value readback
retain their existing scope; a requested calculation check has its own outcome.

### Fixed Flat-Method Basis Rules

Map the supplied rule name to its import ID internally. Match names after case/
whitespace normalization and check the listed Flat calculation basis and asset
type. No existing target method or additional lookup is required. Unknown names,
incompatible selections or explicit target conflicts must be reported without
guessing an ID. A missing rule selection is not automatically defaulted.

| Rule name | Internal ID | Flat calculation basis / asset type |
|---|---:|---|
| Use Transaction Period Basis | 1 | NBV / ALL |
| Use Fiscal Year Beginning Basis | 2 | NBV / ALL |
| Flat Rate Extension | 3 | NBV / ALL; COST / ALL |
| Period End Balance | 4 | COST / ALL; NBV / ALL |
| Year End Balance | 5 | NBV / ALL |
| Year End Balance with Positive Reduction Amount | 6 | COST / ALL; NBV / ALL |
| Period End Average | 7 | NBV / ALL; COST / ALL |
| Year To Date Average | 8 | COST / ALL; NBV / ALL |
| Year End Balance with Half Year Rule | 9 | NBV / ALL |
| Use Recoverable Cost | 10 | COST / ALL |
| Beginning Period | 12 | NBV / ALL; COST / ALL |
| Polish 30% With A Switch To Declining Classical And Flat Rate | 13 | COST / NON_GROUP |
| Polish 30% With A Switch To Flat Rate | 14 | COST / NON_GROUP |
| Polish Declining Modified With A Switch To Declining Classical And Flat Rate | 15 | COST / NON_GROUP |
| Polish Declining Modified With A Switch To Flat Rate | 16 | COST / NON_GROUP |
| Polish Standard Declining With A Switch To Flat Rate | 17 | COST / NON_GROUP |
| Year To Date Average with Half Year Rule | 18 | COST / ALL |
| Polish tax standard declining method with a switch to flat rate with polish adjustment calculation basis applied. | 20 | COST / NON_GROUP |
| Polish tax standard declining method with a switch to flat rate without polish adjustment calculation basis applied. | 21 | COST / NON_GROUP |

The mapping does not establish that an omitted rule ID is mandatory.
A blank UI choice alone does not prove that a blank FSM field is accepted.

### CSV Member Contract

Use the current target export for member inventory, headers, metadata and
encoding. The member mappings below guide package preparation.
Field-rule scope is narrower than the exported schema. Preserve every original
CSV header and XML member when preparing a package; excluded field guidance does
not authorize deleting template columns.
Use this mapping for package structure; current setup values require a data read or export.

| CSV member | Batch | NodeSequence | Columns | Parent or child identity |
|---|---|---|---|---|
| FA_DEPRECIATION_METHOD.csv | CalculatedDepreciationMethod | 1 | 84 | Calculated header: MethodCode, LifeInMonths, SetCode |
| ORA_FA_DEP_FLAT_FORMULA_RATE.csv | FormulaDepreciationMethod | 2 | 85 | Formula header: MethodCode, LifeInMonths, SetCode; contains AnnuityDeprnFlag |
| ORA_FIXED_ASSET_FORMULA_DEPRECIATION_METHOD_RATE.csv | FormulaDepreciationMethod | 3 | 14 | Qualified keys ORA_FA_DEP_FLAT_FORMULA_RATE.MethodCode, ORA_FA_DEP_FLAT_FORMULA_RATE.LifeInMonths, ORA_FA_DEP_FLAT_FORMULA_RATE.SetCode |
| ORA_FA_FLAT_DEPRECIATION_METHOD.csv | FlatDepreciationMethod | 4 | 84 | Flat header: MethodCode, LifeInMonths, SetCode |
| ORA_FIXED_ASSET_FLAT_DEPRECIATION_METHOD_RATE.csv | FlatDepreciationMethod | 5 | 27 | Qualified keys ORA_FA_FLAT_DEPRECIATION_METHOD.MethodCode, ORA_FA_FLAT_DEPRECIATION_METHOD.LifeInMonths, ORA_FA_FLAT_DEPRECIATION_METHOD.SetCode |
| ORA_FA_TABLE_DEPRECIATION_RATE.csv | TableDepreciationMethod | 6 | 84 | Table header, despite the filename: MethodCode, LifeInMonths, SetCode |
| ORA_FA_DEPRECIATION_RATE_SERVICE.csv | DepreciationRateServiceVO | 7 | 13 | Rate rows: MethodCode, LifeInMonths, SetCode, Year, PeriodPlacedInService; carries ProratePeriodsPerYear and RateSourceRule |

### Verified Creation Serialization Profile

Use the listed CSV formats when the current schema supports the fields and
subtype relationships. Populated target examples are not required. Report an
explicit schema conflict instead of changing the mapping.

| Field or group | CSV format | Applies when |
|---|---|---|
| RateSourceRule for Calculated / Table | CALCULATED / TABLE | Apply to the corresponding header and applicable Table rate rows; no invented Calculated rate rows |
| DeprnBasisRule for Cost | COST | Business Calculation Basis only; distinct from the Flat-only numeric DeprnBasisRuleId. Other basis encodings need their own supported mapping |
| DepreciateLastyearFlag | YES / NO for explicit business choices | Use the business choice from ora_defaulting_rules.md or the customer |
| StlMethodFlag | Calculated: YES, fixed. Flat-rate and Formula: NO, fixed. Table: default NO; explicit YES / NO | Match the UI: disabled for Calculated, Flat-rate and Formula; editable for Table. Reject conflicting fixed-setting requests. |
| UseLifeInPeriodsFlag | Y / N when applicable and explicitly selected | Do not use YES / NO for this column or add a period-life value to Flat |
| ExcludeSalvageValueFlag | NO only where the selected subtype profile proves it; omitted nonapplicable field stays blank | Nonblank YES and other subtype combinations require their own evidence; no universal conversion |
| Flat LifeInMonths | True empty field for non-life-based Flat | Do not invent zero or a useful life |
| Flat BasicRate; AdjustingRate; AdjustedRate | Decimal fractions; divide explicit percentages by 100; derive AdjustedRate using ora_defaulting_rules.md | Populate all three fields; do not assume importer derivation |
| Table Rate | Decimal fraction; divide an explicit percentage by 100 (20% becomes 0.2); preserve an explicitly supplied fraction | Apply only to the Table rate-service member; retain every supplied Year/PeriodPlacedInService coordinate |
| Formula AnnuityDeprnFlag | FSCR create policy: `Y` for Yes, `N` for No; blank when omitted | Use the explicit annuity choice. No separate flag-value verification or populated example is required before packaging |

Business defaults are owned by ora_defaulting_rules.md; lookups above resolve
reference sets, rule names and Formula evidence.

### XML Attribute Types and Header Fidelity

| Contract | Verified representation | Required handling |
|---|---|---|
| Header keys | CSVs begin MethodCode, LifeInMonths, SetCode; the XML attribute list orders some fields differently | Preserve CSV header bytes/order from each member. Match XML types by exact attribute name, never by CSV column position. |
| Header fields | LifeInMonths and ProratePeriodsPerYear are int; DeprnBasisRuleId is long; business flags and ordinary text are string | Use the verified creation profile for proven fields; types alone do not establish other requiredness or literals. No numeric-ID guessing. |
| Header flexfields in scope | Attribute1 through Attribute15 and AttributeCategoryCode | Preserve actual header order. Require exact context/label mapping for requested DFF values. |
| Flat details | BasicRate, AdjustingRate, AdjustedRate are decimal; child also has Attribute1 through Attribute15 and AttributeCategoryCode | Use the verified fraction-rate profile and explicitly populate AdjustedRate; retain distinct basic/adjusting pairs. Do not infer units for a changed target from decimal type alone. |
| Formula details | FormulaActual, FormulaDisplayed, FormulaParsed are string; OriginalRate, RevisedRate, GuaranteeRate are decimal | Presence of parsed/actual fields does not prove automatic formula parsing. Do not manufacture engine expressions. |
| Table rate details | Year and PeriodPlacedInService are int; Rate is decimal; keys are unqualified | Do not put the matrix in the table-header member or copy qualified flat/formula keys into this member. |
| Audit fields | CreationDate and LastUpdateDate are dateTime; CreatedBy, LastUpdatedBy, LastUpdateLogin are string | Apply Audit-Field Defaults; header-only exports contain no date/dateTime sample format. |
| Annuity flag | AnnuityDeprnFlag is string only in the reference formula header | Apply the FSCR create policy above; do not add the column to calculated, table, or flat header CSVs. |
| Delete marker | MarkForDelete is string on each header | Apply Create Blank Defaults on create. Reject any marker requesting deletion. Header presence does not authorize deletion or establish other nonblank marker values. |

### Import Batches

| BatchName | ImportSequence | BatchSize | Scope |
|---|---|---|---|
| CalculatedDepreciationMethod | 0 | 500 | Calculated method header |
| FormulaDepreciationMethod | 1 | 500 | Formula header and formula child |
| FlatDepreciationMethod | 2 | 500 | Flat header and flat child |
| TableDepreciationMethod | 3 | 500 | Table method header |
| DepreciationRateServiceVO | 4 | 500 | Rate-service rows after the relevant method header |

Retain these relationships in the original metadata; do not hand-rewrite its
service or node paths. ZIP member order is not ImportSequence. Do not populate
the same requested method in every header merely because the schemas overlap.
Production creation is outside this skill's current FSM route. The inspected
VM migration implementation exports Calculated, Formula, Flat and Table and has
no dedicated Production import dispatch; generic import acceptance is unverified.
Do not manufacture a Production batch or reuse the Calculated batch to bypass scope.

### Business Fields and Export Mapping

Use business labels in defaulting, validation and previews. These are descriptive
labels, not a claim that every label matches the Fusion screen. For Additional
Information fields, use the configured segment label after context resolution;
the numbered labels below are placeholders. Exact CSV names remain internal.

| Business field | Export column | Mapping rule |
|---|---|---|
| Method Code | MethodCode | UI Name / Method Code; preserve exact supplied code. |
| Life in Months | LifeInMonths | Apply field-wise rules and proven target serialization in the applicable member. |
| Reference Data Set | SetCode | Show the supplied or defaulted set name; use its verified SetCode. Never put setId in a SetCode column. |
| Depreciate in Year Retired | DepreciateLastyearFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Straight-Line Method | StlMethodFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Method Type | RateSourceRule | Apply field-wise rules and proven target serialization in the applicable member. |
| Calculation Basis | DeprnBasisRule | Apply field-wise rules and proven target serialization in the applicable member. |
| Prorate Periods per Year | ProratePeriodsPerYear | Apply field-wise rules and proven target serialization in the applicable member. |
| Description | Name | UI Description; UI Name selects Method Code. |
| Created By | CreatedBy | Apply field-wise rules and proven target serialization in the applicable member. |
| Creation Date | CreationDate | Apply field-wise rules and proven target serialization in the applicable member. |
| Last Updated Date | LastUpdateDate | Apply field-wise rules and proven target serialization in the applicable member. |
| Last Updated By | LastUpdatedBy | Apply field-wise rules and proven target serialization in the applicable member. |
| Last Update Login | LastUpdateLogin | Apply field-wise rules and proven target serialization in the applicable member. |
| Additional Information Field 1 | Attribute1 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 2 | Attribute2 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 3 | Attribute3 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 4 | Attribute4 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 5 | Attribute5 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 6 | Attribute6 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 7 | Attribute7 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 8 | Attribute8 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 9 | Attribute9 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 10 | Attribute10 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 11 | Attribute11 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 12 | Attribute12 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 13 | Attribute13 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 14 | Attribute14 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Field 15 | Attribute15 | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Additional Information Context | AttributeCategoryCode | Resolve configured context and segment label; do not invent a UI label from the column number. |
| Polish Adjusted Calculation Basis | PolishAdjCalcBasisFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Depreciable Basis Rule | DeprnBasisRuleId | Show selected rule name; resolve its identifier internally. |
| Exclude Salvage Value | ExcludeSalvageValueFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Delete Request | MarkForDelete | Apply field-wise rules and proven target serialization in the applicable member. |
| Use Life in Periods | UseLifeInPeriodsFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Disabled | DisabledFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Guarantee Rate Method | GuaranteeRateMethodFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Japan Impairment Calculation Basis | JpImpCalcBasisFlag | Apply field-wise rules and proven target serialization in the applicable member. |
| Annuity Method | AnnuityDeprnFlag | Apply the FSCR create policy: explicit Yes -> `Y`, explicit No -> `N`, omitted -> blank. |
| Formula Parent Method Code | ORA_FA_DEP_FLAT_FORMULA_RATE.MethodCode | Exact owning formula parent value; retain the qualified column name in the CSV only. |
| Formula Parent Life in Months | ORA_FA_DEP_FLAT_FORMULA_RATE.LifeInMonths | Exact owning formula parent value; retain the qualified column name in the CSV only. |
| Formula Parent Reference Data Set | ORA_FA_DEP_FLAT_FORMULA_RATE.SetCode | Exact owning formula parent value; retain the qualified column name in the CSV only. |
| Formula Actual Expression | FormulaActual | Apply field-wise rules and proven target serialization in the applicable member. |
| Formula Displayed Expression | FormulaDisplayed | Apply field-wise rules and proven target serialization in the applicable member. |
| Formula Parsed Expression | FormulaParsed | Apply field-wise rules and proven target serialization in the applicable member. |
| Original Rate | OriginalRate | Apply field-wise rules and proven target serialization in the applicable member. |
| Revised Rate | RevisedRate | Apply field-wise rules and proven target serialization in the applicable member. |
| Guarantee Rate | GuaranteeRate | Apply field-wise rules and proven target serialization in the applicable member. |
| Flat-Rate Parent Method Code | ORA_FA_FLAT_DEPRECIATION_METHOD.MethodCode | Exact owning flat-rate parent value; retain the qualified column name in the CSV only. |
| Flat-Rate Parent Life in Months | ORA_FA_FLAT_DEPRECIATION_METHOD.LifeInMonths | Exact owning flat-rate parent value; retain the qualified column name in the CSV only. |
| Flat-Rate Parent Reference Data Set | ORA_FA_FLAT_DEPRECIATION_METHOD.SetCode | Exact owning flat-rate parent value; retain the qualified column name in the CSV only. |
| Basic Rate | BasicRate | Apply field-wise rules and proven target serialization in the applicable member. |
| Adjusting Rate | AdjustingRate | Apply field-wise rules and proven target serialization in the applicable member. |
| Adjusted Rate | AdjustedRate | Apply field-wise rules and proven target serialization in the applicable member. |
| Period Placed in Service | PeriodPlacedInService | Apply field-wise rules and proven target serialization in the applicable member. |
| Table Rate | Rate | Apply field-wise rules and proven target serialization in the applicable member. |
| Year of Asset Life | Year | Apply field-wise rules and proven target serialization in the applicable member. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_method_flexfield_design | New-definition readiness and immutable create-ZIP validation, even when DFF input is omitted | Immutable batch identity, target, method identities, subtype and supplied context/segment values | One completed FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS data export through core.fusion-api.apps-common.descriptive-flexfields; execute Method DFF Resolution | Definition/process identity, application/DFF/context, enabled segments, requiredness, columns and type/value-set contracts | Scope each method header and Flat-rate child independently against the same batch definition | Required-field maps, validated values, conversions, import mappings and evidence; NO_CONFIGURED_DFF for an empty applicable scope | Missing required values or invalid input returns missing_or_invalid_input; incomplete or ambiguous metadata/mapping returns unverified. Apply the scoped empty-outcome rule below; NO_CONFIGURED_DFF returns resolved |

### Method DFF Resolution

Apply [Shared Fixed Assets DFF Rules](../../SKILL.md#shared-fixed-assets-dff-rules)
before the definition checks below; `NO_CONFIGURED_DFF` is a resolved outcome.

Obtain one completed same-environment Manage Fixed Assets Descriptive
Flexfields data export per immutable create batch through
core.fusion-api.apps-common.descriptive-flexfields. Use
FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS, Financials / Fixed Assets;
resolve task sequence and export eligibility through the authoritative catalog
and shared export workflow. The parent obtains populated-export authorization
through that workflow before process creation; this resolver is not export
consent. Keep this definition export separate from the
method task's import schema and existing-method data export.

Reuse the definition export for all methods and rate rows in the unchanged
batch, including final ZIP validation and approval replies. A new batch or
changed batch/environment needs a new export; never export per method or row.
Retain batch identity, environment, ProcessId, ZIP reference, completion and
coverage evidence through the calling project workflow.

1. Resolve ordinary method DFF from FND_APP_DESCRIPTIVE_FLEXFIELD.csv:
   ApplicationId=140 and DescriptiveFlexfieldCode=FA_METHODS. For Flat-rate
   details, resolve ApplicationId=140 and DescriptiveFlexfieldCode=FA_FLAT_RATES
   separately from the same export. Scope each context and field map to its
   own DFF and owning method or rate row; never copy header DFF values to children.
   Continue with configured scopes when another scope returns NO_CONFIGURED_DFF.
   A missing parent with matching child definitions, conflicting identity or
   ambiguous mapping remains unverified; unrelated DFF rows are not a conflict.
2. Read enabled global definitions from
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv for each applicable DFF.
   Resolve a supplied context from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv
   by one exact enabled ContextCode, otherwise one exact enabled Name. Read
   enabled context-sensitive definitions from
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv for that exact application,
   DFF and context. Blank context does not waive global requirements.
3. Require nonblank values for every applicable RequiredFlag=Y segment,
   including hidden segments, even when no DFF input was supplied. Recover
   supplied values before asking one concise question using business prompts
   and the affected method or rate pair. Validate optional supplied values too.
   Match unique current ColumnName, SegmentCode or Prompt within the applicable
   scope; reject unknown, disabled, out-of-context, ambiguous or conflicting input.
4. Delegate read-only value-set verification to Manage Fixed Assets Flexfield
   Value Sets through its shared/core route. With no ValueSetCode, validate the
   supported column contract. Format Only checks type, format, length,
   precision, scale and range; Independent checks exact eligible membership;
   Dependent also checks the eligible parent/value pair. Table membership and
   other unsupported validation types return unverified under the current
   delegated contract. Never create, enable or modify a set or value.
5. Retain supplied values and canonical conversions separately and show
   conversions in review. Map enabled segments by current metadata to the
   owning subtype's actual import headers. Method headers use their own
   AttributeCategoryCode and Attribute1 through Attribute15; Flat children
   use their own equivalent columns. Do not infer a segment label from its
   column number or add DFF columns to Table rate-service or Formula children.
6. Regional/global flexfields use their own metadata identity and mappings
   only when a regional context is supplied. Resolve that identity from the
   current definition export; do not assume it equals the ordinary DFF or
   reuse application/context mappings. With no regional context, record the
   request-scope exclusion and continue ordinary DFF validation.

For immutable ZIPs, validate captured context and values without rewriting
the archive. A missing required or invalid value needs a separately reviewed
corrected package. After import, the parent must fresh-verify every approved
context and value using the same field map. This flow populates existing
DFF definitions; it does not create or deploy flexfields. Export-only discovery
and a verified existing no-op without DFF changes do not invoke this resolver.


## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Existing identity found | Compare all requested header fields and applicable complete child configuration. Classify Existing-Identical only with complete equivalent evidence; otherwise Existing-Different or Comparison-Incomplete. Apply Disabled State Verification in ora_defaulting_rules.md: blank/null alone is not an issue when no state was requested. Explicitly disabled matches must be disclosed and cannot be silently reused or duplicated. |
| Create request conflicts | Present exact business differences and request a different identity for creation. Changes to an existing definition or its children are outside this skill's current scope; never reinterpret create as update. |
| Fresh target export is required | Use resolve_method_export_metadata for schema and resolve_method_child_configuration for explicitly authorized populated state. Record target, task, scope, terminal export result, artifact integrity, and metadata coverage. A schema-only template cannot prove existing data or update eligibility. |
| Undocumented BOSS fields or filters | Do not infer camelCase names from database columns. Record the rejected or absent contract. For the existing-method view, use the declared populated-export fallback; other unresolved lookups stop until their own contract is established. |
| Read-only authentication rejection | Use the selected core authentication/client behavior for one known-recoverable refresh. Never switch environment or use a browser as an undeclared lookup route. |

### Reference Data Set Verification

Use the same selected-name validation pattern as Manage Prorate Conventions:
escape the filter literal through the shared client, page the filtered setIdSets
collection completely, and resolve name validity and SetCode together. Reuse the
result for the unchanged target and selected name. If the method-view join needs
a numeric setId and the result does not supply one unambiguous ID, use the declared
same-task populated export to compare the verified SetCode. Do not guess an ID or
make a second set-code lookup.

### Grouped REST Retrieval

Deduplicate exact requested code/life/set identities and reference-set selectors
for the unchanged batch. Use target-supported BOSS parameters and verify visibility,
response shape and completeness. Method-view hasMore true or incomplete retrieval
uses the existing declared complete-export fallback; do not copy Value Sets root
paths, framework versions, child-link names, or filter grammar into this BOSS route.

### Scoped Existing-Definition Export

Select exact requested method/code-life-set parents from the completed same-target
task export. Additional exported rows are baseline evidence, not approved changes.
Do not invent export criteria. Explicit setup-data authorization remains separate
from template/spec authorization.

### Complete-Batch Comparison

Index exact parents and owned rate/formula children with source-row references.
Compare every requested material field. Include disabled rows in existence checks;
do not combine incomplete sources or infer equivalence from the parent alone.
Exclude no-op parents/details from the change proposal. One unresolved method
stops the proposed batch before mutation.

### Method-Type Scope

| Method | Required design evidence | Separate work |
|---|---|---|
| Calculated | Confirmed life and intended basis; annual straight-line rate is derived from life | Book calendar and category assignment |
| Table | Approved rate matrix indexed by year of life and prorate period, life, intended period structure, and basis | Calendar/prorate-convention setup |
| Flat-rate | Approved basic/adjusting combinations, units, and calculation basis | Bonus rules and asset-specific selections |
| Formula | Approved formula representations, life when required and basis; include the annuity option when requested or supplied in the design, following Business Formula Intake in ora_input_validation.md | Calculation testing is separate and performed only when requested through a supported route. For annuity use, feature opt-in, Allow annuity depreciation on a book, monthly calendars, and interest-rate assignment are separate work |

### Current-Target Contract Verification

The member inventory above is a schema reference, not a substitute for current
package bytes. Obtain and inspect a fresh same-target export before using it.
Check current fields, types and subtype relationships against the CSV mappings
above. Populated target examples are not required for those mappings. Templates
provide schema, while data reads/exports establish existing state within their
verified scope. An empty export does not prove seeded methods are absent.
Neither a template nor an existing row proves parser behavior or import success.

Keep environment identities, process identifiers, archive hashes and setup data
in the project workspace. Never substitute another product's import behavior or
override the current target's exported field set with this inventory.

## Existing Definition and Requested Values

An existing matching header proceeds to DEPM.CHECK_DETAIL_SCOPE. It does not
establish that requested details match. Preserve complete ownership, identity
and affected source rows for the unchanged request.

| Outcome | Condition | Output |
|---|---|---|
| definition_only | Exact compatible parent matches under Disabled State Verification; no detail changes requested | Reuse definition; no import. |
| details_present | All requested details/material fields match complete current evidence | Reuse definition and details; no import. |
| details_missing | Requested detail is absent from complete coverage of an existing parent | Return out of scope; adding details amends an existing definition and is not supported by this create-only route. |
| blocked | Coverage, encoding, mapping or required fields remain unknown/differing/ambiguous | Return exact issues; no automatic create/update or partial batch import. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPM.RESOLVE_DFF | decision | 42 | reference_lookup | resolved->DEPM.RESOLVE_CREATE_EVIDENCE;missing_or_invalid_input->DEPM.HANDLE_INPUT;unverified->DEPM.HANDLE_LOOKUP | DEPM.APPLY_DEFAULTS | stop | Create readiness or immutable create-ZIP validation. Execute resolve_method_flexfield_design even when DFF inputs are omitted. Evaluate each DFF scope independently; NO_CONFIGURED_DFF leaves only that scope blank while other configured scopes are validated. Required or invalid business values follow the input route; incomplete metadata or mappings follow the lookup route. |
| DEPM.RESOLVE_CREATE_EVIDENCE | decision | 44 | evaluate_result | resolved_or_not_applicable->DEPM.SELECT_PACKAGE_SOURCE;blocked->DEPM.HANDLE_DEPENDENCY | DEPM.RESOLVE_DFF | stop | Create only, after DFF resolution. Resolve an applicable Flat import ID through resolve_depreciable_basis_rule_import_value and Formula design through resolve_method_formula_design, including resolve_formula_calculation for supplied/requested calculation examples with separately recorded local-only outcomes. Use the verified serialization profile. Skip nonapplicable contracts; one missing applicable evidence item stops the affected batch before packaging. |
| DEPM.LOOKUP_REFERENCE_SET | decision | 18 | reference_lookup | resolved->DEPM.CHECK_BASIS_RULE;invalid_or_unverified->DEPM.HANDLE_LOOKUP | DEPM.VALIDATE_INPUT | stop | Apply the Reference Data Set selection rule in Standard Defaults before this lookup. Execute resolve_method_reference_set through the declared shared client and require complete name/code evidence. |
| DEPM.CHECK_BASIS_RULE | decision | 19 | evaluate_result | resolved_or_not_applicable->DEPM.RESOLVE_DEPENDENCIES;invalid->DEPM.HANDLE_LOOKUP | DEPM.LOOKUP_REFERENCE_SET | stop | Use resolve_depreciable_basis_rule only for a supplied Flat-rate rule name. Validate against the packaged fixed list locally; other types or omitted rule are not applicable. This check returns no import ID; package mapping remains with resolve_method_export_metadata. |
| DEPM.LOOKUP_EXISTING | decision | 30 | reference_lookup | match->DEPM.CHECK_DETAIL_SCOPE;absent->DEPM.APPLY_DEFAULTS;different_or_ambiguous->DEPM.HANDLE_LOOKUP | DEPM.RESOLVE_DEPENDENCIES | stop | Execute resolve_existing_depreciation_method through the declared core REST client using assetDepreciationMethodsView; classify exact identity only from complete authorized evidence. |
| DEPM.CHECK_DETAIL_SCOPE | decision | 35 | evaluate_result | definition_only->DEPM.DONE_MATCH;details_present->DEPM.DONE_DETAILS;details_missing->DEPM.HANDLE_DETAILS;blocked->DEPM.HANDLE_DETAILS | DEPM.LOOKUP_EXISTING | stop | Existing parent matches; compare every requested detail. Missing or differing details cannot enter creation or amendment preparation. |
