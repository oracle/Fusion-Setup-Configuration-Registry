# Third-party name and role validation through REST

Use for THIRD_PARTY owner-name resolution and supporting parent checks for THIRD_PARTY_SITE, after the selected target/project and identity intake are established. These are read-only owner-reference calls through core.fusion-api.rest-api-client, not profile creates. Read the shared standard REST client instructions first; use its OAuth environment and REST-Framework-Version: 9. Do not use page searches or BOSS.

## Role intake

Use the customer/supplier role explicitly requested or established by applicable verified same-target usage evidence. If role is needed to select/validate the owner and is unknown, ask: “Is this party a customer, a supplier, or both?” Retain awaiting_input and resume after the answer; do not guess from a name, tax setup or available endpoint. If both is selected, reconcile both role results to the same party rather than creating two profiles. Ask only for missing role context; do not request CustomerFlag or SupplierFlag payload values. Service-derived flags reflect actual verified usages, including dual roles.

## Customer route

```http
GET /fscmRestApi/resources/11.13.18.05/customerAccountSitesLOV
```

Use separate query parameters `q=CustomerName='<exact escaped name>'`, `fields=CustomerName,PartyNumber,CustomerAccountId,AccountNumber,SiteName,SiteUseId,SetName`, `onlyData=true`, `limit=100`, `offset=0`. If PartyNumber is supplied, constrain/check it too. This resource returns customer account/site rows: collapse multiple rows for the same exact PartyNumber after checking identity facts agree. Multiple accounts or sites for one party are not multiple third-party owners. One distinct exact party supplies canonical PartyNumber and customer-role evidence within the returned context. This site-based resource does not cover all possible customers; zero rows do not establish that the customer party does not exist. Report the coverage/access gap and seek corrected identity or supported owner evidence, not prerequisite creation.

## Supplier route

```http
GET /fscmRestApi/resources/11.13.18.05/suppliers
```

Use `q=Supplier='<exact escaped name>'`, `fields=Supplier,SupplierId,SupplierPartyId,SupplierNumber,RegistryId,Status,InactiveDate`, `onlyData=true`, `limit=100`, `offset=0`. Match exact supplier name and all supplied role-specific identifiers. SupplierPartyId identifies the TCA party; SupplierId and SupplierNumber identify the supplier and must not be substituted for PartyNumber. RegistryId is returned as party-registry context, but do not assume an unverified mapping is the canonical PTP PartyNumber. Resolve/reuse a verified PartyId-to-PartyNumber mapping; for organization parties use the declared organization route below, checking PartyId=SupplierPartyId. Record Status/InactiveDate; apply additional activity rules only when applicable to the request/reviewed policy.

## Organization identity route

```http
GET /crmRestApi/resources/11.13.18.05/hubOrganizations
```

For an organization name use `q=OrganizationName='<exact escaped name>'`; for a supplier party-ID bridge use `q=PartyId=<verified SupplierPartyId>`. Request `fields=OrganizationName,PartyId,PartyNumber,PartyUsageCode`, with `onlyData=true`, `limit=100`, `offset=0`. Verify all supplied identity constraints locally and retain exact PartyId/PartyNumber. A general organization match does not by itself establish customer/supplier eligibility: reconcile it with verified role evidence above or applicable same-target usage evidence. Do not treat PartyUsageCode or a generic organization row as proof of all role assignments. This organization route does not resolve individual/person parties; retain a supported person/customer identity evidence gap rather than forcing them into it. No other endpoint is implicitly authorized by a failed/denied route.

## Shared matching and outcomes

Escape apostrophes in string literals by doubling them; use client parameter encoding, not raw shell interpolation. Preserve business numbers as text and internal IDs without floating-point conversion. Retrieve every filtered page through hasMore=false, checking count/offset/progress under stable filters, fields and security/date context. Deduplicate only agreeing records for the same canonical party. Exact supplied number/name/role constraints must all agree.

One distinct exact party: automatically use its verified canonical PartyNumber. Multiple distinct exact parties: present name, PartyNumber and distinguishing customer/supplier/account context and ask the user to select; never choose the first. Revalidate the selected owner. A complete no-match means no visible match in that resource's coverage, not global absence. Auth/access, transport/server, malformed, conflicting, cross-target or incomplete results block resolution rather than becoming “party missing.” Follow core bounded auth recovery and the established account workflow; do not switch routes or credentials to bypass a denial.

For THIRD_PARTY_SITE, this procedure validates the parent; continue with [parent-scoped site name REST validation](third-party-site-name-validation.md) for supplied PartySiteName and PartyName. Resolve/check the site under that parent and retain the exact verified TCA PartySiteNumber before helper assessment and creation. SiteName, SiteUseId, customer account/site IDs and supplier site IDs are not substitute PartySiteNumbers.

After owner resolution, run the existing exact partyTaxProfiles GET for separate profile existence/readback. Owner existence is not PTP existence; missing PTP is the create case after verified absence. Preserve the REST Data Loader route, supported schema, offline helper, Task Hook and exact-artifact approval. Never create a party/site or require an unrequested parent PTP.

Retain original name/number/role, role question/answer or verified evidence, target, request/query and retrieval time, complete pages, canonical party mapping, coverage/context observations, user selection if needed and separate PTP outcome. These instructions do not claim live target access or successful validation.

Sources: [Oracle Financials 26D customerAccountSitesLOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-customeraccountsiteslov-get.html), [Oracle Procurement 26D suppliers](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-suppliers-get.html), [Oracle Sales hubOrganizations](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-get.html). USER-THIRD-PARTY-NAME-REST-20261115 selects these read routes and asks to request role when needed. No live target call is performed by this authoring update.
