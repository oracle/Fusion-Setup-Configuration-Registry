# Evidence and publication boundaries

The exact task is EXM_MANAGE_DETAIL_TRANSACTION_CODES. Its task routing uses
the shared lookup search UI in the Expenses module, rather than a fixed-type
edit invocation. The seeded product-code type is EXM_MC_PRODUCT_CODE. Custom
product-code types require explicit business scope; the broad module export
also includes unrelated setups.

| Source ID | Reviewed component | Supported claims |
|---|---|---|
| SRC-CODE-00 | Setup task seed for the exact task | EXM/APPLICATION search mode and task-flow identity |
| SRC-CODE-01, SRC-CODE-02, SRC-CODE-03 | Task/business-object/reference-attribute metadata | Exact FSM object, portable scope and reference keys |
| SRC-CODE-04, SRC-CODE-05 | Lookup service AM implementation and definition | Export filtering, type/code import, SetCode resolution, missing-set warnings and separate commits |
| SRC-CODE-06, SRC-CODE-07, SRC-CODE-08 | Code VO, entity and Java setters | Complete identity, limits, defaults, uniqueness, dates and seed/configuration restrictions, including Tag |
| SRC-CODE-09, SRC-CODE-10, SRC-CODE-15 | Task-flow, search page and bindings | UI field groups, selection controls and required markers |
| SRC-CODE-11, SRC-CODE-12, SRC-CODE-13, SRC-CODE-16 | Type VO/entity and Java | Type identity, module ownership, uppercase name, labels and user-level create defaults |
| SRC-CODE-14 | Reference-set resolver | SetCode to SetId mapping |
| SRC-CODE-17, SRC-CODE-18, SRC-CODE-19 | Owned code/type translation metadata | Parent and language ownership, preservation boundaries |
| SRC-UI | Read-only exact-task walkthrough | Visible existing fields, unsaved new-code row and LOVs; canceled without saving |

Exact internal source locations, captured code and environment values remain
in the private project evidence register. This task ships no internal URLs,
hostnames, classification banners, source excerpts or customer setup exports.
The starter workbook contains no environment data. Environment-generated
workbooks remain project artifacts.

Oracle Financials 26D was the newest accessible published documentation at
authoring review; the 27A index was unavailable. The development export reported
a newer release. That does not prove deployment parity or live qualification.

- [Financials 26D documentation](https://docs.oracle.com/en/cloud/saas/financials/26d/index.html)
- [Corporate card mapping rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html): lookup and downstream mapping responsibilities.
- [Generic lookup reads](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html): identity, module, configuration, pagination and returned child links.
- [Reference set reads](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidsets-get.html): exact portable set codes and identities.

Recheck the latest published release and exact environment schema at use.
Untouched seeded rows may be omitted by the export filter. An empty or missing
export row cannot establish code absence or permit reconstruction of an update.

## Code-only execution scope

The current Applications Common index resolves to 26D; the 27A index remained
unavailable at this revision. Oracle's [CSV export/import guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
excludes seeded data and requires unused CSV members to retain their headers.
Seeded lookup-type label changes cannot be recovered by synthesizing an omitted
FSM row. A separate PATCH stage is outside this task's declared Data Loader
route. Following the requested code-only scope, the workbook accepts codes in
existing types and rejects all lookup-type mutations. Source metadata for type
imports/defaults remains historical product evidence, not permission for this
workflow to author parent rows. Read-only lookup-type validation remains required.

## Generated translations and installed-language evidence

The reviewed code EO extends `OAEntityImpl`; its owned translation association
joins LookupType, LookupCode, ViewApplicationId and SetId. The reviewed
translation EO has SHA-256
`c317e51d7f9631f4622f26029f5090da9e8a3d003c148479d07b9bbbb4aa8a86`.
The exact shared association has SHA-256
`ea034d46e59b5078c081c5f13a7cf0459145154b98ce9a84a0787a583c76ae5d`.
`SRC-PC-TL-ASSOCIATION` identifies that reviewed shared component, not another
task's runtime or environment data.

`SRC-PC-OA-MLS` is the archived public Applications Core framework reference
linked by [the policy](generated-translations.json). It describes translated
entity creation and installed-language access. It supports the anticipated
owned-row model together with the current EO/association; it does not prove
current deployed import behavior.

`SRC-PC-INSTALLED-LANGUAGES` is the public installed-language GET contract
linked by the same policy. On 2026-11-13 the current Applications Common index
resolved to 26D, while the 26D/27A operation pages were unavailable. The usable
operation reference is 26C; the framework API is archived 11g. Those gaps remain
explicit. Read the current destination through the declared core BOSS client;
never copy a language list from these examples or another task. Fresh exported
rows after an approved import must independently qualify the expectation.

## CREATE ModuleId export projection

`SRC-CODE-06` (`LookupGenericVO.xml`, SHA-256
`91acb893c58a87031fb453df2df668ea2626b3c2da50a29184fa33316fa6c3bf`)
selects `ApplTaxonomyPEO.MODULE_ID`, joins a code to its exact lookup type/view,
then joins that type's ModuleId to the taxonomy entity. The ModuleId
ViewAttribute uses `ApplTaxonomyPEO` (SelectList/Where and EntityUsage, lines
25–27, 45–52, 86–103 and 251–255). This qualifies only the anticipated export
value of a newly created code: the exact fresh selected parent's ModuleId.
It is not an authored create field or a generic blank-to-value exemption.
The field-scoped [projection policy](module-export-projection.json) is hashed
into sealed verification plans. Readback retains the blank candidate value,
expected and actual projected values, source ID and reason. Blank/wrong actual
ModuleId fails; updates preserve the existing exported value exactly.

## CREATE computed UpdateStartDate export projection

`SRC-CODE-06` and `SRC-CODE-07` mark `UpdateStartDate` nonpersistent and
nonupdateable. `SRC-CODE-08` (`LookupGenericEOImpl.java`, SHA-256
`9dd22bb91fbbf391ec562e95e894f7ce5e4c51006d5ff80216c4a007d43190ec`)
implements the getter by calling `updateStartDate()` (lines 454–456).
For the exact task's `appsLookupServiceAM` root, `skipValidationFromJava`
returns false and the method's outer else returns true (lines 977–1054).
`SRC-CODE-05` declares that service AM and its code VO. This qualifies a
computed export permission flag; it does not set `StartDateActive` or authorize
an implementor to author the control column.

The separate [source-bound policy](start-date-export-projection.json) permits
only CREATE postimages to expect literal `true`, while the submitted control
remains blank. Updates also submit blank but preserve the captured baseline
control in expected readback. Both projection policy files contribute to one
deterministic combined policy digest. A wrong field/value, missing policy,
duplicate/incomplete field pair or changed digest fails closed. No unexpected
row receives an exception. Existing failed reports and approval seals remain
historical evidence; changing this policy cannot qualify an old sealed run.
