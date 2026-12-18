# Project Numbering Reference Lookups

Before any selected REST read, apply the offering's
[REST query compatibility preflight](../../../references/rest-query-compatibility.md).
The active workflow selects core.fusion-api.rest-api-client and its target.
The framework qualification below resolves each selected owner's version policy
before acquisition. The task contributes read specifications and evaluates
returned evidence; it owns no HTTP, authentication or import adapter.

## Framework Qualification Before Acquisition

PJN.FRAMEWORK declares the query-free catalog reads below. After valid input,
run this qualification before the first native baseline or membership export,
including acquisition performed before the Loader Task Hook. Retain its receipt
when evaluating the task graph. A new independent saved-state acquisition phase
qualifies FSCM again before exporting; HCM is required only when that phase
performs a Project Unit or Business Unit reference read. Reuse a receipt only
within its unchanged acquisition phase, configured origin, authenticated profile
and API family. A historical export or another pod's catalog cannot supply it.

Resolve relative paths against the selected trusted profile's configured
restBaseUrl through the public standard Fusion REST workflow. The catalog GETs
send no business query and may omit the framework header to discover the server
default. Complete normal core authentication when needed; no pre-existing
version receipt is required for these explicitly declared discovery requests.
Apply the artifact/context preflight below before writing their evidence.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/ --method GET \
  --properties "${FUSION_PROPERTIES:?selected trusted profile}" \
  --output "${FSCM_VERSION_METADATA:?new project evidence path}"
```

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/ --method GET \
  --properties "${FUSION_PROPERTIES:?selected trusted profile}" \
  --output "${HCM_VERSION_METADATA:?new project evidence path}"
```

After qualification, pass the resolved family header on the declared reference
describe reads as shown below, and on all business pages in the same family.
The Lookup Execution Rules own selection and evidence validation; these command
forms do not choose a version or configure the separate FSM export adapter.

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/11.13.18.05/organizations/describe --method GET \
  --properties "${FUSION_PROPERTIES:?selected trusted profile}" \
  --header "REST-Framework-Version=${pjn_hcm_rest_framework_version:?qualified HCM reference version}" \
  --output "${HCM_REFERENCE_METADATA:?new project evidence path}"
```

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV/describe --method GET \
  --properties "${FUSION_PROPERTIES:?selected trusted profile}" \
  --header "REST-Framework-Version=${pjn_fscm_rest_framework_version:?qualified FSCM reference version}" \
  --output "${FSCM_REFERENCE_METADATA:?new project evidence path}"
```

The public [Oracle Common Features framework contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Setting_the_REST_Framework_Version.html)
documents default-version behavior and context-root capability discovery. The
[FSM export process contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-fscmrestapi-resources-11.13.18.05-setuptaskcsvexports-taskcode-child-setuptaskcsvexportprocess-processid-get.html)
includes the existing no-header GET form. These establish the protocol; the live
selected target's catalog establishes its actual default and supported versions.

## Local Lookups

The named authorities here are current, successful, target-bound outputs of the
declared export/reference workflows. Supplied business values and historical
samples are not those authorities.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_numbering_native_evidence | Before proposal preparation and on independent native readback | Fresh whole-task data export and selected native schema from shared.setup-export.task-level-export for ORA_PJF_CONFIGURE_PROJECT_NUMBERING; original successful owner receipts, target/release, metadata, files and hashes | Validate exact task/target, successful terminal acquisition, safe original package, both native headers and full row widths. Require populated parent/default state and complete requested-dimension and preservation coverage; template-only or scoped/partial data cannot establish absence | NativeSchema, parent row, default row, detail rows, acquisition/completeness evidence and baseline digest | Missing, failed, stale, wrong-target/task, changed or incomplete evidence blocks; use the owner's original process reconciliation route |
| find_numbering_configuration | Every change or comparison | Validated native baseline from inspect_numbering_native_evidence | Require one ORA_PJF_PROJECT_AUTO_NUMBERING.csv parent; preserve exact TableName key and resolve current SourceCode using the dimension mapping | Existing parent key, current Configure By and original parent bytes | Zero or multiple parent rows is an evidence/identity blocker, never permission to create another parent |
| find_numbering_details | Every change or comparison | Validated ORA_PJF_PROJECT_AUTO_NUMBERING_DETAIL.csv from inspect_numbering_native_evidence | Preserve all rows and dimensions. Match an override by exact SourceCode plus DeterminantName; identify the unique existing default using ORA_PJF_NONE and its baseline name. Count logical identities, distinguish an existing update from proven absence for create, and compare automatic pairs excluding the current row | Complete default/override baseline, exact native keys/names, current fields, pair conflicts and preservation digest | Ambiguous or incomplete baseline blocks; no row in a complete bound baseline establishes only that the requested configuration override is absent, not that its determinant does not exist |
| verify_numbering_bu_membership | Business Unit override after unique BU identity resolution | Fresh same-target PJF_CONFIGURE_PROJECT_ACCOUNTING_BUSINESS_FUNCTION data export acquired through shared.setup-export.task-level-export, including PJF_INSTALLATION.csv.Name and its current native metadata, plus the unique BU identity receipt | Match the canonical current-language BU name to one configured Project Accounting implementation row. Correlate any returned stable identifiers; a generic financial BU alone does not establish Projects membership. If names cannot be correlated uniquely, eligibility remains unverified | ProjectAccountingMembership, canonical name and membership evidence bound to the selected BU | Missing implementation rows leave membership unverified unless the owning receipt explicitly proves complete authoritative membership coverage. Failed/incomplete export or ambiguous identity correlation returns unavailable/incomplete/unverified, never a fabricated ineligible result |

## Live Lookups

Describe the selected resource first. Request full rows when a projection has not
been qualified. Escape query literals, pass parameters through the owning client,
and follow every page using returned offset plus returned limit until hasMore is
false. Missing/nonadvancing pagination, contradictory duplicate identities or
missing required fields is incomplete evidence. Reuse one completed receipt per
distinct reference and target/identity/date within a validation run.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_numbering_fscm_framework | After valid input, before any native acquisition or FSCM business GET; again for a new saved-state acquisition phase | Selected trusted project/environment, configured restBaseUrl, authenticated profile, acquisition phase and new evidence path | GET /fscmRestApi/resources/ through core.fusion-api.rest-api-client standard Fusion REST workflow; query-free capability discovery with the server default and no framework header | items[].version; exact release entry's adf:extension.defaultFrameworkVersion and adf:extension.allowedFrameworkVersions | Apply Framework Qualification Before Acquisition for release 11.13.18.05. Qualify the export owner's advertised default separately from any explicit reference-GET header. Retain configured-origin/profile/phase binding and original receipt | pjn_fscm_export_framework_version; pjn_fscm_rest_framework_version when a business reference is selected; catalog and policy evidence | Failed read gives PJN.LOOKUP_UNAVAILABLE. Missing, malformed, ambiguous, conflicting, wrong-family or wrong-context evidence gives PJN.LOOKUP_INCOMPLETE; unsupported governing adapter/header policy gives PJN.EXECUTION_UNSUPPORTED. No dependent export or business GET proceeds |
| resolve_numbering_hcm_framework | Before any Project Unit or Business Unit HCM reference GET in an acquisition phase; not required for a default-only, parent-only or Project Type-only request | Selected trusted project/environment, configured restBaseUrl, authenticated profile, acquisition phase and new evidence path | GET /hcmRestApi/resources/ through core.fusion-api.rest-api-client standard Fusion REST workflow; query-free capability discovery with the server default and no framework header | items[].version; exact release entry's adf:extension.defaultFrameworkVersion and adf:extension.allowedFrameworkVersions | Apply Framework Qualification Before Acquisition for release 11.13.18.05. Resolve a compatible explicit reference header from this HCM catalog and the selected owner policy. An FSCM receipt cannot qualify this family | pjn_hcm_rest_framework_version and original target/profile/phase-bound HCM catalog and policy evidence | Failed read gives PJN.LOOKUP_UNAVAILABLE. Missing, malformed, ambiguous, incompatible or wrong-context evidence gives PJN.LOOKUP_INCOMPLETE. No HCM describe, business GET or dependent row validation proceeds |
| resolve_numbering_project_unit | Project Unit override | Exact determinant_name, selected target/language and current Fusion evaluation date | GET /hcmRestApi/resources/11.13.18.05/organizations/describe, then GET /hcmRestApi/resources/11.13.18.05/organizations with onlyData=true, escaped q=Name='{name}' when queryable and complete pagination, through core.fusion-api.rest-api-client | OrganizationId, Name, ClassificationCode, EffectiveStartDate, EffectiveEndDate and returned Status; full classification/effective rows for the selected ID | Count distinct OrganizationId values after exact-name matching. Require a current-effective PRJ_PROJECT_UNIT classification, with inclusive date bounds in the workflow's Fusion date context. Do not substitute a department or a generic project organization; retain all selected-ID classifications before deciding eligibility | Target Project Unit identity, canonical Name, classification, effective-date and complete-scope receipt; Name becomes DeterminantName | Complete zero exact identities gives not found; multiple distinct eligible identities gives ambiguity; proven classification/date failure gives ineligible. Missing date alignment, scope or required fields remains unverified/incomplete and blocks the affected row |
| resolve_numbering_business_unit | Business Unit override | Exact determinant_name, target/language, current Fusion date and Project Accounting membership evidence | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV/describe, then GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV with onlyData=true and complete exact-name scope; GET /hcmRestApi/resources/11.13.18.05/organizations for the resolved identity's current name/effective rows through core.fusion-api.rest-api-client | BusinessUnitId, BusinessUnitName, returned ActiveFlag; OrganizationId, Name, EffectiveStartDate, EffectiveEndDate and classification context; verified PJF_INSTALLATION membership | Resolve one canonical BU identity and current-effective current-language name, then require verify_numbering_bu_membership. ActiveFlag alone is neither the numbering task's Projects-membership predicate nor a substitute for effective evidence. Do not impose another task's active-only filter | Target BU identity, canonical name, effective/name and Projects-membership receipts | Multiple uncorrelated candidates block as ambiguous or unverified as evidenced; complete authoritative no-match and proven membership/date failure remain distinct. No first-row selection and no generic-BU-only success |
| resolve_numbering_project_type | Project Type override | Exact determinant_name and selected target | GET /fscmRestApi/resources/11.13.18.05/projectTypesLOV/describe, then GET /fscmRestApi/resources/11.13.18.05/projectTypesLOV with onlyData=true and complete pagination through core.fusion-api.rest-api-client | ProjectTypeId, ProjectType and collection scope; retain returned dates as observations | Match exact ProjectType to one distinct ProjectTypeId across the completed collection. The native field is ProjectType, not ProjectTypeName. Add no Project Unit/BU date rule or extra active-date filter. If collection scope cannot cover the requested identity, reconcile with a fresh owning-task PJF_MANAGE_PROJECT_TYPES export whose identity coverage is established | Canonical ProjectType becomes DeterminantName; retain resolved ID only as reference evidence | Complete correctly scoped zero gives not found; distinct eligible duplicates give ambiguity. Restricted/partial/failed evidence is incomplete/unavailable, not a proven invalid type; conflicting native/REST evidence blocks |
| find_numbering_financial_candidate | Resulting Automatic row has a candidate | Exact unformatted Prefix plus exact Next Number, or Next Number alone when Prefix is empty; target and current baseline | GET /fscmRestApi/resources/11.13.18.05/projects/describe, then GET /fscmRestApi/resources/11.13.18.05/projects with onlyData=true and escaped q=ProjectNumber='{candidate}', through core.fusion-api.rest-api-client | ProjectId, ProjectNumber and returned scope/completeness evidence | A verified exact match with established financial-project scope is a conflict. Confirm that scope from the qualified resource contract or authoritative evidence; do not invent a returned category field. A zero visible result is not proof of absence across security scopes or templates. Unestablished scope follows the bounded supplemental-check disposition below | Verified financial candidate conflict, or explicit validation_status=deferred_to_fusion with checks Not assessed; never an invented all-project no-conflict result | Known exact financial conflict blocks. Unavailable or incomplete supplemental candidate coverage is disclosed and deferred to native service validation; identity, configuration pair, baseline and package gates are not deferred |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Acquisition version prerequisite | Complete the applicable declared framework resolvers before invoking a native export or reference GET. This is the acquisition preflight even when the enclosing manifest acquires its baseline before formal Loader task validation. A new independent readback phase reacquires FSCM capability evidence and preserves the export owner's default behavior; record its binding alongside the saved-state comparison |
| Catalog validation | Require a successful complete items array with exactly one entry whose version is 11.13.18.05. Require adf:extension.defaultFrameworkVersion and a nonempty adf:extension.allowedFrameworkVersions array. Accept positive JSON integers or decimal integer strings; reject booleans, fractions, empty/malformed values and conflicting release entries. Normalize for comparison and require the default to belong to the allowed set. Missing or inconsistent evidence is PJN.LOOKUP_INCOMPLETE; a failed request is PJN.LOOKUP_UNAVAILABLE |
| Independent FSM export policy | For shared.setup-export.task-level-export and its FSM engine, select their existing no-header/server-default behavior only after successful FSCM catalog qualification. Record the advertised default as pjn_fscm_export_framework_version; do not add a header option that the adapter does not expose. This applies to numbering, membership and fallback reference exports and subsequent status/result/enclosure reads. Select exact task-code acquisition and preserve the owner's request and response contract. A fixed header required by an actually governing owner that the export adapter cannot send is PJN.EXECUTION_UNSUPPORTED; never bypass it |
| Standard reference GET policy | For each required HCM/FSCM business-reference family, an explicitly governing fixed workflow policy remains authoritative: derive that version from the owner, verify it is allowed in that family's catalog and use it unchanged. Otherwise this task's preparatory lookup workflow prefers the advertised default when it supports the declared query grammar; if it does not, select the lowest advertised documented-compatible version that does. Expanded q expressions require framework version 2 or later under the offering preflight. No compatible evidenced version means PJN.LOOKUP_INCOMPLETE; do not weaken a filter or guess an undocumented version. Record separate pjn_hcm_rest_framework_version and pjn_fscm_rest_framework_version values as applicable |
| Header propagation and owner separation | Pass the resolved family-specific value through the core CLI's documented --header option on every reference describe, business GET and pagination request. Recheck the actual header against its receipt. The HCM receipt cannot qualify FSCM, and the explicit reference header does not configure the separate FSM exporter. Data Loader control/status/error reads retain the Loader's own fixed policy; do not substitute a discovered default for it |
| Run evidence | Retain the owner/client and policy source, selected environment and configured origin, authenticated profile binding without credentials, API family and release, acquisition phase/time, original catalog path and SHA-256, default/allowed versions, effective version, header present or deliberately absent, and unchanged query form. Bind the export's default-version receipt to its process and later readback evidence. A target/profile/policy change or known capability change invalidates the binding before another request |
| Failure boundary | Catalog failure, wrong family/target/profile, stale phase, missing fields, malformed versions or an unsupported owner/header policy stops dependent export/reference acquisition and marks dependent checks Not assessed. No proposal, ALREADY_MATCHES or saved-state success may bypass this gate. PJN-POL-001 supplemental candidate deferral cannot waive version, authentication or target qualification |
| Workflow context preflight | Before acquisition or output, bind the selected project, environment and authenticated profile to the owning workflow. Use its documented interface and repository-contained helper locations; reject caller-supplied helper paths, changed origins or silent profile defaults. REST reads and each pagination request retain that context through the owning client; do not forward credentials to a returned link or implement task-local HTTP/authentication |
| Artifact boundary preflight | Before the owning workflow reads or writes an artifact, resolve its complete path within the selected project's declared artifact/export root. Reject traversal, an escaping absolute path, symlink components or a linked destination, and require a new version or confirmed replacement. Validate workflow-generated filename components as single basenames before export, including environment and process identifiers; recheck containment before consuming the result. An unconstrained owner output option is not permission to leave the project |
| Native package inspection | Inspect the original ZIP without extracting or executing members. Require the expected native CSV and ASM metadata layout; reject absolute/traversing member names, links, encrypted or unreadable members and unexpected executable or macro-capable content. Never open customer documents with macros enabled. Retain only sanitized evidence references; authentication and its private cache remain wholly owned by the core workflow |
| Native baseline authority | Use the original whole-task data export, not REST child visibility alone, for cross-dimension state, default, create/update matching and preservation. Independent native readback uses a fresh post-operation export from the same owning workflow |
| Import name resolution | Migration resolves SourceCode and DeterminantName before alternate-key matching and can take the first returned identity. Required determinant identity and ambiguity checks must pass before import; no source-ID copying and no service deferral for these checks |
| Date and language context | Capture the current Fusion evaluation date, date/timezone authority and language once for a lookup. If current-effective identity cannot be established, report unverified eligibility. Do not silently substitute the host date or a different language |
| Zero, one or many | Only successful complete correctly scoped evidence establishes absence or uniqueness. Deduplicate repeated observations of one stable identity before counting. A configured override's absence does not imply determinant absence |
| Freshness | Acquire/reuse evidence within one validation run for the same target, authenticated identity, language and evaluation date. Known changes invalidate the proposal before immutable approval. The owning Loader's later approval continuation verifies retained artifact/context integrity rather than rerunning lookups or changing the approved bytes |
| Saved-state verification | After actual terminal success, independently export and compare default, parent dimension, all requested fields and all unrelated rows. REST parent/detail GETs may supplement that comparison but cannot replace complete native cross-dimension coverage |
| Required reference unavailable | Return the distinct task error and dependent Not assessed results; collect independent blockers. Do not invent a match, eligibility, ID, no-match result or new lookup route |

## Supplemental Candidate Validation Disposition

PJN-POL-001 applies only to the supplementary project-number existence read.
Use the declared read when available and reject a known exact conflict. If
security/scope or retrieval prevents a complete authoritative candidate check,
retain the exact supplied candidate, disclose the missing coverage and record
validation_status=deferred_to_fusion, blocking=false. The native import service
remains responsible for its own numbering validations. Preparation does not
certify a deferred candidate; accepted initiation remains in progress, and a
later requested result/readback must retain any native rejection or discrepancy.

This disposition does not waive a failed rule. It never applies to required
business input, determinant identity/ambiguity/eligibility, complete numbering
baseline, pair uniqueness, current native schema, selected operation support,
target/authentication, artifact integrity or the Loader's approval gates.

## Native FSM Contract

| Item | Contract |
|---|---|
| Acquisition | Complete resolve_numbering_fscm_framework before invoking shared.setup-export.task-level-export for ORA_PJF_CONFIGURE_PROJECT_NUMBERING, Project Foundation, Project Financial Management. Bind its qualified export-default policy receipt, successful owner outcome, target, task, release, original metadata and hashes. The full data baseline is required; a separate template is optional when that baseline supplies the verified current native schema |
| Native members | ORA_PJF_PROJECT_AUTO_NUMBERING.csv and ORA_PJF_PROJECT_AUTO_NUMBERING_DETAIL.csv with original ASM_SETUP_CSV_METADATA.xml. Preserve original formats and parent-before-detail metadata order |
| Reference-only exports | Project Accounting and other reference exports are validation evidence only. Do not merge their business-object members or metadata into the numbering import package |
| Parent header/key | TableName, SourceCode. For default or override detail updates without an explicit parent change, retain the original parent heading with zero data rows against the verified existing parent and exact TableName key. This preserves saved Configure By; never derive a parent data row from the default or override SourceCode |
| Explicit Configure By change | For a supported change_configure_by with current downstream-impact confirmation, include exactly one parent data row preserving the baseline TableName and setting SourceCode to the explicit target code. Supported targets are ORA_PJF_NONE, ORA_PJF_PROJ_UNIT, ORA_PJF_BU_UNIT and ORA_PJF_PROJ_TYPE. An already-matching target uses no parent data row. Never create or replace a missing parent |
| Parent-only or combined package | A parent-only change retains the original detail header with zero detail rows; it requests no determinant identity or new number. A combined parent/detail change includes the one confirmed parent row and all otherwise qualified requested detail rows in their own dimensions and order. Retain original ASM metadata and parent-before-detail ordering; never serialize unchanged default/override rows as a consequence of the basis change |
| Detail header/key | SourceCode, DeterminantName, MethodCode, NextAutomaticNumber, NumberType, PrefixValue. Use this complete CSV header order; match exact dimension and target name, preserving baseline key spelling and localization |
| Field mapping | For update_default, retain the existing ORA_PJF_NONE SourceCode and exact exported default DeterminantName. For an override, configure_by maps to its own detail SourceCode and canonical name to DeterminantName, independently of saved Configure By. Method maps to MethodCode; Next Number to NextAutomaticNumber; manual Type to NumberType; Prefix to PrefixValue. Native NextAutomaticNumber is long; preserve exact integer text |
| General default update | update_default reuses the unique existing default detail key/name and one complete six-column native detail row. Support valid same-method field edits, Manual Numeric/Alphanumeric Type changes, both Manual/Automatic Method transitions, and Automatic Prefix/Next updates. Build the effective final row using the owning input/defaulting rules; no direction, Type or value is hardcoded to a test example. Omit every unrelated row from the update payload and preserve it through baseline/readback comparison |
| Default empty-cell encoding | Serialize empty effective NumberType, PrefixValue and NextAutomaticNumber as empty cells in the complete default row, retaining every native column. This includes the required resets on Method change and an explicitly empty Automatic default Prefix. Omitted values are first preserved or reset by the defaulting rules, not silently serialized as clears. Explicit null/special-null and omitted native columns remain outside this encoding contract |
| Ordinary override create/update | Prepare new overrides and existing-row updates in every supported dimension from the verified schema and complete baseline. Both Method transitions, Manual Type changes and Automatic Prefix/Next edits use the complete six-column detail row and the owning input/defaulting rules. Reuse the exact existing logical key for update; a transition does not become create. Preserve parent/default and unrequested fields/rows |
| Mixed-dimension details | Override creates and updates, including Method transitions, may combine Project Type, Business Unit and Project Unit SourceCode values in one package, including inactive dimensions. Match each row by SourceCode plus DeterminantName and apply that dimension's required lookups. Use a header-only parent and original metadata; retain input order and all rows. A dimension mismatch alone requires neither a parent change nor an inactive-dimension waiver |
| Active basis | Saving an override for another dimension does not activate that dimension. The saved or explicitly confirmed requested Configure By selects the applicable numbering basis, with the existing default fallback. None selects the existing default only. Use the complete baseline plus requested row changes to disclose existing/requested rows becoming applicable or inactive |
| Empty values on create | A new Manual row has empty PrefixValue and NextAutomaticNumber; a new Automatic row has empty NumberType and may have empty PrefixValue. These creation values do not qualify a clear of an existing nonempty field |
| Override empty-cell encoding | Serialize the complete effective row with empty PrefixValue and NextAutomaticNumber on a change to Manual and empty NumberType on a change to Automatic. The customer's conditional Type or Next Number is required. An explicitly empty Automatic PrefixValue clears it for Project Unit, Business Unit and Project Type. Preserve omitted fields before serialization; empty cells are not omitted columns or an explicit null marker |
| Exact integer transport | Serialize NextAutomaticNumber as the exact integer text validated by the input resource, including zero, negative and 18-digit values; use no floating-point conversion or formatting. The common native detail field is long with precision 18 and scale 0. No additional positive-only or increasing-only rule is established; ordinary pair/candidate checks still apply |
| Separate operation limits | Explicit null/special-null encodings, omitted native columns and clears outside the stated complete-row empty-cell contract remain held with PJN.OPERATION_UNQUALIFIED. Qualified default/override Method transitions, Automatic Prefix clears and valid integer boundaries do not require an operation-scope waiver |
| Batch contract | Validate every requested item and distinct reference before one immutable package, regardless of dimension; reject duplicate SourceCode plus DeterminantName keys and conflicting automatic pairs. Preserve the parent unless an explicit supported change passes the design confirmation gate. Keep all requested active/inactive details together. No silent valid-row subset or dimension-by-dimension parent switching. Report actual per-row/partial outcomes and reconcile before any correction; no atomic rollback promise |
| Completion | Data Loader owns preparation, Task Hook, approval, submission and later selected status work. A fresh independent native export proves exact business values and preservation; a successful preview or initiation alone does not |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJN.FRAMEWORK | step | 15 | reference_lookup | resolved->PJN.LOOKUPS;issues->PJN.ISSUES | PJN.INPUT | stop | Run resolve_numbering_fscm_framework before native acquisition or FSCM business reads and resolve_numbering_hcm_framework when Project Unit or Business Unit reference reads are required. Bind the export default and explicit lookup-header policies to their own family, target/profile and acquisition phase. Failed or incomplete qualification stops before dependent acquisition |
| PJN.LOOKUPS | step | 20 | reference_lookup | resolved->PJN.DEPENDENCIES;issues->PJN.ISSUES | PJN.FRAMEWORK | stop | Require the applicable qualified framework receipts, inspect the declared native evidence, then resolve required determinant identities and applicable reads with their explicit family headers. Supplemental candidate deferral is resolved with an explicit disposition; required missing/ambiguous evidence returns issues |
