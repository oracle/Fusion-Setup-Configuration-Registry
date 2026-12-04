# Customer Supplier Association Reference Lookups

## Local Lookups

These resolvers evaluate specific evidence, not an implementor's generic
confirmation. Evidence must identify its target, date, source workflow, coverage
and supported fields. Missing evidence blocks a check only when that check is
applicable to the requested assignment operation. Native guards remain
mandatory. The source-evidence guide records the reviewed package structure
and the limits of that evidence.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_iccs_scope | Definition intake | Same-run results from resolve_iccs_legal_entity and, for one-organization scope, resolve_iccs_organization; supplied explicit scope | Require verified legal entity; one-organization scope requires unique enabled organization and matching LE identifier/name. All-organizations is explicit native null and skips only the organization lookup, not legal-entity verification | Verified LegalEntityId, LegalEntityIdentifier, optional IntercoOrgId and IntercoOrgName; explicit scope receipt | Stop for missing, failed, stale, wrong-environment or ambiguous lookup; route prerequisite repair to owner |
| resolve_iccs_parties | Customer or supplier supplied/retained | Same-run resolve_iccs_customer_account and resolve_iccs_supplier identity results for each applicable party; returned supplier status observations | Require one exact account number with consistent description/party, allowing authoritative blank description; require one exact supplier number/name. Supplied IDs must agree. Block missing, ambiguous or conflicting identities. Retain returned supplier status as an observation without adding an activity requirement to identity matching | Exact target CustAccountId, AccountNumber, AccountName, PartyName and VendorId, SupplierNumber, SupplierName for verified package mapping; returned supplier status observations | Correct identity; no native name fallback or party creation. A known native failure remains blocking |
| resolve_iccs_existing | Create/update, reuse or comparison | Complete current populated same-task target export; resolved scope and party IDs; verified field correspondence | Match native LegalEntityId plus IntercoOrgId, with explicit null scope. Exactly one is existing; multiple block. Complete requested-key coverage is required to prove absence. Across complete coverage reject customer or supplier reuse by a different LE and duplicate org/customer combinations. Overlay explicit changes on matched baseline, preserving omitted supported values | Existing identity receipt, operation decision, field differences, preserved values, coverage/freshness; equivalent only with complete requested-definition comparison | Missing/incomplete/stale export blocks. Differing create collision requires explicit update intent; missing update never becomes create |
| resolve_iccs_package | Edited preparation or import | Original authorized same-task CSV ZIP, Core-preflight immutable artifact, task catalog, target release and Verified Package Contract below | Require exact task/target compatibility; safe archive members, approved paths, exact two-member set, 33 ordered headers, unique columns, 33-cell row width, UTF-8 text, metadata types and exact name-based CSV/XML mapping. Prepare complete supported update rows from current baseline rather than relying on adapter omission behavior; reject explicit clears, identity changes and unknown fields. Native operation acceptance remains subject to target validation, not proved by this schema receipt | Verified physical schema, compatibility, preserved-value and supported-operation receipt, or exact blocker | Stop on missing/incompatible contract, unknown package variant or unsupported clearing/key change; no trial import |
| resolve_iccs_native_readiness | Organization-scoped supplier or supplied/changed DFF | Current selected target/version/package support and applicable deployed field/value-set evidence | Verify the exact org-scoped supplier operation's compatibility. For changed DFF, require the supported physical/deployed field contract; preserve untouched baseline values and record unchanged blank-field applicability. These guards remain mandatory | Native compatibility and DFF applicability/evidence receipt | Missing, failed or ambiguous applicable target/DFF contract blocks assignment preparation; no guessed source parity, truncation or unsupported change |

## Assignment Validation Contract

All six ordered task resources remain mandatory. Validate exact identities,
cardinality, explicit scope, LE/organization dates and linkage, cross-LE reuse,
package/metadata/33-column shape, the current complete baseline, organization-
scoped supplier compatibility and applicable DFF evidence. Known native failures
remain blocking. Core authentication, captured-source integrity, Run Book
binding and contextual approval remain unchanged.

### Native Source Boundary

The reviewed 27A source family `FUSIONAPPS_11.13.27.01.0_LINUX.X64`, central
label `261119.1523.S`, contains no Internal-type, activity or primary-site
predicate in the examined assignment importer, selected customer/supplier
lookup criteria and task entity validations. Source paths relative to
`fusionapps/` include:

- `fin/components/ledger/fun/intercompanySetup/model/src/oracle/apps/financials/commonModules/intercompanySetup/intercompanyCustomerSupplierService/applicationModule/IntercompanyCustomerSupplierServiceAMImpl.java`, lines 291-585: identity derivation, row-error collection and native migration handoff.
- `fin/components/ledger/fun/intercompanySetup/model/src/oracle/apps/financials/commonModules/intercompanySetup/intercompanyCustomerSupplierService/view/CustomerAccountVO.xml`, lines 43-251: identity-only SQL and criteria.
- `fin/components/ledger/fun/intercompanySetup/model/src/oracle/apps/financials/commonModules/intercompanySetup/model/entity/IntercompanyCustomerSupplierEO.xml`, lines 218-287 and 791-919, and `IntercompanyCustomerSupplierEOImpl.java`, lines 1187-1329: existence, scope, reuse and supplier-warning rules.
- `prc/components/procurement/poz/publicView/src/oracle/apps/prc/poz/publicView/SupplierPVO.xml`, lines 206-236, 2673-2709 and 3235-3273, plus complete `SupplierPVOImpl.java`: the selected supplier identity lookup has no pay-site predicate.

These are bounded source observations, not proof of every generic framework
layer, exact deployed-patch equality or successful target import. Native FSM
remains the final authority for actual execution. Preserve any known deployed
native error and its supported recovery; do not waive it from an absence claim.

## Live Lookups

Legal-entity and organization identity use the lookup pattern from
[Manage Intercompany Organizations](../../manage-intercompany-organizations/ora-resource/ora_reference_lookups.md),
rechecked against the 26D contracts. These are task-validation reads through
the selected project's governed client, not requests to execute organization
maintenance. Run the legal-entity lookup first and the organization lookup only
for explicit one-organization scope. The assignment read remains optional.
The customer/supplier identity LOVs below apply only when that party is present;
they do not replace a complete baseline or applicable native-readiness checks.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_iccs_customer_account | Customer assigned or retained | Exact AccountNumber and any supplied AccountName, PartyName or existing CustAccountId | GET /fscmRestApi/resources/11.13.18.05/customerAccountSitesLOV through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py; q=AccountNumber='<exact text>' for safely encoded literals, or q=CustomerAccountId=<verified integer> for known ID; fields as listed; onlyData=true; limit=500; offset=0; orderBy=SiteUseId:asc | CustomerAccountId,AccountNumber,AccountDescription,CustomerName,PartyNumber,SiteUseId; items,count,offset,hasMore | Apply Party Identity REST Contract below; retrieve all pages, exact-match number/ID and deduplicate account identity by CustomerAccountId across site rows. Require one distinct account with consistent number/description/customer name and agreement with supplied values; blank description is valid. Retrieve all site rows before identity cardinality | CustomerAccountId -> CustAccountId evidence; AccountNumber -> CSV AccountNumber; AccountDescription -> CSV AccountName; CustomerName -> CSV PartyName. SiteUseId and PartyNumber remain evidence only | No visible matching site rows means identity is unresolved by this resource, not that account is nonexistent. Many distinct accounts or conflicting account attributes block; resolve through supported customer-owner evidence, never another guessed endpoint |
| resolve_iccs_supplier | Supplier assigned or retained | Exact SupplierNumber and any supplied SupplierName or existing VendorId | GET /fscmRestApi/resources/11.13.18.05/suppliersLOV through the same governed REST client; q=SupplierNumber='<exact text>' for safe literals or q=SupplierId=<verified integer> for known ID; fields as listed; onlyData=true; limit=500; offset=0; orderBy=SupplierId:asc | SupplierId,SupplierNumber,SupplierName,SupplierPartyId,Status; items,count,offset,hasMore | Complete exact-number/ID matching and reconcile supplied name; deduplicate by SupplierId and require one distinct identity. Retain Status as an observation without filtering identities or requiring ACTIVE for identity matching. No alternate-name or native first-row fallback | SupplierId -> VendorId evidence; SupplierNumber -> CSV SupplierNumber; SupplierName -> CSV SupplierName; SupplierPartyId and observed Status remain evidence | Zero, many or mismatching identities and incomplete/failed retrieval block; an absent status is not an invented ACTIVE value or proof of nonexistence. Do not create suppliers |
| resolve_iccs_legal_entity | Association scope requires target LE identity | Exact LE name, LegalEntityIdentifier or existing LegalEntityId; task effective date or selected environment business date | GET /fscmRestApi/resources/11.13.18.05/legalEntitiesLOV through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py; q=Name='<exact name>' for safe name literals, q=LegalEntityIdentifier='<exact identifier>' for identifier-only input, or q=LegalEntityId=<verified integer> for supplied ID; fields as listed; onlyData=true; limit=500; offset=0; orderBy=LegalEntityId:asc | LegalEntityId,Name,LegalEntityIdentifier,EffectiveFrom,EffectiveTo; items,count,offset,hasMore | Apply Scope LOV Contract below. Match exact supplied values across complete results; unique name resolves automatically. Ask for identifier only when name matches multiple distinct IDs and no supplied identifier resolves them. Check effective dates after cardinality | LegalEntityId for native scope comparison; LegalEntityIdentifier -> existing CSV LegalEntityIdentifier; retain Name and dates as evidence only | Zero exact matches: corrected identity; multiple unresolved matches: precise identifier or existing ID. Failed/incomplete read blocks rather than implying absence |
| resolve_iccs_organization | Explicit one-organization scope after legal entity resolves | Exact IntercoOrgName or existing IntercoOrgId and verified LE identity receipt | GET /fscmRestApi/resources/11.13.18.05/intercompanyOrganizationsLOV through the same governed REST client; q=IntercoOrgName='<exact name>' for safe literals or q=IntercoOrgId=<verified integer> for supplied ID; fields as listed; onlyData=true; limit=500; offset=0; orderBy=IntercoOrgId:asc | IntercoOrgId,IntercoOrgName,EnabledFlag,LegalEntityIdentifier,Name; items,count,offset,hasMore | Complete exact-name/ID cardinality first; reconcile both when supplied. Require one identity, EnabledFlag=true, LegalEntityIdentifier equal to verified LE identifier and Name equal to verified LE name. Name is LE name, not organization name; no LegalEntityId field/filter is assumed on this resource | IntercoOrgId for native scope comparison; IntercoOrgName -> existing CSV IntercoOrgName; retain LE linkage and enabled status as evidence | Zero matches, unresolved duplicates, disabled identity, absent/conflicting LE linkage or incomplete read blocks. Ask for precise existing ID for ambiguity; never choose first or create organization |
| read_iccs_assignments | Explicit task read or selected reference check after supported target contract is confirmed | Verified target LE ID; optional existing organization or map ID | GET /fscmRestApi/resources/11.13.18.05/intercompanyCustomerSuppliersLOV through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py; q=LegalEntityId=<verified integer>; fields as listed; onlyData=true; limit=100; offset=0 then advance using returned offset plus count | CustomerSupplierMapId, LegalEntityId, LegalEntityName, IntercompanyOrgId, IntercompanyOrgName, CustomerAccountId, CustomerAccountNumber, CustomerName, CustomerPartyName, SupplierId, SupplierNumber, SupplierName; items,count,offset,hasMore | Apply REST Contract below; paginate fully, exact-match returned IDs and explicit null organization locally. Do not infer association absence from access-filtered or incomplete results | Read-only map/party/scope identity; CustomerName maps to account description, CustomerPartyName to party name; no DFF/audit completeness claim | Stop on failure, unverified target schema, incomplete pages or ambiguous scoped match; use authorized export workflow for baseline, never another API as a shortcut |

## Party Identity REST Contract

### Assignment-resource validation during import

For the user's selected unchanged native roundtrip, read_iccs_assignments may
provide customer/supplier **assignment-reference identity** for already existing
exact LE/organization keys. Confirm target metadata, resolve source scope,
capture all assignment pages in the same validation workflow, and compare the
CSV inspected from the immutable artifact with `scripts/assignment_lov_validation.py` through its pure
`validate_assignments` function or stdin-only CLI. Its inputs are captured CSV
text, Describe metadata, complete assignment pages, and resolved legal-entity
and organization receipts; no source ZIP or captured file is reopened.

Require one scoped map and exact customer number/description/party name,
supplier number/name, and consistent party-ID presence. A changed or new party
that is not corroborated by that existing map still requires the original
customer/supplier owner lookup. The comparison result is identity-only; it does
not satisfy a complete native baseline comparison. A real identity, package,
scope, DFF or known native failure remains blocking. Do not use a whole-resource
not-applicable or overridden result to bypass these checks.

### Identity Lookup Handling

Both declared identity resources are verified against Oracle **26D** REST
documentation linked in ../references/association-source-evidence.md. They
are selected read-only Core-client operations, not master-maintenance routes.
Use the same selected environment, trust, authentication and complete-pagination
rules as Scope LOV Contract. Numbers remain text, including leading zeros;
IDs are exact integers. If safe query-literal encoding is unavailable, omit q
and exact-match locally across the complete paginated collection. URL encoding
alone does not escape query operators. Never interpolate unsafe values.

| Concern | Required handling |
|---|---|
| Customer granularity | One account may return multiple site rows. Count distinct CustomerAccountId values after exact account matching, not rows or SiteUseId values. Repeated account attributes must agree; site-specific differences are valid |
| Customer field names | CustomerName is the customer party name and maps to native PartyName. AccountDescription maps to native AccountName. These differ from assignment-LOV CustomerName, which denotes account description; do not share that mapping across resources |
| Blank account description | Preserve verified null/blank as the native blank representation. Do not substitute the party name. A supplied nonblank description conflicting with returned blank blocks consistency |
| Supplier field names | suppliersLOV exposes SupplierName; the separate suppliers master resource uses Supplier for its display name. This task selects suppliersLOV only; do not mix fields between contracts or map SupplierPartyId to VendorId |
| Identity cardinality | Establish exact identity across complete, unfiltered results so filtering cannot hide ambiguity. Retain supplier Status as an observation without an ACTIVE gate |
| Existing evidence and serialization | Reconcile captured input with verified business values. Only existing native CSV fields are populated; internal IDs/status/site fields stay evidence. A changed captured source requires new preparation and a fresh Core preflight and Task Hook validation before approval |
| Lookup result limits | An access-filtered LOV is not a complete master export. No visible customer site rows do not establish account nonexistence; failed/partial lookup never means zero. Stop unresolved identity rather than inventing a fallback API |

## Scope LOV Contract

| Request or Check | Contract |
|---|---|
| Name-only legal entity input | Accept it without demanding an identifier. Retrieve all exact name matches and deduplicate by LegalEntityId. One match supplies ID and identifier automatically; more than one requires the identifier only if absent; zero means correct the name. Verify any already supplied identifier/ID against the same record |
| Identifier-only native CSV input | Resolve exact LegalEntityIdentifier and require one LegalEntityId; do not require an otherwise unnecessary LE name. Treat identifiers as text, preserving leading zeros |
| Safe query literals | Pass parameters separately through Core --query handling. URL encoding is not query-literal escaping. If safe literal encoding is not established, retrieve the same paginated collection without q and exact-match locally; never interpolate quotes/operators or use wildcard/fuzzy matching |
| Complete collections | Require items plus valid count, offset and hasMore; advance by response.offset + response.count with unchanged query/fields until hasMore=false. Reject nonadvancing/repeated pages, inconsistent IDs, unknown completeness and conflicting duplicate-ID records. Estimated totalResults does not prove uniqueness |
| Legal-entity activity | Resolve name cardinality before checking EffectiveFrom/EffectiveTo against task effective date or selected target business date. Null date bounds are open; unavailable evaluation date or inactive selected entity blocks affected preparation |
| Organization linkage | Compare the organization response LegalEntityIdentifier and Name to the uniquely verified legal entity. Do not query nonexistent LegalEntityId on this LOV or compare its Name to IntercoOrgName. Missing linkage blocks; no inferred association from an unrelated BU |
| Organization cardinality and status | Count exact-name matches before EnabledFlag checking so filtering cannot hide ambiguity. Supplied existing ID may disambiguate, but must agree with any name and verified LE. Require boolean true for assignment eligibility; do not serialize this flag into the association CSV |
| Explicit all-organizations scope | Skip organization GET and retain null scope; do not lookup or serialize the literal All. Legal-entity lookup still runs |
| Serialization | Populate only the verified native CSV business-key fields LegalEntityIdentifier and IntercoOrgName; IDs, names and status are evidence and do not become new columns. Changes to captured input require a separately prepared source and fresh Core preflight and Task Hook validation |
| Failure and scope | Use the existing auth, response-shape, transport and diagnostic policies. No failed read becomes zero matches. These identity reads do not establish full existing-definition equality or import success |

## REST Contract

For an explicitly requested whole-task assignment read/comparison, after the
source legal entities have resolved and target metadata has passed, the selected
assignment collection GET may omit q and retrieve the complete visible task
collection. After metadata confirms CustomerSupplierMapId, use limit=25,
offset=0 and orderBy=CustomerSupplierMapId:asc, keeping that ordering unchanged
on every page. Read pages sequentially, advancing by returned offset+count;
do not dispatch independent offset pages in parallel or rely on default order.
Stop only at hasMore=false. Require unique map IDs and unambiguous scoped keys
across all pages, then complete coverage of the requested exact LE/organization
keys. Reject overlapping pages and restart the complete ordered read; never
deduplicate partial pages into a passing result. Extra visible rows are not
additional import inputs. Partial or access-filtered coverage cannot prove
global absence; this read does not prove import success.

For the explicitly selected assignment-resource validation, confirm the target
contract first with GET
`/fscmRestApi/resources/11.13.18.05/intercompanyCustomerSuppliersLOV/describe`
through the declared Core REST client, using REST-Framework-Version=9 and
Accept-Language=en. Do not pass metadataMode for a specific resource. Check
the returned exact attribute names/types and queryability before using fields,
filters or ordering; retain only a sanitized metadata receipt. Stop on mismatch
or unavailable metadata. Oracle's 26D
[Access Metadata guide](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Use_Metadata_Catalog.html)
documents this read. This target check closes compatibility for the observed
environment only; it does not establish public 26D field parity or import success.

Oracle 26D endpoint index confirms the collection and item GET and composite
scope. Its detailed endpoint pages were inaccessible during review; the
read_iccs_assignments field/query details are a documented **25D fallback**,
not verified 26D field parity. This limitation does not apply to the two scope
LOVs, whose 26D detailed contracts were verified.
Require supported target contract evidence before using the detailed query.
See ../references/association-source-evidence.md for exact documentation links.

Build queries with the Core client's parameter handling, not shell or SQL
interpolation. The assignment-read q uses an already validated integer; do not add
undocumented filters. Preserve exact IDs and nulls. CustomerName is account
description, not CustomerPartyName. Never treat LOV maximum lengths as native
CSV storage bounds. hasMore=true with zero count, absent paging metadata,
repeated pages, inconsistent IDs or access failure blocks completeness.
Estimated totalResults is not proof of complete retrieval.

Only selected-environment HTTPS destinations approved by Core are permitted.
Retain profile, audience and trust policy on every page. Do not pass credentials
to returned foreign links, follow cross-host redirects, disable TLS checks or
read a token cache directly. Evidence receipts retain coverage and sanitized
results; full sensitive rows are not reusable skill/audit content.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICCS_REFERENCES | step | 20 | reference_lookup | success->ICCS_DEPENDENCIES;failure->ICCS_ISSUES | ICCS_INPUT | stop | Resolve scope and exact assigned-party identities, the current baseline and applicable native compatibility/DFF evidence |

## Verified Package Contract

Developer-supplied package inspected on 2026-11-18 without extraction or
execution. Metadata identifies this exact task, ObjectType TASK, CreatedByFlow
TASK_CSV, ProcessType EXPORT, ProcessStatus COMPLETED and source release
11.13.26.10.0. These describe the source export, not a successful import or the
selected target. No customer rows, environment value or submitting identity is
retained in reusable guidance.

| Component | Exact Contract | Handling |
|---|---|---|
| Members | FUN_IC_CUST_SUPP_MAP.csv; ASM_SETUP_CSV_METADATA.xml | Exactly these two files; reject duplicates, unsafe paths, symlinks, corrupt or incompatible archives |
| Object and batch | FUN_IC_CUST_SUPP_MAP; IntercompanyCustomerSupplier | Match metadata to this task, not a sibling object |
| XML row path | /IntercompanyCustomerSupplierVO/IntercompanyCustomerSupplierVORow | Retain metadata; native XML evidence is not a standalone execution route |
| CSV shape | 33 ordered unique headers below; each data row has 33 cells | UTF-8 text, CSV quoting preserved; observed file has no UTF-8 BOM |
| XML types | CreationDate and LastUpdateDate are dateTime; all other listed attributes are string | Match by exact attribute name; do not use CSV position as XML position or invent numeric types for business identifiers |
| Native process metadata | NodeSequence 1; ImportSequence 0; BatchSize 500; MigrateFlag Y; IncludeExternalDataFlag Y | Preserve metadata under Core handling; not project task sequence, CSV fields or authorization to change process flags |

Exact ordered CSV headers:

```text
SupplierNumber,LegalEntityIdentifier,AccountNumber,AccountName,AttributeCategory,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute16,Attribute17,Attribute18,Attribute19,Attribute20,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,PartyName,SupplierName,IntercoOrgName
```

Exact ordered XmlAttributeList:

```text
AttributeCategory,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute16,Attribute17,Attribute18,Attribute19,Attribute20,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,SupplierNumber,LegalEntityIdentifier,AccountNumber,AccountName,PartyName,SupplierName,IntercoOrgName
```

All 33 XML attribute names occur exactly once in the CSV. The first CSV field
SupplierNumber is XML position 27; LegalEntityIdentifier is XML position 28.
CreationDate is CSV position 27 but XML position 23. Positional mapping would
therefore corrupt values. No ID, version, action, delete or Enabled column is
present. Audit fields remain system managed; preserve supported native handling
and do not ask users to fabricate values.

Aggregate observations: 79 rows, all width 33, no duplicate exported
LegalEntityIdentifier/IntercoOrgName keys and no row lacking both party numbers.
There are 14 organization-scoped rows, including 13 with supplier numbers.
Of 73 customer-number rows, 26 have blank AccountName but populated PartyName.
All DFF cells are blank. These observations establish valid exported shapes,
not DFF configuration, new-value bounds, target create/update eligibility or
explicit clearing behavior. A blank organization represents exported null
scope only when the business scope is explicitly all organizations.

Preserve absent versus explicit input decisions. For updates, retain omitted
business values from the matched complete baseline and emit full 33-column
rows. A blank in an existing row may be retained as observed; it is not a
request to clear a previously populated value. Reject sparse rows and explicit
clears rather than interpreting an undocumented adapter sentinel. Preserve
the metadata and original source ZIP; only prepare separately scoped copies.
