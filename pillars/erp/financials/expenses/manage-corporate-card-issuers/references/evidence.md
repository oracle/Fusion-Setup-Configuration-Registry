> Current qualification update: see adapter-semantics.md and additional-source-review.md. Historical template/duplicate/status gaps below are superseded only where those reviews explicitly resolve them. Other source gaps remain visible.

# Reviewed source register

| Source ID | Source | Authority boundary |
|---|---|---|
| SRC-CS-AM | Implementation source: fusionapps/fin/components/payables/exm/creditCard/shared/publicModel/src/oracle/apps/financials/expenses/creditCard/shared/corporateCardProgramService/applicationModule/CorporateCardProgramServiceAM.xml | Wires exact import/export and resolver components. |
| SRC-CS-IMPORT | Implementation source: fusionapps/fin/components/payables/exm/creditCard/shared/publicModel/src/oracle/apps/financials/expenses/creditCard/shared/corporateCardProgramService/applicationModule/CorporateCardProgramServiceAMImpl.java | Issuer number/site-number lookup and missing-record creation. Separate program import follows; no universal field-update assertion. |
| SRC-CS-VO | Implementation source: fusionapps/fin/components/payables/exm/creditCard/shared/publicModel/src/oracle/apps/financials/expenses/creditCard/shared/corporateCardProgramService/view/SetupPartyReferenceVO.xml | Export shape and company-account linked-party filter only; not writable create metadata. |
| SRC-CS-PEO | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicEntity/src/oracle/apps/cdm/foundation/parties/publicEntity/core/PartyPEO.xml | Read-only public entity; number key and physical sizes. Not mutation authority. |
| SRC-CS-ORGAM | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/organizationService/applicationModule/OrganizationAM.xml | Nested writable service targets used by issuer import hook. |
| SRC-CS-LOOKUP | Implementation source: fusionapps/fin/components/payables/exm/creditCard/shared/publicModel/src/oracle/apps/financials/expenses/creditCard/shared/corporateCardProgramService/view/PartyPVO.xml | Import AltKey resolves using PartyNumber. |
| SRC-CS-SITEVO | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/partyService/view/PartySiteVO.xml | Site key references writable PartySiteEO; country LOV uses TerritoryPVO, validated flag uses YES_NO. Import serializes a subset only. |
| SRC-CS-SITEEO | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/publicModel/core/entity/PartySiteEO.xml | Site number unique key; defaults A and N; import overrides identifying flag Y. Custom validation implementation remains to review. |
| SRC-CS-ORGVO | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/organizationService/view/OrganizationPartyVO.xml | OrganizationPartyVO defaults PartyType ORGANIZATION; import calls this writable view. |
| SRC-CS-EO | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/publicModel/core/entity/PartyEO.xml | Writable party metadata includes status default A. Custom Java and organization profile validation remain to review. |
| SRC-CS-SEED | Implementation source: fusionapps/fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml | Both issuer aliases map to EXM_SETUP_PARTY_REFERENCE.xml and SetupPartyReferenceVORow; four alternate-key seed attributes. |
| SRC-HELP-26D | https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/how-can-i-configure-corporate-card-issuers.html | UI setup and company-account/payment prerequisites only, not FSM field mutability. |
| SRC-INDEX-26D | https://docs.oracle.com/en/cloud/saas/financials/26d/index.html | Current public documentation release index. |
| SRC-CS-PARTYEOIMPL | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/publicModel/core/entity/PartyEOImpl.java | Reviewed setters, profile defaulting and unique-number validation; inherited behavior remains an explicit gap. |
| SRC-CS-PARTYSITEEOIMPL | Implementation source: fusionapps/crm/components/crmCommon/hz/parties/publicModel/src/oracle/apps/cdm/foundation/parties/publicModel/core/entity/PartySiteEOImpl.java | Reviewed setters, profile defaulting and unique-number validation; inherited behavior remains an explicit gap. |

Historical same-task CSV evidence supplied the six entities and 165 fields. Customer rows and raw source files are excluded from this skill. The local redacted copy is analysis-only.

Exact internal retrieval links and capture hashes are retained in the private project evidence register, not distributed with this task.
