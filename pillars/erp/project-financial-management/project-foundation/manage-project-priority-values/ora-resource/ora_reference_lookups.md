# Project Priority Reference Lookups

## Channel-specific authority

The fixed-parent and complete-code resolvers below apply to both REST and FSM
creation and maintenance. Comparison exports never supply resolved business input values.
Native preparation selects its schema source before acquisition: use the
successful populated baseline by default, or an explicitly selected fresh
header-only template. Both use shared.setup-export.task-level-export: verify task,
target environment, lookupType=PJF_PROJECT_PRIORITY_CODE, mode=edit, both native
member headers/order and ASM row mappings. Preserve the selected source's exact ASM bytes and
one populated parent member from an independently acquired native setup-data
baseline. Preserve its exact bytes for code operations; parent-only operations
change only explicitly requested allowed parent cells. Reconcile its parent controls and complete code business state with
the independent Apps Common reads below; mismatch or incomplete state blocks.
Schema provenance establishes shape, not persistence. Oracle's documented FSM
merge rules permit updating an existing record by unchanged identity. That does
not establish field-specific null, audit or saved-state behavior. Apply the
Native customer-code clear contract only to its listed fields; other native
clears remain held. All completed configurations need independent readback. Missing/changed selected-source evidence blocks FSM; it does
not change these resolvers or select a different execution route.

## Native acquisition evidence

### Schema-source selection

| Selected mode | Required sources | Evidence and result |
|---|---|---|
| Baseline schema, normal FSM preparation | Fresh exact-task populated data export acquired through Task Level Export's data workflow, plus independent complete same-target Apps Common state | Require owner exit zero and recognized successful resolved status, process/target/task binding and original ZIP hash. Use --schema-from-baseline with --baseline; no template acquisition is required. Validate exactly one EXPORT and TASK_CSV_SERVICE metadata value, unique nonblank environment/release, exact schema and completed ASM. Reconcile the existing extensible parent and complete codes before using the original baseline ASM and parent bytes |
| Explicit header-only template | Fresh exact-task header-only template and independently acquired populated baseline, plus complete Apps Common state | Use --template with --baseline; require successful owner outcomes for both sources, subject only to the bounded explicit template-status exception below. Match target/release and preserve the template ASM |
| Source mode or artifact changes | New proposal with selected mode, original process identities, source hashes and current references | Invalidate prior preview/approval and re-evaluate all applicable checks. Never silently switch mode in response to an unresolved export |

The populated baseline supplies native schema and preservation state, never
requested business values or inferred defaults. A manual counterpart comparison
export cannot supply it. Codex retains acquisition evidence from the public owner
separately from the offline preparer's schema_source fingerprint. A local
COMPLETED metadata value does not prove a successful owner outcome. In baseline
mode an unused template's unknown outcome remains recorded as unknown and is
not overridden; it is not an input to the newly selected proposal. A failed,
incomplete or unknown baseline owner outcome blocks both modes.

| Observation | Interpretation | Required handling |
|---|---|---|
| Owner exit zero and recognized successful resolved status; exact native validation also passes | Acquisition prerequisite satisfied for that bound artifact | Retain binding, raw and resolved status, actual provenance and artifact hash; continue remaining task and Loader checks |
| Raw result StatusCode absent but owner resolves a successful outcome | Raw absence and owner resolution are different evidence | Retain both and the owner's actual resolution provenance; never invent StatusSource |
| Required source has ProcessCompletedFlag true, result rows absent, downloaded ASM COMPLETED, owner status unknown or exit nonzero | Completed acquisition process with unresolved owner outcome; not a proven failed or successful FSM import | Stop native preparation/import readiness for this proposal. Reconcile only the original bound process through Task Level Export's public result workflow |
| Result remains unresolved after supported same-process reconciliation | Export-owner outcome contract remains unsatisfied | Report the acquisition owner and exact missing result contract. Do not start another export, change exporter or infer success from ASM. Without an explicit applicable task-rule waiver, stop |
| User explicitly requests continued use of the specific completed template despite its missing result status | A narrowly scoped task-rule exception may permit native processing; the exporter outcome remains unresolved | Apply the bounded exception below through the public Data Loader workflow. Preserve unknown/nonzero evidence and mark only the affected acquisition check overridden; never report exporter success |
| Owner reports failure or incomplete process | Actual owner result remains authoritative | Preserve the reported result and use its documented log/status recovery; no task-local outcome override |

Native validation independently requires exactly one ASM ProcessStatus=COMPLETED
in the populated baseline and any selected template. A valid artifact alone never
satisfies the owner-outcome requirement or authorizes an exception. Keep server export ProcessId separate from ASM
placeholder identifiers and from any later Data Loader/FSM import identifiers.
Use get_setup_task_csv_export_result.py with the known process, template-only
mode for templates and an output under the original bound project directory.
Omitting template-only changes the resource, not the outcome. A lower-level CLI
exit zero with unknown status also fails this task's acquisition requirement.
The offline preparer's acquisition_outcome establishes no owner result.
No task-local exporter, framework-function call or status reconciliation is
permitted. Acquisition success does not approve import or establish persistence.

### Bounded template-status exception

The public Data Loader task-rule workflow permits an explicit user waiver; see
core/data-loader/references/task-rule-registry-execution.md. This task recognizes
that workflow only for native_acquisition.template.owner_status when all of the
following facts are verified: the original bound template process completed,
its result status is absent rather than an explicit failure, its FileContent
ZIP passes every exact-task/environment/release/scope/schema check, and an
independently acquired populated baseline has a successful owner outcome and
passes reconciliation with complete current reference reads. Retain the exact
template hash, process identity, original owner exit/status and the user's
specific waiver reason. The waiver neither resolves nor repairs the exporter.

Do not solicit a general waiver as routine recovery. Honor an existing explicit
instruction only for its identical artifact, target and scope. A changed artifact
or target needs a new decision. Failed/incomplete exports, invalid artifacts,
missing execution owners, policy-prohibited writes and other failed checks do
not qualify for this exception. DFF, explicit REST route and unqualified native-null holds remain unchanged.

Use the documented persistent Data Loader session with
--allow-readiness-override only after that explicit waiver. Evaluate all checks;
record the owning reference resource as overridden with the original finding
and exact waiver reason, while retaining successful results for its other
checks. Dependent design/execution gates consume this qualified exception and
must not demand separate waivers for the same missing template status. Keep the
original issue visible in the owner's immutable preview and normal submission
approval; a task-rule waiver does not authorize upload/import. Without a qualified
exception the normal stop remains in force. Runtime must not edit these rules,
fabricate a successful node outcome, skip validation or replay an old approval.

Data Loader Task Hook evaluates the captured nativeSources/records; it must not
reopen source files. The same complete lookup snapshot proves absent create
identities or exact customer update identities and detects Meaning conflicts.
Creation never becomes an implicit update. Explicit native updates merge only
requested non-key values into reconciled native rows. Parent-only operations
emit the changed fixed parent and a header-only child member; code operations
preserve the native parent. Exclude no-op rows, and emit no package for a fully
satisfied request. No deletion, key replacement or unrequested child replay.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_project_priority_parent | Validated create or update request; refresh immediately before submission | Fixed LookupType PJF_PROJECT_PRIORITY_CODE; selected authorized environment | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_PROJECT_PRIORITY_CODE through core.fusion-api.apps-common.lookups and core.fusion-api.rest-api-client | LookupType, Meaning, Description, ModuleId, CustomizationLevel, RestAccessSecured, CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin, links | Exactly the requested parent; CustomizationLevel E; authenticated successful response in the selected target; use the task-owned authenticated execution preflight; returned metadata does not prove mutation permission | Verified parent identity, extensibility, active language and access state; canonical same-origin link retained only transiently | Missing, wrong, ambiguous or inaccessible parent stops planning; never create the parent or relax security |
| find_project_priority_codes | After parent/schema validation; refresh before the selected write and independently after submission or an uncertain response | Verified fixed parent and active language; code operations also supply exact normalized LookupCode and requested code Meaning; parent-only operations request an unfiltered preservation baseline | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_PROJECT_PRIORITY_CODE/child/lookupCodes; follow complete same-origin pagination; code verification also follows returned same-origin item self links with GET | LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag, CreatedBy, LastUpdatedBy, LastUpdateDate, links; pagination count, limit, offset and hasMore | Read every page to hasMore=false. Code operations classify exact case-sensitive code identity and different-code Meaning collisions. An existing eligible customer code is already configured only when all supplied fields and normalized create defaults match its reconciled native cells; omitted optional fields are preserved. Missing/protected ownership or pending DFF intent blocks this create no-op classification. Parent-only operations preserve all rows without looking for a requested code or comparing parent Meaning to child Meaning. Independent verification compares requested effects and preserved values | Complete current collection and protected baseline; code operations additionally return exact code match/absence and label collisions; parent operations return complete code-preservation evidence | Code operations require zero matches for an absent create, one exactly matching eligible customer identity for a read-only create no-op, or one exact existing update target. Existing differing create values require explicit update intent. Parent operations require no child target and may preserve a verified empty collection. Duplicate identities, failed reads or incomplete pagination stop every operation; failed reads are never absence |
| resolve_project_priority_update_schema | After parent validation on standard update only; create/update_dff skip this standard-field schema check | Verified parent, requested update fields, authorized target and language context | GET /fscmRestApi/resources/11.13.18.05/standardLookups/describe through the unchanged shared REST client | Resources.standardLookups.children.lookupCodes item actions and attributes: name, type, mandatory, updatable, maxLength and precision | For changed requested fields require writable metadata consistent with the managed standard-field allowlist; item PATCH is required only for an explicitly selected REST update, not for native FSM. Complete matching state needs no write capability; configuration restrictions and immutable identity still win over generic metadata | Target schema readiness and sanitized validation facts; no DFF or translation write permission inferred | Missing required metadata or incompatible changed fields stop update; absent PATCH stops only explicit REST execution; no automatic alternate route |
| resolve_project_priority_dff_metadata | DFF intent before all phases and refreshed before DFF action | Configured target and requested/current segment labels/context codes | GET /fscmRestApi/resources/11.13.18.05/standardLookups/describe through core.fusion-api.rest-api-client; select children.lookupCodes.children.lookupsDFF; follow actual polymorphic describe references and LVVO___FLEX_Context returned links/finder; paginate options | API name/title, writable/mandatory/type, maxLength, FND_ACFF_MaximumLength, FND_ACFF_SegmentName, FND_ACFF_IsGlobal, FND_ACFF_ValueSetInfo, context discriminator and enabled context codes | Exact API name or unique title; stricter deployed length; supported text format-only contract; exact enabled FND_LOOKUP_VALUES_B context | Actual base/context schemas, complete contexts and disclosed field mapping | Unknown, ambiguous, inaccessible or unsupported contract stops whole request before base writes |
| find_project_priority_dff_state | DFF-bearing existing code and independent verification | Verified parent, exact code and returned item/child links | GET returned lookup-code item/child links with expand=lookupsDFF through core.fusion-api.rest-api-client; follow complete returned same-origin child pagination and item self links | Complete deployed DFF values, contexts, identity, links and base/ownership fields | Exactly one complete DFF item per existing requested code, no duplicate identity or missing page | Current child state and exact same-origin item link retained transiently | Zero or multiple children, failed/incomplete reads stop DFF proposal; absent new base returns deferred until independently verified |
| resolve_project_priority_parent_schema | Parent operations after fixed-parent resolution | Configured target, fixed LookupType and requested parent fields | GET /fscmRestApi/resources/11.13.18.05/standardLookups/describe through core.fusion-api.apps-common.lookups and its public REST client | Resources.standardLookups attributes with name/type/updatable/mandatory/nullable/maxLength/precision, and item actions | Use the parent resource, not children.lookupCodes. Require writable string metadata and actual length for changed allowed fields; parent PATCH is required only for explicit REST. Explicit nullable evidence is required for a Description clear; native parent Description uses its separate qualified contract below. Complete matching state needs no mutation capability | Actual describe envelope with selected environment and aware capture time; validated changed fields | Missing, ambiguous, wrong-resource or incompatible evidence blocks a changed parent proposal; no guessed schema or change to Module/configuration level |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_project_priority_native_package | FSM preparation at DESIGN after complete live parent/code checks | Selected baseline-schema or explicit template mode, independent populated setup-data baseline, complete same-target Apps Common snapshot and validated business request; owning acquisition workflow evidence establishes provenance and freshness | Apply the schema-source selection and acquisition tables above. Task-local preparer requires exact task/environment/release/headers/ASM row mapping, one extensible parent, matching parent business controls and complete code business state; code create preserves parent bytes and emits absent codes only; explicit update preserves parent bytes and every unrequested native target cell, emits changed customer rows only and rejects unresolved null clears; parent-only updates preserve all nonrequested parent cells and emit a header-only child member. Complete matching requests emit no ZIP. Compare actual captured nativeSources at Task Hook without reopening the source | Original selected-source ZIP and process binding, schema_source kind/hash/release/ASM hash, baseline/package hashes, existing parent with only an explicit parent delta, changed child count, exact cell changes and mapping provenance; template fields are null when no template was selected; not approval or saved-state proof | Missing, incomplete, wrong-target, drifted or conflicting required-source evidence blocks the complete package; no parent synthesis, dropped business intent, implicit create-as-update or deletion |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| PJFPR.PARENT | Invoke resolve_project_priority_parent only; require owning workflow preflight before any external call |
| PJFPR.CODES | Invoke find_project_priority_codes only; reuse the complete read for this request's identity classification, never a stale collection for pre-submit or verification |
| Pagination | Follow same-origin returned next links or documented limit/offset progression until hasMore=false. Repeated pages, missing continuation, duplicate identities or page failure stop the read. Stop after 1,000 pages and report incomplete state; never infer absence from a truncated read |
| Resource identifiers | URL-encode any identifier; do not construct hash keys, interpolate untrusted filter text or follow an untrusted returned host |
| Parent security | AUTH or another visible security label alone does not prove write privilege; failure of authentication or authorization stops the action |
| Language consistency | Default to service-default when no language override is supplied or configured: omit Accept-Language on parent, schema, every page, item GET and POST/PATCH. For one resolved supported explicit tag, pass the same --header Accept-Language=<tag> to every shared-client invocation. Codex compares this context with the immutable approval before dispatch. A changed context or contradictory observed language stops the action; do not compare meanings across contexts. Missing project language needs no separate question |
| Protected state | Snapshot the parent and predefined HIGH, MEDIUM and LOW states for preservation checks; LastUpdatedBy=SEED_DATA_FROM_APPLICATION also identifies predefined data |
| Verification | Use fresh independent GETs, not the POST/PATCH response or cached pre-submit rows. Preserve comparison fields and record actual optional-field observations without treating them as universal defaults |
| Code update state | Read parent Meaning, Description, ModuleId, configuration, REST access and audit freshness; for every code also include Tag, CreatedBy, LastUpdatedBy and LastUpdateDate with all supported base fields. Require exactly one existing customer row and GET its returned self link. Canonicalize the complete baseline without opaque links; fresh pre-submit state must match the approved fingerprint unless the requested state is already satisfied |
| Code update preservation | Independent fresh parent and complete-code GETs compare the identity set, parent, all unrelated rows, every requested value and every omitted target base field. Only the target row audit freshness may change. Translation/DFF preservation is not inferred from base collection reads; report any separate child observations accurately |
| Source-linked text | A base Meaning/Description PATCH may propagate to source-linked translation rows and change their audit fields. Disclose this possibility; independent translation edits or unproven translation-preservation requirements remain gated |
| Update concurrency | For code or parent updates use If-Match only when the selected owning public workflow exposes a real server ETag for this exact item. Otherwise disclose fresh-read protection has a race window; never invent an ETag, claim atomic protection or substitute transport |
| Parent-only state | Resolve the same exact fixed parent and read the complete code collection as a preservation baseline. No LookupCode is requested, so do not classify missing child intent as a missing code. Bind parent snapshot and parent describe independently to the selected environment and aware capture times. Keep parent changes separate from code requests; an approved parent-only native request uses only the parent member |
| Parent preservation | Parent-only proposals preserve LookupType, ModuleId, CustomizationLevel, every code and each unrequested parent field. Capture parent/current-code fingerprints without opaque links. Fresh pre-dispatch reads must match; independent post-action reads must prove requested values and preserved state. Unreadable state after a security change remains unverified, never permission to reset security |
| Evidence | Keep sanitized resolver name, completeness, match counts and necessary business facts in the project record. Opaque URLs, internal IDs, ETags, payload bytes and credentials remain transient |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.PARENT | step | 40 | reference_lookup | matched->PJFPR.SCHEMA;failure->PJFPR.FAILED | PJFPR.DEFAULTS | stop | Every code or parent request; resolve_project_priority_parent |
| PJFPR.SCHEMA | step | 45 | reference_lookup | ready->PJFPR.PARENT_SCHEMA;not_applicable->PJFPR.PARENT_SCHEMA;failure->PJFPR.FAILED | PJFPR.PARENT | stop | Code update invokes resolve_project_priority_update_schema; other operations return not_applicable without a child-schema check |
| PJFPR.PARENT_SCHEMA | step | 47 | reference_lookup | resolved->PJFPR.CODES;not_applicable->PJFPR.CODES;failure->PJFPR.FAILED | PJFPR.SCHEMA | stop | Parent operations invoke resolve_project_priority_parent_schema; code operations return not_applicable without a parent-schema check |
| PJFPR.CODES | step | 50 | reference_lookup | resolved->PJFPR.DFF_META;failure->PJFPR.FAILED | PJFPR.PARENT_SCHEMA | stop | Every code or parent request invokes find_project_priority_codes; parent operations use the complete collection only for preservation |
| PJFPR.DFF_META | step | 52 | reference_lookup | resolved->PJFPR.DFF_STATE;not_applicable->PJFPR.DFF_STATE;failure->PJFPR.FAILED | PJFPR.CODES | stop | DFF intent invokes resolve_project_priority_dff_metadata; otherwise no external call |
| PJFPR.DFF_STATE | step | 54 | reference_lookup | resolved->PJFPR.DESIGN;deferred->PJFPR.DESIGN;not_applicable->PJFPR.DESIGN;failure->PJFPR.FAILED | PJFPR.DFF_META | stop | Existing DFF-bearing codes invoke find_project_priority_dff_state; new absent base defers item resolution until verified; no DFF intent is not_applicable |

# Deployed DFF workflow

## Intake and supported scope

Accept business labels only after a unique match to deployed writable segment
metadata. Carry normalized desired values in dff using exact API names; do not
guess names from labels. Read the named DFF resolvers in ora_reference_lookups.md.
Supported values are nonblank format-only text segments within the stricter
deployed length and enabled context selection. Do not hardcode a segment name,
length, context or value-set type. Unsupported types/LOVs, ambiguous labels,
missing metadata, null/blank DFF clears, switching an existing nonblank context,
translation writes and context definition/deployment stop before all writes.
Space-containing code DFF writes remain held until a supported item-link contract
is verified; never rename a code or strip DFF intent to evade a hold.

## Native customer-code clear contract

| Scope | Business fields | Native representation | Authority and conditions | Required verification |
|---|---|---|---|---|
| Existing customer code under the fixed standard lookup | Description, Tag, StartDateActive, EndDateActive, DisplaySequence | Empty cell in that existing native CSV column for an explicitly requested null delta | The task service delegates to the migration helper's task CSV transform, which selects setupHub XmlCSVAMImpl and CSVXmlTransform. The active transform marks root and accessor view objects for explicit XML null output before writing XML. Require the original successful same-task LookupWS ASM, exact native field/type lists and reconciled complete current customer state; use no foreign-importer sentinel | After terminal native import independently read each exact record and complete collection; verify requested values are empty and every omitted field, unrelated record and fixed parent is preserved |
| Already-empty customer optional | The same five fields, represented as empty text or null in complete current state | No write and no ZIP when no other delta remains | Normalize only the comparison copy; retain original native cells in preservation evidence | Complete matching state and no unintended side effects |
| Fixed extensible Project Priority parent | Description only, supplied as explicit null in update_lookup_type | Empty cell in the existing FND_APP_STANDARD_LOOKUP.Description column; copy all other reconciled parent cells and retain a header-only child member | Exact same-task LookupWS schema and original ASM required. Root explicit-null CSV/XML conversion and saved native import behavior qualified on release 11.13.27.01.0. Require writable nullable parent metadata, complete current state, normal acquisition and Data Loader approval; this contract does not cover Meaning, security, DFF or other scopes | Independently verify Description empty, all unrequested parent controls and every pre-existing code preserved; disclose concurrent changes and incomplete preservation checks |
| Unqualified scope | DFF segments or fields outside the separate customer-code and parent allowlists | No inferred native clear representation | Retain the relevant execution hold; an arbitrary column, sentinel or nullable describe attribute does not qualify a native import contract | Return the exact missing contract without dispatch |

Omitted business fields are copied from the independently reconciled native row;
they are not requests to clear. Explicit integer zero remains zero. Native date
clears use the same empty-cell mapping; nonempty dates keep their established
native format. This mapping changes no parent row, ASM, headers or importer.
Its source authority is the active task CSV conversion chain, not a blank export
or generic lookup-text upload format. Source-derived preparation is not proof of
field-specific saved-state behavior on a target release.

## Native DFF execution boundary

| Evidence | Supported conclusion | Required behavior |
|---|---|---|
| The selected native task schema contains parent and code members with no deployed DFF segment or child mapping | The current native contract does not establish how to import DFF values | Retain pending DFF intent and block dependent execution; do not invent a segment column, extend ASM, or treat metadata deployment as a value update |
| Deployed lookupsDFF metadata and an exposed child update operation | Segment resolution and offline proposal validation are available | Keep the selected write-route qualification until a supported owner satisfies it; metadata availability alone grants no execution route |
| A documented lookup-text upload format includes flexfield segments | That format belongs to a different importer | Do not substitute it for this task's native FSM workflow |

## Evidence and offline proposal

Before any base creation acquire genuine current deployed metadata and complete
lookup/DFF state through the named read-only resolvers. Resolve all prospective
new-record DFF values against metadata even though their item does not exist yet.
Use scripts/plan_priority_dff.py only for explicit update_dff after verified base.
The CLI accepts --request, --snapshot, --dff-evidence, --environment and --origin.
Use the configured Fusion origin, never an origin derived from a returned URL.
Inputs and stdout may contain protected state/opaque links: retain them only in
private transient storage. The planner performs no authentication or network
access and cannot prove freshness, authority, approval or saved-state success.

Snapshot contains environment, aware captured_at, exact parent, complete items,
hasMore=false; each requested existing row includes ownership fields and its
completely paginated lookupsDFF collection. Require exactly one child item.
DFF metadata evidence contains environment, captured_at, base describe attributes,
by_context describes keyed by actual context code, and complete contexts options.
Use the actual default and context-specific describes returned by Fusion.

Validate requested segments' writable flag, type, segment identity, mandatory
fields, configured lengths and format-only value-set metadata. Context options
must resolve once, be enabled and belong to FND_LOOKUP_VALUES_B. Context-specific
segments require the selected or verified current context. Compare required
values after merging requested global values with preserved applicable state;
never carry hidden values from an old context into a different one.

## Phased execution

Single-record automatic DFF create selects REST base creation then DFF; multiple
original records select FSM base creation then DFF. Explicit channel selection
remains authoritative and all-existing update_dff skips base creation. Selecting
native-package with DFF intent produces a base-only package with pending DFF
intent, never a claim that the ZIP implements all requested configuration.

Complete all validation and metadata prerequisites before the base action.
Never nest DFF objects in a base create or standard sparse update. After actual
base acceptance/terminal success independently verify exact base values and
preservation. Refresh deployed metadata and full DFF state, then construct the
explicit update_dff request. The local planner returns only changed values and
the exact returned same-origin DFF item link; it never invents a composite key.
A matching complete request is already configured and requires no write.

Apply the execution-route qualification in ora_design_enforcement.md before
any dependent base creation. The separate DFF public-client workflow and Fusion
child operation are known; the unresolved gate is policy-permitted write
ownership. Do not classify that gate as an unknown segment, missing Fusion API
or missing Task REST command. Task REST is not selected by this DFF workflow.
An exposed child operation or working transport does not supply a policy
exception, so unqualified dependent writes remain held.

After that prerequisite is satisfied, the declared owner must support the
metadata-validated minimal body and exact resolver-returned DFF item identity,
REST-Framework-Version 9, the same configured profile/language, current approval
and independent child readback. Use only its documented public workflow inputs;
no task HTTP/auth code, framework-function calls, guessed keys or mutation retries.

The authorization/preflight contract in ora_design_enforcement.md (Project Priority channel contracts) applies to each
phase. Preview exact target, code, before/after values, context/segment mapping,
normalized body and preservation scope. Obtain the owning workflow's exact
approval; previous base/FSM approval alone does not approve different DFF effects.
Reread current evidence immediately before dispatch and rebuild on drift.
Record sanitized once-only intent; delegate each approved update once. Require
HTTP 200 and independent item plus complete child readback. Compare requested
values and unrequested child/base/parent state. Base and DFF outcomes remain
separate; partial base success is PARTIALLY_CONFIGURED until DFF verification.

On denied access, failed/partial/unknown base or DFF outcome, stale metadata,
missing child or conflicting observations, stop dependent writes and preserve
known state. Never replay a base create after child failure, automatically
retry a mutation, switch writer, clear values or promise atomic rollback.
Reconcile through supported independent reads before a new approved correction.

## Public source contract

Native maintenance uses the existing task's exported CSV schema and Oracle's
documented FSM merge contract: unchanged identities can be updated; omitted
records are not deleted. Preserve all package members and the original formats.
These sources do not establish field-specific CSV blank-clear behavior.

- https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html
- https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html

The Standard Lookups lookupCodes resource and its lookupsDFF child expose the
separate base and DFF operations. Runtime segment availability comes from the
target's deployed describe, not a universal hardcoded schema.

- https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf.html
- https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf-lookups-dff.html

Parent operations use the separately documented standard-lookup resource.
Its generic writable schema does not waive the configuration-level restrictions:
Project Priority remains Extensible, so Module changes are excluded. REST access
business choices correspond to the published lookup-type access enum; retain
the mapping provenance and independently verify the actual target values.

- https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-patch.html
- https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-standardlookuptypes-standardlookuptypes_id-query-post.html
- https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/overview-of-lookups.html
