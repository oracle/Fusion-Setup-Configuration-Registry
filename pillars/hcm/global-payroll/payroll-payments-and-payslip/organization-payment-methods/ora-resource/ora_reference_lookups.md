# Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_hdl_row_attribute_values | Generated DAT and XLSX Attribute and Identity Completeness requires metadata, identity or reference values for a row | Current component-specific HDL template and attribute metadata captured by the selected core.data-loader workflow; normalized row intent and values; already verified outputs of the task's declared resolvers or an authorized documented setup-data export | Match the exact component and attribute names; read MandatoryStatus, AttributeType, UserKeyAttrNames, AttributeMapKeyReferenceType, ReferenceIntObjName and IntKeySupported where provided. Keep own record keys, parent keys and foreign keys separate. For each selected key strategy require all members and verify the resolved entity against its exact LDG, parent and date context. Use only documented component-aware REST/export-to-HDL mappings; never assume similarly named IDs or display names are interchangeable | Per-row attribute inventory and requiredness; complete own-key alternatives; complete parent/foreign-reference alternatives; verified existing IDs and persisted codes/names; value provenance, mapping and unresolved-field evidence for generation | Missing or ambiguous component metadata, key members, verified identities or mapping contract: return a field-specific input-validation or catalog-mismatch blocker. Resolve additional values only through the existing documented resolver workflow or authorized export; no new URL, guessed field mapping, invented ID or source-system-key fallback |
| find_payment_source_rule_date_overlap | Before create or update design validation when PaymentMethodRule rows are proposed | Proposed rule rows and verified existing rule date ranges for the same OPM; resolved Payment Source identity, rule identity, DefaultFlag, EffectiveStartDate, EffectiveEndDate | Compare distinct rules under the same OPM and exact Payment Source identity in the resulting proposed state; do not compare an updated row against its own superseded version. Normalize dates to date values and use inclusive ranges. An omitted EffectiveEndDate means the documented end of time; a missing or invalid start date or an invalid range is unresolved. A conflict exists only when at least one rule has DefaultFlag Y and max(first start, second start) is on or before min(first end, second end). Evaluate the entire proposed effective range, including defaults that begin after the proposed start; checking only today's date or the first day is insufficient | Conflicting rule pairs and their overlap start/end dates, or verified no overlap; date-range completeness evidence | Zero overlapping pairs with complete evidence permits reuse in disjoint periods; retain every overlapping pair for the design blocker. Missing, ambiguous, or incomplete existing date-range evidence blocks validation; a current-date snapshot alone cannot prove no overlap. New-parent same-archive requests use all proposed rows and require no existing-parent lookup |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| check_organization_payment_method_duplicate | Before create preview | EffectiveStartDate, OrganizationPaymentMethodName, LegislativeDataGroupId from resolve_ldg_by_exact_name | GET /hcmRestApi/resources/latest/organizationPaymentMethodsLOV?effectiveDate=<EffectiveStartDate in yyyy-MM-dd>&q=OrgPaymentMethodName='<OrganizationPaymentMethodName>' and LegislativeDataGroupId=<LegislativeDataGroupId>&fields=OrgPaymentMethodName,LegislativeDataGroupId,CurrencyCode,PaymentTypeName,EffectiveStartDate&onlyData=true; required HTTP header REST-Framework-Version: 9 on every request and page | OrgPaymentMethodName, LegislativeDataGroupId, CurrencyCode, PaymentTypeName, EffectiveStartDate | Use exactly the listed REST attributes in fields and q; OrganizationPaymentMethodName is only the input placeholder and HDL target, never a REST attribute. Match the supplied OPM name exactly within the resolved LegislativeDataGroupId as of EffectiveStartDate; zero matching items permits create preview; one or more matching items within that LDG blocks the create request | Existing organization payment method state within the resolved LDG | Stop when one or more matches within the resolved LDG are returned; stop on lookup failure |
| resolve_ldg_by_exact_name | LegislativeDataGroupName is supplied and LegislativeDataGroupId or LegislationCode is needed | LegislativeDataGroupName | GET /hcmRestApi/resources/latest/legislativeDataGroupsLOV?q=Name='<LegislativeDataGroupName>'&fields=LegislativeDataGroupId,Name,LegislationCode&onlyData=true | LegislativeDataGroupId, Name, LegislationCode | Enclose the LDG string value in single quotes in the q expression, never double quotes; pass each query parameter separately through the shared REST client. Match the supplied LDG name exactly against Name and require exactly one result across all returned pages | LegislativeDataGroupId: resolved LDG ID; Name: LDG display name used for the exact match; LegislationCode: resolved legislation code | Zero results: report LegislativeDataGroupName and invalid value; multiple results: report ambiguity and require a more precise LDG value |
| resolve_currency_by_exact_display | A currency name or display value is supplied instead of CurrencyCode | Currency name or display value | GET /fscmRestApi/resources/latest/currenciesLOV | CurrencyCode, Name | Match the supplied currency name or display value exactly against Name and require exactly one result | CurrencyCode: resolved currency code; Name: currency display name used for the exact match | Zero results: report the Currency field and invalid value; multiple results: report ambiguity and don't select automatically |
| resolve_payment_type_by_legislation | A payment-type name or display value is supplied, or PaymentTypeCode or PaymentTypeId is needed | Payment type name or display value, LegislationCode from resolve_ldg_by_exact_name | GET /hcmRestApi/resources/latest/paymentTypesLOV?finder=findByLegislationCode;LegislationCode=<LegislationCode> | BasePaymentTypeName, PaymentTypeName, BasePaymentTypeId, Category, LegislationCode | Restrict results to the LegislationCode resolved from the LDG; then match the supplied payment-type name or display value exactly against PaymentTypeName and require exactly one result | PaymentTypeCode: BasePaymentTypeName; PaymentTypeName: matched display name; PaymentTypeId: BasePaymentTypeId | Zero results: report Payment Type, invalid value, and legislation; multiple results: report ambiguity and don't select automatically |
| derive_payment_category_by_payment_type | Category is required for field applicability or Payment Type changes | Payment type display value, PaymentTypeCode or PaymentTypeId, LegislationCode from resolve_ldg_by_exact_name | GET /hcmRestApi/resources/latest/paymentTypesLOV?finder=findByLegislationCode;LegislationCode=<LegislationCode> | BasePaymentTypeName, PaymentTypeName, BasePaymentTypeId, Category, LegislationCode | Restrict results to the LDG-derived LegislationCode; match the selected payment type exactly by its validated BasePaymentTypeName, BasePaymentTypeId, or PaymentTypeName display value and require exactly one result | Category: category returned for the selected payment type; PaymentTypeName: matched display name | Zero results: stop and report Payment Type plus legislation; multiple results: report ambiguity and don't derive Category automatically |
| resolve_legal_employer_names_by_ldg | BankAccountName or BankAccountId must be resolved for a PaymentSource | LegislativeDataGroupId | POST /hcmRestApi/resources/latest/organizationPaymentMethods/action/getLegalEntityNames with body {"ldgId":"<LegislativeDataGroupId>"}; Content-Type: application/vnd.oracle.adf.action+json | Response key-value pairs; values are legal employer names | Accept values from the key-value response only for the supplied LegislativeDataGroupId | LegalEmployerNames: response values used as the bankAccounts query scope | Zero legal employers: stop bank-account resolution and report the LDG; duplicate returned values: de-duplicate identical legal-employer names within this operation before the bank-account query |
| resolve_bank_account_by_legal_employer | A bank-account name is supplied instead of BankAccountId, after legal-employer names are resolved | BankAccountName, LegalEmployerNames, EffectiveStartDate | GET /api/boss/data/objects/ora/erpCore/bankingSetup/v1/bankAccounts?$fields=name,startDate,endDate,payrollUseAllowedFlag,bank.name,bankBranch.name,bankBranch.branchNumber,accountNumber,bank.countryCode&$filter=legalEntity.legalEntityName IN (<LegalEmployerNames>) AND payrollUseAllowedFlag=true | items[].name, items[].startDate, items[].endDate, items[].payrollUseAllowedFlag, items[].accountNumber, items[].$id, items[].$context.etag, items[].bank.name, items[].bank.countryCode, items[].bank.$id, items[].bank.$context.etag, items[].bankBranch.name, items[].bankBranch.branchNumber, items[].bankBranch.$id, items[].bankBranch.$context.etag, hasMore | Replace <LegalEmployerNames> with the deduplicated names returned by resolve_legal_employer_names_by_ldg as individually quoted filter values; require payrollUseAllowedFlag=true; match BankAccountName exactly to items[].name and require exactly one account; confirm its Payroll use and active date range using Bank Account Identity and Activity Verification below; complete the declared metadata and detail reads if a successful identity response lacks status evidence | BankAccountId: matched items[].$id; BankAccountName: matched items[].name; Active status for the effective date, startDate, endDate and Payroll use: lookup evidence only | Zero results: report Bank Account and invalid name; multiple results: report ambiguity and don't select an account automatically; inactive or Payroll-ineligible account: stop before preview; identity-only success: complete the declared status reads before reporting a verification gap |
| resolve_tax_reporting_unit_by_ldg | TaxReportingUnitName is supplied for a PaymentMethodRule | LegislativeDataGroupId, TaxReportingUnitName | POST /hcmRestApi/resources/latest/organizationPaymentMethods/action/getTaxReportingUnits with body {"ldgId":"<LegislativeDataGroupId>"}; Content-Type: application/vnd.oracle.adf.action+json | Response key-value pairs; key is TaxReportingUnitId and value is TaxReportingUnitName | Match TaxReportingUnitName exactly against returned values and require exactly one pair | TaxReportingUnitId: matched response key; TaxReportingUnitName: matched response value | Zero results: report Tax Reporting Unit and invalid value; multiple results: report ambiguity and don't select automatically |
| resolve_payment_source_report_category_by_ldg | A worker or third-party-payee report-category name is supplied | LegislativeDataGroupId from resolve_ldg_by_exact_name, report-category name, report-category role | GET /hcmRestApi/resources/latest/paymentSourceReportCategoriesLOV?finder=findByLegislativeDataGroup;LegislativeDataGroupId=<LegislativeDataGroupId> | ReportCategoryId, CategoryName | Match the supplied category name exactly against CategoryName within the LDG and require exactly one result; retain whether the input is for workers or third-party payees | WorkerReportCategoryId: ReportCategoryId for worker input; ThirdPartyReportCategoryId: ReportCategoryId for third-party-payee input; CategoryName: matched display name | Zero results: report the applicable report-category field and invalid value; multiple results: report ambiguity and don't select automatically |
| resolve_third_party_payment_method_by_opm | A third-party name is supplied for a PaymentMethodRule | OrganizationPaymentMethodId, third-party name | GET /hcmRestApi/resources/latest/thirdPartyPersonPaymentMethods?finder=findByFilterCriteria;OrganizationPaymentMethodId=<OrganizationPaymentMethodId> | PartyId, PartyName | Restrict results to the resolved OrganizationPaymentMethodId; match the supplied third-party name exactly against PartyName and require exactly one result | ThirdPartyId: PartyId; PartyName: matched display name | Zero results: report Third-Party Name and invalid value; multiple results: report ambiguity and don't select automatically |
| resolve_opm_by_exact_name_for_physical_delete | A permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion is requested using an OPM name | LegislativeDataGroupId, OrganizationPaymentMethodName, SysEffectiveDate | GET /hcmRestApi/resources/latest/organizationPaymentMethods?finder=findByFilterCriteria;LegislativeDataGroupId=<LegislativeDataGroupId>,SysEffectiveDate=<SysEffectiveDate> | OrgPaymentMethodId, OrgPaymentMethodName, LegislativeDataGroupId, EffectiveStartDate, EffectiveEndDate, paging metadata | Consume all pages; match OrganizationPaymentMethodName exactly within the supplied LDG and require exactly one result | OrgPaymentMethodId: matched ID; OrganizationPaymentMethodName: matched name; effective-date evidence | Zero results: stop and report the OPM name; multiple exact matches: stop and report ambiguity without selecting one |

## BOSS Service Authentication Contract

This supplemental contract applies to the BOSS bank-account resolver and does not replace any existing lookup, endpoint, or error-handling instruction.

| Endpoint Class | Endpoint | Required Authentication | Prohibited Authentication | Behavior |
|---|---|---|---|---|
| BOSS service | `/api/boss/data/objects/ora/erpCore/bankingSetup/v1/bankAccounts` | Obtain and use a BOSS access token using the BOSS scope and BOSS client. | A Fusion access token by itself. | Identify the request as a BOSS service before it is invoked; select the BOSS-scoped token and stop if it is unavailable. |
| Fusion service | Non-BOSS Fusion endpoints used by this task | Obtain and use a Fusion access token using the Fusion scope and Fusion client. | Reusing the BOSS client as the Fusion client. | Obtain the Fusion-scoped client before task work and select it only for Fusion service requests. |

No authored resource, diagnostic, preview, or result may disclose either access token.

## Bank Account Identity and Activity Verification

These steps are part of resolve_bank_account_by_legal_employer and are authorized read-only dependency validation. Run all BOSS requests through core/fusion-api/rest-api-client/scripts/boss-rest_client.py with the BOSS-scoped token cache and REST-Framework-Version: 9. No separate user instruction or approval is needed for these reads. Never treat an identity match or Payroll-use filter alone as proof of activity.

| Sequence | Applies When | Request or Check | Required Evidence or Outcome |
|---|---|---|---|
| 1 | Before selecting bank-account status fields for the current validation run | GET /api/boss/data/objects/ora/erpCore/bankingSetup/v1/$openapi/bankAccounts; read the bank-account item schema properties and any allOf members | Confirm name, startDate, endDate and payrollUseAllowedFlag with their live types, nullable flags and descriptions; startDate is when the account becomes active and endDate when it is no longer active; never guess an activeFlag or request $fields=* |
| 2 | The verification date is selected | Use the PaymentSource EffectiveStartDate, or its validated parent OPM EffectiveStartDate when inherited; for an explicit current-status-only query use the user's current date | A valid comparison date; do not invent a missing effective date for a create request |
| 3 | LegalEmployerNames and the live status-field contract are available | Execute the scoped collection request declared in Live Lookups and consume every page | Exactly one exact BankAccountName match within the LDG-derived legal-employer scope; retain its BankAccountId and name |
| 4 | A successful scoped response uniquely resolves identity but omits active-date or Payroll-use evidence | GET /api/boss/data/objects/ora/erpCore/bankingSetup/v1/bankAccounts/<BankAccountId>?$fields=name,startDate,endDate,payrollUseAllowedFlag, using only the ID resolved in step 3 | Returned $id and name must match the scoped account; obtain explicit startDate, endDate and payrollUseAllowedFlag fields before deciding readiness; this detail read cannot replace the legal-employer scope check |
| 5 | Identity and status fields are available | Normalize the requested YYYY/MM/DD date and returned ISO YYYY-MM-DD dates to date values; require payrollUseAllowedFlag=true; require a non-null startDate to be on or before the verification date and a non-null endDate to be after it | Account identity, Payroll use and activity all pass for the requested effective date; endDate is the date when the account is no longer active |
| 6 | A requested date field is explicitly null | Treat an explicit null as an open boundary; a null endDate means no recorded closing date | Preserve the explicit-null evidence; an absent field is not null and requires the detail read in step 4 |
| 7 | Verification succeeds | Retain the identity and active-date evidence for Task Validation and continue the existing Data Loader workflow | No repeated bank-account confirmation; never populate these lookup-only status fields in HDL |

Source: live BOSS bank-account OpenAPI field definitions verified during this session. Oracle's current metadata-access contract documents the resource-level $openapi route: https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html.

## Derived Codes and Existing-Record References

For new OPM and Payment Source components, consume [Mandatory Code Derivation Contract](ora_defaulting_rules.md#mandatory-code-derivation-contract) from initial input normalization. Do not perform a Fusion lookup to choose a new code or ask the user to enter either code. Child references to new same-hierarchy components use the derived values. Existing-record references continue through their declared identity resolvers; do not assume persisted codes equal display names or invent a missing response field. An incomplete existing-reference contract remains a catalog mismatch, not a request for user code input.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Preparing any REST request for the Organization Payment Methods task | Apply REST Endpoint Contract Enforcement below before issuing every declared lookup, hierarchy read, focused verification, item request, page request or documented discovery action. Use only the selected endpoint's documented REST method, attributes, finder names and variables, accessors, action parameters and query grammar; never derive them from an HDL object or its hierarchy. Missing contract details require the read-only metadata discovery below; unresolved or conflicting details block the dependent request |
| Preparing an organizationPaymentMethodsLOV request | Always send the HTTP request header REST-Framework-Version: 9, including every paginated or item request; pass --header REST-Framework-Version=9 through the shared REST client, never as a query parameter. Do not omit the header or substitute another version. Validate every fields entry and every q attribute against the REST LOV Contract allowlist before sending. Use OrgPaymentMethodName, never OrganizationPaymentMethodName; use OrgPaymentMethodId, never OrganizationPaymentMethodId; BaseOrgPayMethodName is the REST base-code field, never OrganizationPaymentMethodCode. Do not request PaymentTypeCode, PaymentTypeId, BasePaymentTypeName or BasePaymentTypeId from this LOV; use the documented payment-type resolver when needed. Map response fields to HDL only after the REST response is received; an unlisted attribute blocks this request pending contract correction, without probing a guessed alias |
| No matching organization payment method | Continue to the approval gate |
| One or more matching organization payment methods | Block create; require an explicit update request or a new name |
| Lookup authentication, authorization, or transport failure | Stop before preview; do not retry a write |

## BOSS Bank Account Response Field Mapping

| Response Field | Meaning | Lookup or HDL Use |
|---|---|---|
| items[].name | Bank-account display name | Compare exactly with the supplied BankAccountName and retain as the matched BankAccountName |
| items[].startDate | Date when the account becomes active | Compare with the verification date; explicit null is an open lower boundary; lookup evidence only |
| items[].endDate | Date when the account is no longer active | Require the verification date to precede a non-null endDate; explicit null means no recorded closing date; lookup evidence only |
| items[].payrollUseAllowedFlag | Whether the account is used for Payroll | Require true in addition to identity and active-date validation; lookup evidence only |
| items[].accountNumber | Bank-account number | Supporting lookup evidence only; don't substitute it for BankAccountId |
| items[].$id | Bank-account identifier | Map the uniquely matched value to BankAccountId |
| items[].$context.etag | Bank-account response version | Response metadata only; don't include it in the HDL data |
| items[].bank.name | Bank name | Supporting lookup evidence |
| items[].bank.countryCode | Bank country code | Supporting legislation and country evidence |
| items[].bank.$id | Bank identifier | Supporting lookup evidence; don't substitute it for BankAccountId |
| items[].bank.$context.etag | Bank response version | Response metadata only; don't include it in the HDL data |
| items[].bankBranch.name | Bank-branch name | Supporting lookup evidence |
| items[].bankBranch.branchNumber | Bank-branch number | Supporting lookup evidence |
| items[].bankBranch.$id | Bank-branch identifier | Supporting lookup evidence; don't substitute it for BankAccountId |
| items[].bankBranch.$context.etag | Bank-branch response version | Response metadata only; don't include it in the HDL data |
| hasMore | Pagination indicator | Continue retrieving pages until false before enforcing zero, one, or multiple exact-match behavior |

## BOSS Bank Account Sample Response

The example retains the supplied response shape while replacing environment-specific identifiers, account numbers, and ETags with placeholders.

```json
{
  "items": [
    {
      "name": "BOACheckinhAcc1",
      "accountNumber": "<bank-account-number>",
      "$id": "<bank-account-id>",
      "$context": {
        "etag": "<etag>"
      },
      "bank": {
        "name": "Bank of America1",
        "countryCode": "US",
        "$id": "<bank-id>",
        "$context": {
          "etag": "<etag>"
        }
      },
      "bankBranch": {
        "name": "Bank of America",
        "branchNumber": "<bank-branch-number>",
        "$id": "<bank-branch-id>",
        "$context": {
          "etag": "<etag>"
        }
      }
    }
  ],
  "hasMore": false
}
```

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.CHECK_DUPLICATE | decision | 4 | reference_lookup | clear->OPM.RESOLVE_PRENOTIFICATION_ENABLEMENT;exists->OPM.FAILED;failure->OPM.FAILED | OPM.VALIDATE_DEPENDENCIES | stop | Create request; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | check_organization_payment_method_duplicate |
| OPM.DELETE_RESOLVE_OPM | step | 121 | reference_lookup | resolved->OPM.DELETE_RESOLVE_SOURCES;failure->OPM.DELETE_FAILED | OPM.VALIDATE_PHYSICAL_DELETE | stop | A permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion is requested; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | resolve_opm_by_exact_name_for_physical_delete |
| OPM.DELETE_RESOLVE_SOURCES | step | 122 | reference_lookup | complete->OPM.DELETE_RESOLVE_RULES;failure->OPM.DELETE_FAILED | OPM.DELETE_RESOLVE_OPM | stop | A permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion is requested; retain the full source collection even when it is empty, using root-deletion results for impact disclosure only; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | retrieve_payment_sources_by_parent_opm_and_effective_date |
| OPM.DELETE_RESOLVE_RULES | step | 123 | reference_lookup | complete->OPM.ENFORCE_PHYSICAL_DELETE;failure->OPM.DELETE_FAILED | OPM.DELETE_RESOLVE_SOURCES | stop | A permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion is requested; retain every active rule and its source mapping even when the collection is empty, using root-deletion results for impact disclosure only; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | retrieve_payment_rules_by_opm_and_effective_date |

## REST LOV Contract

| Contract Item | Documented Value | Runtime Use |
|---|---|---|
| Method | GET | Read-only discovery and validation only |
| Required request header | REST-Framework-Version: 9 | Always send explicitly for organizationPaymentMethodsLOV collection, item and paginated requests, whether the path uses latest or 11.13.18.05; do not rely on the server default or pass the header as a query parameter |
| Collection path | /hcmRestApi/resources/11.13.18.05/organizationPaymentMethodsLOV | Retrieve OPMs as of a specified date |
| Item path | /hcmRestApi/resources/11.13.18.05/organizationPaymentMethodsLOV/{organizationPaymentMethodsLOVUniqID} | Retrieve one OPM by its unique resource key |
| Effective-date query | effectiveDate in yyyy-MM-dd format | Retrieve rows effective as of the supplied date |
| Query filter | q supports BaseOrgPayMethodName, Category, CurrencyCode, EffectiveEndDate, EffectiveStartDate, LegislationCode, LegislativeDataGroupId, OrgPaymentMethodId, OrgPaymentMethodName, and PaymentTypeName | Narrow duplicate and reference checks |
| Field projection | fields with a comma-separated list drawn only from BaseOrgPayMethodName, Category, CurrencyCode, EffectiveEndDate, EffectiveStartDate, LegislationCode, LegislativeDataGroupId, OrgPaymentMethodId, OrgPaymentMethodName, and PaymentTypeName | Request only the resolver-required REST fields with exact spelling and case; never substitute HDL attribute names |
| Paging | limit, offset, hasMore, and count | Continue reading until all relevant pages are evaluated |
| Mutation policy | No request body and no write operation is documented for this LOV resource | Never use this REST resource to load or mutate OPM data; use HCM Data Loader |

## LOV Response to HDL Crosswalk

| LOV Response Field | HDL Field or Validation Use |
|---|---|
| BaseOrgPayMethodName | Compare with the business or base OPM identifier when supplied |
| OrgPaymentMethodId | Existing-record identity for verification; use a freshly resolved identifier only when the current operation-specific Data Loader contract accepts it. Generated HDL uses supported business-key parent references and never source-system keys |
| OrgPaymentMethodName | OrganizationPaymentMethodName duplicate and identity validation |
| CurrencyCode | CurrencyCode combination validation |
| EffectiveStartDate | EffectiveStartDate and effective-as-of validation |
| EffectiveEndDate | EffectiveEndDate and active-range validation |
| PaymentTypeName | Validate the selected business payment type display value |
| BasePaymentTypeName | Returned by paymentTypesLOV through resolve_payment_type_by_legislation, not organizationPaymentMethodsLOV; map that resolver value to PaymentTypeCode and never request this field from organizationPaymentMethodsLOV |
| BasePaymentTypeId | Returned by paymentTypesLOV through resolve_payment_type_by_legislation, not organizationPaymentMethodsLOV; map that resolver value to PaymentTypeId and never request this field from organizationPaymentMethodsLOV |
| Category | Read-only payment category, such as cash, check, or electronic transfer |
| LegislationCode | Country-specific rule selection |
| LegislativeDataGroupId | Validate the LDG identity associated with the OPM |

The LOV endpoint supplies reference values only. This file defines reference reads and their result mappings. Import processing is defined in the enclosing task SKILL.md's HDL Import Workflow.

The two custom actions above are read-only value-discovery operations even though they use POST. They must not create or update Organization Payment Methods, legal employers, bank accounts, or tax reporting units.

## Reference Resolution Order

| Sequence | Reference Value | Required Resolution |
|---|---|---|
| 1 | Legislative data group | Resolve LegislativeDataGroupId and LegislationCode from an exact LegislativeDataGroupName |
| 2 | Currency | Resolve CurrencyCode when a currency display value is supplied |
| 3 | Payment type | Use the LDG-derived LegislationCode to scope paymentTypesLOV, then resolve PaymentTypeCode or PaymentTypeId |
| 4 | Legal employers | Use LegislativeDataGroupId with getLegalEntityNames before querying bank accounts |
| 5 | Bank account | Search bankAccounts only within the resolved legal-employer-name scope and resolve BankAccountId |
| 6 | Report categories | Use LegislativeDataGroupId to resolve worker and third-party-payee report-category IDs or codes independently |
| 7 | Tax reporting unit | Use LegislativeDataGroupId to resolve the TaxReportingUnitName to the returned key |
| 8 | Third party | Use the resolved OrganizationPaymentMethodId to scope thirdPartyPersonPaymentMethods and resolve the third-party ID or code |

## Standard Reference and LOV Rules

| Situation | What Happens |
|---|---|
| A reference name or LOV display value is supplied | Run the applicable resolver and write only its resolved code or ID into a code-or-ID HDL attribute |
| A code or ID is already supplied and has been validated | Use it directly and don't repeat the name-resolution lookup |
| An exact name or display value returns one result | Cache the resolved value for the current operation and reuse it for every row with the same resolver inputs |
| An exact name or display value returns no results | Stop before DAT or archive approval and report the field plus invalid supplied value |
| An exact name or display value returns multiple results | Stop with an ambiguity error; don't choose the first or any automatic match |
| A name remains unresolved for a code-or-ID field | Don't include the unresolved name in that HDL field or submit the archive |
| Resolver inputs differ between rows | Treat the inputs as a different cache key and resolve independently |
| A session isn't active when a live lookup is required | Obtain a fresh authorized Fusion session before the read-only lookup; never store or expose its token in the authored resources or output |

## Reference Attribute to HDL Mapping

| Business Field | HDL Level | Accepted Input | Resolved HDL Value | Resolver |
|---|---|---|---|---|
| Legislative data group | OrganizationPaymentMethod and child context | LegislativeDataGroupName or validated LegislativeDataGroupId | LegislativeDataGroupId and LegislationCode for dependent lookups; retain LegislativeDataGroupName when the selected HDL user-key shape uses it | resolve_ldg_by_exact_name |
| Payment Type | OrganizationPaymentMethod | Payment-type display value, validated PaymentTypeCode, or validated PaymentTypeId | PaymentTypeCode from BasePaymentTypeName or PaymentTypeId from BasePaymentTypeId according to the selected HDL shape | resolve_payment_type_by_legislation |
| Currency | OrganizationPaymentMethod | Currency display value or validated CurrencyCode | CurrencyCode | resolve_currency_by_exact_display |
| Bank Account | PaymentSource | BankAccountName or validated BankAccountId | BankAccountId, with BankAccountName retained only when the selected HDL user-reference shape uses it | resolve_bank_account_by_legal_employer |
| Report Category for workers | PaymentSource | Worker report-category name or validated ID or code | WorkerReportCategoryId or WorkerReportCategoryCode according to the selected HDL shape | resolve_payment_source_report_category_by_ldg |
| Report category for third-party payees | PaymentSource | Third-party report-category name or validated ID or code | ThirdPartyReportCategoryId or ThirdPartyReportCategoryCode according to the selected HDL shape | resolve_payment_source_report_category_by_ldg |
| Tax Reporting Unit | PaymentMethodRule | TaxReportingUnitName or validated TaxReportingUnitId | TaxReportingUnitId, with TaxReportingUnitName retained only when the selected HDL user-key shape uses it | resolve_tax_reporting_unit_by_ldg |
| Third-Party Name | PaymentMethodRule | Third-party display name or validated ThirdPartyId or ThirdPartyCode | ThirdPartyId or ThirdPartyCode according to the selected HDL shape | resolve_third_party_payment_method_by_opm |

## Organization Payment Methods REST Hierarchy Discovery

This supplemental read-only contract uses `/hcmRestApi/resources/latest/organizationPaymentMethods`. It augments the existing LOV and HDL instructions and does not authorize a REST mutation. Each invocation must process every response page before it reports a complete result.

### Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| retrieve_opms_by_ldg_and_effective_date | An OPM inventory is requested for an LDG as of a system-effective date | LegislativeDataGroupId, SysEffectiveDate | GET `/hcmRestApi/resources/latest/organizationPaymentMethods?finder=findByFilterCriteria;LegislativeDataGroupId=<LegislativeDataGroupId>,SysEffectiveDate=<SysEffectiveDate>` | All returned attributes and paging metadata; no field projection | Retain every OPM returned for the exact LDG and system-effective date; don't reduce the result to the first match | Complete OPM collection; every returned field; runtime attribute metadata profile | Zero matches is a valid empty collection; duplicate identifiers or an unpageable response are mapping errors and must be retained and reported |
| retrieve_opm_details_by_id_and_effective_date | Complete OPM details, the parent OPM name, an existing OPM immutable-field baseline, or existing-parent PaymentSource inheritance evidence is required | OrgPaymentMethodId, SysEffectiveDate | GET `/hcmRestApi/resources/latest/organizationPaymentMethods?finder=findByOrgPayMethodId;OrgPaymentMethodId=<OrgPaymentMethodId>,SysEffectiveDate=<SysEffectiveDate>&expand=additionalDetails` | All returned OPM and `additionalDetails` attributes, including logical start and logical end dates | Require exactly one OPM identity for the supplied ID and date; preserve the requested ID and returned denormalized name | OPM detail, OPM ID, OPM name, logical dates, every returned field, runtime attribute metadata profile; preserve returned OrgPaymentMethodName, Payment Type, Currency, and LegislativeDataGroupId as the existing-parent baseline for OPM.ENFORCE_HDL_DESIGN | Zero matches: retain the requested ID and report an unresolved OPM; multiple identities: report ambiguity and don't choose one; a missing protected-field value blocks the comparison and must not be filled from a proposed replacement or child input |
| retrieve_payment_sources_by_parent_opm_and_effective_date | Payment Sources must be reconstructed under a parent OPM, Multiple Payment Source Routing needs the complete sources of an existing OPM, Confirm rule design needs an existing source for a user-selected default rule, a rule lacks its Payment Source name, or a permanent OPM hierarchy deletion requires the complete active source collection | ParentOrgPayMethodId, SysEffectiveDate | GET `/hcmRestApi/resources/latest/organizationPaymentMethods?finder=paymentSourceFinder;ParentOrgPayMethodId=<ParentOrgPayMethodId>,SysEffectiveDate=<SysEffectiveDate>&expand=additionalDetails` | All returned Payment Source and `additionalDetails` attributes, including bank account, worker report category, third-party-payee report category, effective dates, logical dates, parent reference, and other reference or LOV fields | Retain every source whose parent reference resolves to ParentOrgPayMethodId; preserve source IDs and names; prefer a returned OPM name, otherwise invoke `retrieve_opm_details_by_id_and_effective_date`; for a PaymentSource deletion target, exact-match the supplied ID or name and require one source; for root deletion, retain the entire collection for impact disclosure only and don't emit child DELETE records | Payment Sources grouped under the parent; OPM ID and name; Payment Source IDs and names; reference values; logical dates; runtime attribute metadata profile | Zero sources is a valid complete lookup result for Multiple Payment Source Routing, root deletion and hierarchy discovery but is no target for a PaymentSource deletion; a source whose parent can't be resolved remains in the output with its original ID and a mapping error; duplicate or ambiguous target identities block deletion and are not merged |
| retrieve_payment_rules_by_opm_and_effective_date | Payment Method Rules must be reconstructed beneath their Payment Sources, Multiple Payment Source Routing needs the complete rules of an existing OPM with multiple sources, a PaymentSource is added to an existing OPM and Confirm rule design needs the existing default-rule state, or a permanent OPM hierarchy deletion requires the complete active rule collection | OrgPaymentMethodId, SysEffectiveDate | GET `/hcmRestApi/resources/latest/organizationPaymentMethods?finder=findByOrgPayMethodId;OrgPaymentMethodId=<OrgPaymentMethodId>,SysEffectiveDate=<SysEffectiveDate>&expand=paymentMethodRules,additionalDetails,paymentMethodRules.additionalDetails` | All returned OPM, Payment Method Rule, and expanded `additionalDetails` attributes, including default status, employee or third-party payment flag, Tax Reporting Unit, third-party identity and name when returned, payment criteria, OPM ID, Payment Source ID, Payment Source name when returned, effective-dated fields, and logical dates | Retain each rule separately; map it only to the Payment Source identified by the applicable returned identifier; prefer a returned Payment Source name, otherwise invoke `retrieve_payment_sources_by_parent_opm_and_effective_date` and exact-match the identifier; for a PaymentMethodRule deletion target, exact-match the supplied returned identity and require one rule; for source or root deletion, retain rules for impact disclosure only and don't emit rule DELETE records; only an explicitly selected PaymentMethodRule deletion emits that rule record | OPM details and logical dates; rules grouped by Payment Source; TRU; third-party identity and returned name for third-party routing coverage; OPM ID; Payment Source ID and name; rule logical dates; default status; runtime attribute metadata profile | Zero rules is a valid lookup result for Multiple Payment Source Routing, which must report uncovered sources rather than infer coverage; zero rules is also valid for Confirm rule design, source or root deletion, and hierarchy discovery but is no target for a PaymentMethodRule deletion; for default-rule presence, consume all pages and return explicit zero rules rather than treating an incomplete response as zero; unresolved default status, dates, OPM identity, or source mapping blocks that check; unresolved or ambiguous source mapping retains the rule and original identifier and blocks deletion; never combine rules from different sources |

### Deletion Identifier and Parent Mapping

Use the existing hierarchy responses below as the authority for deletion identifiers. Preserve the exact returned parent relationship; never substitute the selected object's own ID for its parent ID. The required DAT fields are validated by Deletion Record Parent Reference Validation in ora_input_validation.md.

| Resolver | Returned Identity and Parent Fields | Values to Fill | If Missing or Inconsistent |
|---|---|---|---|
| resolve_opm_by_exact_name_for_physical_delete | OrgPaymentMethodId on the uniquely resolved root OPM | OrganizationPaymentMethodId: root OrgPaymentMethodId; no parent HDL component reference applies to this root | Stop when root identity or LDG scope is unresolved or ambiguous |
| retrieve_payment_sources_by_parent_opm_and_effective_date | OrgPaymentMethodId on the selected source row; ParentOrgPayMethodId on that same row | PaymentSourceId: source OrgPaymentMethodId; OrganizationPaymentMethodId: source ParentOrgPayMethodId, which must equal the resolved root OPM ID | Stop when source identity is missing, its parent is missing, or its parent differs from the selected OPM |
| retrieve_payment_rules_by_opm_and_effective_date | OrgPayerMappingId on the selected rule; OrgPaymentMethodId on that same rule | PaymentMethodRuleId: rule OrgPayerMappingId; PaymentSourceId: rule OrgPaymentMethodId, which must equal the exact resolved source ID beneath the selected OPM | Stop when rule identity is missing, the source reference is missing, or the rule-to-source mapping is unresolved or inconsistent |

### Runtime Attribute Metadata Profile

For each distinct field returned by any hierarchy lookup, create one metadata entry. The response payload establishes the returned field set; authoritative service metadata, lookup results, and existing documented contracts establish the characteristics below. If a characteristic isn't present in those sources, record it as undocumented and don't infer it from an HDL attribute with a similar name.

| Metadata Property | Required Capture Rule |
|---|---|
| Attribute name | Preserve the exact REST response property name and its object path, including expanded child paths |
| Display name | Record the documented service display label; otherwise mark it undocumented |
| Data type | Record the documented REST type; otherwise mark it undocumented; don't infer a scalar type solely from one sample value |
| Required or optional | Record endpoint- and operation-specific requiredness from authoritative metadata; otherwise mark it undocumented |
| Business key indicator | Identify documented keys and hierarchy identifiers; otherwise mark it undocumented |
| Reference or LOV type | Record the documented target or resolver and retain both returned IDs and names; otherwise mark it undocumented |
| Validation rules | Record documented format, range, cross-field, effective-date, and reference validations; otherwise mark them undocumented |
| Allowed values | Resolve through the applicable existing LOV or reference resolver when one is documented; otherwise mark them undocumented |
| Maximum length or precision | Record the documented REST limit; otherwise mark it undocumented; don't copy an HDL limit unless the REST contract explicitly shares it |
| Returned value | Preserve the value associated with the hierarchy node; sanitize only credentials, tokens, and prohibited sensitive diagnostics |

### Effective-Date and Reference Resolution Rules

| Situation | Required Behavior |
|---|---|
| `additionalDetails` is expanded | Capture logical start and logical end dates at the exact OPM, Payment Source, or Payment Method Rule level where returned |
| Logical date property names differ from business labels | Preserve the exact returned property names and associate them with the logical-start or logical-end meaning only when authoritative metadata documents that meaning |
| A returned reference includes both ID and denormalized name | Preserve both values without replacing either one |
| A required denormalized OPM name is absent | Call `retrieve_opm_details_by_id_and_effective_date` with the parent ID and the same SysEffectiveDate |
| A required denormalized Payment Source name is absent | Call `retrieve_payment_sources_by_parent_opm_and_effective_date` with the OPM ID and the same SysEffectiveDate, then exact-match the returned Payment Source identifier |
| A returned reference or LOV value has an existing resolver | Apply that resolver's exact-match and zero-or-many behavior; don't select the first result |
| A field has no documented resolver | Preserve its identifier and value, mark the unresolved metadata property as undocumented, and surface the gap instead of inventing a mapping |

### REST Hierarchy Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.READ_LIST | step | 101 | reference_lookup | matches->OPM.READ_DETAILS;no_matches->OPM.READ_HIERARCHY_EMPTY;failure->OPM.READ_HIERARCHY_FAILED | none | stop | Full OPM hierarchy discovery is requested for an LDG and date; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | retrieve_opms_by_ldg_and_effective_date |
| OPM.READ_DETAILS | step | 102 | reference_lookup | complete->OPM.READ_SOURCES;failure->OPM.READ_HIERARCHY_FAILED | OPM.READ_LIST | stop | For each OPM ID returned by OPM.READ_LIST; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | retrieve_opm_details_by_id_and_effective_date |
| OPM.READ_SOURCES | step | 103 | reference_lookup | complete->OPM.READ_RULES;failure->OPM.READ_HIERARCHY_FAILED | OPM.READ_DETAILS | stop | For each OPM ID being reconstructed; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | retrieve_payment_sources_by_parent_opm_and_effective_date |
| OPM.READ_RULES | step | 104 | reference_lookup | complete->OPM.READ_HIERARCHY_DONE;failure->OPM.READ_HIERARCHY_FAILED | OPM.READ_SOURCES | stop | For each OPM ID being reconstructed; apply REST Endpoint Contract Enforcement to this resolver and each required metadata or paging request | retrieve_payment_rules_by_opm_and_effective_date |

## LDG-Scoped Duplicate Check Example

Use the OPM creation date for effectiveDate and the LDG identifier returned by resolve_ldg_by_exact_name. A same-name OPM in another LDG does not count as a duplicate for this lookup.

```text
/hcmRestApi/resources/latest/organizationPaymentMethodsLOV?effectiveDate=2026-01-01&q=OrgPaymentMethodName='ZHRX-CN-CLI-OPM-CASH' and LegislativeDataGroupId=300100037952462
```

## Legislative Data Group Lookup Example

Source: user-requested correction following Fusion's ViewCriteria rejection of the double-quoted LDG string value. This example implements resolve_ldg_by_exact_name above.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/latest/legislativeDataGroupsLOV \
  --query "q=Name='ABC US LDG'" \
  --query 'fields=LegislativeDataGroupId,Name,LegislationCode' \
  --query onlyData=true \
  --header REST-Framework-Version=9
```

The outer double quotes are shell quoting; the single quotes around ABC US LDG are part of the Fusion filter expression. Do not send `q=Name="ABC US LDG"`. Read the LDG display name from the response attribute `Name`; retain the existing zero-match and ambiguity behavior.

## Deterministic OPM Duplicate Lookup Request

Source: user instruction to use only REST attributes in OPM LOV requests after an executor incorrectly supplied the HDL attribute OrganizationPaymentMethodName in fields. This example implements check_organization_payment_method_duplicate; the existing resolver owns matching and duplicate behavior.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/latest/organizationPaymentMethodsLOV \
  --query 'effectiveDate=2026-11-06' \
  --query "q=OrgPaymentMethodName='FSCR opm 17' and LegislativeDataGroupId=300100037952462" \
  --query 'fields=OrgPaymentMethodName,LegislativeDataGroupId,CurrencyCode,PaymentTypeName,EffectiveStartDate' \
  --query onlyData=true \
  --header REST-Framework-Version=9
```

Replace only the effective-date, OPM-name literal and resolved LDG-ID values for the current request. Keep the endpoint, REST attribute names, projection and parameter names as documented. Use single quotes for the OPM string literal and yyyy-MM-dd for effectiveDate; pass query parameters separately through the shared REST client. Follow the existing paging contract before deciding whether an exact LDG-scoped duplicate exists. This duplicate resolver runs for creation, not for an unrelated update to an existing OPM.

## REST Endpoint Contract Enforcement

Source: user instruction to enforce documented REST attributes, finders and accessors for every endpoint in the OPM task, use endpoint describe metadata where required, and never assume REST names from HDL objects. This contract owns request construction for all declared OPM lookup resolvers, including hierarchy and caller-requested post-load reads. It supplements every lookup row; endpoint-specific authentication, field-selection scope, approval and mutation-route restrictions remain in force.

| Situation | What Happens |
|---|---|
| Selecting a REST operation | Select the exact documented resolver, service, resource version, method and path for the requested task operation. REST metadata can establish supported syntax but cannot authorize a new operation or alternate mutation route. Do not infer collection, item, action or child paths from HDL component names |
| Constructing fields, q, orderBy or BOSS projections and filters | Use the exact REST property names and paths supported for that endpoint and parameter. A returned attribute is not automatically queryable or sortable. Never substitute an HDL attribute, label or code column; a field on another endpoint does not establish support here |
| Constructing finder | Use the exact endpoint finder name, variable names, required values and documented variable types. Do not rename variables to match HDL fields or copy a finder from another collection |
| Constructing expand or child-resource navigation | Use only accessors documented or advertised for this exact parent resource. Validate every segment of a nested accessor path. Do not manufacture paymentSources from the HDL PaymentSource component; the documented paymentSourceFinder is a separate collection lookup |
| Checking organizationPaymentMethods hierarchy names | OPM and source responses use OrgPaymentMethodId and OrgPaymentMethodName; the source's parent link is ParentOrgPayMethodId. Rules use OrgPayerMappingId, OrgPaymentMethodId, DefaultValue and ThirdPartyIndicator. OrgPaymentMethodId on a rule identifies its Payment Source, not the root OPM. These names are scoped to their response objects and do not establish that every name is queryable, projectable or expandable |
| Comparing REST responses with requested HDL values | Apply only an explicit component-aware mapping after response retrieval. OrganizationPaymentMethodId, PaymentSourceId, PaymentMethodRuleId, PaymentSourceName, DefaultFlag and ThirdPartyPaymentFlag are HDL names and do not become REST request fields because they occur in the DAT. Preserve the existing Deletion Identifier and Parent Mapping contract and other documented value mappings |
| Required REST attributes, finder definitions or accessors are missing or uncertain | Execute the read-only endpoint metadata discovery below before the dependent business-data request. Capture only the supported contract needed for this operation; no guessed request or alias probing |
| Documentation and current endpoint metadata disagree | Stop the affected request and report the exact endpoint, version, attribute/finder/accessor and discrepancy. Do not silently replace a documented field or bypass a missing accessor with a similarly named HDL field |
| A response omits a requested value | Distinguish an absent property from an explicit null. Consult the endpoint contract and metadata when needed; do not fabricate the value, treat another object's ID as equivalent, or invent a new accessor |
| Selecting field scope | Preserve complete-discovery behavior for the existing full-inventory resolvers. For a separately required focused read-back, use only REST projections established for that endpoint and its child objects; do not improvise a combined fields/expand request. If caller and task projection requirements cannot both be satisfied by a documented request, report the contract conflict before calling rather than guessing |
| Sending the request | Use the existing service-specific shared client, configured origin and scope, and REST-Framework-Version: 9 on every request, including metadata and subsequent pages. Keep header values separate from URL query parameters. Validate required identifiers and yyyy-MM-dd effective-date values under the existing rules |
| Completing the lookup | Consume the required pages and nested collections before deciding uniqueness, absence or relationship completeness. Record the resolver, exact REST names used, metadata source when consulted, match count and supported response-to-HDL mappings without credentials or tokens |

### Read-Only REST Metadata Discovery

These are conditional substeps of the affected existing resolver, not an alternative business-data execution route. Existing reference_lookup nodes apply them before their dependent request when contract details are missing; callers of the same resolvers must apply the same check.

| Endpoint Class | Metadata Request or Source | Information to Confirm | Stop Condition |
|---|---|---|---|
| Standard Fusion REST collection | GET the selected documented collection path with /describe appended, using the same configured service, origin and resource version; for example /hcmRestApi/resources/latest/organizationPaymentMethods/describe | Exact collection/resource identity; REST attributes; supported queryability and projection information where exposed; finder names, variables and types; advertised child accessors and their own attributes; action descriptors when a documented discovery action is selected | Describe failure, malformed response, wrong resource identity or missing required contract evidence: stop the dependent request; do not guess a replacement endpoint |
| Nested collection or item contract | Use the parent describe's advertised child metadata or metadata link for that exact resource and the documented item/child route | Own fields and accessor path for the child object, item key contract and endpoint-specific finders; do not inherit the root attribute list blindly | A parent advertises no requested child, or the child contract cannot be established: stop rather than synthesize the child from the HDL hierarchy |
| Documented Fusion discovery action | Use the enclosing collection's describe action descriptor or its advertised action metadata | Exact documented action name, HTTP method, parameter names, types and response shape; the action remains limited to its already documented read-only purpose | Action metadata does not establish the required signature: stop; do not assume /action/<name>/describe exists |
| BOSS bankAccounts | Use the existing GET /api/boss/data/objects/ora/erpCore/bankingSetup/v1/$openapi/bankAccounts contract and advertised schema references through the BOSS client | Exact BOSS property paths, schema members and supported resource operations and parameters; preserve the existing Bank Account Identity and Activity Verification steps | Required evidence remains missing: stop; do not substitute an ADF /describe route or a Fusion-scoped token |

Metadata discovery establishes REST request shape only. It never changes the requested task scope, creates missing setup, waives a lookup failure, or authorizes direct REST setup mutation. A valid REST request is not proof of successful load or verified business state.
