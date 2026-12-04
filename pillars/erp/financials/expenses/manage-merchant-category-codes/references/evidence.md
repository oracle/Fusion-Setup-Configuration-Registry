# Evidence and scope

Reviewed 2026-11-04. Oracle's published Financials index is 26D; the attempted
27A Expenses index was unavailable. Exact 26D Help and Common REST pages were
reviewed. Source is SOURCE-SNAPSHOT-a832b44f25f2, accessed through
`ade codesearch` on the developer-supplied VM and its matching central checkout.
The two available ADE view files were not readable; central source was used.
These source contracts do not assert deployment parity or successful imports.

| Source ID | Exact source | Reviewed authority |
|---|---|---|
| SRC-RELEASE | https://docs.oracle.com/en/cloud/saas/financials/26d/ | Published product release index |
| SRC-HELP | https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html | Preconfigured ORA_EXM_MCC_CODES; distinct from the task parameter |
| SRC-TASK | fusionapps/fin/fun/db/data/FinFunShared/SetupTaskSD.xml, EXM_MANAGE_MERCHANT_CATEGORY_CODES | ManageGenericLookupTF, mode=edit, lookupType=EXM_MERCHANT_CATEGORY_CODE |
| SRC-BO | fusionapps/fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml, exact task; SetupBusinessObjectSD.xml, FUN_APP_GENERIC_LOOKUP; SetupBOReferenceAttributeSD.xml, FUN_APP_GENERIC_LOOKUP | FSM service membership, file/node paths, reference key registration; no reference existence inferred |
| SRC-UI | fusionapps/fin/components/financialCommon/fun/appsLookups/ui/public_html/WEB-INF/oracle/apps/financials/commonModules/appsLookups/ui/flow/ManageGenericLookupTF.xml and GenericEditFlow.xml; ui/public_html/oracle/apps/financials/commonModules/appsLookups/ui/page/SearchGenericLookups.jsff; ui/adfmsrc/oracle/apps/financials/commonModules/appsLookups/ui/page/SearchGenericLookupsPageDef.xml | Exact type edit routing, disabled type creation, required code/set/meaning, SetId dropdown, Enabled Y/N and code field bindings |
| SRC-UI-AM | fusionapps/fin/components/financialCommon/fun/appsLookups/model/src/oracle/apps/financials/commonModules/appsLookups/lookupService/applicationModule/appsLookupServiceAMImpl.java, initGenericLookupType1 | Exact type criterion; module-descendant search is a different task path |
| SRC-IMPORT | fusionapps/fin/components/financialCommon/fun/appsLookups/appsLookupsService/src/oracle/apps/financials/commonModules/appsLookups/appsLookupService/applicationModule/appsLookupServiceAMImpl.java, exportData/importData | Customer-modified-only export filter; SetCode resolution; missing-set row removal/warning; readXML create/update; no atomic rollback inferred |
| SRC-AM | Same service applicationModule/appsLookupServiceAM.xml | LookupGeneric1 and SetIdLookupVO wiring |
| SRC-VO | Same service view/LookupGenericVO.xml | LookupGenericEO mapping, type/code/view/set identity, SetCode derivation and export selection; exported ModuleId projects ApplTaxonomyPEO joined by the exact parent type's ModuleId (Where and association, lines 45–54 and 86–103; attributes 237–255). See module-export-projection.json for source hash and narrow comparison scope. |
| SRC-SET-VO | Same service view/SetIdLookupVO.xml | FND_SETID_SETS_VL exact SetCode criterion |
| SRC-EO | fusionapps/fin/components/financialCommon/fun/appsLookups/model/src/oracle/apps/financials/commonModules/appsLookups/model/entity/LookupGenericEO.xml | Code/type 30, meaning 80, description 240, tag 150; Y/N and default Y; refresh flag default N and required; code/meaning uniqueness; date order |
| SRC-EO-JAVA | Same entity/LookupGenericEOImpl.java | UI customization checks on enabled/date/tag; service AM bypass is not administrator permission |
| SRC-REST-TYPE | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html | Paginated exact type read, returned child links; expanded code DFF exposes full identity |
| SRC-REST-SET | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidsets-get.html | Destination SetCode/SetId/SetName and collection pagination |
| SRC-MCC-SEEDED-REST-LIVE | Controlled nonproduction qualification, 2026-11-06; sealed workbook/export/raw GET/Describe, separately approved core PATCHes, full readback and reopened UI | One untouched seeded code: seven-field update and exact inverse including four original nulls; independent KO/US, unique US projection, full business/DFF/TL preservation; zero new rows; audit history remains modified |
| SRC-MCC-PARENT-REST-LIVE | Controlled nonproduction qualification, 2026-11-06; parent workbook, complete raw capture/Describe, separately approved core PATCHes, full readback and reopened UI | Existing fixed-parent Meaning/Description update and original-value restoration; independent KO/US, unique US projection; all code/DFF/TL and other parent business state preserved; no other locale or inherited-text qualification |

## Observed development evidence

SRC-MCC-FSM-TEXT-UPDATE (reviewed 2026-11-09): the existing task importer
`appsLookupServiceAMImpl.importData` reads the owned LookupGeneric view tree;
the service AM links LookupGenericTranslationVO, whose entity-backed writable
Meaning/Description map to LookupGenericTranslationEO and its existing owned
parent/language association. ADE CodeSearch located the importer and direct
matching central source reads corroborated the mapping. No restricted source
excerpts are distributed here. The existing native translation CSV provides
explicit retained language identities. The guarded operational rule is in
export-backed-text-updates.md. Complete literal fixture readback tests verify
candidate expectations, not deployment behavior. The Run 1 failure demonstrated
an overly broad local packaging guard; no failed server update was observed.
Actual source-group persistence must be qualified by fresh governed import
readback. This evidence does not extend the seeded or parent REST language scope.

Additional review on 2026-11-05 qualified new-code framework translations:
LookupGenericTranslationEO.xml (SHA-256
`c317e51d7f9631f4622f26029f5090da9e8a3d003c148479d07b9bbbb4aa8a86`)
and LookupGenericEOToTranslationEO.xml (SHA-256
`ea034d46e59b5078c081c5f13a7cf0459145154b98ce9a84a0787a583c76ae5d`)
establish owned parent keys plus Language, required SourceLang and refresh N.
Source IDs: SRC-MCC-TRANSLATION-EO and SRC-MCC-TL-ASSOCIATION.
SRC-MCC-OA-MLS is the [archived OAEntityImpl API](https://docs.oracle.com/cd/E39540_01/fa_apirefs.1111/e22562/oracle/apps/fnd/applcore/oaext/model/OAEntityImpl.html),
which describes creation for the installed-language population and default text
mapping. This is 11g framework documentation, not current deployment proof.
SRC-MCC-INSTALLED-LANGUAGES is the [26C installed-language endpoint](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-languages-views-installedlanguage-get.html).
Equivalent 26D/27A topic URLs were unavailable during latest-release checking;
that topic gap is explicit. Actual environment languages are refreshed at run
time, never shipped as fixed options. The limited SourceLang predicate and fresh
post-import qualification requirement are in generated-translations.json.

The selected nonproduction environment's fresh template ProcessId was
300105452827158 and current-data export ProcessId was 300105452835874.
Both returned FileContent, all four CSVs and task metadata. The current export
was header-only, consistent with the source's customer-modified filter.
Read-only destination calls independently found the task type, 14 codes and
317 reference sets. The UI confirmed the exact type, Extension configuration
level, fields and reference-set LOV, including customer sets. A new empty
row was inspected and cancelled; no configuration was saved or imported.
The historical transcript records these observations. The restart removed the
temporary workspace containing the original raw packages, reads and screenshots;
they have not been recovered. These observations cannot substitute for fresh
live evidence or qualify a newly bound test campaign.

## Operation boundaries

Create: source-backed existing-type code creation with explicit required
identity/meaning and refresh default; no live candidate import was run here.
Update/end-date: source-backed readXML fields, subject to complete selected-row
preservation, permissions and date validation. Untouched seeded-code imports
are outside this skill's supported FSM CSV scope; see SRC-FSM-SEEDED-SCOPE below.
This does not assert that every seed-origin UI edit is impossible. Physical delete,
independent translation authoring and DFF authoring are outside this intake.
Existing-parent labels use the separate guarded route described below.

The developer test suite and packaging checks establish local contracts only.
Live creation, updates, end dating and post-import reconciliation require an
approved nonproduction campaign through the co-shipped Data Loader contract.

## Untouched seeded-code scope

SRC-FSM-SEEDED-SCOPE is Oracle's [Export and Import CSV File Packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html).
On 2026-11-06, the canonical [Applications Common index](https://docs.oracle.com/en/cloud/saas/applications-common/)
still selected 26D. The FSM guidance excludes seeded data from CSV export/import.
Untouched seeded-code CSV imports are therefore outside the supported FSM scope;
complete REST reads alone do not establish a task-specific import exception.

## Historical withdrawn REST qualification

The separate seeded-code and lookup-type REST stages were removed in v0.4.0
to comply with current Data Loader routing. The following is historical evidence
only. It does not declare an available route or authorize a future PATCH.

The existing code EO maps EnabledFlag, dates, DisplaySequence and Tag to base
columns; labels delegate through OAEntityImpl and the translation entity. ADE
FPH source review of LookupGenericTranslationEOImpl found generated accessors,
not the framework's propagation implementation. Do not claim that source proves
translation fanout. Direct source reads use the selected ADE logical view when
available; a matching central read-only source tree was used for the missing
translation file. Indexed results do not imply an unread logical-view file exists.

Fresh current Generic Lookups Describe advertises parent and code PATCH; code
dates are native type=date, EnabledFlag length 1, Tag length 150, Meaning 80 and
Description 240. The withdrawn stage required current Describe anew for every prepared field.
Translation child item actions advertise GET only; there is no direct translation
PATCH route. Preparation records a bounded text expectation only for independently
translated rows with a unique observed Meaning/Description projection. Live
readback must qualify that expectation; inherited and ambiguous translations block.

The current 26D [metadata guide](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html)
documents Describe contracts and Accept-Language for metadata labels. It does
not establish business write-language control. The 26D parent PATCH page was
indexed but unavailable to the documentation reader; current live Describe is
the executable field/action contract, not an inferred public example. The prior
DisplaySequence qualification alone does not qualify broader text or field behavior.

The later SRC-MCC-SEEDED-REST-LIVE qualification independently exercised all seven
code fields and their exact restoration, including original-null Description,
EndDateActive, DisplaySequence and Tag. SRC-MCC-PARENT-REST-LIVE separately
exercised parent Meaning/Description and exact restoration. Both cycles passed
full raw API reconciliation and reopened UI checks. Final complete protected
business state matched the original across parent, sets, all codes, translations
and DFFs, with no new rows. Final FSM export preserved prior business rows and
now included the modified seed records with restored business values; newly
exported rows are not new physical rows.

Each invocation in these two later qualification cycles passed a fresh same-process check with a sixty-second
reserve. Qualification used project-only controllers and explicit one-time user
instructions for exact-state revalidation after approval, including audit and
hypermedia equality except captured_at and exact Describe. That exception is not
a standing runtime approval policy or permission to bypass ordinary review.
Earlier expiry-blocked attempts and the historical sequence timing deviation remain
recorded separately. This is bounded independent-US language coverage, not a
full current-version 186-case FSM campaign, other-locale qualification or clearance
of unrelated sibling audit findings. The original environment data and operational
artifacts were lost with the temporary workspace at restart. Transcript recovery
preserves the reported historical outcomes, not their missing native evidence.
No historical approval or campaign result transfers to the reconstructed bundle.

## Restart recovery revision 0.3.5

The functional descriptor, protocol bridge, prior manifest text and approved
metadata-sequence reference were recovered with their recorded source hashes.
Other available task files were reconstructed from completed source changes.
The lower contract runtime and its generic tests use the available Builder asset
preimages plus recorded task patches, and require fresh regression validation.
The missing workbook, compiled registry, test catalog and registration files are
regenerated. Their new bundle hashes require a fresh campaign and review.
This recovery introduces no new business operation or approval authority.

The reviewed SRC-VO filter uses LAST_UPDATED_BY, not CREATED_BY, to exclude
untouched seed rows. Customer-modified, export-backed rows are a distinct case:
their actual retained export values, translation/DFF preservation and ordinary
field permissions remain mandatory. Do not label every seed-origin code as
unsupported, alter audit values to force export inclusion, or make a preliminary
UI change to bypass the supported scope. This is a scope clarification of the
existing missing-row guard, not new live qualification or a runtime change.
