# Third-party site and parent name validation through REST

Use for THIRD_PARTY_SITE input with PartyName and/or PartySiteName, including validation when business numbers are also supplied. Reuse applicable verified target identity evidence; otherwise execute these read-only steps through core.fusion-api.rest-api-client in the selected environment. Read its standard REST instructions, use OAuth and REST-Framework-Version: 9, and retain the task's existing role intake. No UI search is required.

## Resolve the parent first

Use [third-party name/role validation](third-party-name-validation.md): resolve exact PartyName to a canonical parent PartyNumber/PartyId using the declared customer/supplier/organization routes, verifying supplied numbers and role. Ask customer, supplier or both only when needed and unknown. One distinct exact parent is automatic; multiple distinct parents require user selection before a child-site search. A supplied PartyNumber must agree with PartyName. Owner role evidence remains separate from generic organization existence.

## Organization party-site name route

For a verified organization parent, use:

```http
GET /crmRestApi/resources/11.13.18.05/hubOrganizations/{PartyNumber}/child/Address
```

Use the returned/discovered parent/child links when available; URL-encode the canonical parent business number as a path segment. Pass query parameters separately:

```text
q=PartySiteName='<exact escaped site name>'
fields=AddressId,AddressNumber,PartySiteName,PartyId,PartyNumber,PartyName,Status,Address1,City,Country
onlyData=true
limit=100
offset=0
```

When the site number is supplied, constrain/check AddressNumber too. If only the number is supplied, query AddressNumber and verify any provided PartySiteName locally. Escape string apostrophes by doubling them and use client encoding. Use only fields supported by the documented and current target shape; an unavailable required identity field is a validation gap, not permission to discard the supplied constraint.

The resource documents PartySiteName as Site Name and AddressNumber as Site Number; its actions refer to PartySiteEO. Retain the selected AddressId/AddressNumber and verify their mapping to the TCA party-site identity through current metadata or applicable same-target evidence before using canonical PartySiteNumber. Do not merely relabel a supplier site ID, customer SiteUseId, account-site number or LocationId. The final REST create remains keyed by verified TCA PartySiteNumber, not a site name or address text.

Compare the exact returned PartySiteName and any supplied site number. Require the returned PartyNumber/PartyId to agree with the resolved parent and PartyName to agree with supplied parent-name evidence; diagnose conflicts rather than silently accepting a site under another party. Keep roles, status and any applicable effective-date context as evidence; do not invent universal site eligibility filters.

Retrieve all filtered pages through hasMore=false under stable query/security context, checking counts/offset progress and conflicting repeated IDs. One distinct exact parent-linked site: automatically use its verified canonical PartySiteNumber. Multiple distinct sites with the same name under that parent: show site numbers, names and address context and ask the user to select. The same site name under another parent is not a match. Complete zero means no visible site match in this resource's coverage. Denied, unavailable, malformed, cross-target, conflicting or incomplete evidence blocks validation; do not infer absence, bypass access with another route or create a prerequisite.

This declared child route covers organization parties. Do not substitute it for a person-party route. If a requested parent/site is outside the supported coverage or lacks a verified mapping, retain the unresolved identity evidence and ask for the exact business identity or supported evidence rather than claiming universal coverage. CustomerAccountSitesLOV SiteName or supplier AddressName alone does not establish the exact TCA PartySiteName/number mapping.

## Intake and create boundary

Resolve a supplied site name to a verified site number before calling the existing offline helper's assess/create preparation. PartySiteName is supporting validation context, not a create payload field. The helper accepts it with an exact canonical PartySiteNumber, compares it against verified owner/site evidence and excludes it from proposedCreate/DAT. Do not bypass the helper's required-number guard with an arbitrary evidence row. If helper intake still has an unresolved number, follow this name-resolution step before asking for a number; retain existing explicit EBS source-ID-only intake requirements.

Keep independent parent/site linkage, role evidence and exact site-specific partyTaxProfiles existence checks. Validating a site does not prove its PTP exists or require a parent PTP. Continue through supported REST Data Loader fields, actual artifact validation, Task Hook, exact-package approval and readback; never create/change a party or site.

Retain original parent/site names and numbers, environment, exact read paths/queries, retrieval time, complete pages, parent identity, selected AddressId/AddressNumber-to-TCA mapping provenance, match counts, user selection when needed and separate PTP outcome. This update declares validation behavior; it does not claim live target access or target mapping verification.

Source: [Oracle Sales REST — Get all organization addresses](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-partynumber-child-address-get.html), including PartySiteName, PartyName, PartyNumber, AddressNumber and AddressId. USER-THIRD-PARTY-SITE-NAMES-REST-20261115 requests party/site name validation. No live call or import was made for this authoring change.
