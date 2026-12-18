# Virtual Card Program Reference Lookups

Route these standard lookup reads through `core.fusion-api.apps-common.lookups` and its Standard Lookups guidance, which delegates relative paths to the governed REST client. Validate the selected environment, privileges and returned lookup identity; stop on 401/403 and do not treat authorization failures as missing codes. These are read-only preflight calls. They do not authorize FSM import or provider transmissions.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_virtual_card_purpose | When the corresponding field is supplied or required | ORA_IBY_VCARD_PURPOSE; candidate code or reviewed label; candidate effective date | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ORA_IBY_VCARD_PURPOSE/child/lookupCodes?onlyData=true&limit=100&offset={offset} | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive, hasMore | Exact LookupCode, EnabledFlag Y and effective date within returned interval; exhaust pagination. Map a reviewed label case-insensitively only when one enabled code matches. | Serialize LookupCode; labels are business presentation only. | Stop for missing, disabled, expired, ambiguous, incomplete-page or failed-response evidence; never substitute a source-only seed. |
| resolve_virtual_card_type | When the corresponding field is supplied or required | ORA_IBY_VCARD_TYPE; candidate code or reviewed label; candidate effective date | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ORA_IBY_VCARD_TYPE/child/lookupCodes?onlyData=true&limit=100&offset={offset} | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive, hasMore | Exact LookupCode, EnabledFlag Y and effective date within returned interval; exhaust pagination. Map a reviewed label case-insensitively only when one enabled code matches. | Serialize LookupCode; labels are business presentation only. | Stop for missing, disabled, expired, ambiguous, incomplete-page or failed-response evidence; never substitute a source-only seed. |
| resolve_virtual_card_issuer_type | When the corresponding field is supplied or required | ORA_IBY_VCARD_ISSUER_TYPE; candidate code or reviewed label; candidate effective date | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ORA_IBY_VCARD_ISSUER_TYPE/child/lookupCodes?onlyData=true&limit=100&offset={offset} | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive, hasMore | Exact LookupCode, EnabledFlag Y and effective date within returned interval; exhaust pagination. Map a reviewed label case-insensitively only when one enabled code matches. | Serialize LookupCode; labels are business presentation only. | Stop for missing, disabled, expired, ambiguous, incomplete-page or failed-response evidence; never substitute a source-only seed. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Pagination | Increment offset until hasMore is false; preserve enabled/date evidence for the selected environment. |
| Absent update field | Preserve baseline value; do not request a replacement merely because no new value was supplied. |
| Source versus environment | SUP_INV_PMT, SINGLE_USE, MULTI_USE and BANK are reviewed seeds, not proof of current availability. Do not adopt EMP_EXP_SPEND without current deployed evidence. |

## FSM Import Resolution Contracts

The following are internal import-hook queries, not public APIs or separately executable preflight endpoints. Do not call import to perform a read-only lookup. Require verified existing prerequisite identity and ownership before the governed Data Loader handoff.

| Reference | Inputs | Internal resolver | Matching behavior | Failure boundary | Evidence |
|---|---|---|---|---|---|
| Card platform | BepName | VirtualCardProgramServiceAMImpl.importData -> PaymentSystemInfoPVO.FindByName | Case-insensitive STARTSWITH Name | ID not assigned in resolver block; no explicit missing-reference diagnostic. ID not assigned if additional result; no explicit ambiguous-reference diagnostic. | SRC-PLATFORM-RESOLVER, SRC-FSM-AMIMPL |
| Platform account | Key1, Ownertype | VirtualCardProgramServiceAMImpl.importData -> PaymentSystemKeysPVO.findByKeyOwnerType | Key1 STARTSWITH plus Ownertype equality; no platform ID context | ID not assigned in resolver block. ID not assigned when more than one result. | SRC-ACCOUNT-RESOLVER, SRC-FSM-AMIMPL |
| Issuing bank | BankName, HomeCountry, Key1 condition | VirtualCardProgramServiceAMImpl.importData -> BankPVO.BankNameValidationCriteria | Bank name equality (case-insensitive) plus home-country equality; resolver block is nested under supplied Key1 | Issuer ID not assigned in resolver block. First row selected; task must not treat that as uniqueness proof. | SRC-BANK-RESOLVER, SRC-FSM-AMIMPL |
| Funding instrument | PaymentInstrumentAlias | VirtualCardProgramServiceAMImpl.importData -> PaymentInstrumentServiceVO.ByPaymentInstrumentAliasCriteria | Alias equality case-insensitive; no currency or legal-entity context | Instrument ID not assigned; primary EO requires ID. First row selected; no explicit ambiguity diagnostic. | SRC-INSTRUMENT-RESOLVER, SRC-FSM-AMIMPL |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| VC.LOOKUPS | step | 20 | reference_lookup | pass->VC.DEPENDENCIES;fail->VC.ISSUES | VC.INPUT | stop | For this task |

## Evidence

| Source ID | Source | Location |
|---|---|---|
| SRC-LOOKUP-API | Get all lookup codes | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-get.html |
| SRC-LOOKUP-SEED | Virtual card lookup definitions | fin/iby/db/data/StandardLookupTypeSD.xml |
| SRC-FSM-AMIMPL | VirtualCardProgramServiceAMImpl.java | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/virtualCardProgramService/applicationModule/VirtualCardProgramServiceAMImpl.java |
| SRC-PLATFORM-RESOLVER | PaymentSystemInfoPVO.xml | fin/components/payables/iby/sharedSetup/paymentSystems/publicView/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/publicView/PaymentSystemInfoPVO.xml |
| SRC-ACCOUNT-RESOLVER | PaymentSystemKeysPVO.xml | fin/components/payables/iby/sharedSetup/paymentSystems/publicView/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/publicView/PaymentSystemKeysPVO.xml |
| SRC-BANK-RESOLVER | BankPVO.xml | fin/components/payables/ce/bankRelationships/publicView/src/oracle/apps/financials/cashManagement/bankRelationships/publicView/BankPVO.xml |
| SRC-INSTRUMENT-RESOLVER | PaymentInstrumentServiceVO.xml | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/virtualCardProgramService/view/PaymentInstrumentServiceVO.xml |
