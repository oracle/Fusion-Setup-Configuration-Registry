# Evidence boundaries

Reviewed 2026-11-10. The exact task uses the fixed EXM_MIS_INDUSTRY_CODE
lookup, the generic financials lookup edit UI and its shared FSM service.
Code create and export-backed updates are source-backed operations. Physical
delete, lookup-type changes and independent DFF/translation authoring are outside
this workbook's scope. This is an intake/serializer boundary, not a statement
that other Fusion workflows lack those capabilities.

| Source ID | Reviewed source | Authority |
|---|---|---|
| SRC-TASK | SetupTaskSD.xml, EXM_MANAGE_MIS_INDUSTRY_CODES parameters | Exact type edit routing |
| SRC-BO | SetupTaskBusinessObjectSD.xml, SetupBusinessObjectSD.xml and SetupBOReferenceAttributeSD.xml | Exact task membership, service, portable scope and reference keys |
| SRC-IMPORT | appsLookupServiceAMImpl.java, importData/exportData | SetCode resolution, missing-set row warning/removal, create/update through readXML, separate commits |
| SRC-AM | Service appsLookupServiceAM.xml | LookupGeneric1 and SetIdLookupVO wiring |
| SRC-VO | Service LookupGenericVO.xml | Four-part key, entity ownership, module projection and translation accessor |
| SRC-EO | LookupGenericEO.xml | Requiredness, limits, defaults, uniqueness and date validators |
| SRC-EO-JAVA | LookupGenericEOImpl.java | Customization restrictions and setters |
| SRC-UI | ManageGenericLookupTF.xml, SearchGenericLookups.jsff and PageDef | Required fields, reference-set LOV, fixed-type edit controls |
| SRC-MIS-TRANSLATION-EO | LookupGenericTranslationEO.xml | Framework-owned language identity and refresh default |
| SRC-MIS-TL-ASSOCIATION | LookupGenericEOToTranslationEO.xml | Owned parent/language mapping |
| SRC-MIS-FSM-TEXT-UPDATE | Importer, owned translation accessor and translation EO | Preserve source-language groups for export-backed text edits |

Detailed source locations and captured source remain in the private project
evidence register. Internal links, hostnames, source excerpts, environment values
and classification banners are not part of the distributable task.

Oracle's verified published Financials documentation is 26D. The 27A release
index was unavailable at review time. Read-only development-environment evidence
reported a newer release; it does not establish deployment parity or live import
success. No create/update/import campaign is claimed by this static build.

Public references:

- [26D Financials](https://docs.oracle.com/en/cloud/saas/financials/26d/)
- [Mapping Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html): MIS feed transaction codes and separate mapping-rule setup.
- [Generic lookups GET](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html): exact type/view and returned child links.
- [Reference sets GET](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidsets-get.html): SetCode, SetId, SetName and pagination.

Language verification uses the documented installed-language service in the
translation policy. Its older documentation and framework API are explicit
limitations; verify exact newer-release availability and current metadata at use.

An empty current-data export is not evidence that codes do not exist. The
export filter and separate live lookup population must be reconciled. Never
reconstruct an existing export-omitted row or silently treat it as a create.

The [metadata sequence contract](metadata-sequence-evidence.md) records the
source-reviewed export-local ordering policy: SRC-MIS-FSM-SEQUENCE-PRODUCER,
SRC-MIS-FSM-SEQUENCE-CONSUMER and SRC-MIS-LOOKUP-XML-GROUPS. It retains strict
task/schema checks and requires independent historical-run qualification.
