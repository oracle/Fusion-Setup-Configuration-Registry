# FSM conversion rate type contract

The current task exports two CSVs and one metadata XML. Public documentation was
verified in Financials 26D. Authoring also inspected indexed source 27.01 and a
target exporting release 27.04; runtime must validate its own export shape.

## Portable keys and row shape

| Member | Row identity | Population |
|---|---|---|
| GL_DAILY_CONVERSION_TYPE.csv | UserConversionType | One row per new or explicitly selected existing type |
| ORA_GL_CONVERSION_RATE_RULE.csv | Parent UserConversionType + FromCurrency + ToCurrency | One self-row per contra, EnabledFlag N |
| ASM_SETUP_CSV_METADATA.xml | GL_MANAGE_CONVERSION_RATE_TYPES | Preserve exact source bytes; never fabricate metadata |

Parent header, in export order:

```text
UserConversionType,LastUpdateDate,LastUpdatedBy,CreationDate,CreatedBy,LastUpdateLogin,Description,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,FemEnabledFlag,FemScenario,FemRateTypeCode,FemTimeframe,SecurityFlag,PivotCurrencyCode,EnforceInverseRateFlag,UserOverrideCrossRateFlag,EnableCrossRateFlag,AttributeCategory
```

Child header:

```text
GL_DAILY_CONVERSION_TYPE.UserConversionType,FromCurrency,ToCurrency,EnabledFlag,LastUpdateDate,LastUpdatedBy,CreationDate,CreatedBy,LastUpdateLogin
```

## Every parent field

| CSV field | Source for a new type | Limit / treatment |
|---|---|---|
| UserConversionType | Direct user name | Required; 30 characters; portable unique name |
| Description | Direct optional input, otherwise empty | 240 characters |
| PivotCurrencyCode | Derived from exact eligible currency lookup | 15 characters; required when cross enabled |
| EnforceInverseRateFlag | User boolean or N | Required Y/N; N is observed UI default |
| UserOverrideCrossRateFlag | User boolean or N | Required Y/N |
| EnableCrossRateFlag | User boolean or N | Required Y/N; explicit cross-rate intent maps to Y |
| SecurityFlag | EO default N | Definition access security is separate scope |
| AttributeCategory | Empty | 150 characters; preserve on update |
| Attribute1 through Attribute15 | Empty, each column retained | 150 characters each; preserve on update; configured DFF rules need a separate contract |
| FemEnabledFlag | Empty | Legacy Enterprise Planning and Budgeting field; preserve on update |
| FemScenario | Empty | 100 characters; preserve on update |
| FemRateTypeCode | Empty | 30 characters; preserve on update |
| FemTimeframe | Empty | Numeric; preserve on update |
| LastUpdateDate,LastUpdatedBy,CreationDate,CreatedBy,LastUpdateLogin | Empty on new rows | Fusion-generated history. Preserve exported values on retained existing rows; do not create user audit values |

The internal ConversionType is generated and remapped by Fusion using the
UserConversionType alternate key. ObjectVersionNumber, enterprise/seed columns
and DefaultConversionType are absent from the export. Never add them. The live DB
name limit is 30 despite a larger EO precision in indexed source.

## Every child field

| CSV field | Source | Treatment |
|---|---|---|
| GL_DAILY_CONVERSION_TYPE.UserConversionType | Derived from parent name | Exact match with included parent |
| FromCurrency | Resolved contra CurrencyCode | Required, 15 characters |
| ToCurrency | Derived equal to FromCurrency | Required; UI's automatic assignment is excluded in the migration service |
| EnabledFlag | N | Self-membership marker; do not use Y for these rows |
| LastUpdateDate,LastUpdatedBy,CreationDate,CreatedBy,LastUpdateLogin | Empty on new memberships | Fusion history; preserve exported values on retained rows |

For synthetic type FSCR_CROSS_EXAMPLE, pivot USD, contra EUR and CAD, author
EUR/EUR/N and CAD/CAD/N, each with the parent name. Fusion's entity insert logic
generates EUR/CAD/Y and CAD/EUR/Y. The migration view exports only N rows. For n
contras the expected membership count is n; the physical rule table can contain
n² rows, including n(n−1) generated directional pairs. Daily exchange-rate
amounts are separate and are not created by merely importing these rules.

## Packaging and comparison

Use a real CSV reader/writer, UTF-8 and correct quoting. Retain exported headers,
member names/order and XML. Empty child means a header-only member, not a missing
file or dummy blank record. No wrappers, traversal paths, duplicate members,
spreadsheet formulas, operating-system metadata or unrelated exported data.

Start new parents with every header mapped to empty, then populate the supported
business fields. For updates start from the exact selected baseline parent and
overlay only supplied business fields. Carry all existing self N memberships for
that parent plus requested additions, deduplicated by the exact composite key.
Removing rows is not a supported delete mechanism. Keep original export intact.

Compare verification by UserConversionType and contra code set, ignoring WHO
changes and row order. Compare description, pivot and all three feature flags;
also compare preserved optional fields on updates. A success job is insufficient
if intended state is absent or differs. Never infer generated daily rate amounts
or a global default-type change from these CSVs.

## Verified authoring experiments

Research on 2026-11-24 used FSCR Data Loader imports on a target exporting
11.13.27.04.0. New parent-only creation with a header-only child file, inverse
enforcement, and cross-rate creation with two self N memberships all succeeded.
A subsequent scoped update changed a description and added a third contra while
retaining the existing two. Verification exports matched the requested state
and preserved unrelated business fields and memberships. A deliberate exact
repeat import also completed with no warnings; normal runtime still skips an
identical requested state instead of submitting it again.

These experiments establish the listed paths, not every possible combination
of flag changes or advanced attributes. Negative prompts in the test catalog
define preflight behavior; they are not claims of live server rejection.
Run-specific names, payloads, process logs and comparisons are retained only in
the untracked authoring project.

## Evidence and sources

- [Oracle 26D functional behavior](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/guidelines-for-creating-conversion-rate-types.html): currency eligibility, inverse enforcement, cross rates, nonretroactive changes and no type deletion.
- [Oracle 26D parent table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/gldailyconversiontypes-10107.html): limits, unique identity and field meanings.
- [Oracle 26D child table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glcrossrateruledtls-10104.html): composite key and self/pair storage. Its legacy reference to GL_CROSS_RATE_RULES is not the CSV parent link; the actual migration parent is DailyConversionType.
- Code Search source root: fusionapps/fin/components/ledger/gl/currencies/manageRate/model/src/oracle/apps/financials/generalLedger/currencies/manageRate/ in FUSIONAPPS_11.13.27.01.0_LINUX.X64. DailyConversionTypeEO.xml/Impl, CrossRateRuleEO.xml/Impl, currenciesService/view/CrossRateRuleVO.xml and CurrenciesServiceAMImpl.java establish defaults, generated pairs, export filter and alternate-key import.
- model/view/DefaultConversionTypeVVO.xml writes GL_SYSTEM_USAGES.DEFAULT_CONVERSION_TYPE; it is not part of this task's two exported BOs.
- Runtime uses the current project's export and declared REST receipt, not research snapshots or a database connection.
