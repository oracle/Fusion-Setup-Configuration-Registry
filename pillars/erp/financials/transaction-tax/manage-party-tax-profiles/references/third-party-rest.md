# Third-party and site profile creation

Use for THIRD_PARTY and THIRD_PARTY_SITE customer/supplier profiles. This branch
creates profiles through REST Data Loader; BU/LE retain their FSM workflow.
The task does not create parties, sites, registrations, exemptions, reporting
codes or fiscal classifications. Banks have separate maintenance behavior.

## EBS limited migration policy

Apply this standing user-approved policy to EBS THIRD_PARTY and
THIRD_PARTY_SITE creates. Read `ebsMigrationPolicy` in
`../third-party-rest-contract.json`. This scope choice does not authorize an
upload, bypass identity checks, or change BU/LE FSM field handling.

Preserve these populated EBS settings using the corresponding REST fields:

| EBS source field | Target field | Reviewed source example |
|---|---|---|
| PROCESS_FOR_APPLICABILITY_FLAG | ProcessForApplicabilityFlag | Y |
| ROUNDING_LEVEL_CODE | RoundingLevelCode | LINE |
| ROUNDING_RULE_CODE | RoundingRuleCode | NEAREST |
| INCLUSIVE_TAX_FLAG | InclusiveTaxFlag | N |
| ALLOW_OFFSET_TAX_FLAG | AllowOffsetTaxFlag | N |
| COUNTRY_CODE | CountryCode | US |

The example values reproduce the reviewed migration configuration. They are
not defaults: preserve each row's supplied supported values, leave omitted
settings omitted, and validate reference codes against current target
evidence. Do not overwrite a different source value or replace a missing
country with US. Other supported requested settings remain in scope.

Omit the following fields from EBS third-party/site create input without
asking for the same omission approval on each file:

- ALLOW_AWT_FLAG
- USE_LE_AS_SUBSCRIBER_FLAG
- LEGAL_ESTABLISHMENT_FLAG
- FIRST_PARTY_LE_FLAG
- REPORTING_AUTHORITY_FLAG
- COLLECTING_AUTHORITY_FLAG
- SELF_ASSESS_FLAG
- RECORD_TYPE_CODE

Retain every omitted field's original value and the standing-policy reason in
the source field-disposition report and exact-artifact preview. This is an
explicit limited migration, not a claim that these source values were
persisted. A request to migrate all source settings, or to retain any listed
field, overrides this policy and requires support review; never silently drop
that explicit request. Other unsupported populated business fields also
require review. EBS IDs, audit/version fields and source flags remain
traceability/readback evidence rather than supplied create values.

Do not ask users to supply CustomerFlag, SupplierFlag or SiteFlag. Verify the
owner's customer/supplier usage and exact site linkage, let the service derive
the flags, and compare fresh readback with that evidence. For a customer-only
site the expected Customer/Supplier/Site values are Y/N/Y. Derive expectations
for other cases independently; customer-and-supplier owners may have both
usage flags Y, and party-level profiles have SiteFlag N. Report source/target
usage differences rather than forcing source flags into the payload.

Keep logical booleans in the offline helper's supported format. At the loader
serialization boundary, use Y/N when live registered metadata declares these
flags as one-character strings. Inspect the final DAT rows and reject Python
True/False text for those fields. JSON REST boolean metadata does not establish
the DAT encoding. Continue through central conversion, final-archive semantic
validation, Task Hook, exact-artifact approval and post-load reconciliation.

## Workflow

1. Inherit the exact environment/project/Run Book and original request. Normalize
   one or more rows with PartyTypeCode, PartyNumber for a party or exact TCA
   PartySiteNumber for a site (resolve supplied PartySiteName first through third-party-site-name-validation.md), optional PartyRole/PartyName/PartySiteName/parent PartyNumber,
   and supported settings from third-party-rest-contract.json. Ask for missing
   business identity after checking applicable verified mappings, except
   that EBS source-ID-only rows must first follow the canonical skill
   **EBS source-ID-only migration intake** request. A crosswalk or source
   lookup must not silently replace that user request. Preserve
   leading zeros and explicit false values. Never ask for internal IDs.
2. Independently verify the owner exists, its customer/supplier usage and, for a
   site, the exact parent/site linkage and supplied PartySiteName through [site-name REST validation](third-party-site-name-validation.md). Follow [third-party name/role validation](third-party-name-validation.md) for the declared customerAccountSitesLOV, suppliers and hubOrganizations read routes, or reuse applicable verified same-target evidence. If role is required and unknown, ask customer, supplier or both before dependent validation. Resolve one exact party automatically; ask for selection among distinct parties. Customer account/site rows for one PartyNumber are one owner, and supplier numbers are not PartyNumbers. If supported owner evidence is unavailable, state
   the dependency evidence gap; a name, a supplied number or zero PTP rows alone
   does not prove an owner exists. Do not create or require a parent PTP for an
   unrequested parent profile.
3. Use core.fusion-api.rest-api-client for the declared GET with
   REST-Framework-Version: 9. Filter by exact PartyTypeCode and canonical
   PartyNumber; site adds PartySiteNumber. Use shared query escaping and complete
   pagination. Request PartyTaxProfileId,PartyId,PartyTypeCode,PartyNumber,
   PartyName,PartySiteNumber,CustomerFlag,SupplierFlag,SiteFlag and applicable
   requested settings. Verify access scope and target linkage. Failed, forbidden,
   partial or cross-target results do not prove absence. One matching profile
   means Already exists — skipped, even if requested settings differ. Multiple
   matches or conflicting identity evidence block creation.
4. For a confirmed missing profile, validate supplied settings and target codes,
   country and representative registration-number rules. Keep omitted settings
   omitted. Source-derived CustomerFlag, SupplierFlag and SiteFlag are readback
   assertions; do not serialize them or PartyId/PartyTaxProfileId. The reviewed
   create hook resolves business numbers and fills these values itself. For a
   site, keep parent PartyNumber as verification context and serialize only
   PartySiteNumber plus PartyTypeCode and requested settings.
5. Delegate source/sample/metadata/mapping preparation to core.data-loader. Use
   partyTaxProfiles only after current metadata confirms that exact root, its
   endpoint, current template/attributes and business-number POST mapping. The
   public POST is not proof of loader publication. Do not invent a registered
   object, template, numeric-ID resolver or source discriminator. An unavailable
   loader contract is Not submitted — blocked, not permission for direct POST,
   a registration CSV, FBDI, a UI save or an alternate loader. Build create-only
   records with explicit RestAction=POST, omit system/derived root headers, and
   remove sample placeholder values. Registered child headers may remain empty;
   child data is outside this request. Do not hand-build a DAT template.
6. Run the helper's validate action on the final immutable ZIP after central
   conversion. It parses actual DAT rows, compares every missing requested
   profile/setting, rejects extras, updates, child data and duplicate records,
   and binds request, evidence, loader contract and archive hashes. This is an
   offline semantic check, not live validation or approval. Core Data Loader
   then invokes its Task Hook, evaluates every applicable rule and retains the
   exact preview. Recheck absence and evidence currency before its one approval
   and submission; changed source, scope or artifact requires revalidation.
7. Report upload and initiation separately. Apply the existing PTP notification
   preference through Data Loader's bounded completion/error monitoring. Inspect
   row failures even with successful package counts. Notify conclusive skips or
   failures immediately. A duplicate created meanwhile requires fresh readback,
   never upsert/update or automatic retry.
8. After successful processing, retrieve the exact PTP through the same GET.
   Require pre-import absence and matching owner/site, server-derived usage/site
   flags and every requested setting before Created and verified. A complete
   authorized zero match means Not created; unavailable/mismatched readback or
   an unfinished load means Creation unverified. Retain per-row outcomes and
   receipt linkage. A profile found after unverified baseline absence does not
   establish new creation. No automatic repair, rollback or resubmission.

## Offline helper interface

```text
python3 scripts/third_party_profile.py plan --request <request.json>
python3 scripts/third_party_profile.py assess --request <request.json> --evidence <before.json>
python3 scripts/third_party_profile.py validate --request <request.json> --evidence <before.json> --artifact <final.zip> --loader-contract <loader-evidence.json>
python3 scripts/third_party_profile.py reconcile --request <request.json> --evidence <before.json> --after <after.json>
```

The request is `{ "environment": "<selected-environment>", "rows": [...] }`.
Each row is flat business input. Action defaults to create and Method to REST;
other operations/methods are rejected. Use PartyRole customer, supplier or
customer_and_supplier when specified; otherwise independently verified owner
usage supplies the role. Names can be resolved through supplied unique owner
evidence; they never become POST keys. The plan returns missingFields and an
intake action for unresolved input rather than treating it as a Fusion error.

Evidence JSON has the same environment and one rows entry per original row:

- owner: environment, verified=true, sourceRef, PartyTypeCode, canonical
  PartyNumber, PartySiteNumber for sites, PartyName when supplied and roles
  containing the verified customer and/or supplier usages. Retain provenance,
  retrieval time and independently checked access with the referenced evidence.
  Supplied PartySiteName must match the verified owner/site evidence and remains validation-only.
  Name-only party resolution also requires matchCount=1; ambiguous matches need
  an exact user selection rather than an automatically chosen number.
- profileLookup: environment, status=success, authorizedScope=true, sourceRef,
  exactConditions as a dictionary of PartyTypeCode/PartyNumber and optional
  PartySiteNumber, and pages containing actual items/count/offset/hasMore.
  Include retrievedAt as a timezone-qualified ISO timestamp. The helper requires
  contiguous complete pagination. It does not authenticate
  supplied evidence or establish its currency; the selected workflow does that.
- referenceChecks: one current verified environment/sourceRef/field/value entry
  for each supplied setting marked referenceValidation in the REST contract.
  RepresentativeRegistrationNumber evidence also retains CountryCode. Apply
  third-party-lookup-validation.md for rounding, InclusiveTaxFlag and
  TaxClassificationCode, retaining exact lookupType and canonical code evidence.
  InclusiveTaxFlag requires both ZX_INCLUSIVE_TAX validation and a verified
  representation mapping; local boolean checks alone are insufficient.

Loader evidence retains environment, verified=true, sourceRef, exact
businessObject, collectionPath, createSupported=true, sections mapping every
current discriminator to its template attribute list, templateSha256 and
metadataSha256. Populate this from actual central metadata/template validation,
not from examples or public documentation. The helper requires one root DAT in
the actual final ZIP and uses supplied live section schemas only for comparison.
It never creates or validates the authenticity of loader metadata.

After evidence retains environment, rows with fresh profileLookup evidence,
taskValidation with the exact validate result, and loadReceipt with environment,
status=succeeded, sourceRef, diagnosticsReviewed=true, requestSha256 and artifactSha256 matching that
validation, plus timezone-qualified submittedAt and completedAt. Readback must
follow completion and pre-import absence must precede submission. Only use
succeeded after reviewing the actual central load result and full row diagnostics.
Retain conclusive failed/skipped rows in rowOutcomes keyed by original request
row index, with status, sourceRef and reason; these outcomes take precedence over
package counts and trigger immediate noncreation reporting.
The retained request/evidence hashes bind reconciliation to pre-import absence.
Conclusive per-row skip/failure diagnostics are reported immediately through the
central monitoring workflow even before this readback step is possible.

## Registration prerequisite handoff

Accept a coordinating Manage Tax Registrations request carrying verified owner,
type, role, exact party/site and same-environment zero-match evidence. It is a
separate profile-create request with its own Data Loader preview/approval.
Return the verified PTP ID, type, party/site/parent identity, environment and
evidence references; do not create a registration. The coordinator must perform
a fresh PTP lookup and revalidate its suspended registration and approval.
This skill's version alone does not authorize dispatch or prove runtime readiness.

## Evidence and release boundary

Version Check: Oracle 26C REST documentation was available; 26D could not be
retrieved. Code Reviewed On: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, index dated
2026-11-02. No target loader publication or live create/persistence test was
performed by this authoring update. Revalidate target metadata at execution.

- SRC-REST-PTP-26C: [Create a party tax profile](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-partytaxprofiles-post.html).
- SRC-REST-PTP-GET: [Get all party tax profiles](https://docs.oracle.com/en/cloud/saas/financials/25d/farfa/op-partytaxprofiles-get.html); current source also exposes the identity fields used here.
- SRC-CODE-REST-PTP-ROW: restModel/view/PartyTaxProfileVORowImpl.java, lines 1205–1344, under fin/components/financialCommon/zx/configuration/party/publicModel/src/oracle/apps/financials/tax/configuration/party. populatePartyId requires the type-specific number, enforces CountryCode for a nonblank representative number, checks duplicates and derives IDs/flags.
- SRC-CODE-REST-PTP-AM: restModel/applicationModule/PartyTaxProfileAMImpl.java, lines 591–701, under the same publicModel package. getPartyDetails resolves the party or TCA site; a site uses PartySiteId as PTP PartyId and parent PartyId for usage. Duplicate checks use type plus resolved owner.
- SRC-CODE-REST-PTP-VO: restModel/view/PartyTaxProfileVO.xml, under that package; business-number attributes and BooleanYN mapping reviewed.
- SRC-CODE-TP-FSM and SRC-CODE-TPS-FSM: ThirdPartyTaxProfileServiceAMImpl.java lines 263–326 and 1082–1104; ThirdPartySiteTaxProfileServiceAMImpl.java lines 167–233 and 995–1017, under party/partyService. Active FSM import/export operates on TaxRegistrationVO; profile VO processing is commented out with bug 11852470. ZX_CUSTOMER_TAX_PROFILE / ZX_CUSTOMER_SITE_TAX_PROFILE must not be represented as standalone PTP create objects.

These internal source paths explain behavior; they are not callable endpoints.
