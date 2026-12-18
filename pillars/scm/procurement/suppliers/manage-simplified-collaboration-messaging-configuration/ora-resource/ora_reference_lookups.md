# Reference Lookups

## Source

- Oracle readiness: Redwood: Configure Collaboration Messaging, 26B, https://docs.oracle.com/en/cloud/saas/readiness/erp/26b/fins26b/26B-fin-wn-f43222.htm
- Oracle readiness: Streamline the Import and Export of Messaging Setup Data, 26C, https://docs.oracle.com/en/cloud/saas/readiness/scm/26c/sccv26c/26C-sccv-wn-f46531.htm
- Oracle FSM 26C: migration preparation and setup security, printed pages 41 and 75–79, https://docs.oracle.com/en/cloud/saas/applications-common/26c/oafsm/using-functional-setup-manager.pdf
- Oracle readiness: Redwood with classic flows, 26D, https://docs.oracle.com/en/cloud/saas/readiness/scm/26d/proc26d/26D-procurement-wn-f50500.htm

## Shared Lookup Execution Contract

These resolver definitions are read-only contracts selected by the invoking
task workflow. They do not independently authorize a Fusion request. Before
any GET, complete that workflow's input, environment identity, privilege,
source-route and diagnostic checks. Missing or stale route evidence blocks
execution; do not use browser navigation, captured authentication, guessed
endpoints or another integration as a fallback.

| Lookup Family | Common Skill | Execution Contract |
|---|---|---|
| CMK partner identifier standard lookup | core.fusion-api.apps-common.lookups, references/standard-lookups.md | the qualified field contract and the qualified field contract identify LookupPVO/FND_LOOKUPS. Read the exact ORA_CMK_EXT_PTNR_ID_TYPE standard lookup and its returned lookupCodes child through the shared client. Do not require generic ApplicationCode or switch views after an authorization failure |
| CMK and partner UI LOV collections | core.fusion-api.rest-api-client, references/fusion-rest-api.md | Bind each collection below to its source-confirmed runtime path in the selected environment. Retain the supplied finder, parent scope and projection. These business-object LOVs are not Application Common lookup types |
| Feature state | core.fusion-api.rest-api-client, references/fusion-rest-api.md | Use the explicit Features collection path and filter in the owning resolver; this is not an Application Common lookup-code request |

Read the selected common skill and its routed reference before execution. All
requests use core/fusion-api/rest-api-client/scripts/fusion_rest_client.py
with the selected environment properties, method GET, no body, and
REST-Framework-Version: 9. Pass each parameter as a separate --query key=value
argument; let the client encode it once. Use structured argument values rather
than interpolating selections or search text into shell commands. Shared Core
owns OAuth, token caching, configured HTTPS host validation, redirect rejection
and its single 401/403 refresh retry; do not implement these in a pillar adapter
or add another authentication retry loop. Keep the selected environment, service,
client/scope and current authenticated principal bound through every read and
retry. An environment label is not proof of a named Fusion user. A request to
use another principal must return an authentication prerequisite to the owning
Core login workflow; never silently reuse the previous principal or inspect,
decode, copy or persist a cached token in task evidence. Resume only with the
selected identity/context established by that workflow. Task validation does
not log in, refresh tokens or change shared authentication configuration.

Follow only validated same-target resource links. Preserve query and parent
scope across REST pages and require a complete, well-formed response before
claiming uniqueness or absence. A runtime route is required input, not a
permanent captured URL. Record sanitized status, stage, failure class, message,
recommended action, environment and evidence references in the invoking
project run; keep tokens, headers and raw protected responses out of durable
artifacts. Classify lookup failures as input validation, catalog mismatch,
auth/authz, transport/environment, Fusion API, process timeout or artifact
persistence as applicable. No lookup performs a write or bypasses the invoking
workflow's approval and immutable-artifact gates.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_simplified_feature_state | Automatically before simplified configuration export/import or bounded supplier qualification; do not ask the user to check the feature | Configured source or destination host and ORA_CMK_B2B_DOCUMENT_SETUP | Route through core.fusion-api.rest-api-client using its references/fusion-rest-api.md and scripts/fusion_rest_client.py; GET /fscmRestApi/resources/11.13.18.05/features with q=FeatureCode='ORA_CMK_B2B_DOCUMENT_SETUP', fields=FeatureCode,FeatureType,EnabledFlag, and onlyData=true | FeatureCode,FeatureType,EnabledFlag | Exactly one same-host item with the exact feature code, FeatureType: FEATURE, and EnabledFlag: Y; a Redwood page profile is not evidence | Feature code, enabled flag, source or destination host, environment, UTC read time | Stop before export or import if disabled, absent, ambiguous, unreadable, or cross-environment |
| resolve_cmksc_customer | Customer partner-property create intake or final reference validation; supplier and unchanged-package operations skip; applies to ensure_partner_setup selections as well | Selected target, source-confirmed runtime route, partner kind and optional customer selection | For reference_profile native_customer_account_fsm selected before intake, apply the Public Existing-Customer Account FSM Profile below: qualify a represented native CustomerNumber/PartnerKey1 through the current public organization read. All other profiles retain the following contract. Through core.fusion-api.rest-api-client, GET b2bCustomersLOV with onlyData=true; fields=CustomerId,CustomerName,CustomerNumber; limit=25; offset=0. When an exact CustomerNumber is already selected, require its current describe attribute queryable=true and use q=CustomerNumber='<escaped exact business number>'; escape embedded single quotes by doubling them and pass the whole q through Core query encoding. Complete every filtered page and require one exact selected number; never stop at a first hit or fall back to an unfiltered scan after failure. Without an exact selected number retain the existing browsing scope. This current describe-qualified string equality narrows only the selected customer read and does not establish provider/account eligibility | CustomerId, CustomerName, CustomerNumber and pagination | Require explicit customer/supplier choice before GET; exact returned identity or one exact number or case-insensitive exact name within the complete response. Partial text narrows displayed choices only | Selected CustomerId, exact CustomerName and CustomerNumber; derive customer number without another question | selection_required for missing partner kind or customer choice, with no GET until kind is known; not_applicable for supplier/unchanged import; blocked on invalid response or route |
| resolve_cmksc_customer_account | Customer partner-property intake after selected customer; specific-account scope only; applies to ensure_partner_setup selections as well | Verified CustomerId, customer-wide or specific-account scope, optional account selection and source-confirmed runtime route | For reference_profile native_customer_account_fsm, apply the declared current customerAccountSitesLOV read and exact party/account join below; coalesce repeated site projections of the same account. All other profiles retain the following contract. Through core.fusion-api.rest-api-client, GET b2bCustomerAccountsLOV with finder=customerAccountFinder;bindCustomerID=<selected CustomerId>; onlyData=true; fields=CustomerAccount,CustomerAccountDescription,CustomerAccountId; limit=25; offset=0 | CustomerAccount, CustomerAccountDescription, CustomerAccountId and pagination | Require selected customer before GET; exact CustomerAccountId or one exact CustomerAccount in the complete customer-scoped response. Reject an account from another customer; do not use account description as an identity | Retain CustomerAccountId, exact CustomerAccount and CustomerAccountDescription with parent CustomerId; display account number plus description | selection_required without GET if account scope is missing; not_applicable without GET for explicit customer-wide scope, supplier or unchanged import; selection_required for an unresolved account; blocked on malformed or incomplete scoped read |
| resolve_cmksc_supplier | Supplier partner-property intake or final reference validation; customer and unchanged-package operations skip; applies to ensure_partner_setup selections as well; also when explicitly invoked by create_account_number_fsm, create_ship_to_assignment_fsm or the account/ship-to REST preflight | Selected target, supplied supplier number or name, optional previously resolved identity and source-confirmed runtime route; Partner Properties Public Sources | Through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/suppliersLOV with onlyData=true; fields=SupplierId,SupplierName,SupplierNumber; limit=25; offset=0. When SupplierNumber is supplied, add q=SupplierNumber='<escaped exact number>'. Otherwise use q=SupplierName='<escaped exact name>' for an explicitly exact name, or the unfiltered request only for Browse. Apply Supplier Exact Selection and Resume below | SupplierId,SupplierName,SupplierNumber and pagination | Complete the current filtered scope to hasMore=false; coalesce identical repeated SupplierId projections using Partner Lookup Execution. Require exactly one distinct identity and agreement with every supplied number, name and retained ID. A filtered result need not complete the unfiltered supplier universe; it establishes only the selected supplier. No substring, first-row or number-to-ID inference | Retain SupplierId, exact SupplierName and SupplierNumber with target, query fingerprint, read time and scoped completeness; derive internal identity without asking for it | selection_required for absent input, complete zero-match or multiple distinct candidates; blocked for conflicting supplied references, unexpected filter results, incomplete or malformed response, or failed request; no automatic unfiltered fallback |
| resolve_cmksc_supplier_site | Supplier intake after supplier selection; applies to ensure_partner_setup selections as well; also create_account_number_fsm, create_ship_to_assignment_fsm and the selected account/ship-to REST preflight after supplier resolution; explicit supplier-level create_supplier_property with no requested site/BU returns not_applicable without GET. Never infer this scope from a no-match or failed site read | Verified SupplierId, optional site selection and source-confirmed runtime route | Through core.fusion-api.rest-api-client, GET suppliersLOV/<selected SupplierId>/child/sitesLOV with fields=ProcurementBU,ProcurementBUId,SupplierSite,SupplierSiteId; limit=25; offset=0 | ProcurementBU, ProcurementBUId, SupplierSite, SupplierSiteId and pagination | Exact SupplierSiteId or one case-insensitive exact SupplierSite within the complete selected-supplier scope; use ProcurementBU as disambiguating context. Require nonempty returned ProcurementBU and ProcurementBUId for the selected site | Retain SupplierSiteId, exact SupplierSite, ProcurementBU and ProcurementBUId with parent SupplierId; derive Business Unit rather than asking again | selection_required for missing or ambiguous site; not_applicable for customer/unchanged import; blocked for mismatched parent, missing BU or incomplete read |
| resolve_cmksc_provider | Partner-property create intake after partner resolution; revalidate provider passed by Run Book; applies to ensure_partner_setup selections as well | Selected target, source-confirmed b2bProviders runtime route and optional retained Provider selection | For reference_profile native_customer_account_fsm, qualify the existing Service Provider through the public exact-name tuple and matching complete native provider-task export specified below. No attachment/category setting is inferred; requests needing those extra settings do not qualify for this limited profile. All other profiles retain the following contract. Through core.fusion-api.rest-api-client, GET b2bProviders with finder=hcmSearch;bindUserDefined=true,bindInput=; onlyData=true; totalResults=true; fields=AttchProcessMthd,ProviderId,ProviderName,ProviderType,ProviderTypeMeaning,SpCategory,UserDefinedFlag; limit=25; offset=0 After selection, GET the published /fscmRestApi/resources/11.13.18.05/b2bServiceProviders after describe confirms ServiceProviderId,ServiceProviderName,UserDefined. Use a safely escaped exact-name q filter and complete paging; require one exact name, matching retained provider ID and stored flag Y or N. This selected read is part of the resolver; never fallback to a write or UI boolean conversion. For a declared public supplier-property operation selected at intake with an existing Service Provider business name, qualify that supported scope through the documented b2bServiceProviders read and a fresh complete no-criteria same-target provider-task export obtained by the invoking shared task-export workflow. Require one exact ProviderName/UserDefined/ProviderType export tuple with Service Provider type, then one exact public ServiceProviderName/UserDefined tuple and its current ID. The public tuple supplies only its documented identity/stored flag; the export qualifies provider type. This separately selected profile does not call an unpublished b2bProviders route, does not infer Direct-provider absence, and does not supply partner identifiers. Direct providers, unknown/multiple type tuples or missing export evidence retain their precise capability block; do not substitute this Service Provider profile after a failed write. | ProviderId, ProviderName, ProviderType, ProviderTypeMeaning, SpCategory, AttchProcessMthd, UserDefinedFlag and pagination | Exact ProviderId or one case-insensitive exact ProviderName in the complete captured user-defined scope; verify same-target retained provider without reasking. Do not silently broaden the finder or infer PartnerId from ProviderId For the explicit existing-Service-Provider public-operation profile, require exact name/stored-flag/type export evidence and current unique public identity; never equate the public UserDefined flag with ProviderType or invent category/attachment fields not requested by that operation. | Retain ProviderId, exact ProviderName, ProviderType code, ProviderTypeMeaning and UserDefinedFlag. Display Provider Type without asking for it; these projected fields do not supply Partner ID or Partner ID Type Retain the public tuple and its evidence fingerprint for SPUserDefined; a missing or conflicting tuple blocks preparation. | selection_required for missing/invalid/ambiguous provider; not_applicable for unchanged import; blocked on incomplete read or conflicting retained identity |
| resolve_cmksc_customer_business_unit | Customer properties only when Business Unit supplied or requested; supplier BU comes from its site; ensure_partner_setup resolves only a set BU | Selected target, optional Business Unit choice or explicit omission, source-confirmed runtime route | Through core.fusion-api.rest-api-client, GET finBusinessUnitsLOV with onlyData=true; totalResults=true; fields=BusinessUnitId,BusinessUnitName; limit=25; offset=0 | BusinessUnitId, BusinessUnitName and pagination | Exact BusinessUnitId or one case-insensitive exact BusinessUnitName in the complete response; no default or first-row selection | Retain selected BusinessUnitId and exact BusinessUnitName as customer business input for the captured OrderProcessingBUId field; PartnerKey3 correspondence is established by the qualified field contract; apply the qualified field contract/the qualified field contract-backed preparation contract and current target checks | not_applicable without GET for explicit omission, supplier or unchanged import; selection_required for select/skip decision or unresolved supplied choice; blocked on incomplete or malformed read For ensure_partner_setup an unspecified or clear BU skips GET and customer questions; reconciliation records its state separately. |
| qualify_cmksc_supplier_property_state | Explicit read-only supplier-property qualification after feature and identifier-type checks | Configured project host and privately retained approved expected supplier/site/provider property; approved expected values are comparison inputs, never current-state authority | Through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/b2bSupplierPartnerProperties with finder=getBySupplierIdAndSiteId;bindSupplierId=<retained SupplierId>,bindSupplierSiteId=<retained SupplierSiteId>; fields=PartnerPropertyId,SupplierId,SupplierSiteId,ProcurementBUId,ServiceProviderId,PartnerId,PartnerIdTypeCode,PartnerTypeCode,ApplicationPartnerCode,DvmGroup; onlyData=true; limit=25; offset=0. Source: Partner Properties Public Sources | Requested property fields and complete pagination | Read every page preserving supplier/site scope; require exact numeric supplier/site and provider equality and PartnerTypeCode Supplier. Compare returned key/BU and partner identifiers/type to the retained approved mapping fields; compare optional properties only when an expected value is available. Distinguish zero matches, multiple matches and field differences; never infer absence from an incomplete read | Fresh matching-property result, per-field compared/matched/different/not-compared status, target and UTC read time. This read verifies the observed supplier snapshot only; it does not prove customer mappings, create behavior or all unrelated setup unchanged | Stop with a precise no-match, ambiguous, difference, incomplete-read, schema or authorization outcome. Preserve earlier import status; do not create/update anything or substitute a browser/another endpoint |

## Lookup Operations

These read contracts use the qualified runtime routes, public field semantics
and current task-export profile below. Customer execution does not load
internal design pages or implementation archives. All selected reads remain
subject to current metadata, privileges, identity and pagination checks.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_cmksc_partner_id_type | Identifier-type qualification, or partner-property preparation when a type is supplied; skip without GET for normal operations with no type; ensure_partner_setup always reads the complete eligible-code evidence before property reconciliation, even when the input type is unspecified | Configured same-target host, ORA_CMK_EXT_PTNR_ID_TYPE, supplied code if present and operation date; the qualified field contract and Partner Properties Public Sources establish standard lookup authority | For reference_profile native_customer_account_fsm, use the public genericLookups type/child contract below for the explicitly requested identifier type; the same code/effectivity checks apply. All other profiles retain the following contract. Through core.fusion-api.rest-api-client: GET /fscmRestApi/resources/11.13.18.05/standardLookups with q=LookupType='ORA_CMK_EXT_PTNR_ID_TYPE', limit=25, offset=0. Require one exact type and follow its same-target lookupCodes child link from @context.links for Framework Version 9 or links for the documented representation; reject conflicting duplicate links; retrieve all pages with fields=LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive, onlyData=true, limit=25 and offset=0 | Parent LookupType and @context.links or links; child LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive and pagination | Exactly one parent type; no duplicate code identities or malformed dates. Membership uses exact LookupCode. A supplied readable identifier type resolves to exactly one enabled effective case-insensitive exact Meaning when it is not an exact code; preserve the label separately from the returned code. For ensure_partner_setup retain the full same-target code set for later effective-identifier design validation, even when no type is supplied; never invent a code. A supplied code must be enabled and effective on the operation date; null dates are unbounded and an end date on/before that date is inactive. Qualification without a supplied code reports choices and eligibility metadata, not a default | Qualified code when supplied, returned choices and current membership/eligibility evidence. Provider-dependent identifier requirements remain in ora_design_enforcement.md For ensure_partner_setup a complete code read with no supplied type returns verified with the full code/eligibility evidence, not a default code; later reconciliation validates any retained effective code against that evidence. | Stop on absent/ambiguous type, incomplete pages, missing child link, invalid/disabled/inactive code, auth/authz or malformed data; preserve omission without inventing a code |
| check_cmksc_partner_property_duplicate | Before preparing a new partner property and again before final import preview; skip for source export, unchanged-package import and read-only qualification; ensure_partner_setup uses this read for reconciliation before any create | Exact target, selected partner/account or supplier/site, provider, intended identifiers and source profile; known model key and importer key are distinct | For reference_profile native_customer_account_fsm explicit create, consume the invoking shared workflow fresh completed same-target full configuration-task export, validate the exact native fifteen-column schema, and perform the complete native collision rules below. This profile neither calls a private customer-property collection nor supports update/reconciliation. All other profiles retain the following contract. Supplier: through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/b2bSupplierPartnerProperties. Customer: GET the source-confirmed same-target b2bCustomerPartnerProperties collection in the supplied runtime route family; the qualified field contract identifies its resource and GET rowfinders. Read each applicable collection completely with onlyData=true, limit=25 and offset=0. Supplier reads must also pass orderBy=PartnerPropertyId:asc on every page under Supplier Property Ordered Pagination; customer scope retains its existing source-confirmed request. Do not use an account-only finder for cross-customer absence | Supplier: PartnerPropertyId,SupplierId,SupplierSiteId,ProcurementBUId,ServiceProviderId,PartnerTypeCode,PartnerId,PartnerIdTypeCode,ApplicationPartnerCode,DvmGroup. Customer: PartnerPropertyId,CustomerId,CustomerAccountId,OrderProcessingBUId,ServiceProviderId,PartnerTypeCode,PartnerId,PartnerIdTypeCode,DvmGroup. Require every requested attribute even when its value is null | Require valid pagination to hasMore=false and unique PartnerPropertyId values. Normalize IDs to exact decimal identity and null only to null; never equate null with zero. Conservatively block create for any existing same partner, nullable account/site, provider and type; separately check the qualified field contract importer alternate-key tuple PartnerId,PartnerIdTypeCode,PartnerKey1,PartnerKey2,PartnerKey3,PartnerTypeCode. Customer additionally blocks the same provider/PartnerId/PartnerIdTypeCode on a different CustomerId when the pair is present, under the declared collision policy. These checks protect create intent without claiming the older entity key equals the importer key For ensure_partner_setup apply Partner Reconciliation Comparison below to this complete snapshot instead of declaring a unique existing match a create collision. Explicit create retains the original collision rule. | No-collision or existing-match result, key profile, UTC time and a private complete before-snapshot for the applicable collection; bind evidence to exact intended row and target Reconciliation additionally retains absent/unique/conflicting-scope classification, requested-state comparisons and effective optional values, bound to the new request fingerprint. | Only complete zero-collision evidence permits create preparation. Existing or ambiguous matches block create and require an explicit update decision; absent route, missing fields, incomplete enumeration, auth/authz and schema mismatch stop without mutation For ensure_partner_setup return reconciled for complete absence or one exact-scope property with field comparisons; multiple scope matches or alternative-key conflicts block. No existing property is edited by this read. |
| verify_cmksc_partner_property_state | After a completed partner-property import, before claiming the requested property exists | Exact target and task, immutable approved package/row intent, completed Core Data Loader result, original selections and the complete before-snapshot from qualify_cmksc_first_customer_property for the first-create profile, otherwise check_cmksc_partner_property_duplicate | For reference_profile native_customer_account_first_create_fsm after its successful import, consume the supplied completed full before/after native exports and apply First Customer Account Native Collision Rules / Native readback without any property-collection call. Otherwise for reference_profile native_customer_account_fsm after its successful import, consume completed fresh full before/after exact-task exports supplied by the invoking shared workflow and apply Native Customer Account Export Verification below. It initiates no export or network call and does not use a synthesized customer-property resource. All other profiles retain the following contract. Use the same source-confirmed supplier or customer collection and complete pagination contract as check_cmksc_partner_property_duplicate through core.fusion-api.rest-api-client; use its declared requested projection. Re-read the same target collection; never generate an opaque item key | All requested identity/property fields plus complete pagination; compare the current snapshot to the private before-snapshot | Require exactly one row at intended partner, nullable account/site, provider and type. Compare all intended keys, PartnerId,PartnerIdTypeCode,DvmGroup and supplier ApplicationPartnerCode; customer BU compares to OrderProcessingBUId and supplier BU to ProcurementBUId. Explicit create omissions must remain null/empty as declared in input validation; missing attributes are not null. Compare all other partner-property rows by returned identity and projected values to the before-snapshot. For create, intended row identity must be absent before and present after. Report separate matched/different/not-compared coverage; other BOs are covered only by immutable-package delta and per-BO import results, never a claim that the entire environment is unchanged | Verified requested property, create-versus-existing outcome, compared-field coverage, unchanged-compared-property result and sanitized evidence. Retain raw rows only in private runtime storage | Missing/multiple intended rows, field differences, unexpected changes, incomplete reads, missing before/approval evidence or schema mismatch return verification blocked/failed. A successful job alone is insufficient; never retry an import automatically |

## Supplier Property Ordered Pagination

Source Partner Properties Public Sources: Oracle Get all B2B supplier partners, 26C,
https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-b2bsupplierpartnerproperties-get.html,
used as older-release field-reference evidence because the 26D page was
unavailable during qualification. The endpoint documentation supports orderBy and identifies
PartnerPropertyId as the supplier-property primary key. Installed behavior
must still be validated. The ordering and checkpoint rules below are FSCR
read-integrity policy, not permission to repair Fusion records.

| Situation | What Happens |
|---|---|
| Beginning a supplier-property collection read | check_cmksc_partner_property_duplicate requests orderBy=PartnerPropertyId:asc with its existing projection, scope and limit. Its post-import verifier uses the identical ordered contract. Do not change the endpoint, drop requested attributes or infer uniqueness from labels. |
| Validating each ordered page | Require integer-compatible nonnull PartnerPropertyId values, exact count/offset/limit and boolean hasMore. IDs must be strictly increasing within a page and greater than the previous page's last ID; compare arbitrary-precision decimal integers, not lexical strings or floating-point values. Require every projected field even when null. Advance offset by raw count; no-progress and duplicate identities remain failures. |
| An earlier unordered read repeated IDs across pages | Retain that read as incomplete integrity evidence. Begin the declared ordered read at offset 0 with a new fingerprint containing target, collection, projection, filter, orderBy and scope. Never combine unordered pages or their offsets with the ordered snapshot, and never deduplicate them to claim completeness. |
| Resuming an ordered read | Require the identical target, route, query/order, projection and request fingerprint. If snapshot continuity cannot be established or the checkpoint is stale, restart only this read at offset 0. This is not permission to resubmit an import or restart an otherwise verified connection. |
| Ordered pages still repeat IDs, go backwards or disagree on fields | Stop as a Fusion API/read-integrity failure. Preserve sanitized counts and private page evidence. Report possible collection instability or concurrent change without claiming the cause is proved. Do not coalesce duplicates, discard conflicting rows, increase the page size as a uniqueness shortcut, switch API/browser routes or delete supplier records. |
| Ordered enumeration reaches hasMore=false | Only a valid complete unique ordered snapshot may enter the existing collision/reconciliation comparisons. Ordering does not lock the collection or prove absence during concurrent writes; any detected continuity failure blocks the snapshot. Re-read freshness-sensitive evidence before final approval as already required. |

## Partner Reconciliation Comparison

| Situation | What Happens |
|---|---|
| ensure_partner_setup reads current properties | Use check_cmksc_partner_property_duplicate and its existing complete same-target collection contract. Select exact partner, nullable site/account, provider and type, retaining supplier BU or customer account scope as requested. Require zero or one exact-scope row and preserve all alternate-key and cross-customer conflict evidence. A same supplier/site/provider/type row with a different Procurement BU is an existing-scope difference, not evidence to append another row; compare that derived BU explicitly. Multiple scope rows or conflicting alternative keys block; a first page never proves absence. |
| Compare supplied properties | Compare set PartnerId, qualified PartnerIdTypeCode, DvmGroup, supplier ApplicationPartnerCode and customer BU through their declared mappings and exact resolved identities. Validate supplier BU against its selected site's derived identity. Record differences without changing intended scope or selecting another row to make it match. |
| Compare unspecified properties | For one unique row, require every projected attribute and retain its current optional value as preserved. With no row, keep the value absent for later create validation. A missing attribute is not a blank. Do not require unspecified fields to equal null and do not use values from another supplier, account, provider or target. |
| Compare clear directives | Record an explicit field-specific clear as already-empty or change-required, keeping that intent separate from absent customer input. Clear is not a route or update approval. For existing rows retain the proposed effective empty value for provider-design checks; do not mutate it. |
| Effective identifier | Pass the set resolved code, preserved current code or explicit empty effective state to CMKSC.RECONCILE_SETUP. Consume the complete same-target eligibility evidence already read by CMKSC.VERIFY_IDENTIFIER_TYPE; reject a missing, stale, disabled or inactive effective code without inventing a code or adding a hidden GET. Keep the actual and requested pair distinct. |
| Return coverage | Return per-field matched/different/preserved/already-empty/change-required coverage and absent/unique/conflict identity evidence. Bind results to target, time, source profile and new request fingerprint. Keep raw fields and IDs private; do not claim a historical import, a new insertion or whole-environment preservation from this comparison. |


## Source and Runtime Boundaries

The existing customer-resource adapter is not established as a public API by this workflow. Use the supplied
same-target runtime collection; a missing public catalog page does not make
it unsupported. The source customerProcessingFinder includes customer-wide
blank-account rows as well as account matches, so it cannot prove exact
account uniqueness. Full customer enumeration is intentional for the
cross-customer identifier check.

Entity identity and FSM matching are separate contracts. Use the qualified
alternate key and a wider database unique key. Retain their source/version
scope; neither is a universal replacement for the other. The conservative
collision check stops before an existing row can be silently overwritten.
FSM owns actual insert/update matching.

Release/model eligibility is a design gate consuming the existing live
feature/provider results and the declared source profile. There is no
separate source-backed Fusion eligibility endpoint in these materials.
Do not manufacture a lookup to answer a cross-task document-support question.
The invoking workflow owns document/connection scope and current release
applicability; this task owns partner-property validation and import gates.

## Partner Lookup Sources and Boundary

The lookup tables above are the complete FSCR read contracts. Qualify their
current response types, required projections, same-target links and complete
scope before accepting a selection. The public supplier/provider/lookup
references are listed under Partner Properties Public Sources in
ora_input_validation.md; Supplier CSV Mapping and Partner Key and Field
Contract own task-file correspondence. Customer OrderProcessingBUId is
separate from supplier ProcurementBUId. No private capture or internal
document is required from the customer to interpret these rules.

Use the supplied environment-specific /fscmRestApi/rest/rv:<opaque>/en/<version>/
route family through core.fusion-api.rest-api-client with configured OAuth and
REST-Framework-Version 9. Resolve the current route from private supplied
captures or validated same-target links; validate HTTPS host against the
selected environment and each collection against the contracts above. Never
copy captured cookies, bearer tokens, opaque route identifiers or selected
customer/supplier IDs into reusable resources. Do not invent a /resources
replacement or probe other endpoints when the route is stale. A missing route
is a lookup-input gap, not permission to bypass the workflow. Pass each finder
as a structured query value and URL-encode once. Bind parent values only from
the selected verified row, never raw customer text; validate numeric parent
identity before constructing the captured numeric finder/path shape.

## Supplier Exact Selection and Resume

| Situation | What Happens |
|---|---|
| A supplier number is supplied | Prefer the exact-number query in resolve_cmksc_supplier, even when a prior Browse checkpoint is incomplete. Keep leading zeros and case in the number string; do not coerce it to a numeric ID. If a name is also supplied, compare it case-insensitively and exactly to the returned name; disagreement is conflicting input, never permission to ignore one reference. |
| Only a complete exact supplier name is supplied | Use the exact-name query. Compare the returned name case-insensitively and exactly after response validation. A complete zero-match result asks for a supplier number or Browse; do not claim no supplier exists under every possible case variant. Several distinct matching suppliers require a choice using names and numbers. |
| A partial name or Browse is requested | Preserve existing complete-list Browse behavior. Do not invent LIKE syntax, fuzzy selection or a first-match shortcut. A complete filtered exact result does not represent all suppliers or establish absence of other partner properties. |
| Constructing an exact string query | Treat the supplied value as data. Double each apostrophe inside the single-quoted literal, reject control characters, and pass the complete q parameter as one structured Core-client argument for URL encoding once. Do not concatenate customer values into a shell command or accept customer-provided query operators as syntax. |
| A filtered response contains a different number or exact name | Return blocked for incompatible filter behavior or source/schema mismatch. Do not discard unexpected rows to make the result appear unique or silently broaden the request. |
| Switching from Browse to an exact selection | Start a new query-bound checkpoint at offset 0; preserve the old incomplete checkpoint separately. Never merge pages from different targets, query values, projections or route versions. Existing pages may inform display only; refresh the selected supplier through the exact query. |
| Resuming the same lookup | Require the same host, route/version, exact query, projection and request fingerprint. Advance offset by raw count and require hasMore=false for that scope. On timeout, preserve next offset and incomplete status; resume only that request or begin the declared exact-selection path. No supplier setup mutation or connection reimport is part of lookup recovery. |

Partner Properties Public Sources: Oracle Fusion Cloud Procurement 26D Get all suppliers,
https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-supplierslov-get.html,
explicitly lists SupplierNumber and SupplierName as
queryable attributes on suppliersLOV. Query precedence, reference agreement,
checkpoint isolation and failure behavior above are FSCR safety policy for the
declared bounded supplier resolution; documentation is not evidence
that this query has already run successfully on a selected target.

## Partner Lookup Execution

Each CMKSC.PARTNER_* node executes only its matching resolver named in its
Applies When cell. The six nodes run in order, using not_applicable for the
other partner kind. Before the first GET, ask "Who do you want to configure
messaging for: a supplier or a customer?" only if that choice is absent or
conflicting. A connection direction alone does not establish partner kind.
Unchanged ZIP export/import and other BOs skip all six without GET or questions.
No partner lookup creates a supplier, customer, account, site, BU or provider.

For each applicable lookup, preserve finder, fields and parent scope across
all pages; advance offset by returned count until hasMore=false. Validate
items, identities, labels, count/offset and pagination types. For suppliersLOV,
coalesce repeated SupplierId values only when SupplierName and SupplierNumber
are identical; retain one choice per SupplierId and validate selection against
that distinct list. Conflicting names or numbers for the same SupplierId still
block selection. Advance offset by the raw returned count, not the number of
distinct suppliers; a page containing only repeated rows is not a no-progress
failure when its raw count is positive and its offset advances. Record repeat
counts in sanitized diagnostics, without publishing duplicate choices. This
supplier-only read rule does not establish uniqueness of partner-property
records or authorize a write. Other lookup collections still reject duplicate
identities. Reject no-progress pagination, missing hasMore and malformed responses. A
limit of 25 or totalResults does not establish completeness. Do not validate
absence or unique names from the first page alone. If a bounded read cannot
finish, preserve its incomplete status and do not present a complete list.

Ask for a name/number or offer Browse choices. Use literal case-insensitive
substring filtering of display fields within the complete current response;
server-side search is permitted only by Supplier Exact Selection and Resume for suppliers; other collections retain their supplied requests. Show at most ten
choices with name/number and relevant parent context, total matches, Show more
and Refine options. Sort by display label then stable identity. A partial match
requires explicit selection even if only one candidate remains; an exact
unique supplied value may resolve without another question. Keep display
paging separate from REST paging. Never publish internal IDs as customer input
requirements or dump raw responses. Do not send invented search/finder syntax.

Retain valid user selections on resume. Changing customer invalidates account
results and option references; changing supplier invalidates site and derived
BU. Changing provider invalidates provider-derived property evidence. Changing
environment invalidates all references. Revalidate retained text within the
new scope and never silently substitute a first match. Refresh time-sensitive
evidence before final import; retain raw response data only in approved private
runtime storage and sanitize durable diagnostics.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A simplified configuration export or import is requested | Invoke resolve_simplified_feature_state automatically for the exact operation host through the central Core REST client. This read-only check needs no user confirmation. Continue only after EnabledFlag: Y; never ask the user whether the feature is enabled. |
| A documented UI procedure is available without an API contract | Preserve it as guidance; do not substitute browser automation or another endpoint |
| A Redwood configuration-page profile is enabled | Do not use it as a substitute for the Simplify opt-in; classic Redwood and simplified models are distinct |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.PARTNER_CUSTOMER | decision | 2 | reference_lookup | verified->CMKSC.PARTNER_ACCOUNT;not_applicable->CMKSC.PARTNER_ACCOUNT;selection_required->CMKSC.CUSTOMER_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.ROUTING_REFERENCE | stop | For assisted_configuration_setup and assisted_configuration_verify return not_applicable without GET or lookup questions. Otherwise: Partner-property intake: execute only resolve_cmksc_customer; missing kind asks supplier or customer before GET |
| CMKSC.PARTNER_ACCOUNT | decision | 3 | reference_lookup | verified->CMKSC.PARTNER_SUPPLIER;not_applicable->CMKSC.PARTNER_SUPPLIER;selection_required->CMKSC.ACCOUNT_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.PARTNER_CUSTOMER | stop | For assisted_configuration_setup and assisted_configuration_verify return not_applicable without GET or lookup questions. Otherwise: Execute only resolve_cmksc_customer_account; ask customer-wide or specific account when scope missing |
| CMKSC.PARTNER_SUPPLIER | decision | 4 | reference_lookup | verified->CMKSC.PARTNER_SITE;not_applicable->CMKSC.PARTNER_SITE;selection_required->CMKSC.SUPPLIER_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.PARTNER_ACCOUNT | stop | For assisted_configuration_setup and assisted_configuration_verify return not_applicable without GET or lookup questions. Otherwise: Execute only resolve_cmksc_supplier for supplier properties; prefer its exact supplied-number or exact-name scope and require completeness only in that scope |
| CMKSC.PARTNER_SITE | decision | 5 | reference_lookup | verified->CMKSC.PARTNER_PROVIDER;not_applicable->CMKSC.PARTNER_PROVIDER;selection_required->CMKSC.SITE_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.PARTNER_SUPPLIER | stop | For assisted_configuration_setup and assisted_configuration_verify return not_applicable without GET or lookup questions. Otherwise: Execute only resolve_cmksc_supplier_site after selected supplier |
| CMKSC.PARTNER_PROVIDER | decision | 6 | reference_lookup | verified->CMKSC.PARTNER_CUSTOMER_BU;not_applicable->CMKSC.PARTNER_CUSTOMER_BU;selection_required->CMKSC.PROVIDER_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.PARTNER_SITE | stop | For assisted_configuration_setup and assisted_configuration_verify return not_applicable without GET or lookup questions. Otherwise: Execute only resolve_cmksc_provider; reuse and revalidate retained provider |
| CMKSC.PARTNER_CUSTOMER_BU | decision | 7 | reference_lookup | verified->CMKSC.VALIDATE_INPUT;not_applicable->CMKSC.VALIDATE_INPUT;selection_required->CMKSC.CUSTOMER_BU_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.PARTNER_PROVIDER | stop | For assisted_configuration_setup and assisted_configuration_verify return not_applicable without GET or lookup questions. Otherwise: Execute only resolve_cmksc_customer_business_unit; supplier skips without GET |
| CMKSC.RESOLVE_FEATURE_STATE | decision | 20 | reference_lookup | enabled->CMKSC.VERIFY_IDENTIFIER_TYPE;blocked->CMKSC.RETURN_ISSUES | CMKSC.VALIDATE_INPUT | stop | Execute only resolve_simplified_feature_state to check the Simplify feature on the selected operation host |
| CMKSC.VERIFY_IDENTIFIER_TYPE | decision | 21 | reference_lookup |verified->CMKSC.CHECK_PROPERTY_COLLISION;not_applicable->CMKSC.CHECK_PROPERTY_COLLISION;qualification_verified->CMKSC.QUALIFY_SUPPLIER_STATE;verification_ready->CMKSC.VERIFY_PROPERTY_STATE;blocked->CMKSC.RETURN_ISSUES;routing_verification_ready->CMKSC.VERIFY_ROUTING_STATE | CMKSC.RESOLVE_FEATURE_STATE | stop | For qualify_existing_document_routing after its input and feature checks, return routing_verification_ready without identifier-type lookup. Otherwise Execute only verify_cmksc_partner_id_type. For operation qualify_existing_supplier_property, inspect codes and validate any retained supplied code, then use qualification_verified. For post_import_verify, return verification_ready after any applicable code check; other operations use verified or not_applicable according to applicability |
| CMKSC.QUALIFY_SUPPLIER_STATE | decision | 22 | reference_lookup | verified->CMKSC.QUALIFICATION_DONE;blocked->CMKSC.RETURN_ISSUES | CMKSC.VERIFY_IDENTIFIER_TYPE | stop | Only operation qualify_existing_supplier_property: execute qualify_cmksc_supplier_property_state after all qualification preflight checks. Differences, missing/ambiguous records and incomplete reads are blocked outcomes |
| CMKSC.VERIFY_PROPERTY_STATE | decision | 23 | reference_lookup | verified->CMKSC.VERIFICATION_DONE;blocked->CMKSC.RETURN_ISSUES | CMKSC.VERIFY_IDENTIFIER_TYPE | stop | Only post_import_verify: execute verify_cmksc_partner_property_state after completed import and approved-intent/before-snapshot checks |
| CMKSC.CHECK_PROPERTY_COLLISION | decision | 25 | reference_lookup | clear->CMKSC.VERIFY_PARTNER_DEPENDENCIES;not_applicable->CMKSC.VERIFY_PARTNER_DEPENDENCIES;blocked->CMKSC.RETURN_ISSUES;reconciled->CMKSC.RECONCILE_SETUP | CMKSC.VERIFY_IDENTIFIER_TYPE | stop | Execute check_cmksc_partner_property_duplicate for create preparation/final validation or ensure_partner_setup reconciliation. Source export and unchanged-package operations skip without GET; explicit create retains strict collision blocking |


## Public Provider Reference Source

[Oracle service-provider fields](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-b2bserviceproviders-get.html)
document the stored UserDefined Y/N value. The owning provider resolver reads
it directly and checks its identity against the selected supplier/customer
context; a customer needs no internal reference page or provider flag input.


## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_cmksc_runbook_rest_preflight | Only runbook_rest_operation before Run Book payload review and dispatch | Exact selected project/Run Book/task, environment, declared public operation ID, typed business intent and existing reference selections | Through core.fusion-api.rest-api-client first GET the selected declared resource describe. For supplier-property operations retain the owned supplier/site/BU/provider and property reads, current feature evidence and complete same-scope collision check. For create_account_with_ship_to GET /fscmRestApi/resources/11.13.18.05/b2bAccountNumbers with fields=AccountNumber,AccountNumberId,SupplierNumber,SiteName,ProcurementBU;onlyData=false;limit=25;offset=0 and every page; confirm current POST supports the requested nested shipToAssignments fields. Resolve supplier/site/BU and ship-to codes through current supported owning reference evidence before payload readiness. For create_location_code GET /fscmRestApi/resources/11.13.18.05/b2bLocationCodes with fields=B2BLocationCode,CustomerNumber,PartySiteNumber;onlyData=false;limit=25;offset=0 and every page. Resolve current customer/site parent evidence through the owned customer lookup before readiness. For location_reference_profile native_customer_party explicitly selected at intake, execute qualify_cmksc_native_customer_party_site using the separately declared Public Native-Customer Party Reference Profile below rather than requiring an opaque customer-LOV route. This profile is limited to an existing customer already represented in a fresh completed same-target full configuration-task export supplied by the invoking shared workflow; it does not resolve an unrepresented customer or change the partner-property intake route. Preserve returned same-host self/child links privately. Require exact requested identity/code absence and no case-only or duplicate ambiguity. Stop on missing schema/reference/privilege evidence; no write, finder invention or alternative route. For create_account_with_ship_to invoke the owned resolve_cmksc_supplier and resolve_cmksc_supplier_site contracts for the exact current business references, without provider selection. For CMK ship-to eligibility use the documented B2B-specific resource, not an HCM location browse: GET /fscmRestApi/resources/11.13.18.05/b2bShipToLocationsLOV/describe through the same Core client, require readable LocationId,LocationCode,LocationName,SetName and queryable LocationCode, then GET that collection with fields=LocationId,LocationCode,LocationName,SetName;onlyData=true;limit=25;offset=0 for a bounded choice page. A supplied or delegated selected business code requires q=LocationCode='<escaped exact code>' with the same projection and complete paging to establish one exact identity and set scope. Missing or duplicate code matches cannot pass. For delegated non-production tests, record the business-code selection policy and chosen existing scope privately, then run that exact validation; a choice page does not prove uniqueness or absence. Do not map SetName to the account POST Set code, allocate a location ID or create a location. Unavailable HCM records do not prove the CMK B2B location list is empty; HCM validation is separate only when explicitly requested. Missing schema, privileges or intended reference coverage blocks before payload readiness. For update_processing_parameters GET /fscmRestApi/resources/11.13.18.05/b2bMessageParameters/describe and its complete collection with onlyData=false,limit=25,offset=0 and every page; select exactly one intended current parameter identity from the complete result and validate its actual same-host self link. GET that link before readiness to establish readable before-state and PATCH metadata. Require every requested field in the published PATCH schema and current writable attributes, with field-specific meaning/unit/range evidence from the owning validation rules. For update_delivery_type_limit GET /fscmRestApi/resources/11.13.18.05/b2bDeliveryMethodTypes/describe and its complete collection with fields=DeliveryMethodTypeId,DeliveryMethodType,MaximumMessageSize;onlyData=false;limit=25;offset=0 and every page. Resolve one exact type identity, validate and GET its returned self link, retain the existing type code and qualify MaximumMessageSize independently. Neither collection is a create-type or a general parameter-data endpoint. Missing supported item read, field semantics, unit/conversion/range, identity, metadata or privileges blocks that requested setting before approval. For explicit supplier-level create_supplier_property with no site/BU requested, retain the unique supplier identity and verify current POST makes SupplierSiteId and ProcurementBUId optional; leave them omitted. Read the complete supplier-property scope with a safely typed current SupplierId filter and every page, distinguishing actual null site/BU from site-level records. Require no existing supplier-level record before strict create; do not reinterpret a site-level collision as supplier-level permission. For partner role and identifier type, use the existing Core genericLookups/describe then LookupTypeFinder with ViewApplicationId=0 for ORA_CMK_PARTNER_ROLE and ORA_CMK_EXT_PTNR_ID_TYPE; follow only same-host returned lookupCodes links and complete active/date-effective pages. Resolve the exact readable Supplier role and requested identifier type to one current code. These lookups are read-only; no new lookup value or role is created. | Exact operation-specific identities, current writable fields/types/nullability and required/default metadata, complete scoped record evidence and intended-field coverage | Require exact operation-specific scope and current writable fields/types/nullability. For account creation, validate account number, existing supplier/site/BU and every explicit ship-to code; derived IDs are not allocated. For location creation validate existing customer/site and the requested location-code identity; only qualified business-reference fields enter the payload. Current collection presence is not proof of create privilege. Other operations retain their supplier/provider design rules. Processing/size updates require exact private before-state and explicit requested fields; same-value reapply is classified separately from changed-value execution. No reference to a new provider, supplier or account is needed for an independent global-setting update. If an intended account number already resolves, compare its current SupplierNumber/SiteName/ProcurementBU and qualified parent identities with the requested scope before reuse or create. A conflicting supplier/site/BU is an explicit parent-scope conflict; never bind the account to a different site, allocate a replacement account or silently reinterpret strict create as update. | ready with immutable operation/context/preflight fingerprints and resolved nonsecret field bindings; blocked with precise failure class and evidence | Missing/ambiguous identity, unsupported operation/field, missing secure binding, incomplete pages, privilege/schema/read failure or active conflict blocks before payload approval. A public document is not proof of current privileges or deployed behavior; no alternative write route is a fallback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.REST_PREFLIGHT | decision | 11 | reference_lookup | ready->CMKSC.REST_GATE;blocked->CMKSC.RETURN_ISSUES | CMKSC.VALIDATE_INPUT | stop | Only the declared runbook_rest_operation: execute verify_cmksc_runbook_rest_preflight. This node performs reads only and cannot approve or dispatch a mutation |


## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_cmksc_runbook_rest_state | Only runbook_rest_verify after the declared dispatch or for safe uncertain-result reconciliation | Exact approved operation/target, private intent and result reference, observed self/child links and before-snapshot | Through core.fusion-api.rest-api-client GET only the validated same-target self link returned by the exact approved operation; if absent, use its qualified complete collection read and exact scope/name match. For account creation compare account/supplier/site/BU and each requested ship-to assignment from returned validated child links, including membership and count. For location creation compare B2BLocationCode,CustomerNumber,PartySiteNumber and intended scope. Supplier-property operations retain the declared current property comparison. Missing intended readable coverage blocks verification; no synthesized opaque key, retry, import or browser fallback. With REST-Framework-Version 9, read actual self/child links from @context.links as well as the supported top-level links form. Account shipToAssignments may be a paginated object containing items rather than a bare array. Read its complete items and current returned child link; never interpret the envelope as zero assignments or synthesize an opaque path from an unrelated key. Validate same HTTPS origin/port and exact account-resource family before every linked GET. For update_processing_parameters and update_delivery_type_limit, reopen only the exact qualified current self link and compare every requested set/clear with approved intent plus every unrequested readable configuration field against the before-snapshot. Exclude only server-maintained audit timestamps and links from the unchanged-field comparison. Preserve the existing parameter/type identity and full private change record; a same-value result verifies reapply only, not a changed business limit. No other field or backing parameter-data row is implicitly approved. | Every intended readable field, explicit nullable values, identity and qualified file comparison; safe result/coverage evidence | Require exactly one identity in the approved scope and compare every supplied set/clear against approved intent. Match file bytes using source-confirmed decoding; do not omit a requested comparison after read failure. Write-only credential values are never fetched or displayed: report accepted secure-binding coverage separately from connectivity. A read alone after an uncertain dispatch proves requested state only, not which write created it Require every requested ship-to code to be present exactly once under the returned AccountNumberId, with complete membership/count coverage. Where current parent and location identities were qualified before the write, confirm derived VendorId,VendorSiteId and ShipToLocationId against those private identities. Keep returned Set separate from a display SetName; do not invent a conversion. Generated int64 identities may be JSON integers in one qualified response and decimal strings in another, including POST versus GET. Validate a positive ASCII decimal identity within the current type range and compare its exact numeric identity without floating-point conversion; reject booleans, fractions, scientific notation and malformed text. This identity normalization never applies to business account/supplier numbers or location codes, whose leading zeros and text are preserved. | verified requested-state coverage, actual action result, target/time and artifact binding; no new mutation or blanket no-changes claim | Absent/ambiguous/different state, missing intended fields, incompatible links or failed/incomplete reads blocks verification without replay. Preserve accepted/partial/uncertain mutation separately; verified configuration does not prove business-document receipt |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.REST_VERIFY | decision | 13 | reference_lookup | verified->CMKSC.REST_VERIFIED;blocked->CMKSC.RETURN_ISSUES | CMKSC.VALIDATE_INPUT | stop | Only runbook_rest_verify: execute verify_cmksc_runbook_rest_state for the exact approved operation. No preparation, approval or dispatch |

## Lookup Operations

Product prerequisite: [26D messaging setup](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faclm/how-do-i-set-up-collaboration-messaging.pdf).
The reference authority is a current completed Fusion task-data export, not a
customer-authored numeric key or a stored dropdown list.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_cmksc_routing_connection_reference | configure_document_messaging with an explicit requested connection; other operations return not_applicable without GET or artifact inspection | Configured target, current routing request/name/direction, and completed private full provider-task export supplied by the invoking shared export workflow | Consume only that declared completed shared.setup-export.task-level-export result for ORA_CMK_COLLAB_MESG_SERVICE_PROVIDER; this resolver initiates no export or network request. Validate safe ZIP/unique members, metadata task/source/completion, no restrictive criteria and exact complete inbound/outbound connection headers/types before reading rows | PartnerMessageName,ServiceProviderName,SPUserDefined,MessageName,TransformMode and complete direction-specific row membership, plus export provenance/time | Match the exact requested connection name across complete applicable direction scope; zero across both full connection members establishes absence. One exact provider/name/flag/direction tuple is required when scoped. Case-only or multiple matches require selection and block preview. Do not decode or manufacture ORA_CMK_DECISION_DETAIL.Data, broaden provider scope or infer a missing connection from an API failure | verified with exact private reference tuple, missing with zero matches and precise connection prerequisite, not_applicable or blocked with provenance/schema/coverage diagnostic | Missing returns the connection-setup prerequisite before operator context or mutation. Unknown/stale/wrong-target/incomplete export blocks with the invoking workflow source-export next action; never assume absence, call an undocumented endpoint, fabricate a routing ID or mark routing saved |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.ROUTING_REFERENCE | decision | 1 | reference_lookup | staged_create->CMKSC.STAGED_INPUT;staged_verify->CMKSC.STAGED_VERIFY_INPUT;first_property_create->CMKSC.FIRST_PROPERTY_INPUT;first_property_verify->CMKSC.FIRST_PROPERTY_VERIFY;task_composition->CMKSC.COMPOSITION_INPUT;task_composition_verification->CMKSC.COMPOSITION_VERIFY;enabled_composition_verification->CMKSC.COMPOSITION_ENABLED_VERIFY_INPUT;native_combined_create->CMKSC.COMBINED_INPUT;native_combined_verify->CMKSC.COMBINED_VERIFY;verified->CMKSC.PARTNER_CUSTOMER;not_applicable->CMKSC.PARTNER_CUSTOMER;missing->CMKSC.RETURN_ISSUES;blocked->CMKSC.RETURN_ISSUES;native_account_create->CMKSC.FSM_ACCOUNT_INPUT;native_account_verify->CMKSC.FSM_ACCOUNT_VERIFY_INPUT;native_ship_to_create->CMKSC.FSM_SHIP_TO_INPUT;native_ship_to_verify->CMKSC.FSM_SHIP_TO_VERIFY_INPUT;native_location_create->CMKSC.FSM_LOCATION_INPUT;native_location_verify->CMKSC.FSM_LOCATION_VERIFY_INPUT;native_settings_configure->CMKSC.FSM_SETTINGS_INPUT;native_settings_verify->CMKSC.FSM_SETTINGS_VERIFY_INPUT;native_routing_create->CMKSC.FSM_ROUTING_INPUT;native_routing_verify->CMKSC.FSM_ROUTING_VERIFY_INPUT | none | stop | For native_supplier_po_enabled_composition_fsm or native_customer_invoice_enabled_composition_fsm allow only qualify_configuration_task_composition_fsm returning task_composition without GET or verify_configuration_task_composition_fsm returning enabled_composition_verification without GET. Block any other operation locally. Otherwise, first, when reference_profile native_supplier_po_enabled_staged_fsm is selected, accept only qualify_configuration_staged_fsm returning staged_create without GET or verify_configuration_stage_fsm returning staged_verify. Any other outer operation including create_document_routing_fsm returns blocked before its older branch. Internal component projections cannot be invoked as top-level operations or bypass STAGED_PAYMENT. A staged operation with another profile also returns blocked. These branches preserve the complete accepted task stage plan under Staged Supplier PO Inputs and never split a failed composition automatically. For qualify_first_customer_account_property_fsm with reference_profile native_customer_account_first_create_fsm return first_property_create without GET. For verify_first_customer_account_property_fsm or post_import_verify with that profile return first_property_verify without GET. Mismatched profile/operation returns blocked. Other use of this profile is permitted only as an explicitly selected customer/account create component in qualify_configuration_task_composition_fsm; otherwise block before legacy property resolvers. When no operation is explicitly selected, for a request for one same-task package containing multiple rows or BOs, retain its entire row vector and select qualify_configuration_task_composition_fsm before narrower component branches; do not auto-split. For qualify_configuration_task_composition_fsm return task_composition without GET; for verify_configuration_task_composition_fsm return task_composition_verification with original immutable intent and actual terminal job. Configuration Task Composition owns those independently bounded operations without broadening the old account/ship-to branch. After the FSM-only route check, create_account_ship_to_combined_fsm returns native_combined_create and verify_account_ship_to_combined_fsm returns native_combined_verify without GET; the bounded Combined Account and Physical Ship-To profile owns these operations. Otherwise create_account_number_fsm returns native_account_create and verify_account_number_fsm returns native_account_verify without a lookup; these operations use only their dedicated native account branch below. Likewise create_ship_to_assignment_fsm returns native_ship_to_create and verify_ship_to_assignment_fsm returns native_ship_to_verify without a lookup. create_location_code_fsm returns native_location_create and verify_location_code_fsm returns native_location_verify without a lookup. configure_initial_settings_fsm returns native_settings_configure and verify_initial_settings_fsm returns native_settings_verify without a lookup. create_document_routing_fsm returns native_routing_create and verify_document_routing_fsm returns native_routing_verify without a lookup. All other operations retain the following behavior. First apply FSM-Only Route Enforcement: runbook_rest_operation and assisted UI setup/execute return blocked locally without any external call. Otherwise only configure_document_messaging with an explicit connection invokes verify_cmksc_routing_connection_reference on the qualified current complete export supplied by its invoking workflow. Missing connection stops before operator context or routing preview. For assisted_configuration_setup outside that exact document/connection scope, assisted_configuration_verify and every other task operation return not_applicable without GET or artifact inspection. |

## Public Native-Customer Party Reference Profile

Sources: [public CMK partner-key definition, 25D](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/25d/oedsc/cmkpartnerproperties-8177.html),
[public organization GET](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-get.html),
[public ship-to party-site GET](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-shiptopartysites-get.html),
and the [published CMK location-code POST](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-b2blocationcodes-post.html).
The older dictionary explicitly identifies customer PARTNER_KEY1 as a foreign
key to HZ_PARTIES. It is relationship background, not proof of current release
compatibility. Require the current export and both current public joins below;
do not infer current IDs, customer numbers or eligibility from that source alone.

The invoking Run Book selects the existing shared populated exact-task export
step before this intake profile. This resolver consumes its private result and
does not submit another task. Verify host, exact task, completion, full scope,
safe ZIP, exact headers and types. Only rows with an explicitly represented
customer role and nonblank CustomerNumber are candidates. Coalesce identical
CustomerNumber/PartnerKey1 pairs; conflicting identities block. Resolve the
Customer role through the current public genericLookups contract: GET
/fscmRestApi/resources/11.13.18.05/genericLookups with
Finder LookupTypeFinder, LookupType=ORA_CMK_PARTNER_ROLE and
ViewApplicationId=0; follow its validated lookupCodes child link through all
pages and require one enabled/effective exact Meaning Customer. Preserve the
returned LookupCode; do not infer it from a display label or another role.
The customer supplies business identity or delegates non-production fixture
selection; the exporter supplies technical candidates, never invented keys.

The existing verify_cmksc_runbook_rest_preflight node owns these profile reads
for its operation. The native create_location_code_fsm branch selects the same
read-only parent profile through qualify_cmksc_fsm_location_create; neither
selection permits a setup REST write.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_native_customer_party_site | Only create_location_code or create_location_code_fsm with native_customer_party selected before preparation | Fresh completed full exact-task export, represented customer role/number/key, selected target and delegated or explicit customer/site choice | Through core.fusion-api.rest-api-client GET /crmRestApi/resources/11.13.18.05/hubOrganizations/describe, then that collection with q=PartyId=<typed positive PartnerKey1>;fields=PartyId,PartyNumber,Status;onlyData=false;limit=25;offset=0 and every page. After one exact current organization, GET /crmRestApi/resources/11.13.18.05/shipToPartySites/describe and that collection with q=PartyId=<verified current PartyId>;fields=PartyId,PartySiteId,PartySiteNumber,Status,StartDate,EndDate;onlyData=false;limit=25;offset=0 and every page | Current organization identity/number/status; current party-site identity/number/parent/status/effective dates; metadata and pagination | Require current compatible readable/queryable attributes, one organization with exact decimal PartyId equal to the native customer key and exact PartyNumber equal to native CustomerNumber, plus active status. Require each returned site belongs to that verified party, positive unique PartySiteId, nonblank exact PartySiteNumber and current active/effective status. Resolve an explicit requested site by exact PartySiteNumber within that complete same-party result, or retain the delegated selected business site number and require exactly one current row in that same complete parent scope. The parent-scoped collection establishes the exact local match; do not add an unnecessary combined PartyId/PartySiteNumber query or treat an extra failed filter as missing master data. Retain any failed optional request separately and re-establish the declared complete parent-scoped read before accepting its current exact match. Never equate CustomerAccountId, a planning-customer key or an address label with PartyId or PartySiteNumber. This profile establishes ship-to scope only | Exact current CustomerNumber and PartySiteNumber with separate party/site identities and private export/read fingerprints. Preserve returned names as context only. The normal location-code metadata/collision and immutable-payload checks still apply | Missing, conflicting, inactive, ambiguous, unauthorized, unsupported or incomplete joins block before payload preparation. Retain source mismatch and never reinterpret a failed join as permission to create a customer/site, use another route or fabricate a location code |

This is a current-reference qualification profile, not a new write adapter.
The legacy create_location_code operation retains its declared route boundary;
the native create_location_code_fsm branch uses the reads before FSM package
preparation and its own native-export verification. No hub organization,
address or party-site write is permitted. An existing CMK property is only
candidate relationship evidence; the current public party and site reads are
mandatory before preparation.

## Public Existing-Customer Account FSM Profile

This is an explicitly selected reference profile for the existing partner-row
FSM preparation/import route, not a replacement write adapter. Select
reference_profile native_customer_account_fsm before new customer-account
intake, with a separately completed full configuration-task export and full
provider-task export from the invoking shared export workflow. Validate each
export's exact host/task/completion/full scope, ZIP safety, headers and types.
The existing header-only configuration-task template remains the create seed.
Existing runtime profiles and unchanged-package migration remain unchanged.

Public sources: [CMK partner-key relationships, 25D dictionary](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/25d/oedsc/cmkpartnerproperties-8177.html),
[current public organization reference](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-get.html),
[26D customer account sites reference](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-customeraccountsiteslov-get.html),
[public service providers](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-b2bserviceproviders-get.html)
and [public lookup types](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-genericlookups-get.html).
The older dictionary is relationship background; fresh target joins below are
mandatory and prevent treating older reference material as release certification.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_native_customer_account | Only native_customer_account_fsm explicit create with an existing represented customer/account; no optional customer BU set | Complete current native customer-role CustomerNumber,CustomerAccountNumber,PartnerKey1,PartnerKey2 pairs, customer business selection or delegated non-production fixture selection | Through core.fusion-api.rest-api-client GET /crmRestApi/resources/11.13.18.05/hubOrganizations/describe and exact q=PartyId=<positive native PartnerKey1>;fields=PartyId,PartyNumber,Status;onlyData=false;limit=25;offset=0 and all pages. GET /fscmRestApi/resources/11.13.18.05/customerAccountSitesLOV/describe and that collection with q=PartyNumber='<escaped exact verified PartyNumber>';fields=PartyNumber,AccountNumber,CustomerAccountId;onlyData=true;limit=100;offset=0 and all pages | Current public party identity/number/status and account identity/number/party-number relationship | Require one active organization with exact native key/number equality. Every account projection must retain that exact PartyNumber. Coalesce identical PartyNumber/AccountNumber/CustomerAccountId projections from sites; conflicting number-to-ID or ID-to-number relationships block. Select one explicit or delegated account represented in the fresh native CMK export, requiring both native AccountNumber/PartnerKey2 equality and the current public relationship. Preserve business numbers as strings. This reference does not establish invoice processing, site eligibility or an optional BU | Current customer and account business numbers plus separately qualified party/account identities; CustomerId receives the verified party identity under the existing native key contract, never the account ID | Zero current joins, conflicts, inactive party, unsupported metadata, unauthorized or incomplete reads block before editing a package. No customer/account/site is created and no other namespace is substituted |
| qualify_cmksc_native_account_provider_type | Only native_customer_account_fsm or native_customer_account_first_create_fsm provider and identifier-type qualification | Existing selected provider and explicit identifier type; native provider export and operation date | Through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/b2bServiceProviders/describe and its exact-name collection with fields=ServiceProviderId,ServiceProviderName,UserDefined;onlyData=true;limit=25;offset=0 and all pages. Resolve ORA_CMK_PARTNER_ROLE and ORA_CMK_EXT_PTNR_ID_TYPE through genericLookups with finder=LookupTypeFinder;LookupType=<exact type>,ViewApplicationId=0;onlyData=false; follow the validated same-target lookupCodes child link and all pages with fields=LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive;onlyData=true;limit=100;offset=0 | Current provider name/identity/stored flag; current customer role and identifier type codes with eligibility dates | Require one exact provider and stored flag, plus exactly one native ProviderName/UserDefined/ProviderType tuple identifying an existing Service Provider. Resolve the Customer role and explicit identifier type by exact code or one exact case-insensitive meaning among enabled/effective choices. No UI boolean conversion, implicit provider creation or attachment-mode/category inference | Exact native provider name/stored flag and current eligible Customer and identifier-type codes | Missing or conflicting provider tuple, unknown role/type, disabled/inactive code, absent metadata or incomplete reads blocks this profile |

## Native Customer Account Collision and Export Verification

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Limited create scope | Require explicit customer-account create, represented customer/account with both fresh public joins, existing Service Provider, explicit eligible PartnerId/PartnerIdTypeCode, no supplied OrderProcessingBU and no supplier-only fields. Customer-wide, update, clear, supplied BU and extra provider-dependent settings retain their existing qualified profiles; never silently omit them | native_customer_account_fsm intake | |
| Complete current native collisions | Across every ORA_CMK_PARTNER_PROP row, block any same customer/account/provider/stored-flag/customer-role scope, even when its trading-partner identifier differs. Also block the exact native alternate key PartnerId,PartnerIdTypeCode,PartnerKey1,PartnerKey2,PartnerKey3,PartnerTypeCode; block the same provider/stored-flag/PartnerId/PartnerIdTypeCode on a different customer. Preserve all existing rows. Missing or partial native evidence cannot prove absence | Before preparation and final preview | check_cmksc_partner_property_duplicate |
| Existing mapping only | Use the fifteen-column Partner Key and Field Contract: verified target party/account identities in PartnerKey1/PartnerKey2, exact business numbers in CustomerNumber/CustomerAccountNumber, verified provider name/stored flag and eligible role/type codes. Keep PartnerKey3 and all supplier fields empty because this profile requires explicit BU omission and customer scope. Optional DvmGroup remains subject to its own qualified contract. No source-host ID reuse, generated property key, zero/null markup or fabricated value | One-row create preparation | |
| Native saved-state evidence | Require the immutable approved row/ZIP hash, actual successful import status and fresh completed full same-target exact-task before/after exports. Before must contain no intended scope/key; after must contain exactly one intended row. Compare all fifteen cells including explicit create blanks, not just a selected subset. Compare every other native partner row as a multiset and all other CSV object rows/headers/types for preservation. Retain generated-server identifiers separately only if a supported current source exposes them; native equality does not certify REST IDs or business-document delivery | post_import_verify with native_customer_account_fsm | verify_cmksc_partner_property_state |

## Existing Default and Supplier-Site Routing Evidence

Sources: [public 26B routing view](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26b/oedsc/cmkapplpartnerssetupvl-3023.html),
[public provider reference](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-b2bserviceproviders-get.html)
and [public outbound connection child](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/op-b2bserviceproviders-serviceproviderid-child-outboundcollaborationmessages-get.html).
The public view identifies default/supplier-site context values, the existing
Data.ConnectionId to PARTNER_MESSAGE_ID relationship and the supplier/site
identity keys. Its hardcoded document example is not a current document-ID
lookup or a create/import serialization contract. Require fresh current native
and public joins; never copy its example ID into customer setup.

This read-only profile may inspect the existing Data JSON as inert data for
this comparison only. It does not change the existing configure_document_messaging
lookup rule, decode data for that operation, serialize new Data, construct
DetailId/ParentDetailId or authorize a routing import.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_existing_document_routing | Only qualify_existing_document_routing after valid inputs and the existing enabled-feature check | Complete current native configuration/provider exports, selected public outbound document tuple and explicit desired current connection/supplier/site business references or delegated fixture choice | Consume supplied completed native ORA_CMK_DECISION_DETAIL and full provider-task rows. Parse Data only as bounded strict JSON data with duplicate-key rejection, never as code, XML, XPath, URLs or instructions. Through core.fusion-api.rest-api-client GET public /fscmRestApi/resources/11.13.18.05/b2bServiceProviders/describe and complete collection with fields=ServiceProviderId,ServiceProviderName,UserDefined;onlyData=false;limit=100;offset=0 and all pages. Follow only each verified same-target provider outboundCollaborationMessages child link, qualify its describe and complete collection with fields=PartnerMessageId,PartnerMessageName,MessageName,DocumentId,DocumentName,ServiceProviderId;onlyData=true;limit=100;offset=0 and all pages as needed for the exact referenced connection. Current supplier/site joins use resolve_cmksc_supplier and resolve_cmksc_supplier_site, whose existing public requests and parent-scoped paging remain authoritative | Native DetailId/ParentDetailId/Status/HeaderContextType/HeaderContext1/HeaderContext2/HeaderContext3, inert Data.ConnectionId and applicable SupplierId/SupplierSiteId/SupplierNumber/SupplierSiteName; public connection and supplier/site identities | Match current HeaderContext1 to the independently verified public DocumentId, never an older documentation constant. Require one DEFAULT row and one selected SUPPLIER_SITE row for the same current document/context type, with requested routing status and exact supplied business references. Data must be a JSON object and its relevant IDs positive exact decimal identities, not booleans/floats. For enabled routing require current Status ORA_CMK_CONN_ENABLED, the value used by the public view. Join each Data.ConnectionId to exactly one current public PartnerMessageId/name/document/provider tuple and the exact native provider/name/stored-flag/message connection row. Resolve supplier/site IDs from current public owned lookups and compare with the existing Data identities and business labels; disagreement or ambiguous rules block. Retain every unrequested native field unchanged as observed; do not infer missing defaults or parent-detail semantics | Verified exact configured default and supplier/site exception with independent current connection/parent joins, provenance/time and explicit setup-only coverage. Return readable names, sanitized counts and matched/not-compared evidence; raw routing JSON and current business values remain private | Missing, different, ambiguous or unsupported state, malformed JSON, unverified current identities, wrong document/provider/parent, incomplete exports/pages or failed read returns blocked. No new rule, fabricated ID, mutation, fallback UI or guessed route follows this outcome |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.VERIFY_ROUTING_STATE | decision | 24 | reference_lookup | verified->CMKSC.ROUTING_STATE_VERIFIED;blocked->CMKSC.RETURN_ISSUES | CMKSC.VERIFY_IDENTIFIER_TYPE | stop | Only qualify_existing_document_routing executes qualify_cmksc_existing_document_routing after current input and feature checks. Read-only; no preparation, approval, import or setup mutation |

## Current Public Setup Capability Assessment

For explicitly selected read-only CMK capability assessment before preparation,
reuse the unchanged core.fusion-api.rest-api-client GET transport and the
[published Oracle metadata contract](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/fasrp/Resource_Methods.html).
Bind the active project Run Book, exact configured HTTPS target, both CMK task
identities and metadata-read privileges. Through that shared client request
/fscmRestApi/resources/11.13.18.05/describe with metadataMode=minimal,
resources=b2bDocuments,b2bConnections,b2bMessageDefinitions,b2bApplicationPartners,b2bServiceProviders
and REST-Framework-Version 9, retaining the response/errors privately. An
unfiltered application-catalog request is not part of setup or verification.
Only on a 500/502/503 failure may this task select one metadataMode=list read
with the same exact resources filter and visibility. Stop after that bounded
attempt; no mutation follows.

The current task explicitly needs the existing b2bDocuments, b2bConnections,
b2bMessageDefinitions, b2bApplicationPartners and b2bServiceProviders identities.
Apply the task-owned Runtime Route Handoff and Recovery rules in the Service Providers reference guidance to exact named returned links. This reuses declarative metadata checks, not another task execution route or a Core parser. A catalog
inventory may identify a current named routing or external-format candidate as
an authoring lead, but never constructs or probes a guessed resource path.
Before any candidate's data read or write, its owning task must separately
qualify and declare its current exact resource, fields/types/finders, scope,
model compatibility, operation, validation, immutable preview/approval and
saved-state contract. Catalog presence alone is neither a working create route
nor evidence that a classic-only operation changes simplified setup. Preserve
all existing routes and failed observations; never substitute discovery for a
missing task execution step or perform UI setup as an assessment side effect.

The exact-resource assessment is the setup path for the five known names
above. The resources filter is mandatory. The documented include=all option
may be selected at intake together with that exact filter to qualify their
current bindings without first requesting the broad public catalog.
This is one bounded read, not a private-resource inventory or a write route.
Select this exact-resource assessment at intake. For the selected metadata GET,
use the existing Core `--timeout 120` option; no central-client modification or
new retry flag is required. Do not change profiles or switch to list mode
because a request timed out. Persist the selected names, deadline, outcome and
remaining qualification checks. HTTP-error fallback, job polling and import
approval retain their existing separate boundaries.
Do not conclude an endpoint is absent solely because the broad list omitted
it: retain catalog coverage separately from already successful per-resource
reads. A returned unlisted binding still needs its own public product/current
metadata business contract and all existing task preflight/approval checks;
no arbitrary returned resource or undocumented write is executed.

A separately selected authoring-only name inventory may make one documented
metadataMode=list,include=all catalog GET to identify current CMK resource
names and their returned links when the exact public business-resource name
is not known. This requires an explicit authoring request and is never a setup
prerequisite or automatic failure fallback. Retain this URLs-only inventory
privately; it reads no business
rows and does not request the full application model schema. The same task-owned
metadata checks must validate any exact selected name/link before a separate
owning-task metadata contract is declared. Unlisted visibility is retained in
the evidence, not described as a published stable business API. No returned
candidate is executed, registered in Data Loader or used as an alternative
write merely because it exists. Public product meaning and complete current
model/operation qualification remain mandatory before any new task route.

For the remaining CMK setup capability assessment, the exact named candidates
are b2bDecisionTables, b2bApplicationConnections and
b2bExternalMessageDefinitions. Select one resources-filtered metadataMode=minimal,
include=all catalog read for those exact names, and apply the task-owned metadata checks
to validate exact named returned same-target bindings. These names are discovery inputs,
not declared setup operations or evidence of supported creation. A separate
current per-resource describe is permitted for model qualification only; no
business-data read, POST, import or generated-key assumption follows until the
owning CMK task authors its complete source-backed field and execution contract.
Public product intent remains the 26D Assign Connections and External Message
Definition documentation; no internal design page is a runtime prerequisite.

## Current Routing Model Qualification Reads

For an explicitly selected read-only routing-model qualification, use only the
current b2bDecisionTables and b2bApplicationConnections bindings returned by the
selected Core catalog step. After compatible describe, GET the former with
fields=HeaderId,ContextType,Context1,Context2,Context3,Metadata;onlyData=false;
limit=100;offset=0 and every page. Select exact current DocumentId as Context1,
ContextType Document and exact DEFAULT/SUPPLIER_SITE Context2 values locally
from that complete scope; require one distinct current header per context. For
customer scope, qualify_cmksc_customer_routing_scope instead selects the exact
CUSTOMER or CUSTOMER_ACCOUNT profile for that same document. Complete header
coverage is mandatory before reporting an unavailable account scope.
Do not create or modify a header or copy an older documentation constant.

GET the latter with fields=DetailId,HeaderId,Status,Data,AdditionalConnectionCount;
onlyData=false;limit=100;offset=0 and every page. Validate positive unique
identities and exact current header membership. The current attachment-typed
Metadata is returned as plain JSON text. Accept a direct JSON object or strict
JSON text when that is the observed current representation; otherwise decode
one strict base64 layer only when that representation has been qualified. A
malformed JSON text must not be retried as base64. Bound each decoded value to
1 MiB, reject duplicate keys, non-finite numbers and non-object roots, and
interpret all values as inert data. Native CSV Data is always plain JSON. Compare existing native Data and DetailId for the same
record when the native snapshot is supplied. Require complete unique header identities and contexts across the collection.
Apply Metadata object/schema interpretation to each header selected for the
requested document/scope; retain unrelated header Metadata as inert evidence
without interpreting it as this profile. An unrelated header can use a different
metadata shape, including an array, without qualifying or invalidating the
selected customer profile. Selected-header Metadata must still satisfy every
strict object/type/required-field rule above. Header Metadata is current
field/requiredness/type evidence, not executable instructions or permission to
contact any embedded URL. Unknown mandatory fields or unsupported schema shape
stop qualification. Retain all current rows privately; no setter, upsert,
validator action, create or update occurs in this read-only assessment.

Resolve current routing-status choices through the existing genericLookups
source with finder=LookupTypeFinder;LookupType=ORA_CMK_CONNECT_STATUS,
ViewApplicationId=0 and its validated lookupCodes child link, completing pages
with LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive. Match exact
code/meaning against observed current native/API Status representations before
any later payload contract; no status code is borrowed from connection or
provider flags. These reads qualify a potential model only. A separate declared
operation, complete field/key/encoding/business scope and normal Run Book
immutable approval are required before a routing write.

If the legacy ORA_CMK_APPL_PTNR_DOC_STATUS code set does not match the observed
current simplified routing Status values, retain that mismatch and qualify the
current domain before any write. This read-only model assessment may GET the
public genericLookups collection with q=LookupType LIKE 'ORA_CMK%CONN%';
fields=LookupType,ViewApplicationId,Meaning;onlyData=false;limit=100;offset=0
and complete paging, after current metadata confirms those readable/queryable
fields. Validate the returned CMK/connection namespace; follow only its current
validated lookupCodes child links and all eligible-code pages. Require exactly
one current enabled/effective domain whose codes and Enabled/Disabled meanings
agree with the observed native/API simplified routing status values. Keep its
exact current type and code/meaning correspondence. Zero/multiple matching
domains or incomplete evidence blocks payload preparation; do not substitute
legacy label codes, connection-activation codes or infer a code by spelling.


## Current-Metadata Routing Detail Create Profile

The existing verify_cmksc_runbook_rest_preflight owns these read-only gates
when create_document_routing was selected at intake. Resolve the current exact
outbound document through the existing document lookup. Use only the current
filtered catalog bindings and compatible detailed metadata for
b2bDecisionTables, b2bApplicationConnections and b2bConnections. Read complete
header/detail collections using Current Routing Model Qualification Reads;
resolve the exact Document/DocumentId/DEFAULT or SUPPLIER_SITE seeded header.
HeaderId is an existing reference, never an allocated header or old constant.
Require current POST and server-generated DetailId metadata.

GET the current b2bConnections collection with onlyData=false, limit=100 and
every offset page. Request ConnectionId,ConnectionName,DocumentId,
ProviderId,ProviderName,Status,DirectionCode,MessageId,MessageName and
TransformMode; intersect fields with current
metadata. Match exact document identity and requested connection/provider
business names uniquely. Cross-check ConnectionId against PartnerMessageId
and the same document/provider/name in a fresh invoking-workflow provider-task
export, using the declared native connection verification. Preserve current
connection status; this operation never activates it. For a staged Disabled
rule an Inactive connection is permitted and is reported as staged only.
For an Enabled rule require the current enabled connection and current
provider-owned delivery-method qualification; never silently disable a
requested enabled rule to pass validation.

For Supplier Site, use the existing supplier/site-owned public reads:
suppliersLOV, matching exact existing SupplierId and SupplierNumber/name;
then its exact suppliersLOV/SupplierId/child/sitesLOV collection with fields
SupplierSiteId,SupplierSite,ProcurementBUId,ProcurementBU and complete pages.
Require one intended site under that supplier and its current BU ownership.
No supplier, site or BU master is created. Supplier display labels and number
are current values, not inferred from an identifier. Qualify all exact status
choices through current ORA_CMK_CONNECT_STATUS and effective lookupCodes;
legacy ORA_CMK_APPL_PTNR_DOC_STATUS labels are not writable current codes.

Decode the selected current header Metadata as bounded strict JSON, one
base64 layer as qualified from current returned attachment representation.
Require unique metadata names, understood number/varchar2 types and exact
required Y/N flags. For DEFAULT permit only ConnectionId,ConnectionName,
ServiceProviderName. For SUPPLIER_SITE permit the current header's SupplierId,
SupplierName,SupplierNumber,SupplierSiteId,SupplierSiteName plus those three
connection fields. Supply every mandatory field and the requested site pair;
reject unknown fields, missing/partial site pairs and mismatched master or
connection labels. Do not include ProcurementBU unless the current header
explicitly represents it. Business ownership is still verified separately.
Match full existing details under the exact header by default identity or
supplier/site identity before approval. Identical rows return reuse;
conflicting or duplicate scope blocks create and requires a separately
supported update, never a second POST.

The existing verify_cmksc_runbook_rest_state owns fresh exact self-link GET
and complete-detail readback after one dispatch. Compare generated positive
DetailId, exact HeaderId and Status and every intended Data field after the
same strict decoding; reject duplicate JSON keys or extra/missing fields.
Require exactly one intended scope row and all prior details unchanged,
excluding only server audit/link fields. No accepted/uncertain POST is
repeated. Preserve the real action result separately from verification.
The public routing view explains ConnectionId to PartnerMessageId and
supplier/site relationships; its example IDs are never inputs:
[CMK application partner setup view](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26b/oedsc/cmkapplpartnerssetupvl-3023.html).

## Native Supplier-Site FSM Property Profile

Select reference_profile native_supplier_site_fsm at business intake. Existing
supplier, site, provider, identifier-type, collision and property-verification
nodes own this profile; no new execution service or write endpoint is added.
Use the declared suppliersLOV and exact parent sitesLOV GETs to resolve current
SupplierId/SupplierNumber/name and SupplierSiteId/SupplierSite/derived
ProcurementBUId/name. Complete every page and require exact current parent
ownership. Use the declared public b2bServiceProviders GET for current exact
name, ServiceProviderId and stored UserDefined Y/N; match that provider against
the supplied fresh full provider-task export's ProviderName, UserDefined and
ProviderType. Keep the existing role/type/feature and eligibility rules.

For check_cmksc_partner_property_duplicate and prepared-import collision
validation, consume the invoking workflow's completed fresh full exact-task
configuration export. Validate current host/task/completion, no restrictive
criteria, safe ZIP and complete ORA_CMK_PARTNER_PROP schema and rows. Apply the
existing Supplier CSV Mapping, Partner Key and Field Contract and alternate
identifier collision rules to the complete native namespace. Require intended
supplier/site/derived BU/type/provider scope absent and the proposed partner
identifier unambiguous across all rows. A changed identifier or status does
not evade an existing scope. Never copy source-host IDs or invent master IDs.

Prepare one row from the exact current header-only template using the existing
15-column supplier mapping, all required current references and explicit
business inputs. Keep customer/account fields and unspecified optional fields
empty. The normal Core Data Loader and Task Hook own preflight/approval/import.
For verify_cmksc_partner_property_state under this profile, require actual
successful approved FSM processing and fresh completed full before/after
configuration-task exports. Compare all 15 intended cells including create
blanks and exact existing supplier/site/BU relationship. Require zero before
and one intended row after, preserve every previous partner row as a multiset
and every row/header/type in the other seven objects. Generated property REST
IDs are not exported and are not invented or claimed as verified. This is
saved messaging-property creation, not PO routing or supplier delivery proof.

## Native FSM Account Number References

The invoking Run Book supplies current completed full task data for collision
checks and a separate genuine header-only template for creation. These are
private local artifact inputs from the already selected shared export workflow;
this resolver does not initiate an export or use a populated export as the
new-row import seed. Public account business-field meanings are linked in
Native FSM Account Number Creation; all setup mutations remain FSM imports.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_fsm_account_create | Only create_account_number_fsm after valid staged inputs, and again for final prepared-import validation | Exact task/target/active Run Book, business account number, supplier/site/optional BU selection or recorded delegated fixture, current template and complete full export from invoking shared workflow when available | Execute the existing resolve_simplified_feature_state contract first on this target. Then execute only the existing resolve_cmksc_supplier and resolve_cmksc_supplier_site read contracts for this account operation, preserving their exact-number/name scope and complete selected-supplier paging. Consume the supplied full export and template only after task/host/completion/safe ZIP/schema checks. No provider lookup or account REST write | Verified supplier ID/name/number, selected child site ID/code and derived Procurement BU ID/name; complete native account four-cell rows and all template member/header/type metadata | Require enabled feature and one current supplier/site/BU relationship consistent with every supplied value. A duplicate site label in different BUs needs the retained exact BU/identity, never first-row selection. Require current four-string-column account schema. Across the complete account export, zero occurrences of the requested AccountNumber permits strict create; the same number at the intended tuple is a duplicate-create block, and another parent tuple is a parent-conflict block. Missing source artifacts return source_required rather than assuming absence. Missing reference choices return blocked with readable selections; incomplete/failed reads never prove absence | Exact AccountNumber plus current SupplierNumber, VendorSiteCode and ProcurementBU; separate private live IDs; complete before-snapshot, template/source fingerprints, requested scope and current no-collision evidence | source_required for a missing genuine template or full baseline; blocked for disabled feature, unknown/ambiguous/cross-parent references, existing account number, incompatible schema, incomplete pages, auth/authz or transport/Fusion errors. No substitute route or generated customer ID |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_cmksc_fsm_account_state | Only verify_account_number_fsm after its successful-import and immutable-intent checks | Invoking Run Book's explicitly supplied approved four-cell intent and ZIP hash, completed successful Core Data Loader result, private complete before-export and fresh complete same-target after-export from shared.setup-export.task-level-export | Validate exact task/host/completion/full scope and safe ZIP for both exports. Require matching current native account schema and exactly zero intended AccountNumber before, exactly one account row after with all four cells equal to approved intent. Match all previous account rows as a preserved multiset and every row/header/type of each unrelated CSV member unchanged. Verify exactly one added account row and no extra changes. Native export establishes the natural tuple, not an unexported generated AccountNumberId | Verified newly created account business tuple, four-field comparison, complete preserved-row/object coverage, bound result/hash/provenance/time and setup-only result | Block on missing/duplicate/different intended row, wrong target/task, changed approved bytes, incomplete or stale exports, extra rows/changes or unsuccessful/uncertain import. Preserve actual import outcome separately; do not retry or mutate |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FSM_ACCOUNT_REFERENCES | decision | 101 | reference_lookup | verified->CMKSC.FSM_ACCOUNT_PACKAGE;source_required->CMKSC.FSM_ACCOUNT_SOURCE_REQUIRED;blocked->CMKSC.FSM_ACCOUNT_ISSUES | CMKSC.FSM_ACCOUNT_INPUT | stop | Only create_account_number_fsm: execute qualify_cmksc_fsm_account_create. This is the selected read-only feature/parent/source/collision step; no provider selection, export submission or setup mutation |
| CMKSC.FSM_ACCOUNT_VERIFY_STATE | decision | 111 | reference_lookup | verified->CMKSC.FSM_ACCOUNT_VERIFIED;blocked->CMKSC.FSM_ACCOUNT_VERIFY_ISSUES | CMKSC.FSM_ACCOUNT_VERIFY_INPUT | stop | Only verify_account_number_fsm: execute verify_cmksc_fsm_account_state on the bound completed-import and supplied before/after evidence. No external call or setup mutation |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_fsm_ship_to_create | Only create_ship_to_assignment_fsm after valid staged inputs and again at final prepared-import validation | Exact target/task/active Run Book; intended existing account and supplier/site/BU; physical location code or recorded delegated fixture; supplied genuine template and completed full same-target configuration export | First execute resolve_simplified_feature_state, then the existing resolve_cmksc_supplier and resolve_cmksc_supplier_site read contracts. Consume the current full native account and assignment rows and seven-column template. Through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/b2bShipToLocationsLOV/describe and its collection with q=LocationCode='<escaped exact selected code>';fields=LocationId,LocationCode,LocationName,SetName;onlyData=true;limit=25;offset=0 and all pages. Require describe confirms readable fields and queryable LocationCode. No location master or account creation | Current feature, supplier/site/BU identities and business references; exact physical LocationId/LocationCode/LocationName/SetName; complete native account/assignment rows and template types | Require one current supplier/site/BU and exactly one saved AccountNumber row under that exact natural parent tuple; a number under another tuple conflicts. Require one exact physical code/positive identity in the complete eligible location response. Across all current assignments, block the same physical LocationId or exact code under that supplier/site/BU regardless of AccountNumber, distinguishing duplicate from an attempted reassignment; never move a location to the new account silently. Reject a populated customer-location variant. Require the current seven-field profile and no requested assignment before. Missing template/baseline returns source_required; missing parent or ambiguous references blocks before preparation | Qualified seven-cell assignment intent with ShipToCustLocationId empty, current private reference identities, parent existence and assignment-absence evidence, full before-snapshot and source/template fingerprints | source_required for absent artifacts; blocked for missing parent, existing/conflicting assignment, unknown/ambiguous code or parent, cross-BU relation, schema mismatch, disabled feature, incomplete read or auth/transport/Fusion error. No broadened lookup, invented ID or fallback route |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_cmksc_fsm_ship_to_state | Only verify_ship_to_assignment_fsm after successful-import/immutable-intent checks | Invoking Run Book's approved seven-cell intent/hash, successful completed Core Data Loader result and complete fresh same-target before/after task exports from shared workflow | Validate exact task/target/completion/full scope, safe ZIP and compatible complete schemas. Require zero matching physical assignment under the intended supplier/site/BU before and exactly one after with every cell equal to intent and exact saved AccountNumber parent. Preserve all earlier assignment rows as a multiset and every account/other-object row/header/type unchanged. Require one added assignment only | Verified new physical ship-to assignment and exact seven-field/account-parent/preservation coverage. No generated assignment-ID or PO-delivery claim | Block on missing/multiple/different assignment, moved existing assignment, missing parent, extra changes, incomplete evidence or failed/uncertain import. Preserve actual import outcome separately; no replay |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FSM_SHIP_TO_REFERENCES | decision | 121 | reference_lookup | verified->CMKSC.FSM_SHIP_TO_PACKAGE;source_required->CMKSC.FSM_SHIP_TO_SOURCE_REQUIRED;blocked->CMKSC.FSM_SHIP_TO_ISSUES | CMKSC.FSM_SHIP_TO_INPUT | stop | Only create_ship_to_assignment_fsm executes qualify_cmksc_fsm_ship_to_create. Read-only parent/source/location/collision qualification; no account or assignment mutation |
| CMKSC.FSM_SHIP_TO_VERIFY_STATE | decision | 131 | reference_lookup | verified->CMKSC.FSM_SHIP_TO_VERIFIED;blocked->CMKSC.FSM_SHIP_TO_VERIFY_ISSUES | CMKSC.FSM_SHIP_TO_VERIFY_INPUT | stop | Only verify_ship_to_assignment_fsm executes verify_cmksc_fsm_ship_to_state on supplied immutable before/after evidence. No external call |

## Native FSM Customer Location References

Sources for the read-only purpose and account-site joins are the public
[customer addresses](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-partynumber-child-address-get.html),
[address purposes](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-partynumber-child-address-addressnumber-child-addresspurpose-get.html)
and [bill-to sites](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-billtosites-get.html).
The current thirteen-column native profile owns its distinct CSV mapping.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_fsm_location_create | Only create_location_code_fsm after valid business_intake/source_export inputs and again for final prepared_import | Exact target/task/active Run Book, current request fingerprints, location_reference_profile native_customer_party or native_customer_bill_to, new business location code, represented customer/site choice, genuine current template and completed full same-target configuration export supplied by the invoking workflow | First execute resolve_simplified_feature_state. For native_customer_party execute qualify_cmksc_native_customer_party_site, including its current Customer-role and customer/site identity joins. For native_customer_bill_to execute qualify_cmksc_native_customer_bill_to_site below instead; do not require shipToPartySites for a bill-to-only site. Through core.fusion-api.rest-api-client GET /crmRestApi/resources/11.13.18.05/hubOrganizations/<URL-encoded verified PartyNumber>/child/Address/describe then the same Address collection with fields=PartyId,PartyNumber,AddressId,AddressNumber,LocationId,Status,StartDateActive,EndDateActive;onlyData=false;limit=25;offset=0 and all pages. Match the selected same-parent site in that complete scope. GET its documented Address/<URL-encoded selected AddressNumber>/child/AddressPurpose/describe then the complete collection with fields=AddressId,AddressNumber,Purpose,Status,StartDate,EndDate;onlyData=false;limit=25;offset=0 and all pages. GET /crmRestApi/resources/11.13.18.05/billToSites/describe, confirm queryable PartySiteId and required readable fields. When bill_to_reference_profile is customer_account_finder, execute Customer Account Bill-To Reference Qualification below with the same projection and complete paging, then match the exact selected site locally; otherwise GET that collection with q=PartySiteId=<verified positive site ID>;fields=CustAccountId,CustAcctSiteId,SiteUseId,PartySiteId,PartySiteNumber,LocationId,SiteUseCode,Status,Status1,StartDate,EndDate,StartDate1,EndDate1;onlyData=false;limit=25;offset=0 and every page. Never send a setup or master write | Current parent/site identities, matching current Address/Location identity and effective status, complete purpose set and complete same-site bill-to account/site-use tuples, native full location rows, thirteen-field template/types and source provenance | Require compatible metadata, one exact active/effective same-party address agreeing with selected site number/identity, and the purpose required by the selected profile: native_customer_party requires effective SHIP_TO; native_customer_bill_to requires effective BILL_TO and no effective SHIP_TO. Evaluate only effective A purposes and retain complete raw evidence. A context-dependent zero from billToSites without qualified BU context is inconclusive, including under the existing exact-site query profile; stop reference qualification and require the explicitly selected customer_account_finder profile before declaring bill-to absence. BILL_TO requires exactly one distinct active/effective same-site BILL_TO tuple with positive CustAcctSiteId/SiteUseId and matching location; these become the native account-site references. Complete absence of BILL_TO plus zero effective bill-to tuples establishes ship-only empty fields. Conflicting purposes, wrong site, incomplete read or multiple tuples block rather than picking first. Require the standard customer profile in Native FSM Customer Location Code Creation and compatible same-target native evidence. Require no exact/case-only requested LocationCode and no existing customer-number/site mapping in the complete before-export. The template may not contain surrogate identity headers excluded from the current profile | Current thirteen-cell intent with exact customer/site, source-qualified standard constants, SHIP_TO/BILL_TO flags and account-site references, current scope-absence and all-object before snapshot, bound read/source/template/request fingerprints. Preserve optional fields or return their precise profile gap | source_required for missing genuine template/full before-export; blocked for schema/profile mismatch, disabled feature, unavailable/unrepresented customer, missing/ambiguous site/purpose/account tuple, existing code/site mapping, explicit unqualified setting or any incomplete/auth/transport/Fusion read. Never silently remove a bill-to purpose, invent keys or use another create route |


## Bill-To-Only Customer Location Reference Profile

Public scope boundary: the [published Redwood location-code behavior](https://docs.oracle.com/en/cloud/saas/readiness/scm/26c/inv26c/26C-inventory-wn-f46527.htm)
limits site selection to sites without a location code and reflects the site
address purposes in the ship-to/bill-to fields. This does not establish an FSM
contract for two different codes on one site or for overriding those purposes.
Distinguish an unqualified requested mapping from an absent eligible fixture;
do not change the customer document or master data to conceal that gap.

Select location_reference_profile native_customer_bill_to and
bill_to_reference_profile customer_account_finder before the first location
qualification pass. This is an FSM-only reference profile for a represented
existing customer/account and a bill-to-only address. It does not change the
thirteen-column native standard-field contract or enable a REST write.
The [26D location-code guide](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facmm/configuring-and-managing-b2b-messaging.pdf),
printed pages 472–474, distinguishes bill-to and ship-to address use. The
public address, purpose and bill-to-site reads linked above supply independent
parent references; the current exact-task native template and deployed field
contract remain mandatory for preparing an FSM row.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_native_customer_bill_to_site | Only create_location_code_fsm with native_customer_bill_to and customer_account_finder selected at intake | Current exact-task full export, represented Customer-role party/account, current request and explicitly selected or delegated bill-to site and lookup-context BU | Execute the existing public Customer-role qualification and qualify_cmksc_native_customer_account; read complete bill-to candidates using Customer Account Bill-To Reference Qualification for that account and qualified BU, retaining them as unqualified until the address intersection below succeeds. Through core.fusion-api.rest-api-client GET /crmRestApi/resources/11.13.18.05/hubOrganizations/<URL-encoded verified PartyNumber>/child/Address/describe and the complete Address collection with fields=PartyId,PartyNumber,AddressId,AddressNumber,LocationId,Status,StartDateActive,EndDateActive;onlyData=false;limit=25;offset=0 and all pages. For the exact matched address GET Address/<URL-encoded AddressNumber>/child/AddressPurpose/describe and its complete collection with fields=AddressId,AddressNumber,Purpose,Status,StartDate,EndDate;onlyData=false;limit=25;offset=0 and all pages | Verified party/account; complete eligible bill-to tuple including PartySiteId,PartySiteNumber,LocationId,CustAcctSiteId,SiteUseId; address identity, same-party relationship, active dates and complete effective purposes | Require one active same-parent address whose AddressId equals the verified tuple PartySiteId, AddressNumber equals PartySiteNumber and LocationId equals LocationId under compatible current metadata. Keep party, account, site, location and site-use identities distinct. Require one distinct active/effective same-account BILL_TO tuple with positive CustAcctSiteId and SiteUseId, and complete effective address-purpose evidence containing BILL_TO and no SHIP_TO. Deduplicate identical projections only; conflicting IDs, dates or purposes block. Resolve any delegated selection by a recorded business policy and exact unique match, never by first conflicting row. A site with both purposes cannot satisfy a bill-to-only request by suppressing SHIP_TO. No shipToPartySites membership is required | Exact customer and account numbers, bill-to business site number and qualified same-parent address/site/location/account-site/site-use identities; Billto=Y and Shipto empty with populated CustAcctSiteId/CustAcctSiteUseId under the existing thirteen-field contract; retain complete current evidence and native source contract | Block for absent/inactive/ambiguous address or account tuple, wrong parent/BU/site/location, incomplete purpose evidence, any effective SHIP_TO, incompatible current identity join or missing native field contract. Do not create masters, guess an ID, suppress a real purpose or substitute another write route |

## Customer Account Bill-To Reference Qualification

Select `bill_to_reference_profile=customer_account_finder` at business intake
for `native_customer_party` or `native_customer_bill_to` when a represented existing customer account is
available. Preserve any earlier empty site-query result separately; selecting
this documented finder changes reference qualification only, not the native
write route or the customer's requested purposes.

First execute the current party/account join from
`qualify_cmksc_native_customer_account` for the selected represented customer
and account. Do not copy an account key from the native export without that
current public relationship check. Qualify `BillToSiteFinder` and its
`BindCurrentDate`, `BindCustAcctId`, `BindSiteUseCd`, `BindStatus`, and `bu_id`
variables in current `billToSites/describe`. Through the Core REST client GET
that collection with
`finder=BillToSiteFinder;BindCurrentDate=<current YYYY-MM-DD>,BindCustAcctId=<verified account ID>,BindSiteUseCd=BILL_TO,BindStatus=A,bu_id=<verified lookup-context BusinessUnitId>`,
the resolver's same complete field projection, `onlyData=false`, `limit=25`
and `offset=0`, retaining the exact finder across every page. The qualified
BU is a finder variable inside the same finder value, not a separate URL
query parameter; a standalone bu_id is rejected by the service. Resolve it
as described below. An
optional metadata marker alone does not establish useful unscoped behavior;
a complete zero result without qualified BU context is inconclusive for
customer account-site existence. Never invent a BU, negative sentinel or
another customer's account to obtain rows.

Resolve the explicitly selected or delegated non-production business-unit
name through the Core client: GET
`/fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV/describe`, require
readable BusinessUnitId/BusinessUnitName and queryable BusinessUnitName, then
GET that collection with `q=BusinessUnitName='<escaped exact selection>'`,
`fields=BusinessUnitId,BusinessUnitName`, `onlyData=false`, `limit=25`,
`offset=0` and all pages. Require one exact current name and positive integral
ID; retain selection provenance before dispatching the bill-to finder. The
[public Financials business-unit read](https://docs.oracle.com/en/cloud/saas/financials/26b/farfa/op-finbusinessunitslov-get.html)
qualifies identity only. The finder must independently return the selected
customer/account's eligible site tuple under that exact BU context. This is
reference-lookup context, not a requested customer OrderProcessingBU setting;
do not add PartnerKey3 or a new column to the location CSV. No arbitrary
first-unit, cross-account or label-similarity match is permitted.

Require each row's `CustAccountId` to match the verified account. Intersect
the complete results with the verified same-customer address scope by
exact site ID, business site number and location ID. For native_customer_party
retain its ship-to qualification; for native_customer_bill_to use the independent
bill-to address join below and do not require a ship-to row. Preserve all original
purpose, effective-date, uniqueness and account-site/site-use checks. A
qualified delegated site selection may be made within that intersection,
recorded before final purpose validation; never choose the first conflicting
account tuple. Zero results or a BILL_TO purpose without one qualifying
same-site account tuple remains blocked. No account/site/master is created.

Sources: the [published bill-to-site finder](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-billtosites-get.html)
and the existing public customer-account-site reference above. Availability,
matching rows and optional-variable behavior remain current-target checks;
public documentation alone does not prove them.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_cmksc_fsm_location_state | Only verify_location_code_fsm after successful completed import and current-request/immutable-intent checks | Invoking Run Book's exact approved thirteen-cell intent/ZIP hash and current request fingerprints, completed successful Core Data Loader result, complete same-target full before-export and fresh full after-export from shared.setup-export.task-level-export | Verify safe ZIP, exact target/task/completed/full-scope provenance and compatible complete native headers/types. Require zero requested code and zero selected customer/site mapping before, then exactly one added matching code/customer/site row with all thirteen cells equal to approved intent, including Y/empty Billto and Shipto, exact CustAcctSiteId/CustAcctSiteUseId and all intentional blanks. Preserve every earlier location row as a multiset and every row/header/type in all unrelated CSV objects. A current export lacking XrefLocValueId cannot prove its numeric generated value; do not require or invent an absent column | Verified new customer location code, thirteen-field purpose/account-site comparison, complete prior-row/other-object preservation and bound actual FSM/result/source/request evidence; setup-only customer result | Block on missing/multiple/different row, lost purpose flag or account reference, incomplete/current-request mismatch, extra changes or failed/uncertain import. Preserve the actual import outcome independently; do not hide failed field comparisons in a broad success count or replay the import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FSM_LOCATION_REFERENCES | decision | 141 | reference_lookup | verified->CMKSC.FSM_LOCATION_PACKAGE;source_required->CMKSC.FSM_LOCATION_SOURCE_REQUIRED;blocked->CMKSC.FSM_LOCATION_ISSUES | CMKSC.FSM_LOCATION_INPUT | stop | Only create_location_code_fsm executes qualify_cmksc_fsm_location_create. Read-only exact source/customer/site/purpose/account-site/collision qualification; no setup or master mutation |
| CMKSC.FSM_LOCATION_VERIFY_STATE | decision | 151 | reference_lookup | verified->CMKSC.FSM_LOCATION_VERIFIED;blocked->CMKSC.FSM_LOCATION_VERIFY_ISSUES | CMKSC.FSM_LOCATION_VERIFY_INPUT | stop | Only verify_location_code_fsm executes verify_cmksc_fsm_location_state on the bound actual import and complete immutable before/after evidence. No external call |

## Native FSM Initial Settings References

The invoking Run Book supplies the completed current full exact-task export
and genuine header-only template as private local evidence. Global parameter
and document-parameter rows are existing target configuration; their current
identities are preserved. This profile performs no export or setup mutation.
Public product meanings are linked in Native FSM Initial Settings Inputs.
Current metadata and the exact native/API joins below qualify the selected
deployment; an older dictionary or a matching number alone is insufficient.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_fsm_initial_settings | Only configure_initial_settings_fsm after valid business_intake/source_export inputs and again for prepared_import | Exact configured target/task/active Run Book, current source/request fingerprints, explicit initial-setting field states and units, selected existing delivery-type or document/property business labels, current full native export supplied by the invoking shared workflow; require a genuine header-only template only when the qualified changed-row set is nonempty and package preparation is needed | First execute resolve_simplified_feature_state. Validate the full baseline safe ZIP, same task/host/completed/full-scope provenance and exact native schemas before interpreting rows. Qualify identities, field meanings, units and requested-versus-current values before deciding whether a template is needed. If every selected setting already matches, return verified reference qualification with already-equal field evidence from the complete baseline and current reads without requiring a template or initiating an export; the existing design node selects the no-op terminal. For any changed setting require and validate the genuine same-task header-only template before preparation; a missing template cannot waive any baseline, identity or field check. For selected processing settings, through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/b2bMessageParameters/describe and its complete collection with onlyData=false;limit=25;offset=0 and every page; request MsgParamId plus only the current readable API fields listed by the native field mapping. For selected delivery limits, first through core.fusion-api.apps-common.lookups and the same Core client GET /fscmRestApi/resources/11.13.18.05/genericLookups/describe, then genericLookups with finder=LookupTypeFinder;LookupType=ORA_CMK_DEL_METHOD_TYPE,ViewApplicationId=0;onlyData=false; follow its validated same-target lookupCodes child link and all pages with fields=LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive;onlyData=true;limit=100;offset=0. Require one exact lookup context and valid complete code/effectivity evidence. Then GET /fscmRestApi/resources/11.13.18.05/b2bDeliveryMethodTypes/describe and its complete collection with fields=DeliveryMethodTypeId,DeliveryMethodType,MaximumMessageSize;onlyData=false;limit=25;offset=0 and all pages. For selected document properties, execute the Native Document Property Reference Qualification below through the same Core client. Do not substitute the distinct b2bDocuments documentProperties model, synthesize opaque document/item keys, request PATCH capability or dispatch a write | Current parameter identity/selected values and field metadata; current type identities/codes/limits; current document identity/direction and exact property IDs/names/meanings, typed values, read-only eligibility; complete native before rows and template metadata | Require exactly one global parameter row in native export and exactly one current public MsgParamId matching it; compare each selected native/API before-value pair by the qualified mapping. Resolve an exact eligible LookupCode or one case-insensitive exact Meaning among enabled date-effective codes on the operation date; null dates are unbounded and an end date on/before that date is inactive. Require one matching DeliveryMethodType code in the complete current public/native rows, with the same current ID. Independently qualify the exact native/public MaximumMessageSize field binding and MB unit from the 26D product guide plus current metadata or source-qualified representation evidence; equal before values only corroborate that mapping and never prove units. Missing independent field/unit binding blocks this setting. Preserve ModuleId. Resolve a property by exact ParamName or one exact case-insensitive ParamNameMeaning within the complete selected document child; require one positive unique ParamDataId, ReadOnlyFlag false and exactly one native row with that same ID. Require native DefltNumericValue equals ParamNumericValue and native DefltStringValue equals ParamStringValue using current typed/null representation, retaining MaxNumericValue as unchanged bounds metadata. Reject a document/property whose meaning, unit, enum, length or effective eligibility is unqualified. Native ID presence alone does not identify a property. No source ID is copied across environments | Existing qualified row identities, exact current full rows, selected field mappings/units/constraints and effective requested state, complete before/read fingerprints and template fingerprint only when preparation is needed and per-object comparison coverage; no new global identity | source_required for an absent genuine full export, or for an absent genuine template when a nonempty changed-row set needs preparation; blocked for disabled feature, unavailable/ambiguous parent/property, read-only property, missing metadata/link, native/API mismatch, unsupported requested field/unit, malformed/incomplete pages or auth/transport/Fusion error. No arbitrary numeric ID, new global row, guessed route or fallback |

### Native Document Property Reference Qualification

This read-only, version-qualified reference contract belongs to qualify_cmksc_fsm_initial_settings. Metadata discovery alone does not authorize a business-data read or establish a stable public API.

| Step | Request and qualification | Failure behavior |
| --- | --- | --- |
| Describe the collaboration document model | Through core.fusion-api.rest-api-client GET /fscmRestApi/resources/11.13.18.05/b2bCollaborationDocuments/describe. Require exactly Resources.b2bCollaborationDocuments, collection GET support, readable DocumentId,DocumentName,DocumentType,Direction, and a positive integer-compatible DocumentId. Qualify the embedded additionalConfigs child with collection GET support and exactly the required readable fields ParamDataId,ParamName,ParamNameMeaning,ParamNumericValue,ParamStringValue,ReadOnlyFlag. Require positive integer-compatible ParamDataId, integer-compatible nullable ParamNumericValue, nullable string ParamStringValue and boolean ReadOnlyFlag. Extra described fields do not authorize additional projections or writes | Block unavailable or incompatible models; never alias documentProperties fields or infer parameter identities |
| Resolve the existing document | Follow the described same-target HTTPS collection self link, rejecting credentials, alternate origins, query fragments or an unexpected resource path. GET fields=DocumentId,DocumentName,DocumentType,Direction;onlyData=false;limit=100;offset=0 and all pages. Require one exact selected document and direction; cross-check its typed identity/type/direction with any independently qualified document reference used in this composition | Block missing, duplicate, incomplete or inconsistent document scope |
| Read existing properties | From that selected document follow only the actually returned same-target additionalConfigs child link, in @context.links or the supported links form, after matching its described child contract. GET fields=ParamDataId,ParamName,ParamNameMeaning,ParamNumericValue,ParamStringValue,ReadOnlyFlag;onlyData=false;limit=100;offset=0 and all pages. Reject duplicate parameter IDs and incomplete pages. Resolve one exact ParamName or one case-insensitive exact ParamNameMeaning; require ReadOnlyFlag to be the boolean false | Block unavailable child links, ambiguous labels, unsupported value representations or read-only properties; no constructed child key or alternative model fallback |
| Join native before-state | Join the unique positive ParamDataId to exactly one row of the current full native ORA_CMK_COLLAB_MSG_PARAM_DATA export. Compare typed/null ParamNumericValue with DefltNumericValue and ParamStringValue with DefltStringValue. Preserve MaxNumericValue and every unselected cell. Carry the qualified document/property labels, IDs, representations and source fingerprints into the settings design result | Block mismatched values or identities; native row order, a familiar email value and ID presence alone never identify a property. This contract permits neither creation of a property nor direct setup writes |


## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_cmksc_fsm_initial_settings_state | Only verify_initial_settings_fsm after current-request/immutable-intent and actual successful-import checks | Invoking Run Book's exact approved full intended selected rows, per-field business state/unit map, immutable ZIP hash and successful completed Core Data Loader result, complete full before-export and fresh full same-target after-export from shared.setup-export.task-level-export | Validate safe ZIP, exact task/host/completed/unrestricted scope and complete compatible member/header/type sets. Match selected processing row by preserved MsgParamId, selected type rows by preserved DeliveryMethodTypeId plus DeliveryMethodType and selected property rows by preserved ParamDataId with their approved semantic parent binding. Require exactly the same identities/counts before and after: no additions, removals or duplicate identities. Compare every approved changed cell with exact intended value, every unspecified cell of each selected row with its before value, and every unselected row/object as a preserved multiset. Preserve metadata/header/type shape. Classify actually changed values separately from already matching values; same-value import is not changed-value coverage | Exact selected initial settings with per-field before/approved/observed results, unchanged identity/row counts and preserved unrelated settings/objects, actual import and source/request bindings, setup-only evidence | Block on missing/extra/different selected row or field, an unrequested delta, changed parent/key/module/bounds metadata, failed/uncertain import, incomplete/stale evidence or mismatched request/approved bytes. Preserve actual process outcome separately. No retry or scheduler/message-delivery claim |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FSM_SETTINGS_REFERENCES | decision | 161 | reference_lookup | verified->CMKSC.FSM_SETTINGS_DESIGN;source_required->CMKSC.FSM_SETTINGS_SOURCE_REQUIRED;blocked->CMKSC.FSM_SETTINGS_ISSUES | CMKSC.FSM_SETTINGS_INPUT | stop | Only configure_initial_settings_fsm executes qualify_cmksc_fsm_initial_settings. This is the declared read-only source/identity/semantic/field qualification; no provider/supplier creation, export initiation or setup mutation |
| CMKSC.FSM_SETTINGS_VERIFY_STATE | decision | 171 | reference_lookup | verified->CMKSC.FSM_SETTINGS_VERIFIED;blocked->CMKSC.FSM_SETTINGS_VERIFY_ISSUES | CMKSC.FSM_SETTINGS_VERIFY_INPUT | stop | Only verify_initial_settings_fsm executes verify_cmksc_fsm_initial_settings_state on supplied approved actual-import and full before/after evidence. No external call |


## Native FSM Document Routing References

The [public routing view](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26b/oedsc/cmkapplpartnerssetupvl-3023.html)
explains document/context and connection/supplier relationships, not target
IDs. The [26D purchasing integration guide](https://docs.oracle.com/en/cloud/saas/procurement/26d/fainp/pch-collaboration-messaging-framework-outbound.html)
explains supplier-site B2B communication. Current runtime metadata and genuine
exact-task exports qualify this native profile. No internal source-search
service or local research capture is a customer runtime prerequisite.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_fsm_routing_create | Only create_document_routing_fsm after its input gate, including prepared_import revalidation, or the exact routing component of native_customer_invoice_enabled_composition_fsm under qualify_cmksc_task_composition | Current request/target/active Run Book, exact selected document/provider/connection, DEFAULT, SUPPLIER_SITE, CUSTOMER or CUSTOMER_ACCOUNT business scope, full current provider/configuration exports and genuine header-only configuration template supplied by the invoking shared export workflow | First execute assess_cmksc_upstream_connection_handoff when the accepted request has upstream creates; if pending/reconcile, retain that dependency and skip only its unavailable saved provider/connection checks, returning blocked after independently available findings. A validated handoff resumes fresh current references; it does not supply IDs. Execute resolve_simplified_feature_state and the current public document lookup. Through core.fusion-api.rest-api-client use only current catalog-qualified b2bDecisionTables, b2bApplicationConnections and b2bConnections GET/describe bindings and Current Routing Model Qualification Reads above. Use the qualified provider outboundCollaborationMessages child GET and native connection join from qualify_cmksc_existing_document_routing. Resolve the explicit rule status through current ORA_CMK_CONNECT_STATUS lookupCodes and retain the unique enabled, effective code whose meaning exactly matches the requested status. Enabled is admitted here only for the qualified account invoice shape or the explicitly selected enabled_po_routing stage of native_supplier_po_enabled_staged_fsm. Preserve the staged profile field rules; do not reinvoke the caller qualifier. Within composition use the same account invoice shape only for the exact routing component of native_customer_invoice_enabled_composition_fsm after its combined input gate. Ordinary composition and other Enabled scopes do not inherit this exception. For customer or account scope execute qualify_cmksc_customer_routing_scope and apply Customer Routing Native Field Bindings; no supplier callback applies. For the standalone or bounded combined Enabled invoice shape, qualify the saved Active connection through the owning current connection-state definition independently of the routing Enabled code. For supplier scope use resolve_cmksc_supplier and resolve_cmksc_supplier_site plus their current parent/BU check; the declared read-only recovery supplier-site GET records its current B2B communication method. This resolver issues no import, POST, PATCH, validator action or UI write | Current generated DetailId type/default, complete current header Metadata and contexts, all current detail rows, exact document/provider/connection identity and direction, native connection tuple, eligible status and applicable supplier/site/BU ownership and current communication method | Require exact eight-column native profile and generated precision-18 integer DetailId metadata, accepting the current string/BigInt wire representation only as exact positive decimal text without floating-point conversion; derive one existing Document/document-ID header in the exact requested context through its scope qualifier. DEFAULT/SUPPLIER_SITE retain their existing field contract; CUSTOMER/CUSTOMER_ACCOUNT require the separately qualified customer scope, never a substituted context. Decode only qualified current API attachment representations; native Data remains strict plain JSON. Reject duplicate keys, unsupported required metadata/types or nonunique identities. Match one current connection across native/public identity/name/provider/document/direction; Inactive is permitted only for the requested Disabled staged rule. The explicitly selected Enabled supplier-PO profile requires the exact saved Active connection and all qualify_cmksc_enabled_supplier_po prerequisites; the standalone or bounded combined Enabled invoice shape requires the exact saved Active provider-owned connection for current PROCESS_INVOICE_OUT with Out direction and the qualified CUSTOMER_ACCOUNT header. Reject any missing or mismatched connection state; no other Enabled scope is admitted. For DEFAULT require no existing same header/connection rule; for SUPPLIER_SITE require no existing same header/supplier/site/connection rule, regardless of status. Verify selected site ownership and all provided labels. For customer/account scope require the stronger overlap/collision checks in qualify_cmksc_customer_routing_scope. No absence conclusion from an empty partial read | Qualified current header contexts and exact native Data map, blank new DetailId/ParentDetailId, exact requested eligible Disabled or bounded Enabled routing code and independent connection state, same-target absence and coupled-effect evidence; source_required only when exports/template are absent | Missing/incompatible generated-key or field contract, malformed JSON, wrong target/task, incomplete reads, collision or uncertain prior mutation returns blocked with exact diagnostic. No fabricated IDs, fallback setup route or replay |
| verify_cmksc_fsm_routing_state | Only verify_document_routing_fsm after successful completed approved FSM import and verification input gate | Bound current business request, immutable approved eight-cell row/ZIP hash, full before and fresh full after configuration exports, current connection/header/supplier reference evidence and actual successful job result | Consume only genuine complete same-target exact-task export results supplied by the invoking shared exporter and reapply the read-only joins in qualify_cmksc_fsm_routing_create for identity verification without its create-absence requirement; no export initiation or mutation here | All eight native fields, every Data field including generated target references and retained business labels, fresh positive DetailId, Status, parent/context fields, all prior rows and other seven objects, applicable supplier-site communication state and Customer Routing Native Field Bindings for customer/account rows | Require zero intended before rows and exactly one after row, new unique positive DetailId absent from before, blank ParentDetailId, exact requested Status/contexts, strict unique-key Data object with every intended resolved field equal and no unexplained extra/missing field. Compare each representation separately: the native CSV may reintroduce ProcurementBU as the portable exact current BU label, while persisted public Data omits that preparation-only field after importer site resolution. Qualify that difference against current complete native/public before rows; compare the after native row with the exact approved native fields and the public Data without ProcurementBU. Verify the final site and BU through the current public parent relation. No other extra, missing or changed field is exempt. Preserve every prior routing row and all seven unrelated object datasets as multisets with unchanged headers/types. For customer/account rows verify CustomerId/CustomerNumber and, for account scope, CustomerAccountId/CustomerAccount through their selected-parent lookup; for standalone Enabled Invoice Outbound require the persisted Enabled code and freshly confirm the same saved connection is Active under the approved document/provider/connection tuple; require all intended labels and reject an account removed or replaced by a customer-wide rule. Preserve all other customer/account rules and global defaults; do not apply supplier ProcurementBU normalization or callback exemptions. Compare supplier communication method separately only for supplier scope; report any coupled change without claiming rule activation or delivery | verified per requested rule with generated-key and complete field/preservation coverage, actual import IDs and setup-only result; report acceptance and verification separately per requested scope; one scope never proves another | Missing/different/duplicate rule, wrong generated ID, unexpected field/state changes or incomplete evidence returns blocked; preserve successful job status separately and do not reimport |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FSM_ROUTING_REFERENCES | decision | 181 | reference_lookup | qualified->CMKSC.FSM_ROUTING_PACKAGE;source_required->CMKSC.FSM_ROUTING_SOURCE_REQUIRED;blocked->CMKSC.FSM_ROUTING_ISSUES | CMKSC.FSM_ROUTING_INPUT | stop | Only create_document_routing_fsm executes resolve_cmksc_document_assignment_scope for customer/account intent, qualify_cmksc_fsm_routing_create, assess_cmksc_upstream_connection_handoff when upstream creation is declared, and, for CUSTOMER/CUSTOMER_ACCOUNT, qualify_cmksc_customer_routing_scope; fully qualified current native/reference evidence is required at prepared_import. No mutation |
| CMKSC.FSM_ROUTING_VERIFY_STATE | decision | 191 | reference_lookup | verified->CMKSC.FSM_ROUTING_VERIFIED;blocked->CMKSC.FSM_ROUTING_VERIFY_ISSUES | CMKSC.FSM_ROUTING_VERIFY_INPUT | stop | Only verify_document_routing_fsm executes verify_cmksc_fsm_routing_state; exact one-rule result and all-object preservation, no replay |


## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_combined_account_ship_to | Only create_account_ship_to_combined_fsm after valid staged inputs, or its account/physical component projection in qualify_configuration_task_composition_fsm | Exact configured task/target/active Run Book, original business request, selected new account, existing supplier/site/BU and physical location code, genuine template and fresh complete native configuration export from shared workflow | Execute resolve_simplified_feature_state, resolve_cmksc_supplier and resolve_cmksc_supplier_site with their existing exact-number and complete selected-parent scope. GET b2bShipToLocationsLOV/describe and its declared collection through core.fusion-api.rest-api-client with REST-Framework-Version 9, q=LocationCode='<escaped exact business code>',fields=LocationId,LocationCode,LocationName,SetName,onlyData=true,limit=25,offset=0 and all pages. Consume the invoking Run Book supplied complete exact-task before-export and genuine header-only template locally. Require both completed exports from the configured host, with identical release and all eight native headers/types. The supported relationship profile is qualified for native export release 11.13.26.10.0 and the enabled Simplified model. Any other release, changed schema or model requires task-contract compatibility review before this supported classification; equal headers alone do not prove another release. No account REST, master write or exporter call belongs to this resolver | Current supplier identity/number, site identity/code and derived Procurement BU, current positive physical LocationId/exact code/set, feature state, all eight native before object rows and compatible template schemas | Require current enabled feature, exact selected supplier/site/BU parent, one unambiguous current physical location and current native four/seven-column mappings. Require requested AccountNumber absent globally. Require same physical location ID or code absent under the intended supplier/site/BU regardless of existing AccountNumber. Resolve the new assignment parent to exactly the one intended package-local account row with identical AccountNumber,SupplierNumber,VendorSiteCode,ProcurementBU; require exactly one new account and one physical assignment in the selected component projection, with ShipToCustLocationId empty. Its absence from target is expected for this supported same-package contract and is not a missing saved-account error. Other requested components remain in the composition and pass their own contracts; they do not change these parent keys or require a separate two-row import. Return supported_account_physical as the relationship classification only after these current checks pass. Do not require a historical qualification bundle, prior customer project, previous import receipt or task-rule exception for this supported relationship. Never weaken the standalone saved-parent profile | Qualified four-cell new account and seven-cell assignment intent, zero collisions, current private parent/location evidence and source fingerprints, and supported_account_physical classification bound to the current release/model/schema and exact projected parent keys; no claim that this execution has imported or verified saved state | Block entire package for missing, ambiguous, conflicting or partial references, existing account or assignment, incompatible schema, disabled feature, wrong parent, auth/transport/Fusion failure or absent source. Do not reassign, invent keys, split a failed package or infer native execution order |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.COMBINED_REFERENCES | decision | 195 | reference_lookup | qualified->CMKSC.COMBINED_PACKAGE;blocked->CMKSC.COMBINED_ISSUES | CMKSC.COMBINED_INPUT | stop | Only create_account_ship_to_combined_fsm: execute qualify_cmksc_combined_account_ship_to and all applicable Combined Account and Physical Ship-To rules. Package-local intended account is not a claim of prior saved setup |

## Customer Document Assignment Assessment

This assessment preserves the invoking Run Book's original business scope and
classifies each document independently before native qualification. Product
intent is documented in the 26D simplified setup guide. The older 25C
[e-invoicing feature introduction](https://docs.oracle.com/en/cloud/saas/readiness/scm/25c/sccv25c/25C-sccv-wn-f39145.htm)
explicitly distinguishes customer and customer-account assignment; the latest
26D general guide does not spell out that granularity. The 26A
[order-to-cash feature introduction](https://docs.oracle.com/en/cloud/saas/readiness/scm/26a/order26a/26A-order-mgmt-wn-f42053.htm)
describes customer assignment for outbound acknowledgments and excludes inbound
assignment. These older feature descriptions fill that documentation gap;
current target metadata, not a release constant, determines available scope.

### Current Document and Context Qualification

A complete read-only 2610_ARU model assessment on 2026-11-19 joined all 94
current headers with all 45 current public collaboration documents. Invoice
PROCESS_INVOICE_OUT has CUSTOMER_ACCOUNT with explicit account fields;
ACKNOWLEDGE_PO_OUT has CUSTOMER only. PROCESS_PO_IN is inbound. These are
observations of that target, not hardcoded IDs, a universal product restriction
or proof of a native create. Requalify every target and selected document.

An explicitly selected authoring-only customer-routing model qualification may
qualify the existing customer/account resolver bindings with one exact root
GET describe using metadataMode=minimal,include=all and
resources=b2bCustomersLOV,b2bCustomerAccountsLOV, then their returned same-target
describe links through Core. This metadata-only step needs no saved connection
and performs no customer/account data read. An unavailable catalog binding is
an unresolved reference prerequisite, never permission to invent a route,
substitute a PARTNER_PROP identity or declare the preparation profile ready.

### Observed Customer Routing Shape

An earlier completed native 11.13.26.10.0 export contains an existing CUSTOMER
row with six Data fields. Its CustomerId did not join customer-role PartnerKey1
or PartnerKey2 in that snapshot. That inconclusive join must not override the
current scope-specific header or supply an identity mapping. Use the customer
and selected-parent account lookup bindings below, never a field-name guess,
PARTNER_PROP key, observed other-customer ID or invented HeaderContext3.

## Upstream Connection Reference Handoff

The invoking Run Book owns the original local request, pending dependency
intent and the upstream task's actual processing and available saved-state artifacts. This assessment
consumes that declared local context only. It does not issue a lookup, create
a provider/connection, start another task or trust a supplied numeric ID.
Already-existing supplier or customer references without an upstream-create
intent retain their current direct qualification path; no handoff is required.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| assess_cmksc_upstream_connection_handoff | Before saved provider/connection qualification in routing or Configuration composition when the original request declares upstream provider/connection creation; otherwise not_applicable | Invoking Run Book authoritative local accepted request and exact pending dependency links, active project/target/Run Book, existing Core upstream approval/terminal process artifacts and saved-state comparisons when available; no bespoke handoff file is required | Missing or nonterminal upstream processing is pending_upstream, not an unsupported native mapping. Inspect bound evidence rather than trusting a verified flag: same project, normalized target origin, active Run Book, exact provider/configuration task identities, unchanged original request/source, approved upstream ZIP/hash and successful terminal process. Retain expected tuples for every required upstream record and requested document/provider/message/mode/direction and explicit connection state; do not replace Active with Inactive. Require canonical current-project regular artifact paths, no symlink/traversal, valid hashes and chronology. Native completion alone permits refresh_required through the already declared current saved-reference qualifiers; it never proves a row saved. If upstream saved-state comparisons exist, retain their exact scope and outcomes separately; do not require new full-preservation evidence merely to run existing reference reads. A failed/partial/unknown process requires reconciliation. Reject conflicting or changed required intent. Never use a CSV name as ConnectionId or accept an ID solely because it appears in a handoff | not_applicable for ordinary existing references; pending_upstream or reconcile_upstream while upstream processing is unresolved; refresh_required after bound native success, retaining saved_state_not_verified when applicable. Resume existing current provider/connection qualifiers without another business-selection question. All pending/reconcile findings map to the outer blocked outcome. refresh_required is not itself saved-reference qualification or loader_ready; current checks must establish every required saved tuple and ID | Wrong target/project/request/ZIP, malformed evidence or conflicting scope blocks with exact mismatch and upstream owner. No new native acceptance or saved-state claim follows from this assessment. The active selected workflow still owns current reads and export/import approvals. Preserve downstream requirements, global defaults and existing masters; no synthetic ID, silent scope change, custom receipt prerequisite or retry |

## Document Assignment Scope Authority

Business scope is established before native capability selection. The invoking
Run Book supplies the authoritative local original requirements, latest user
clarifications and accepted per-document intent with source references. Oracle
26D [ordering/shipping guidance](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facmm/overview.html)
and [account invoicing guidance](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facmm/set-up-customers-for-invoicing.html)
distinguish these business grains; they do not make every selected implementation
account a restriction on every document. Metadata proves whether a requested
scope is representable, not which business scope the user requested.

| Input Authority | Routing Scope | Account Handling |
|---|---|---|
| explicit_customer_document | customer | Retain an independently selected implementation/invoice/partner-property account as context only; do not add account fields to CUSTOMER Data |
| explicit_account_document | account | Require the document-specific selected account and parent customer; never broaden an explicit account-only requirement |
| implementation_account_context | retain_document_scope | Account/site/master selection, a PARTNER_PROP association or invoice scope alone does not override another document's routing scope |
| inbound_connection_only | connection_only | Retain the inbound connection and its state; no simplified outbound assignment is implied |
| missing_or_conflicting_document_scope | clarification_required | Resolve the document-specific business ambiguity; never infer scope from an available or missing header |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_cmksc_document_assignment_scope | Before customer/account routing classification and native reference selection in standalone routing or Configuration composition | Invoking Run Book authoritative local original requirement/source text, latest explicit user clarifications, accepted per-document intent and separately selected customer/account/site context | Apply Document Assignment Scope Authority per document and requirement. Resolve explicit document-level customer or account intent from its source; a customer-specific requirement may establish customer scope when it contains no conflicting document-specific account isolation. Retain the selected account for its own invoice or partner-property requirement without copying it to acknowledgment routing. implementation_account_context never overrides an established document scope. Latest explicit user clarification supersedes the earlier interpretation only for the affected intent. Preserve sourceRef and requirementId, resolved scope, scope authority and independently retained account context. Inbound connection-only intent is not a routing row; an explicit inbound assignment request remains blocked by its existing direction rule. Missing/conflicting scope returns scope_authority_required through the existing blocked outcome; no header lookup chooses scope | Per-document customer, account or connection_only intent with source-bound authority and retained context; scope_authority_required for unresolved ambiguity. This is semantic qualification only, not native acceptance, package readiness, a scope downgrade or an external-operation authorization | A capability failure does not permit changing explicit account scope. Conversely, do not report missing account routing for a customer-scoped requirement merely because an account was selected elsewhere. Preserve all original requirements, masters, global defaults and unrelated assignments; no guessed scope, global fallback, account field or dropped document |

## Customer Routing Context Profiles

| Requested Scope | Header Context2 | Mandatory Data Fields | Optional Data Fields | Account Fields |
|---|---|---|---|---|
| customer | CUSTOMER | CustomerId,CustomerName,CustomerNumber,ConnectionId,ConnectionName,ServiceProviderName | none | forbidden |
| account | CUSTOMER_ACCOUNT | CustomerId,CustomerName,CustomerNumber,CustomerAccountId,CustomerAccount,ConnectionId,ConnectionName,ServiceProviderName | CustomerAccountDescription | CustomerAccountId and CustomerAccount required by this exact-account profile even when header metadata marks them optional; description retains its optionality |

## Customer Routing Native Field Bindings

| Native Data Field | Authority | Validation |
|---|---|---|
| CustomerId | resolve_cmksc_customer current b2bCustomersLOV.CustomerId | Exact selected CustomerNumber and CustomerName in the same complete customer result; positive integer in header number type, no floating-point conversion or PartnerKey substitution |
| CustomerName | resolve_cmksc_customer current b2bCustomersLOV.CustomerName | Exact returned label, not user-entered display text |
| CustomerNumber | resolve_cmksc_customer current b2bCustomersLOV.CustomerNumber | Exact selected business number as text, preserve leading zeros |
| CustomerAccountId | resolve_cmksc_customer_account current customer-scoped b2bCustomerAccountsLOV.CustomerAccountId | Exact selected-parent CustomerId finder and account number; positive integer, never a party/site/B2B account ID |
| CustomerAccount | resolve_cmksc_customer_account current b2bCustomerAccountsLOV.CustomerAccount | Exact selected account number as text, preserve leading zeros |
| CustomerAccountDescription | resolve_cmksc_customer_account current b2bCustomerAccountsLOV.CustomerAccountDescription | Exact returned label when non-null; omit only when the current lookup value is null and header metadata marks it optional. Never fabricate a description or discard a supplied conflicting label |
| ConnectionId | qualify_cmksc_fsm_routing_create current saved outbound connection | Positive integer joined to exact document, provider and connection name in current public/native evidence; no unsaved cross-task name-to-ID inference |
| ConnectionName | qualify_cmksc_fsm_routing_create current saved outbound connection | Exact current name, matching requested connection |
| ServiceProviderName | qualify_cmksc_fsm_routing_create current saved connection/provider join | Exact current provider name; no master or provider change |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| assess_cmksc_customer_document_assignment | Before selecting composition components or routing profiles for an original customer/account document requirement | Authoritative original local requirement/source links, explicit customer/account/site scope, requested documents/directions, intended connection and independent states | First execute resolve_cmksc_document_assignment_scope, retaining its source-bound per-document result and independent implementation account context. Classify each requirement as messaging_property_only, simplified_outbound_customer_assignment, classic_account_document_association or clarification_required. A PARTNER_PROP row never satisfies assignment. For simplified outbound assignment retain exact scope and require qualify_cmksc_customer_routing_scope; do not return a blanket native_representation_required solely because scope is customer/account. Inbound connection setup remains connection-only, never an inbound routing row; retain any explicitly requested inbound assignment as blocked rather than silently dropping it. Classic association remains a separate unqualified route | One classification per document and original requirement; reference_qualification_required for the authored simplified profile until its live/native gates pass; native_representation_required for an unqualified model, without changing scope or claiming loader readiness | Preserve missing/ambiguous business scope and every blocked logical requirement in complete coverage even if every PARTNER_PROP row validates; no supplier routing substitution, global default, UI fallback, REST write or import |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_customer_routing_scope | Only after semantic classification in create_document_routing_fsm or qualify_configuration_task_composition_fsm for CUSTOMER/CUSTOMER_ACCOUNT; repeat at prepared_import | Exact target/task/active Run Book, outbound document/direction, resolved per-document customer or account scope and its authority from resolve_cmksc_document_assignment_scope, business customer/account numbers only when applicable, saved intended provider/connection, full current native before-export and template | Through unchanged Core REST client use the declared current document lookup and complete Current Routing Model Qualification Reads. Resolve business scope before selecting the native header. Qualify resolve_cmksc_customer through exact root describe with metadataMode=minimal,include=all,resources=b2bCustomersLOV and returned same-target resource describes for the selected bindings; add b2bCustomerAccountsLOV only for resolved account scope. Require collection GET, readable fields and precision-18 BigInt-compatible CustomerId. Only for resolved account scope require CustomerAccountId metadata and customerAccountFinder with bindCustomerID, then invoke resolve_cmksc_customer_account under its complete selected-parent contracts. Customer scope invokes resolve_cmksc_customer only; skip account finder/data reads and account-field requirements for that routing intent, while retaining independent account requirements elsewhere in the composition. For account routing expand the account projection to CustomerAccount,CustomerAccountDescription,CustomerAccountId,CustomerId,CustomerNumber; use the same customerAccountFinder scoped to the selected CustomerId, onlyData=true,limit=25,offset=0 and every page. Require returned CustomerId and CustomerNumber equal the selected customer tuple; no unfiltered account fallback. This profile does not use native_customer_account_fsm PARTNER_PROP keys as routing identities. Never construct an unavailable route or switch profiles after failure | Current document identity/direction, complete Document headers and strict Metadata, exact CUSTOMER/CUSTOMER_ACCOUNT discriminator and fields/types, complete routing details/native rows, current customer tuple and selected-parent account tuple | Require agreement with the source-bound scope from resolve_cmksc_document_assignment_scope before native qualification. Require Out direction and exactly one Document header with Context1 equal to the selected current DocumentId, Context2 exactly from Customer Routing Context Profiles, and empty Context3. Account scope cannot fall back to CUSTOMER. Require all listed profile fields enabled, header required fields covered, number/string types compatible, no unknown required field and, for account scope, both account ID and account number present even if optional in metadata. Account description alone remains optional under Customer Routing Native Field Bindings. Use only Customer Routing Native Field Bindings. Require complete valid native/public detail coverage and matching identities/contexts for every observed row before an absence claim. For exact account scope, block any existing same-document/customer customer-wide rule or same-account rule regardless of status or connection; preserve other accounts. For customer scope block any same-document/customer rule including account-specific rows. Apply the same overlap rules within requested rows. A missing requested header after complete coverage returns scope_not_available with exact document/scope and observed contexts, not generic importer support or automatic scope selection. A missing CUSTOMER_ACCOUNT header cannot block a resolved customer assignment with a qualified CUSTOMER header; implementation account context is not part of that Data. Require the current saved connection state to equal the accepted connection intent, including Inactive when requested; Disabled assignment never excuses an Active connection mismatch. New connections require a later saved-reference qualification; no cross-task generated-ID guessing | Qualified per-document CUSTOMER or CUSTOMER_ACCOUNT header and exact field mapping, absence/overlap evidence and current identity fingerprints for the existing FSM resolver; authored support only until actual native result, and saved_state_verified only after the separate complete comparison. Missing scope returns scope_not_available; a requested new cross-task connection not yet saved returns saved_reference_required. Missing sources or incomplete identity/model evidence remains blocked, never loader_ready. scope_not_available, saved_reference_required and native_representation_required are diagnostic findings mapped to the existing outer blocked transition, not new success outcomes; only a fully qualified scope may continue | Missing/duplicate header, incomplete read, incompatible schema, wrong-parent account, absent saved connection, overlap or unsafe state blocks the exact requirement and full composition. Retain account, states, other documents and all-new intent. No customer-only/default substitution for an explicit account requirement, fabricated ID, account/site master edit, alternate setup route or live qualification import |

## Configuration Task Composition References

The invoking active Run Book supplies authoritative local row intent/field
states and private genuine shared-export source artifacts. The existing named
resolvers remain the only authorities for target identities, codes, fields,
units, collision evidence and saved references. No new endpoint or importer
lookup behavior is introduced.

Evaluate each existing component contract against its own typed component
projection and stage while retaining the whole composition operation, request
fingerprint and row vector in the authoritative context. Component validation
is not a separate import, a narrower whole-request label, or component approval.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_task_composition | Only qualify_configuration_task_composition_fsm after COMPOSITION_INPUT | Exact task/target/active Run Book, requested row/cell vector and field states, current source/request hashes, complete full native baseline and existing master/provider/site/BU/customer/address references for full composition qualification of selected rows only; the combined supplier payment check at business_intake needs only the exact current supplier/site/BU and active Run Book; require the header-only template only when a nonempty changed-row set needs package preparation | At business_intake for native_supplier_po_enabled_composition_fsm, first resolve the exact current supplier/site/BU with the owning LOVs and execute read_cmksc_supplier_site_payment_state. Apply the Combined Enabled Supplier PO Design intake gate before requesting Configuration exports, preparing a package or resolving any pending provider/connection. On failure stop with the exact site/BU and offending stored or unavailable fields. A passing read establishes payment eligibility only and continues through all existing source and dependency checks. For an explicitly selected native_customer_account_first_create_fsm customer/account create component, execute qualify_cmksc_first_customer_property and its independent master/native conflict checks instead of represented-account or private-property collection legs; retain other components and their blockers. First execute assess_cmksc_upstream_connection_handoff for declared upstream creates, preserving pending/reconcile dependencies without attempting their nonexistent saved-reference lookups. Continue independent available checks, but do not prepare or declare complete coverage while any dependency waits. After a bound successful upstream native result, rerun current owning provider/connection qualifiers using post-upstream source evidence; never reuse a before-import export as current connection state. Execute assess_cmksc_customer_document_assignment for original customer/account document requirements and qualify_cmksc_customer_routing_scope for each classified simplified outbound assignment before choosing its CSV component. Retain every scope_not_available, saved_reference_required or native_representation_required finding and map it to the existing blocked outcome. Do not count a property row as that assignment. For the first-create property component, its independent qualifier replaces all generic customer/account/property duplicate resolver legs; never fall through to them. For other components execute only the existing resolvers applicable to requested components: supplier/site/customer/account/provider/partner ID type and duplicate checks for properties; qualify_cmksc_fsm_account_create and qualify_cmksc_fsm_ship_to_create or qualify_cmksc_combined_account_ship_to for their exact account/physical scope; qualify_cmksc_fsm_location_create for customer location codes; qualify_cmksc_fsm_routing_create for Disabled routing, including its qualified CUSTOMER/CUSTOMER_ACCOUNT profiles, or for the exact Enabled account invoice component of native_customer_invoice_enabled_composition_fsm; use qualify_cmksc_enabled_supplier_po only for the routing component of native_supplier_po_enabled_composition_fsm; for its supplier partner property component use resolve_cmksc_supplier, resolve_cmksc_supplier_site, resolve_cmksc_provider, the existing partner ID type qualification and check_cmksc_partner_property_duplicate before preparation and again before preview; qualify_cmksc_fsm_initial_settings for each selected processing/type-limit/document-property row. Use their declared Core GETs, described fields, actual returned links and complete paging. Reuse one complete read only where exact target/scope/schema/freshness satisfies every consumer. Reuse a completed same-project current full before-export or genuine exact-task header-only template when its provenance, target, task, schema, coverage and applicable freshness still satisfy the current contract. A before-export cannot serve as the after-export for a later import. Do not read unrelated object families | Existing component resolvers' typed master/provider/site/account/physical/customer keys and numbers, per-grain absence, routing native/JSON/callback evidence and current complete settings rows with meanings/units/ranges | Require all selected create identities absent and saved references unique. For the selected single new account and single physical assignment, always execute qualify_cmksc_combined_account_ship_to on their exact component projection; consume its supported_account_physical classification and current release/model/schema/key evidence under Supported Same Package Account Relationship. Do not apply the standalone saved-account prerequisite to that new account. The customer location code is never that physical parent. Other new-parent edges require separate native qualification or an explicit exact-edge task-rule exception evaluated by Composition Design. Provider/connection parents from another task must already be saved and qualified. For the four-row Combined Enabled supplier PO package, independently qualify the fifteen-cell supplier property with its existing representation, dependency and duplicate rules using complete current supplier-property evidence and the native baseline. Match PartnerKey1, PartnerKey2, PartnerKey3 and supplier/site/BU business values to the same exact current supplier/site/BU used by the other components. Match the property provider name and stored flag to the verified saved provider that owns the Active PO connection. Require the requested property key absent, retain all existing properties, and do not apply a standalone package row count to this component. The property and rule use saved references; neither row is a package-local parent of the other. For Combined Enabled customer invoice, independently qualify the first-create association and the Enabled invoice rule. Match the association PartnerKey1 and PartnerKey2 and business numbers to the rule's current CustomerId and CustomerAccountId and business numbers; confirm provider name and current stored flag across the two qualifications, and the exact saved provider-owned Active connection. Both rows refer to saved objects and neither is a new parent of the other. Retain both component and collision findings, including customer-wide or same-account invoice overlap, before qualification and final immutable preview. Match each settings row by current identity and property label, evaluate requested plus retained values, preserve purposes and unspecified cells, and report already-equal settings as unchanged | Request-derived per-row qualification, creates/changed-settings/unchanged-settings partition, exact typed dependency edges, complete cell intents and source/target/request/reference fingerprints for COMPOSITION_DESIGN | Any failed, incomplete, ambiguous or unsupported component blocks the whole package with its exact row/field/relationship. Never omit routing/document properties because an example excluded them, fabricate IDs, clear omitted fields or issue setup writes. No-op settings do not create or replace a record |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.COMPOSITION_REFERENCES | decision | 401 | reference_lookup | qualified->CMKSC.COMPOSITION_DESIGN;blocked->CMKSC.COMPOSITION_ISSUES | CMKSC.COMPOSITION_INPUT | stop | Only the selected task composition: execute qualify_cmksc_task_composition with its early combined supplier payment gate at business_intake, then evaluate the composition Template selection rule before requesting any template export when the changed-row set needs preparation, including qualify_cmksc_first_customer_property for its selected first-create component, for each requested component, including Document Assignment Scope Authority through resolve_cmksc_document_assignment_scope, Upstream Connection Reference Handoff through assess_cmksc_upstream_connection_handoff, Customer Document Assignment Assessment, assess_cmksc_customer_document_assignment and qualify_cmksc_customer_routing_scope when applicable, and preserve per-row and per-edge evidence, qualified existing references and explicitly identified intended package parents; no setup writes |
| CMKSC.COMPOSITION_ENABLED_PAYMENT | decision | 410 | reference_lookup | verified->CMKSC.COMPOSITION_ENABLED_LOAD_READY;blocked->CMKSC.COMPOSITION_ISSUES | CMKSC.COMPOSITION_PACKAGE | stop | Only prepared_import for native_supplier_po_enabled_composition_fsm after immutable package checks. Execute read_cmksc_supplier_site_payment_state and apply Combined Enabled Supplier PO Design. Return verified only for a fresh passing exact-site read bound to the immutable package and current attempt |
| CMKSC.COMPOSITION_ENABLED_VERIFY_REFERENCES | decision | 398 | reference_lookup | observed->CMKSC.COMPOSITION_VERIFY;blocked->CMKSC.COMPOSITION_ISSUES | CMKSC.COMPOSITION_ENABLED_VERIFY_INPUT | stop | For the Combined Enabled supplier PO profile, refresh read_cmksc_supplier_site_payment_state after the identified job and compare the saved CMK communication code and unchanged payments with the bound preview. Inspect the unique current native PO rule and exact saved Active connection through the existing routing reference and saved-state joins. Use the routing row projection and its generated-key and ProcurementBU normalization rules; require the actual returned code matching the qualified CMK meaning. For Email, also reconfirm that the same saved Active PO connection uses the exact approved same-provider primary Email method and recipient through the qualified current native delivery readback. For the four-row supplier package, bind the approved property tuple to that same current site, BU and saved provider; the full native after-export is the authority for the exact property row and preservation comparison. For the Combined Enabled customer invoice profile, use the existing current read-only customer/account, document/header, exact saved Active connection and native/public routing identity joins from verify_cmksc_fsm_routing_state. Obtain the unique saved Enabled rule and generated DetailId with the exact CUSTOMER_ACCOUNT context and approved Data, and confirm the association reference tuple against the same current customer, account and provider. Apply no supplier callback, payment or ProcurementBU normalization to the customer profile. Neither branch applies create-time absence or the standalone one-change preservation rule. The composition verifier owns the full archive comparison. Pass actual observations to COMPOSITION_VERIFY. Preserve partial effects on any failed read or comparison |

## Staged Supplier PO Configuration References

The Run Book supplies the authoritative local complete stage plan, original
requirement/field-state intent and actual Core processing/verification receipts.
These are orchestration facts, never authority for current Fusion identities.
The explicitly selected native_supplier_po_enabled_staged_fsm profile is
authored construction support for the existing native model 11.13.26.10.0;
current descriptors, exact-task templates and full exports must qualify it.
Stored Enabled rows establish a representation witness, not new-import acceptance.

Each stage evaluates the named existing component resolver under its explicit
operation projection while retaining the outer complete stage plan. These
account, ship-to, supplier-property and routing projections extend only their
Runs When scope to this selected staged profile; their field, collision and
verification predicates remain binding except the expressly qualified Enabled
status branch. They do not start separate task graphs or cross-task work.

The [26D simplified messaging guide](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faclm/how-do-i-set-up-collaboration-messaging.pdf),
Messaging Documents and Messaging Partners chapters, separates assigning a
supplier connection from adding supplier B2B properties. For a requirement
whose acceptance is the selected supplier-site PO rule and its provider-owned
connection, record provider linkage through that routing tuple and preserve
existing partner-property rows. This is the explicit bounded interpretation,
not a claim that a property row was relinked. An explicitly requested property
change still needs its own supported contract. The 26D guide was verified on
2026-11-23; its 27A edition was unavailable.

Supplier payment fields are documented by the [26D supplier-site GET](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-suppliers-supplierid-child-sites-suppliersiteid-get.html),
with collection navigation from [26D suppliers](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-suppliers-get.html)
and [26D supplier sites](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-suppliers-supplierid-child-sites-get.html).
26D was the latest available Procurement source verified on 2026-11-23; the
27A supplier-site topic was unavailable. The named booleans and nullable
summary fields are read contracts, not permission to change payment setup.
For an explicit default ship-to preservation requirement, Oracle's
[26D supplier-site assignments GET](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-suppliers-supplierid-child-sites-suppliersiteid-child-assignments-get.html)
places the purchasing default on each client BU's supplier-site assignment.
The 27A topic was unavailable. Use the current target metadata and child
collection to qualify this read; the native B2B mapping is a different object.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_staged_supplier_po | Only qualify_configuration_staged_fsm with native_supplier_po_enabled_staged_fsm after STAGED_INPUT | Exact current project/target/Run Book/task; authoritative local complete ordered stage plan and current stage; immutable original requirements; actual prior-stage receipts and full native snapshots; current header-only template for preparation | Apply resolve_simplified_feature_state and existing exact resolve_cmksc_supplier/resolve_cmksc_supplier_site reads. Qualify current stage only through its declared component resolver: association uses Native Supplier-Site FSM Property Profile and existing identifier/role/provider/collision rules; account uses qualify_cmksc_fsm_account_create; physical_mapping uses qualify_cmksc_fsm_ship_to_create with a verified saved account; enabled_po_routing uses qualify_cmksc_enabled_supplier_po. The invoking Run Book supplies completed shared exports; no exporter is called here. Current provider/connection prerequisites are saved references verified through their existing declared public/native joins; never synthesize a cross-task ID or orchestrate another task | Exact component identities, codes, complete collision result and native row intent; previous stage result and saved-state chronology; current template/baseline fingerprints | Require the current stage to be the first unverified stage in the retained complete plan. Every predecessor has a successful terminal native result bound to its approved stage ZIP, matching exact component verifier result and preserved rows; a successful upload, processed count or manually supplied verified flag is insufficient. For physical_mapping, require the account-stage successful result and verify_cmksc_fsm_account_state comparison before this stage starts, then resolve that saved account again from the fresh full native baseline; never use intended-account or combined creation semantics. Association keeps all existing rows, including a blank-provider site row and its identifier/type, unchanged; apply all existing scope and alternate-identifier collisions, and return a precise update-contract blocker when linking requires changing an existing row. No identifiers are copied to manufacture a second association. Require native release/model and all eight schemas compatible; qualify all stage fields and retain every deferred requirement | Qualified current-stage component intent, predecessor evidence and complete retained coverage for STAGED_DESIGN; source_required only for absent genuine template/full baseline after available checks; future stages remain pending; no import or whole-task readiness claim | Any failed/uncertain predecessor, changed plan or artifact, ambiguous reference, collision, unsupported association update, schema/model mismatch or invalid source blocks this stage and all dependent stages; absent genuine template/full baseline returns source_required; preserve actual prior effects and no replay |
| qualify_cmksc_enabled_supplier_po | Only enabled_po_routing stage of native_supplier_po_enabled_staged_fsm or routing component of native_supplier_po_enabled_composition_fsm | Complete selected intent, explicit Enabled supplier-site outbound PO requirement, saved provider/Active connection/primary delivery references and any explicitly requested Email recipient, exact supplier/site/BU, complete current provider/configuration exports and genuine template | Use the primitive current describe/header/JSON/native-key/public-connection reads and joins documented by qualify_cmksc_fsm_routing_create under this explicitly selected profile, without calling that resolver recursively. This resolver owns its Enabled admission checks; the ordinary resolver never calls back into this one. Resolve Enabled from the existing ORA_CMK_CONNECT_STATUS type/returned code-child contract; qualify the connection's Active code independently through its own current status domain. Require current native/public provider, connection and provider-owned primary delivery agreement. Complete every header/detail/connection page. Read only current catalog-qualified bindings; no guessed b2b resource, import or validator action | Generated DetailId contract; complete Document/PO/SUPPLIER_SITE header and metadata; all site rules; exact Active outbound PO connection/provider/message and qualifying saved primary delivery tuple; current Enabled code and native witness | Require one exact current outbound PO document and SUPPLIER_SITE header, all required Data fields/types and the existing eight-column native schema; blank new DetailId and ParentDetailId. Validate Enabled against current eligible lookup and same-model native saved rows rather than spelling a constant or copying another document's code. The connection must be saved Active with its exact requested existing definition and qualified provider-owned primary method. Keep File Export for File Export intent. For the staged or combined supplier PO profile with explicitly requested Email routing, require the already verified exact Active Email upstream composition, then refresh the exact native/public provider and Active PO connection join and its saved same-provider primary Email method and exact approved recipient; qualify the type and recipient with the existing current provider delivery reference contract. For Email require exact current provider and connection agreement plus the authoritative full native delivery row. A complete public delivery child with no Email row does not invalidate the native method evidence already qualified by the Active Email provider profile; record that observation without inventing a public method ID. A conflicting public Email row blocks. Never infer that File Export or Email without the verified recipient covers that intent. Inactive, Loopback or a pending upstream parent cannot qualify. Reject any existing rule for this document/supplier/site regardless of connection or status and any duplicate planned scope. Preserve default and other-site rules. Native Data remains strict plain JSON with existing qualified business labels and ProcurementBU preparation-only normalization; never invent a field, generated ID or implicit document enablement. Supplier Site Payment Read is independently required at the final prepared-import gate | Conditional construction qualification for one Enabled supplier PO row; current-reference/code/schema/collision evidence and exact intended eight cells; no native acceptance or callback success claim | Missing native/status/schema witness, inactive or mismatched connection, wrong provider/delivery, existing site rule, incomplete current data or unknown required header field blocks before preparation; no Disabled substitution, master write or alternate route |
| read_cmksc_supplier_site_payment_state | Early read at business_intake for the combined Enabled supplier PO package, final reference read for prepared_import and post-import verification of enabled_po_routing or the combined Enabled supplier PO package | Current exact supplier number/ID, site ID/name and derived BU from existing owning LOV resolvers; same target/active Run Book and exact intake site/BU binding or final stage/package binding as applicable | Through core.fusion-api.rest-api-client with REST-Framework-Version 9 GET /fscmRestApi/resources/11.13.18.05/suppliers/describe; require compatible readable SupplierId,SupplierNumber and queryable SupplierNumber. GET suppliers with q=SupplierNumber='<escaped exact number>';fields=SupplierId,SupplierNumber;onlyData=false;limit=25;offset=0 and all pages. Require one matching current supplier and follow only its actual same-target sites child link. Require the returned child schema or actual same-parent describe link to qualify requested site fields; do not append a guessed opaque-key/describe path. GET the sites child with fields=SupplierSiteId,SupplierSite,ProcurementBUId,ProcurementBU,Status,B2BCommunicationMethodCode,PayOnReceiptFlag,PayOnUseFlag,InvoiceSummaryLevelCode,InvoiceSummaryLevel;onlyData=false;limit=25;offset=0 and every page. Select the exact site. For business_intake proceed directly to the selected site self read, without template, baseline, ZIP, provider/connection evidence or B2B lookup. For prepared_import and post-import verification, before the final site read qualify ORA_POZ_B2B_COMM_METHOD using GET genericLookups/describe then the existing LookupTypeFinder contract with LookupType=ORA_POZ_B2B_COMM_METHOD,ViewApplicationId=0 and only its actual validated lookupCodes child; require compatible child fields LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive and all effective-code pages. Retain the exact current code whose qualified meaning is collaboration messaging framework; an unknown meaning is a verification gap, never an inferred default. Then GET only the selected site actual validated same-target self/canonical link with the same site fields and onlyData=true. No dependency query, PATCH or payment normalization | Exact current supplier/site/BU ownership; Status and B2BCommunicationMethodCode; PayOnReceiptFlag and PayOnUseFlag as booleans; present nullable-string InvoiceSummaryLevelCode and InvoiceSummaryLevel; observation time/context | Require exactly one supplier and one selected child site matching every retained ID/name/BU. Qualify current field types from metadata; missing fields are unknown, not false or blank. Status uses the canonical ACTIVE representation shown in the 26D supplier-site response, agreeing with current metadata and site ownership; do not compare a localized display label or normalize an unknown status spelling. Record JSON false distinctly from null, omitted, zero or string false; record null and empty-string summary values distinctly from omitted, whitespace and nonblank values. Return actual raw types/values privately with sanitized comparison evidence; business acceptance is owned by Staged Supplier PO Design and Combined Enabled Supplier PO Design. The final prepared-import read must occur after any required prior-stage verification and final artifact preparation in the same validation attempt, immediately before its Task Hook preview; reused earlier site observations cannot satisfy this gate | Fresh exact-site payment and status observations with target/site/BU and observation time for intake, plus B2B observations and source/time/stage or composition/ZIP binding for STAGED_PAYMENT or COMPOSITION_ENABLED_PAYMENT; post-import values for coupled-effect and preservation verification | Missing/ambiguous supplier/site/BU, absent schema/field, invalid type, incomplete pages, failed request or context mismatch blocks; do not equate null with Off, coerce strings, write settings or switch to UI |
| read_cmksc_supplier_site_default_ship_to | Only native_supplier_po_enabled_staged_fsm when the accepted plan explicitly requires preserving the existing purchasing default ship-to for the selected supplier site. Before the first staged import preview and after the successful final routing import through the existing staged nodes | Exact current supplier/site/Procurement BU identities from the owning stage qualification; bound project, environment, Run Book, task, original requirement and stage-plan hash; the first immutable stage ZIP for the before read and the approved final routing ZIP and terminal native result for the after read | Through core.fusion-api.rest-api-client with REST-Framework-Version 9, reuse the supplier and site discovery in read_cmksc_supplier_site_payment_state through selection of the exact site, retaining links. Do not invoke the payment or messaging-code checks for this lookup. Follow only the exact site's actual same-target assignments child link. Qualify GET, readable fields and identity types through its returned child metadata or actual same-parent describe link. GET the child with fields=AssignmentId,ClientBUId,ShipToLocationId,ShipToLocationCode;onlyData=true;limit=25;offset=0 and all pages without a client BU, status or location filter. Do not construct an unverified child link or read a B2B mapping as a supplier assignment | AssignmentId, ClientBUId, ShipToLocationId and ShipToLocationCode; complete page evidence and observation time | Require the exact selected site and BU, consistent page offsets/counts and terminal hasMore=false. Require unique positive AssignmentIds, positive ClientBUIds and present nullable ShipToLocationId and ShipToLocationCode fields on every row. Validate IDs as exact positive decimal integers without floating-point conversion, using current qualified wire types. Preserve null IDs and null or empty codes as distinct observed values. A complete zero-row response proves no assignments, and a missing field, unreadable metadata, or partial collection proves neither absence nor an unset default. Key the snapshot by AssignmentId, retaining the client BU and location ID/code. Include every assignment when the requirement covers the site without a named client BU; do not equate ProcurementBUId with ClientBUId. Bind the initial snapshot and its hash to the first stage Core preview and retain it with its actual approval and successful terminal result. After the final routing success, bind a fresh snapshot to that result; compare the same site and plan, identical assignment keys and exact retained values independent of row order. Missing initial evidence after a mutation cannot be replaced by a later read | Complete timestamped, context-bound assignment snapshots and default ship-to comparison by client BU; retain exact values privately and report only the necessary preservation disposition and affected scope | Missing link/metadata, invalid/duplicate row, incomplete pages, or context mismatch before the first stage blocks preparation for approval. Missing, changed or incomparable evidence after processing blocks final verification while retaining actual results. Do not change an assignment, substitute a B2B mapping, infer no default from an error, or replay an import |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_cmksc_configuration_stage | Only verify_configuration_stage_fsm with native_supplier_po_enabled_staged_fsm | Authoritative local complete stage plan/original intent, exact current stage, approved immutable stage ZIP and successful terminal Core result, complete same-target stage before/after exports and actual previous-stage verification records; fresh routing/site references when final | Validate hashes, current project/Run Book/target/task, chronology and full eight-object schemas. Invoke the existing verifier for the stage's typed component: verify_cmksc_partner_property_state with native_supplier_site_fsm, verify_cmksc_fsm_account_state, verify_cmksc_fsm_ship_to_state or verify_cmksc_fsm_routing_state under the Enabled profile. Require exactly the intended addition and every prior row/unrelated object preserved. Account must be verified before mapping-stage preparation; the after-snapshot of each verified stage is provenance for the next, never evidence that later rows already exist. For routing, compare current Enabled native/public rule and exact active connection, require the confirmed saved Email recipient and same-provider primary method to match the approved intent if the staged Email variant was selected, require one exact site rule, fresh supplier-site payment values unchanged and B2B communication equal to the currently qualified CMK-enabled meaning/code. Do not infer that meaning from the old NONE value or mere rule status. Recheck all prior approved component intents against the final full export and compare initial-to-final expected union of stage additions with complete preservation. For explicit default ship-to preservation, require the original before snapshot bound to the first stage approval/result and the fresh after snapshot bound to the final routing result. Require the exact assignment comparison from read_cmksc_supplier_site_default_ship_to before claiming preservation. Intermediate stages return stage_verified only; complete requires every plan requirement, actual native result and final saved-state check, including upstream saved reference expectations, to pass | stage_verified with pending intents and safe next stage, or complete with all requirement outcomes and preservation evidence; actual process status remains distinct from readback | Any failed/partial/uncertain native result, differing field, missing row, changed prior row, absent payment/callback read or unverifiable stage linkage returns blocked; preserve partial effects, no automatic continuation or replay |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.STAGED_REFERENCES | decision | 601 | reference_lookup | qualified->CMKSC.STAGED_DESIGN;source_required->CMKSC.STAGED_SOURCE_REQUIRED;blocked->CMKSC.STAGED_ISSUES | CMKSC.STAGED_INPUT | stop | Only qualify_configuration_staged_fsm: execute qualify_cmksc_staged_supplier_po and the exact stage component resolver; routing additionally executes qualify_cmksc_enabled_supplier_po. Keep the complete plan and previous-stage verification prerequisites; no mutation |
| CMKSC.STAGED_PAYMENT | decision | 605 | reference_lookup | verified->CMKSC.STAGED_LOAD_READY;not_applicable->CMKSC.STAGED_LOAD_READY;blocked->CMKSC.STAGED_ISSUES | CMKSC.STAGED_PACKAGE | stop | Only prepared_import after loader_ready stage package: for enabled_po_routing execute read_cmksc_supplier_site_payment_state then apply the payment predicates in Staged Supplier PO Design. If the plan explicitly requires preserving the default ship-to, execute read_cmksc_supplier_site_default_ship_to for the first staged package before its preview. Retain the bound first snapshot for all remaining stages without recapturing it. Return verified when all applicable checks have fresh bound passing observations. Other stage kinds return not_applicable without GET when no first-stage preservation check applies. A required read failure or mismatched payment field blocks the current stage, never returns not_applicable |
| CMKSC.STAGED_VERIFY_STATE | decision | 608 | reference_lookup | stage_verified->CMKSC.STAGED_STAGE_VERIFIED;complete->CMKSC.STAGED_VERIFIED;blocked->CMKSC.STAGED_ISSUES | CMKSC.STAGED_VERIFY_INPUT | stop | Only verify_configuration_stage_fsm: for routing refresh read_cmksc_supplier_site_payment_state and declared current connection/routing references. For an explicit default ship-to preservation requirement, also execute read_cmksc_supplier_site_default_ship_to for the final routing comparison. Then execute verify_cmksc_configuration_stage. Preserve every completed and pending requirement; no setup write |

## First Customer Account Property Reference Profile

Select native_customer_account_first_create_fsm before qualification for an
explicit new customer/account messaging-property row. This profile uses the
existing fifteen-column native mapping and FSM execution route, with independent
master references and full native collision/readback evidence. A zero-row
customer/account projection in the native baseline is allowed; it never means
the customer or account is missing. No existing property, private property API,
dummy row, context row or first successful import is an identity prerequisite.
The represented-account native_customer_account_fsm profile remains unchanged.

The invoking Run Book supplies the explicit business selection, create intent
and completed native artifacts. Current customer/account/provider identities
are authoritative only after the following current Core GET joins. For a
composition, qualify this property component independently; success does not
qualify other requested BU/site/location/routing components or erase upstream
saved-state differences.

| Field | Value Source | Requirement |
|---|---|---|
| PartnerKey1 | customer.PartyId | Required verified target party identity, not CustomerNumber |
| PartnerKey2 | account.CustomerAccountId | Required verified target account identity, not AccountNumber |
| PartnerTypeCode | lookups.CustomerRoleCode | Required current enabled/effective customer role |
| PartnerId | request.PartnerId | Required explicit nonblank partner identifier within existing field limits |
| PartnerIdTypeCode | lookups.PartnerIdTypeCode | Required current code for the explicitly selected identifier type |
| ServiceProviderName | provider.ServiceProviderName | Required verified saved provider name |
| SPUserDefined | provider.UserDefined | Required current stored Y value, not a converted UI boolean |
| CustomerNumber | customer.PartyNumber | Required exact business number retained as text |
| CustomerAccountNumber | account.AccountNumber | Required exact business number retained as text |
| DvmGroup | request.DvmGroup | Optional supplied value under its existing field/design rules; unspecified becomes empty |
| ApplPartnerCode | empty | No customer application-partner code inferred from supplier mapping |
| PartnerKey3 | empty | This bounded profile requires explicit omission of customer BU |
| SupplierNumber | empty | Supplier field is inapplicable |
| VendorSiteCode | empty | Supplier field is inapplicable |
| ProcurementBU | empty | Supplier field is inapplicable |

These columns reuse Partner Key and Field Contract. Oracle's
[26D add-customer-properties guide](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faclm/how-do-i-add-customer-b2b-properties-for-my-documents.html)
establishes first-time creation as product behavior, not FSM acceptance.
The latest available topic verified was 26D; its 27A URL was unavailable.
The older [25D partner-key dictionary](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/25d/oedsc/cmkpartnerproperties-8177.html)
is relationship background, not release qualification. Current public master
joins and native field/type compatibility remain mandatory. The current
[26D account-site reference](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-customeraccountsiteslov-get.html)
and [current Sales organization reference](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-get.html) qualify the independent
identity reads below. No new setup REST write is declared.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| qualify_cmksc_first_customer_account | Only native_customer_account_first_create_fsm before preparation and again at immutable validation; independent qualification may run without a template | Exact selected CustomerNumber and AccountNumber, current configured target/project/Run Book; no native property key or association supplied | Through the existing Core REST client first GET /crmRestApi/resources/11.13.18.05/hubOrganizations/describe; require readable PartyId,PartyNumber,Status and queryable PartyNumber. GET that collection with q=PartyNumber='<escaped selected customer number>';fields=PartyId,PartyNumber,Status;onlyData=false;limit=25;offset=0 and all pages. Double embedded quotes in string literals and let Core encode parameters once. Then GET /fscmRestApi/resources/11.13.18.05/customerAccountSitesLOV/describe; require readable PartyNumber,AccountNumber,CustomerAccountId and queryable PartyNumber. GET that collection with q=PartyNumber='<escaped verified PartyNumber>';fields=PartyNumber,AccountNumber,CustomerAccountId;onlyData=true;limit=100;offset=0 and all pages. Use the existing metadata-qualified b2bCustomersLOV exact-number and selected-parent b2bCustomerAccountsLOV finder contracts to cross-check the selected customer/account identities; obtain their exact root filtered catalog bindings before resource describes as declared in Customer Document Assignment Assessment | Active public organization tuple, complete same-customer account projections, exact customer LOV tuple and complete customer-scoped account finder response | Require one exact active PartyNumber with positive precision-18 PartyId, retained separately from its business number. Coalesce repeated identical site projections of PartyNumber,AccountNumber,CustomerAccountId; conflicting number-to-ID or ID-to-number pairs block. Select the explicitly requested AccountNumber under that verified PartyNumber and require positive precision-18 CustomerAccountId. Cross-check customer LOV CustomerId/CustomerNumber with PartyId/PartyNumber and account finder CustomerAccountId/CustomerAccount with the verified account under that exact selected customer. Preserve business strings and leading zeros; never assume numbers equal IDs. No native customer/account association is required. Empty or incomplete account-site coverage is a reference-coverage blocker, not proof the account does not exist. These joins do not qualify bill-to/ship-to purposes or a BU | Verified customer.PartyId/PartyNumber and account.CustomerAccountId/AccountNumber with target/principal/scope/time/descriptor and response fingerprints; no proposed row, setup write or native acceptance | Missing, inactive, wrong-parent, ambiguous, inconsistent, unauthorized or incomplete references block precisely; no existing-property witness, fabricated ID, alternate customer, guessed resource or master write |
| qualify_cmksc_first_customer_property | Only selected first-create profile standalone or its component in configuration composition | Qualified independent master tuple, explicit partner fields, current target/Run Book, supplied complete native configuration and provider baselines | Execute qualify_cmksc_first_customer_account. Reuse qualify_cmksc_native_account_provider_type for the exact existing Service Provider, stored flag and role/type lookups and the existing resolve_simplified_feature_state. Consume the invoking workflow's full completed exact-task native exports; this resolver never exports or calls b2bCustomerPartnerProperties. At final stage consume the separately approved genuine header-only template and immutable preparation evidence | Exact fifteen-column/type profile, complete partner namespace and provider-type scope, current qualified codes, field bindings and target-bound artifact fingerprints | Apply First Customer Account Property Inputs and First Customer Account Native Collision Rules. Require same-target completed full no-criteria safe export, all eight object schemas/rows and compatible current fifteen-column mapping. A valid empty namespace or no customer/account witness is clear when the independent references and all conflict checks pass. Missing/partial/filtered export cannot prove absence. Missing baseline returns source_required after available independent findings; missing template at intake does not make an existing customer missing. Native acceptance, template readiness and saved-state verification remain separate | qualified immutable first-create reference/collision evidence or exact blocked/source_required findings; no submission or blanket component readiness | Scope/type/field/identity/collision/metadata/privilege failure blocks. Preserve independent passed checks; no dummy rows, implicit update, private-collection lookup, template POST, guessed ZIP or approval waiver |

## First Customer Account Native Collision Rules

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Complete scope and keys | Validate every native customer row's selected-customer business-number/key consistency against the live tuple; a selected customer/account number with different native keys is a metadata/integrity conflict, not an update opportunity. No matching row is valid. Block any existing same customer/account/provider/stored-flag/customer-role scope, regardless of partner identifier. Retain exact numeric key and business-number checks independently | Before preparation and final validation | |
| Alternate and cross-customer conflicts | Apply the existing conservative alternate tuple PartnerId,PartnerIdTypeCode,PartnerKey1,PartnerKey2,PartnerKey3,PartnerTypeCode across the complete namespace, plus same provider/stored-flag/PartnerId/PartnerIdTypeCode on a different customer. Blank numeric CSV cells are null scope only; never equate null with zero or missing data. Do not infer a database/importer key from this policy | Before preparation and final validation | |
| Unrelated associations | Existing rows for other verified scopes/providers do not supply identity for this create. Preserve them and all other seven native objects; no copied context row or deletion is permitted | First-create package | |
| Native readback | Require exact approved row/hash, successful bound Core result and fresh full same-target before/after exports. Before has no intended scope/key; after has exactly one new intended row. Compare all fifteen cells including approved blanks, all prior partner rows as a multiset, all other seven object rows/headers/types and original provider/master references. Missing/multiple/different row, changed prior data, incomplete evidence or failed/partial processing blocks verification. No property REST ID or business-message success is inferred | verify_first_customer_account_property_fsm or post_import_verify with this profile | verify_cmksc_partner_property_state |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FIRST_PROPERTY_REFERENCES | decision | 501 | reference_lookup | qualified->CMKSC.FIRST_PROPERTY_DESIGN;source_required->CMKSC.FIRST_PROPERTY_SOURCE_REQUIRED;blocked->CMKSC.FIRST_PROPERTY_ISSUES | CMKSC.FIRST_PROPERTY_INPUT | stop | Execute qualify_cmksc_first_customer_property through its independent master, current provider/code/feature and complete native collision contracts. No setup write or export submission |
