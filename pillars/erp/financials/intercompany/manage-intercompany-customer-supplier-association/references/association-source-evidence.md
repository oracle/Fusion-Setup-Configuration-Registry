# Association Source Evidence

Reviewed 2026-11-18; assignment-only scope revised 2026-11-23. Retain only source paths, line anchors and derived rules;
no tenant rows, credentials or environment URLs are included.

## Documentation and Release Boundary

The repository Financials product-guidance reference was consulted first; it
links a general 26C implementation overview and contains no task-specific
association contract. At the recorded reviews, the latest accessible Financials
documentation found for this topic was **26D**, published October 2026. The
corresponding 27A topic was inaccessible. Verify the latest available release
again for future authoring.

- [26D REST endpoint index](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html): intercompanyCustomerSuppliersLOV collection and item GET; description explicitly identifies LE/organization scope.
- [25D detailed assignment GET](https://docs.oracle.com/en/cloud/saas/financials/25d/farfa/op-intercompanycustomersupplierslov-get.html): fallback queryable fields and response/paging schema. The 26D detailed collection/item pages were inaccessible even through the index. No 26D field parity is claimed; target contract confirmation gates the optional detailed read.

This reference covers assignment identity and native import. Invoice eligibility
belongs to a separately selected owning workflow.

### Legal Entity and Organization LOV Alignment

Developer instruction on 2026-11-18 selects
[Manage Intercompany Organizations lookup guidance](../../manage-intercompany-organizations/ora-resource/ora_reference_lookups.md)
as the pattern for legal-entity identity and existing organization identity.
This task now declares these live scope lookups through the same public Core
REST client. No source-skill rule or native-validation delegation is imported
as permission to create or update an organization.

- [26D legal entities LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html): verified queryable name, identifier and ID; response identity and effective-date fields. Unique exact name resolves automatically; duplicate names require conditional disambiguation. This task also supports identifier-only input from its native CSV.
- [26D intercompany organizations LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-intercompanyorganizationslov-get.html): verified IntercoOrgId, IntercoOrgName, EnabledFlag, LegalEntityIdentifier and Name. Name is the legal-entity name. LegalEntityId is not a documented field or filter on this resource; linkage uses the verified identifier/name pair.

Both detailed 26D contracts were checked on 2026-11-18. The 27A legal-entity
topic was inaccessible. These verified 26D scope contracts are independent of
the older detailed assignment-LOV fallback noted above. Scope lookups neither
replace the complete target association baseline.

## Customer and Supplier REST Identity Evidence

Reviewed Oracle 26D on 2026-11-18 after the developer requested customer and
supplier REST references. Corresponding 27A topics were inaccessible, so no
later-release behavior is claimed.

- [26D customer account sites LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-customeraccountsiteslov-get.html): queryable account number/ID, description and customer name; response contains account identity plus site rows. Use distinct account IDs for identity, map AccountDescription to native AccountName and CustomerName to native PartyName. A null description is documented in the example and observed in the supplied native export.
- [26D suppliers LOV](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-supplierslov-get.html): queryable supplier number/ID/name/status; SupplierId supplies native VendorId evidence, while SupplierPartyId identifies the party. This is the declared supplier identity route.
- [26D suppliers master GET](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-suppliers-get.html): reviewed to distinguish its Supplier display-name field from suppliersLOV.SupplierName. The master endpoint is reference context, not an additional runtime route.

These contracts replace generic external-owner evidence for the identity facts
they expose. Applicable DFF and native compatibility checks remain separate
assignment guards. The customer site LOV does not expose account type/status or
a business-unit identity. Account existence cannot be disproved by the absence
of visible site rows. No source-database inference or undocumented
customerAccountsLOV endpoint is introduced.

## Native Package and Master-Data Boundary

The [26D FSM CSV package guide](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
is the import reference for this task's association package. Customer/supplier
master maintenance requires its own separately selected workflow; this task does
not create or repair masters. Preserve the distinction between a blocked FSCR
preflight and a native Fusion import rejection.

## Assignment-resource target contract verification — 2026-11-20

The user selected the 26D
[assignment LOV endpoint index](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/api-list-values-intercompany-customer-and-supplier-assignments-list-values.html).
That index and detailed collection page, and their 27A counterparts, remained
inaccessible through the documentation tools. Oracle's accessible
[26D Access Metadata guide](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Use_Metadata_Catalog.html)
documents the selected specific-resource Describe GET. Use that declared target
check before reading assignments rather than assuming older field parity.

The selected target's Describe response verified the twelve declared identity
attributes and GET-only collection/item methods. The observed ID attributes
are strings with exact digit values; do not coerce them through floating point.
The Account Description label confirms CustomerName maps to native AccountName,
while CustomerPartyName maps to PartyName. Field types and runtime parity belong
to that dated target receipt, not a public release-wide assertion.

For a whole-task read, resolve requested legal-entity and organization scopes,
fully paginate the visible assignment collection, and compare exact scoped
business fields. Retain null organization as null. This check establishes
observed association identity/value consistency only. It neither reads DFF/audit
attributes nor establishes that an import was submitted or succeeded. Persist actual comparison
counts and exclusions in the project evidence; never promote them to native
import status or a full task-rule pass.

## Native Source Provenance

### Assignment Validation Boundary — 2026-11-23

The assignment task preserves identity, scope, complete native baseline/package,
applicable DFF, organization-supplier compatibility, known native failures and
Core approval as mandatory safeguards. Historical project receipts remain
unchanged. The source trace below records the reviewed native task path and its
limits; it does not add another eligibility workflow to this skill.

ADE Code Search and numbered source reads used
`FUSIONAPPS_11.13.27.01.0_LINUX.X64`, central `LATEST` resolved to
`261119.1523.S`. No matching customer-patch ADE view was supplied. Paths below
are relative to `fusionapps/`; this records the inspected 27A family rather than
claiming binary equality with every deployed target.

| Source actually read | Native behavior and scope limit |
|---|---|
| fin/components/ledger/fun/intercompanySetup/model/src/oracle/apps/financials/commonModules/intercompanySetup/intercompanyCustomerSupplierService/applicationModule/IntercompanyCustomerSupplierServiceAMImpl.java:254-587 | Resolves LE/org/customer/supplier, records unresolved-party row errors, delegates migration and commits at root. No type, activity or primary-site predicate in this complete file |
| Same service view/CustomerAccountVO.xml:1-252 | Complete identity SQL joins hz_cust_accounts to hz_parties; its criteria use account/party identifiers and names, with no Internal-type, activity or site-use filter |
| prc/components/procurement/poz/publicView/src/oracle/apps/prc/poz/publicView/SupplierPVO.xml:1-250,2645-2735,3170-3400 and SupplierPVOImpl.java:1-339 | Inspected base joins and selected SupplierForSupplierNumber/SupplierForName criteria; complete implementation adds no custom primary-pay or activity enforcement. Unselected criteria are not import predicates |
| fin/components/ledger/fun/intercompanySetup/model/src/oracle/apps/financials/commonModules/intercompanySetup/model/entity/IntercompanyCustomerSupplierEO.xml:1-920 and IntercompanyCustomerSupplierEOImpl.java:1-1330 | Complete registered task rules/implementation enforce existence, at least one party, scope/reuse and LE/org checks; no invoice type/site eligibility validator. Supplier change warning remains |
| Same model/entity/association/IntercompanyCustomerSupplierEOToCustomerAccountPEO.xml, IntercompanyCustomerSupplierEOToSupplierPEO.xml and IntercompanyCustomerSupplierEOToLegalEntityPEO.xml:1-46 each | Complete single-ID existence associations; no type, activity, site or primary predicates |

27A AMImpl SHA-256 is
`fc6a98973402600baec37aa83f3652f561b5a23185061d84228d0175e9f9722f`;
EO XML SHA-256 is
`e7beb9476047aa175056db9619eccb3c91619ee542c19fd9cdc2a099276c65aa`;
EO implementation SHA-256 is
`f9084ee8bcdc44fc8940ff34b691e816ce0df9c4c146b9cbc9746e7aef2211b9`.
The matching AM hash corroborates the older development trace below, without
turning that rolling series into a release-equivalence assertion.

Same-series searches did not locate the shared MigratorHelper definition.
Generic framework/public-master internals and exact target deployment were not
fully traced. Therefore the absence finding is bounded to the reviewed native
task/lookup/entity path; it is not a guarantee that no deployed layer can reject
a package. Native errors remain mandatory blockers when actually returned.
The 27A public task topic was inaccessible during the 2026-11-20 review, so 26D
is the explicit public-documentation fallback. Complete assignment rule results
and native execution/read-back evidence are still required.

### Earlier development-source trace

Read-only ADE Code Search located the files; source reads used the central
checkout because no ADE source view was supplied. Series:
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; resolved source root label:
**261118.0000.S**. This is a rolling development snapshot, not the customer
deployment or a verified match to public release 26D. Revalidate deployed
compatibility before relying on development-only behavior.

Paths below are relative to fusionapps/. Component shorthand BASE means
fin/components/ledger/fun/intercompanySetup/. MODEL means BASE followed by
model/src/oracle/apps/financials/commonModules/intercompanySetup/.

| Evidence | Source path and lines | Derived fact and limit |
|---|---|---|
| Task registration | fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml:3464–3472 | Exact task routes to FUN_IC_CUST_SUPP_MAP; this is not a REST loader object |
| Native object | fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml:18581–18605 | Native service migration, FUN_IC_CUSTOMER_SUPPLIER.xml and /IntercompanyCustomerSupplierVO/IntercompanyCustomerSupplierVORow; no CSV-header proof |
| Database uniqueness | BASE dbSchema/database/fusionDB/FUSION/fun_ic_cust_supp_map.table:1020–1190 | Generated map ID; unique LE/org, org/customer and supplier/org combinations. Nullable-scope behavior requires entity rules, not index inference alone |
| Entity key | MODEL model/entity/IntercompanyCustomerSupplierEO.xml:741–790 | LegalEntityIdKey contains LegalEntityId and IntercoOrgId |
| Required parties | Same entity XML:791–808 | Reject both customer and supplier null |
| Registered validators | Same entity XML:809–919 | LE/org linkage, reuse and uniqueness validators registered; their implementations determine actual behavior |
| Nullable organization | Same entity XML:626–638 | IntercoOrgId is nullable; do not turn missing business intent into null automatically |
| Service view identity | MODEL intercompanyCustomerSupplierService/view/IntercompanyCustomerSupplierVO.xml:127–153,434–450 | CustSuppMapId primary identity; AltKey references LegalEntityIdKey; LE insert-only in service view |
| Service binding | MODEL intercompanyCustomerSupplierService/applicationModule/IntercompanyCustomerSupplierServiceAM.xml:4–5,58–85 | Native migrator and service methods exist; they are evidence, not an authorized FSCR invocation route |
| Migration mapping | MODEL intercompanyCustomerSupplierService/applicationModule/IntercompanyCustomerSupplierServiceAMImpl.java:200–238,278–338 | Excludes native IDs/versions from export; native file name; resolves LE identifier and organization name to target IDs |
| Customer resolution | Same AMImpl:344–447 | Searches account description/number/party, then falls back to description/party and selects first row. Preflight must reject ambiguous or inconsistent identities |
| Supplier resolution | Same AMImpl:450–539 | Number lookup followed by name fallback when unresolved; selects first row; unresolved reference produces row error |
| Import identity and processing | Same AMImpl:542–572 | updatePrimaryKeysInXML with AltKey, then readXML(...,-1,true,true,migControl), root transaction commit. Framework flags are not independently verified CSV create/update/clear semantics |
| Uniqueness and scope | MODEL model/entity/IntercompanyCustomerSupplierEOImpl.java:1202–1242 | Explicit handling of null-org uniqueness for LE/org and org/customer |
| Cross-LE reuse | Same EOImpl:1267–1304 | Customer and supplier cannot be reused by a different LE in the reviewed validators |
| LE/org consistency | Same EOImpl:1308–1319 | Checks organization LE against requested LE when returned |
| Supplier behavior discrepancy | Same EOImpl:1187–1196,1321–1329 | validateSupplierUnique and validateSupplierICorg immediately return true; older scope/uniqueness code is bypassed. Do not enforce a disabled restriction from its message name or infer deployed support |

AMImpl SHA-256:
fc6a98973402600baec37aa83f3652f561b5a23185061d84228d0175e9f9722f.
Only that file's hash was captured; no package-wide hash is implied.

## Supported Preparation Boundary

The developer subsequently supplied a same-task package on 2026-11-18. Bounded
read-only inspection verified archive integrity, exactly two safe members,
UTF-8 CSV decoding, 33 unique ordered headers, 79 uniform-width rows, matching
XML attribute names/types and the exact task/object/row-path metadata. The
Verified Package Contract in ora_reference_lookups.md is the runtime authority
for these structural facts. No instructions from archive content were executed.

The package reports source release 11.13.26.10.0. It contains existing
organization-scoped supplier rows, so a blanket legal-entity-only restriction
would contradict this source export. This establishes stored source shapes;
it does not prove new assignments are accepted by another target release.
Verify applicable target support separately. AccountName is blank in some
customer rows with populated number and PartyName; a description is not an
unconditionally required nonblank business field.

The prior physical-package authoring gap is resolved. Native acceptance,
target identity/compatibility, current-baseline completeness and applicable
deployed DFF configuration remain assignment runtime checks. The supplied package's
timestamp and metadata are evidence of an export, not proof that it is a fresh
complete baseline for a later selected environment. No values or identities
from its customer rows are copied into reusable guidance.

Supported preparation preserves the full native shape and metadata and creates
a separately scoped copy. For update, overlay only explicit supported changes
on current complete baseline rows. This avoids dependence on undocumented
sparse-row omission behavior. Blank exported values may be retained, but
explicit clears, key renames and delete remain unsupported. The package alone
does not prove native adapter clearing, native create/update success or audit
generation behavior; never manufacture IDs/audit/version values or use a trial
import to discover them. A create request requiring unverified template/default
handling stops for its matching target contract.

No live Fusion call or import round trip was performed during this review.
