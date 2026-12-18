# Payroll Definitions Reference Lookups

The supplied REST capture establishes target-pod lookup evidence only. These internal UI lookup routes are read-only references, are not public mutation contracts, and must not replace HCM Data Loader. Confirm the target release, REST catalog, session contract, filters, fields, and paging before runtime use.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_legislative_data_group | An LDG reference must be validated for an in-scope object and effective date | Supplied LDG exact name or metadata-supported source-system reference; load effective date | GET /hcmRestApi/resources/&lt;resource-version&gt;/legislativeDataGroupsLOV with q=Name=&lt;exact-name&gt;, fields projection, limit=500, offset=0, and onlyData=true | LegislativeDataGroupId, Name, LegislationCode, count, hasMore, limit, offset | Require exactly one accessible exact-name LDG match and hasMore=false | LegislativeDataGroupName: Name; LegislativeDataGroupId: returned ID when an internal reference is needed; LegislationCode: returned code | Return field-level not-found, ambiguity, authorization, or incomplete-paging error; do not choose automatically |
| resolve_consolidation_group_or_set_by_ldg | A Consolidation Group, also named a Consolidation Set, must be resolved for a PayrollDefinition | Resolved LegislativeDataGroupId and one supplied ConsolidationSetCode, ConsolidationGroupCode, ConsolidationSetName, Name, Consolidation Group, or Consolidation Group Name | GET the literal runtime URL defined in Consolidation Set request serialization below. The comma-delimited content is one finder value; only limit and onlyData are separate query parameters. | LegislativeDataGroupId, ConsolidationSetId, ConsolidationSetName, ConsolidationSetCode, Comments, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, count, hasMore, limit, offset | When code is absent, derive ConsolidationSetCode from the same exact supplied name alias, then keep only rows in the exact resolved LDG and require exactly one exact code or name match and complete paging. Never prompt for a separate code, fuzzy match, or select the first row. | DerivedConsolidationSetCodeCandidate: same exact supplied name alias; ConsolidationSetId, ConsolidationSetName, ConsolidationSetCode, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy | Return field-level not-found, ambiguity, incomplete-paging, authorization, or transport error; an absent separately supplied code is not an error |
| resolve_payroll_definition_lookup_code | A mapped Payroll Definition lookup name or value must be resolved or validated | LookupType and one supplied lookup name or value; mappings: PAY_BASE_DATE to CutoffBaseDate, PAY_BASE_OFFSET to CutoffDayType, HRC_YES_NO to FixedDate and AllowNegativePaymentsFlag, PAY_DATE_OFFSET to DatePaidOffset, PAY_PROC_PERIOD_TYPE to PeriodTypeCode | GET /hcmRestApi/resources/latest/payrollGenericLOV using the exact finder serialization for the selected LookupType | Code, Meaning | Compare the supplied value unchanged against both returned Code and returned Meaning; resolve only one matching row and return that row's actual Code and Meaning | The matched actual Code and Meaning for the mapped PayrollDefinition attribute | Return not-found for zero matches and ambiguity for more than one match; do not normalize, alter, fuzzy-match, or substitute the supplied value |
| resolve_allow_negative_payments_lookup_code | Allow Negative Payments is supplied for PayrollDefinition | Supplied AllowNegativePaymentsFlag lookup name or value | GET the literal Allow Negative Payments lookup URL defined below. The comma-delimited content is one finder value; only fields and onlyData are separate query parameters. | Code, Meaning | Compare the supplied value unchanged against both returned Code and returned Meaning; resolve only one matching row and return that row's actual Code and Meaning | AllowNegativePaymentsFlag: Code; AllowNegativePaymentsMeaning: Meaning | Return not-found for zero matches and ambiguity for more than one match; do not normalize, alter, fuzzy-match, or substitute the supplied value |
| resolve_payroll_definition_by_ldg_and_effective_date | An existing PayrollDefinition must be resolved for update or calendar extension | LegislativeDataGroupId, exact PayrollName, and SysEffectiveDate | GET the literal Payroll Definition request URL defined below. The complete comma-delimited text is one finder value; only limit, offset, and onlyData are separate query parameters. | LegislativeDataGroupId, LegislationCode, PayrollName, PayrollId, ConsolidationSetId, ConsolidationSetName, ReportingName, PeriodType, EffectiveStartDate, EffectiveEndDate, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, count, hasMore, limit, offset | Keep only rows in the exact LDG whose PayrollName exactly matches and whose effective range contains SysEffectiveDate; require exactly one row and complete paging. Never use an ID from another LDG or outside the requested effective date. | PayrollId, PayrollName, LDG, ConsolidationSetId, PeriodType, EffectiveStartDate, EffectiveEndDate; retain audit values as evidence | Return field-level not-found, ambiguity, incomplete-paging, authorization, or transport error |
| resolve_period_type_by_legislation | A PeriodTypeCode or pay frequency must be validated | Resolved LDG and LegislationCode; supplied PeriodTypeCode or pay frequency | GET /hcmRestApi/resources/&lt;resource-version&gt;/payrollDefinitionsLOV with finder=findByWord, LegislativeDataGroupId=&lt;resolved-id&gt;, SysEffectiveDate=&lt;load-date&gt;, fields projection, limit=500, offset=0, and onlyData=true; verify the HDL attribute LookupName PAY_PROC_PERIOD_TYPE in the refreshed business-object metadata | PayrollId, LegislativeDataGroupId, LegislativeDataGroupName, PeriodType, count, hasMore, limit, offset; PayrollDefinition attribute metadata AttributeName, LookupName, and MandatoryStatus | Require the supplied value to be an exact distinct PeriodType returned for the resolved LDG, hasMore=false, and the refreshed HDL metadata to identify PAY_PROC_PERIOD_TYPE | PeriodTypeCode: exact PeriodType; SupportedCalendarPattern: target-template fields combined with the Oracle-documented pattern for that exact code | Return field-level not-found, ambiguity, metadata-mismatch, or incomplete-paging error; do not copy a code across legislations |
| resolve_organization_payment_method_by_ldg_and_date | A default or additional Organization Payment Method must be listed and resolved | LegislativeDataGroupId, EffectiveDate in YYYY-MM-DD, and one supplied Organization Payment Method Name, OrgPaymentMethodName, BaseOrgPayMethodName, OrganizationPaymentMethodCode, OrgPaymentMethodId, or DefaultPaymentMethodCode | GET /hcmRestApi/resources/latest/organizationPaymentMethodsLOV with effectiveDate=&lt;EffectiveDate&gt;, q restricted to the exact LDG and supplied identity, fields=OrgPaymentMethodId,OrgPaymentMethodName,BaseOrgPayMethodName,PaymentTypeName,Category,CurrencyCode,LegislativeDataGroupId,LegislationCode,EffectiveStartDate,EffectiveEndDate, limit, offset, and onlyData=true; retrieve every page until hasMore=false | OrgPaymentMethodId, OrgPaymentMethodName, BaseOrgPayMethodName, PaymentTypeName, Category, CurrencyCode, LegislativeDataGroupId, LegislationCode, EffectiveStartDate, EffectiveEndDate, count, hasMore, limit, offset | When OrganizationPaymentMethodCode is absent, derive it from the same exact supplied Organization Payment Method Name, OrgPaymentMethodName, or BaseOrgPayMethodName; keep only records in the exact LDG and effective on EffectiveDate, then require exactly one exact supplied identity match. For a default method, apply the existing prohibition on EFT or electronic-file-transfer methods. | DerivedOrganizationPaymentMethodCodeCandidate: same exact supplied name or base-name alias; OrgPaymentMethodId; retain OPM name, base name, payment type, category, currency, LDG, and effective dates as evidence. Use only the target PayrollDefinition or ValidPaymentMethod metadata-supported code or ID reference form. | Return not-found, ambiguity, incomplete-paging, authorization, transport, effective-date-range, or EFT-default error; an absent separately supplied code is not an error and must not prompt the user |
| resolve_payroll_ledger_by_ldg | Ledger, LedgerName, LedgerId, or LedgerCode is explicitly supplied | Configured target environment; payroll LDG context; supplied ledger name or ID, or separately evidenced code | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV/describe, then the collection using the Ledger Lookup procedure below | LedgerId, Name, LedgerCategoryCode, LedgerTypeCode, CurrencyCode, ChartOfAccountsId, PeriodSetName; count, hasMore, limit, offset | Exhaust paging and require exactly one exact name or ID match of type L; return not_required without a request when no ledger is supplied. The endpoint has no LDG or effective-date filter; do not infer eligibility from identity resolution | ResolvedLedgerId and LedgerName; map to PayrollDefinition.LedgerId only when target HDL metadata supports it. Preserve code separately only when independently evidenced | Return not-found, ambiguity, incomplete-paging, auth/authz, transport, conflicting-identity, or unsupported-code-contract errors as applicable; never substitute the display name for LedgerCode |

## Lookup Execution Rules

## Ledger Lookup

Use `core.fusion-api.rest-api-client` for these read-only calls, with the environment and OAuth configuration from `core/auth/fusionEnv.properties` and `REST-Framework-Version: 9`. Do not copy a ledger ID between pods. Keep the resolver name `resolve_payroll_ledger_by_ldg` for compatibility; the LDG is payroll context, not a supported ledger filter.

1. If no ledger identity is supplied, return `not_required` and omit both ledger fields. When a ledger is supplied, do not silently drop it to permit loading.
2. Inspect the target `ledgersLOV/describe` metadata. Confirm the projected attributes and `KeywordFinder` / `PrimaryKey` finder binds before using them. The verified collection has no `LedgerCode`, `LegislativeDataGroupId`, or effective-date attributes or binds.
3. For `Ledger` or `LedgerName`, use `finder=KeywordFinder;SearchTerm=<ledger-name>`. The verified bind accepts the name as text; require a name without finder delimiters (comma, semicolon, equals sign), control characters, or line breaks before serialization. Do not let supplied values become finder grammar. If the value cannot be represented safely, return a field-level validation error or use a separately confirmed safe query builder; URL encoding alone is not query-language escaping.
4. For `LedgerId`, validate a positive decimal integer of at most 18 digits and use `finder=PrimaryKey;LedgerId=<ledger-id>`. Retain the decimal string without JavaScript Number conversion, which can lose precision. If name and ID are both supplied, require them to identify the same returned record.
5. Request the fields below with `limit=500`, `offset=0`, and `onlyData=true`. Continue using the returned page size/offset until `hasMore=false`; a failed or incomplete page blocks resolution. KeywordFinder is candidate search, not an exact-match guarantee. Filter candidates by exact unchanged `Name` or `LedgerId` and `LedgerTypeCode=L`, then require exactly one match. Retain business attributes only; `@context` is transport metadata.
6. Map the resolved ID to `PayrollDefinition.LedgerId` only after reconciling that numeric foreign-key attribute with the target HDL metadata. A supplied `LedgerCode` requires a separate confirmed code-to-ID contract; this LOV does not expose a code. Never derive a code from `Name`. If an evidenced code and name/ID disagree, return a conflicting-identity error.
7. Identity resolution is distinct from payroll eligibility. Do not add an invented LDG/effective-date filter or claim that this LOV proves an LDG-to-ledger relationship. Validate any target-required payroll eligibility constraints using separately confirmed payroll lookup or configuration evidence; report an unresolved eligibility requirement separately from a resolved identity. Continue through the existing HDL validation and approval gates.

```text
GET /fscmRestApi/resources/11.13.18.05/ledgersLOV
finder=KeywordFinder;SearchTerm=<ledger-name>
fields=LedgerId,Name,LedgerCategoryCode,LedgerTypeCode,CurrencyCode,ChartOfAccountsId,PeriodSetName
limit=500&offset=0&onlyData=true
```

### Ledger Validation Scenarios

| Scenario | Expected outcome |
|---|---|
| No ledger supplied | `not_required`; omit LedgerId and LedgerCode; no lookup request. |
| One exact name match among keyword candidates, including a renamed display name | Resolve the returned ID; preserve the actual name; never manufacture LedgerCode. |
| Positive 18-digit ID supplied | Use PrimaryKey with the exact decimal string; no precision loss. |
| No exact match, multiple exact matches, or ledger-set-only matches | Return not-found or ambiguity; do not select the first candidate. |
| Name and ID disagree, or only an unevidenced LedgerCode is supplied | Return conflicting-identity or unsupported-code-contract; do not guess. |
| Match appears on a later page, or a later page fails | Resolve only after complete paging; otherwise return incomplete-paging. |
| Finder delimiters/control characters in name, malformed ID, or auth/transport failure | Reject unsafe inputs before the call; classify service failures without treating them as absence. |
| Payroll LDG eligibility has not been evidenced | Preserve resolved identity but do not claim payroll eligibility or invent a filter. |

## Consolidation Set Request Serialization

For `resolve_consolidation_group_or_set_by_ldg`, construct the request exactly as this pattern. Replace only `<pod-host>` and `<LegislativeDataGroupId>`; preserve the commas inside the `finder` value. Do not hard-code either replacement value.

```text
https://<pod-host>/hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery?finder=findByWord;PayRestName=ConsolidationGroupUI_PayrollConsolidationSetVO,DisplayAttributes=LegislativeDataGroupId||ConsolidationSetId||ConsolidationSetName||ConsolidationSetCode||Comments||CreationDate||CreatedBy||LastUpdateDate||LastUpdatedBy,AdditionalViewCriteria=findByLDGId,ParameterKeys=pLegislativeDataGroupId,ParameterValues=<LegislativeDataGroupId>&limit=500&onlyData=true
```

Do not convert the commas after PayRestName, DisplayAttributes, AdditionalViewCriteria, or ParameterKeys to `&`. Do not split DisplayAttributes, AdditionalViewCriteria, ParameterKeys, or ParameterValues into independent URL parameters. This internal runtime route interprets that complete comma-delimited string as the finder value. limit and onlyData remain separate parameters after `&`.

## Payroll Definition Request Serialization

For `resolve_payroll_definition_by_ldg_and_effective_date`, construct the request exactly as this pattern. Replace only `<pod-host>`, `<LegislativeDataGroupId>`, `<SysEffectiveDate>`, and `<PayrollName>`; do not hard-code any replacement value.

```text
https://<pod-host>/hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery?finder=findByWord;PayRestName=PayrollDefinitionUI_PayrollDVO,DisplayAttributes=LegislativeDataGroupId||LegislationCode||PayrollName||PayrollId||ConsolidationSetId||ConsolidationSetName||ReportingName||PeriodType||EffectiveStartDate||EffectiveEndDate||CreationDate||CreatedBy||LastUpdateDate||LastUpdatedBy,SortBy=PayrollName asc,AdditionalViewCriteria=SearchCriteria,ParameterKeys=pLegislativeDataGroupId||SysEffectiveDateBindVar,ParameterValues=<LegislativeDataGroupId>||<SysEffectiveDate>,SearchTerms=<PayrollName>,FilterAttributes=PayrollName&limit=500&offset=0&onlyData=true
```

Keep all text after `finder=` through `FilterAttributes=PayrollName` as one comma-delimited finder value. Do not change any comma to `&` or split DisplayAttributes, SortBy, AdditionalViewCriteria, ParameterKeys, ParameterValues, SearchTerms, or FilterAttributes into separate query parameters. Only `limit=500`, `offset=0`, and `onlyData=true` are joined with `&`.

## Allow Negative Payments Lookup Serialization

For `resolve_allow_negative_payments_lookup_code`, construct the request exactly as this pattern. Replace only `<pod-host>`; do not hard-code it.

```text
https://<pod-host>/hcmRestApi/resources/latest/payrollGenericLOV?fields=Code,Meaning&finder=findByWord;PayRestName=HcmLookupValuePVO,AdditionalViewCriteria=findByLookupType,ParameterKeys=LookupTypeBindVar,ParameterValues=HRC_YES_NO&onlyData=true
```

Keep the comma-delimited text after `finder=` as one finder value. Do not change its commas to `&`; only `fields=Code,Meaning` and `onlyData=true` are separate query parameters.

| Situation | What Happens |
|---|---|
| A mapped payroll lookup name or value is supplied | Compare that exact unchanged value against both returned Code and returned Meaning; resolve only one matching row and return its actual Code and Meaning. Ledger identities instead follow the Ledger Lookup procedure above. |
| A lookup returns zero matches | Return a field-level not-found error and do not prepare the dependent row. |
| A lookup returns more than one match | Return ambiguity and do not select a row automatically. |
| The same resolved value is needed again in one operation | Reuse the resolved result while its LDG and effective-date scope remain unchanged. |
| A response already contains the required display name | Retain it for end-user details; keep the underlying HDL reference value separate. |
| A runtime REST ID and an HDL reference are both available | Preserve them separately and use only the reference form declared by the target View Business Objects export. |
| A route, finder, response field, eligibility contract, or paging rule is unresolved | Stop before presenting the affected lookup or task as runtime-ready. |
| A live lookup is performed | Treat it as read-only reference resolution; never use the internal UI resource for create, update, delete, import, or calendar adjustment. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PD.RESOLVE_REFERENCES | decision | 3 | reference_lookup | resolved->PD.APPLY_DEFAULTS;not_required->PD.APPLY_DEFAULTS;blocked->PD.HANDLE_ERROR | PD.RESOLVE_DEPENDENCIES | stop | A reference or LOV-style input requires validation or resolution |

## Sources

- Live ledger LOV describe metadata and a successful exact-name lookup, verified 2026-10-22; target HDL metadata confirms LedgerId (numeric foreign key) and LedgerCode (alternate user key). These establish identity resolution, not an LDG eligibility relationship.
- Oracle Fusion Cloud Financials, Get all ledgers: https://docs.oracle.com/en/cloud/saas/financials/26b/farfa/op-ledgerslov-get.html
- Developer-provided PayrollDefinition-HDL.md and supplied resolver requirements, accessed 2026-08-14.
- Developer-provided PayrollDVO source establishing the VBCS/Redwood calendar attribute names, accessed 2026-08-14. This is field-validation evidence only and does not establish a payrollGeneric mutation payload.
- Internal runtime evidence: payrollGeneric route for the Consolidation Group / Consolidation Set business object and Payroll Definitions, supplied 2026-08-14.
- Target-pod Data Loader request 171809 error evidence confirming that OrgPaymentMethodName is not accepted as OrganizationPaymentMethodCode, reconciled with target-supported numeric OPM foreign-key attributes on 2026-08-13.
- Developer-provided Payroll Definitions resolver, Allow Negative Payments lookup, and Planned Submission Fixed Date requirements, accessed 2026-08-14.
- Oracle Fusion Cloud HCM, Examples of Loading Payroll Definitions and Time Periods: https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/examples-of-loading-payroll-definitions-and-time-periods.html
- Oracle Fusion Cloud HCM, Organization Payment Methods LOV REST API: https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-organizationpaymentmethodslov-get.html
