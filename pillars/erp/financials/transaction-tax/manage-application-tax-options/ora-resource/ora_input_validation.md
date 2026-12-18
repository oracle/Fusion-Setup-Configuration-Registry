# Input Validation

Source IDs resolve in ../references/source-register.json.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and identity | Create if absent or read-only validation; update/delete/end-date rejected; Name + EnterpriseId + ApplicationShortName + EventClassCode + EntityCode + WhtTaxFlag | Stop affected row | Resolve exact target identity and preserve nullable scope; no guesswork | Every request |  |
| Business Unit | Name and target EnterpriseId | Block generation | Use current authorized target evidence; FSM resolves name plus enterprise | Every row | resolve_business_unit |
| Application | Canonical ApplicationShortName with verified display-name mapping | Block generation | Resolve actual FND application; never serialize display name into short-name field | Every row | resolve_application |
| Current state | Fresh successful same-task export or exact-scope independent evidence with explicit scoped exception | Do not infer absence | Export failure/empty UI search alone is insufficient | Create-if-absent | resolve_existing_options |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact schema | Require exact 34 ordered columns, metadata object/path/sequence/type agreement, full CSV row width and trailing blanks | Every package |  |
| Business keys | Use complete six-field portable identity; nullable context stays distinct; no Name-only or application-only deduplication | Every row | resolve_existing_options |
| Defaulting sequence | No holes before a later nonblank value in orders 1-7. Reject repeated values as a design constraint consistent with filtered UI LOV; EO duplicate helper invocation is not proven | Supplied hierarchy | resolve_hierarchy |
| Application hierarchy | Payables200/Expenses10016: AP; Receivables222: AR; Purchasing201: PO; Project Billing10035: PA. Never infer Expenses CSV short name | Supplied hierarchy | resolve_hierarchy |
| Tax classification | Require when orders1-6 include FINANCIAL_OPTIONS or SYSTEM_OPTIONS; validate application/BU-specific classification domain. Explain server clearing when context does not use applicable FINANCIAL_OPTIONS or SYSTEM_OPTIONS | Classification or hierarchy supplied | resolve_classification |
| Rounding | Precision is an integer; EO precision1. When precision and MAU supplied, MAU must meet EO minimum 10^(-precision) and fractional representation check. Do not silently round or derive | Supplied rounding |  |
| Currency length conflict | Reject more than15 characters for current contract; report/EO permit30 while 26D database documents15. Refresh on release change | TaxCurrencyCode supplied | resolve_currency |
| Flags | Eight ZX_YES_NO fields use Y/N. WhtTaxFlag uses I/W; explicit blank remains blank. Never default all flags to N | Populated flag | resolve_choice_flags |
| Lifecycle and audit | Use complete field-contract.json; audit is framework managed and serialized blank by the adapter; business-cell preservation excludes history. Update, key rename, delete, end-dating and rollback are unsupported by this create-only skill | Every request |  |
| UI state | Precision and MAU are conditionally editable; screenshot disabled state is not a permanent readonly contract | UI-to-CSV mapping |  |

## Complete field contract

| CSV field | Type | Max characters | Role | Required / conditional | Default ownership | Create | Update | Evidence |
|---|---|---|---|---|---|---|---|---|
| DefOptionHier1Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| DefOptionHier2Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| DefOptionHier3Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| DefOptionHier4Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| DefOptionHier5Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| DefOptionHier6Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxClassificationCode | string | 50 | Implementor business input | TaxClassificationCode required when selected hierarchy uses FINANCIAL_OPTIONS or SYSTEM_OPTIONS | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxMethodCode | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | EO default EBTAX on creation; only omitted input | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| InclusiveTaxUsedFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxUseCustomerExemptFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxUseProductExemptFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxUseLocExcRateFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxAllowCompoundFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxRoundingRule | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxPrecision | int |  | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxMinimumAccountableUnit | decimal |  | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| UseTaxClassificationFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | EO default Y on creation; only omitted input | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| AllowTaxRoundingOvrdFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| HomeCountryDefaultFlag | string | 1 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| RecordTypeCode | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | EO default USER_DEFINED on creation; only omitted input | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| CreationDate | dateTime |  | Framework managed audit | Framework history; not business input | No synthesized default; preserve explicit blank and existing values | unsupported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| CreatedBy | string | 64 | Framework managed audit | Framework history; not business input | No synthesized default; preserve explicit blank and existing values | unsupported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| LastUpdateDate | dateTime |  | Framework managed audit | Framework history; not business input | No synthesized default; preserve explicit blank and existing values | unsupported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| LastUpdatedBy | string | 64 | Framework managed audit | Framework history; not business input | No synthesized default; preserve explicit blank and existing values | unsupported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| LastUpdateLogin | string | 32 | Framework managed audit | Framework history; not business input | No synthesized default; preserve explicit blank and existing values | unsupported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| DefOptionHier7Code | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| SalesTaxGeocode | string | 30 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| Name | string | 240 | Resolved portable identity | Required exact target BU name, target EnterpriseId and application short name | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| ApplicationShortName | string | 50 | Resolved portable identity | Required exact target BU name, target EnterpriseId and application short name | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| EventClassCode | string | 30 | Resolved portable identity | Nullable context is identity; preserve explicit blank only with exact current evidence | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| EntityCode | string | 30 | Resolved portable identity | Nullable context is identity; preserve explicit blank only with exact current evidence | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| EnterpriseId | long |  | Resolved portable identity | Required exact target BU name, target EnterpriseId and application short name | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| WhtTaxFlag | string | 1 | Resolved portable identity | Nullable context is identity; preserve explicit blank only with exact current evidence | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |
| TaxCurrencyCode | string | 15 | Implementor business input | Optional unless applicable source-backed conditional validation requires it | No synthesized default; preserve explicit blank and existing values | supported | unsupported | SRC-ATO-SERVICE-VO, SRC-ATO-EO |

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_APPLICATION_TAX_OPTIONS::AllowTaxRoundingOvrdFlag, ZX_APPLICATION_TAX_OPTIONS::ApplicationShortName, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier1Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier2Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier3Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier4Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier5Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier6Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier7Code, ZX_APPLICATION_TAX_OPTIONS::EnterpriseId, ZX_APPLICATION_TAX_OPTIONS::EntityCode, ZX_APPLICATION_TAX_OPTIONS::EventClassCode, ZX_APPLICATION_TAX_OPTIONS::HomeCountryDefaultFlag, ZX_APPLICATION_TAX_OPTIONS::InclusiveTaxUsedFlag, ZX_APPLICATION_TAX_OPTIONS::Name, ZX_APPLICATION_TAX_OPTIONS::RecordTypeCode, ZX_APPLICATION_TAX_OPTIONS::SalesTaxGeocode, ZX_APPLICATION_TAX_OPTIONS::TaxAllowCompoundFlag, ZX_APPLICATION_TAX_OPTIONS::TaxClassificationCode, ZX_APPLICATION_TAX_OPTIONS::TaxCurrencyCode, ZX_APPLICATION_TAX_OPTIONS::TaxMethodCode, ZX_APPLICATION_TAX_OPTIONS::TaxMinimumAccountableUnit, ZX_APPLICATION_TAX_OPTIONS::TaxPrecision, ZX_APPLICATION_TAX_OPTIONS::TaxRoundingRule, ZX_APPLICATION_TAX_OPTIONS::TaxUseCustomerExemptFlag, ZX_APPLICATION_TAX_OPTIONS::TaxUseLocExcRateFlag, ZX_APPLICATION_TAX_OPTIONS::TaxUseProductExemptFlag, ZX_APPLICATION_TAX_OPTIONS::UseTaxClassificationFlag, ZX_APPLICATION_TAX_OPTIONS::WhtTaxFlag -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ATO.INPUT | decision | 1 | validate_input | valid->ATO.DEPENDENCIES;invalid->ATO.BLOCKED | none | stop | Every request |
