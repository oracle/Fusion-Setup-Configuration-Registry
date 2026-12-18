# Application Tax Options component map

Reviewed 2026-11-10. Exact source paths and bounded claims are in source-register.json. Source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.

## Screen to business components

| Layer | Component | Evidence |
|---|---|---|
| Page | oracle.apps.financials.tax.configuration.event.ui.page.ApplicationTaxOptionsCreate.jsff | SRC-ATO-PAGE |
| Binding | ApplicationTaxOptionsCreatePageDef.xml, ApplicationTaxOptionsVO iterator, ApplicationTaxOptionsAMDataControl | SRC-ATO-PAGEDEF |
| UI AM | oracle.apps.financials.tax.configuration.event.uiModel.applicationModule.ApplicationTaxOptionsAM / ApplicationTaxOptionsAMImpl | SRC-ATO-UI-AM, SRC-ATO-UI-AM-JAVA |
| UI VO | oracle.apps.financials.tax.configuration.event.uiModel.view.ApplicationTaxOptionsVO | SRC-ATO-UI-VO |
| Main EO | oracle.apps.financials.tax.configuration.event.model.entity.ApplicationTaxOptionsEO / ApplicationTaxOptionsEOImpl | SRC-ATO-EO, SRC-ATO-EO-JAVA |
| Table | ZX_PRODUCT_OPTIONS_ALL | SRC-ATO-EO, SRC-ATO-EDM |
| FSM AM | oracle.apps.financials.tax.configuration.event.eventService.applicationModule.ApplicationTaxOptionsServiceAM / ApplicationTaxOptionsServiceAMImpl | SRC-ATO-AM, SRC-ATO-IMPORT |
| FSM VO | oracle.apps.financials.tax.configuration.event.eventService.view.ApplicationTaxOptionsVO | SRC-ATO-SERVICE-VO |
| Service | oracle.apps.financials.tax.configuration.event.eventService.ApplicationTaxOptionsService | SRC-ATO-SEED |
| FSM business object | ZX_APPLICATION_TAX_OPTIONS | Supplied current metadata and SRC-ATO-SEED |

## UI fields and LOVs

Model LOV package: oracle.apps.financials.tax.configuration.event.model.view.

| UI control | UI binding / data | LOV VO / source | FSM field and boundary |
|---|---|---|---|
| Business Unit | LOV_Buname; Buname1 and OrgId | BusinessUnitVVO, FUN_ALL_BUSINESS_UNITS_V STATUS=A | Name plus EnterpriseId; import BusinessUnitPVO BuAltKeyByName resolves OrgId |
| Application Name | LOV_ApplicationName; ApplicationNameVVA | ApplicationNameVVO, FND_APPL_TAXONOMY_VL UserModuleName / AlternativeId | ApplicationShortName resolved by ApplicationPVO; name is not the CSV short name |
| Defaulting Order 1 | LOV_DefOptionHier1Code; LookUpDefaultingOptionVA | LookUpHier2VVO SearchByDefaultOrder1 | DefOptionHier1Code |
| Defaulting Order 2–6 | LOV_DefOptionHier2Code…6; LookUpDefaultingOption2VA…6VA | LookUpHier2VVO with prior-code exclusions | DefOptionHier2Code…6Code; serialize LookupCode, not Meaning |
| Tax Currency | LOV_TaxCurrencyCode; CurrencyLovVA | CurrencyLovVO, FND_CURRENCIES_VL with optional preference lookup | TaxCurrencyCode; rendered CurrencyCodeAndName is not serialized |
| Tax Precision | TaxPrecision | Scalar EO Integer precision1 | Conditionally editable, not always readonly |
| Minimum Accountable Unit | TaxMinimumAccountableUnit | Scalar EO BigDecimal | Conditionally editable; source minimum/scale rule applies |
| Tax Method (AR context) | TaxMethodCode | LookupPVO ZX_TAX_METHOD_OPTIONS | Optional CSV field; default EBTAX; full code inventory unresolved |
| Tax classification | Classification LOV accessors | TaxInputClassificationCodeVVO / TaxClassificationCodeVVO | TaxClassificationCode; application and BU set context matter |
| Hidden package flags | Eight yes/no EO list validators | LookupPVO ZX_YES_NO | Y/N; not WhtTaxFlag |
| Rounding rule / record type | EO list validators | LookupPVO ZX_ROUNDING_RULE / ZX_RECORD_TYPE | Canonical seeded codes, not labels |

The screenshot shows six orders, but CSV and EO include DefOptionHier7Code. Retain and validate sequence across seven; the exact eligible order7 domain needs evidence before a requested new value is treated as resolved.

## Identity and import trace

1. Name + EnterpriseId resolve the target OrgId through BusinessUnitPVO. The UI BusinessUnitVVO and FSM BusinessUnitPVO have different roles.
2. ApplicationShortName resolves ApplicationId through oracle.apps.fnd.applcore.applications.model.publicView.ApplicationPVO.
3. EventClassCode + derived ApplicationId + EntityCode resolve EventClassMappingId through the service ApplicationEventClassMappingVO, when context is supplied.
4. Service VO AltKey maps to EO key spelled **UnquiComposite**: ApplicationId, OrgId, EventClassMappingId, WhtTaxFlag. The database unique index confirms the same scope.
5. Import updates primary keys in XML, reads through MigratorHelper, then commits. Missing BU can cause row removal with a warning instead of row insertion.
6. EO duplicate detection additionally queries ApplicationTaxOptionVVO with UseTaxClassificationFlag=Y and excludes the current ProductOptionsId. This is separate from database uniqueness.

The full portable key therefore retains Name, EnterpriseId, ApplicationShortName, EventClassCode, EntityCode and WhtTaxFlag, including exact empty context. Blank never means wildcard. The supplied 130-row export has unique complete tuples, but is historical evidence, not a future target baseline.

## Related direct dependencies

TaxInputClassificationCodeVVO invokes ZX_TDS_UTILITIES_PKG.get_setid_from_cache('ZX_TAX_CLASSIFICATION_CODES', OrgId); the package body was not inspected because CodeSearch search/short-link access failed. TaxModelHelper controls conditional EO validation gates; do not assert every path always invokes a particular method. The EO duplicate-order helper exists, but invocation was not established; rejecting repeats is the skill's UI-consistent design check rather than an asserted FSM diagnostic.
