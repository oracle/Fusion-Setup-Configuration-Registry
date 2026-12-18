# Profile maintenance qualification

Single-profile Name/Description, Comments, Recommend As, date, processing-rule, compatible matching and separate audience, specific learning-item resource and automatic learning-item recommender updates have a bounded execution route
below. Other maintenance categories remain in development.
`scripts/recommendation_maintenance.py` provides local assessment, an exact
before/after proposal, stale-baseline detection and preservation verification.
It has no network, approval or submission capability. Its output must not be
used as approval or to bypass the bounded task validation for PATCH.

## Name and Description execution

The implementation route selects the existing active project/Run Book and
`CUSTOM_MANAGE_RECOMMENDATION_PROFILES`. This route permits one exact existing
profile and nonblank Name/Description changes, Comments set/explicit-clear,
resolved Recommend As, date, processing-rule or compatible matching changes,
through unchanged Core Data Loader. Stop Date explicit clearing is also supported. Supported child writes use the separate sections below. Other child writes,
other clears and status changes are not enabled. Bounded multi-profile updates use the separate Bounded bulk maintenance section below.

1. Resolve the exact ID/number using the declared Core GET reader. Capture all
   root settings, all four complete child collections, and complete nested
   `personListAttachment` collections. Retain actual identity and any returned
   ETag as evidence; never manufacture a version or unobserved nulls.
2. Run `recommendation_maintenance.assess` for the explicit business request.
   Confirm target, current administrator/loader access and current ADF_REST
   metadata. Preserve every setting omitted from the request.
3. Read the complete profile again. Use
   `recommendation_workbook.prepare_maintenance(schema, proposal, scope, current, output)`
   to write one sparse PATCH workbook through Core's existing writer. This calls
   `execution_request`, which rejects baseline/scope drift and all unsupported edits.
4. Start the normal Core load session. At REC-INPUT, call
   `validate_captured_update(record, proposal, scope, current)` on Core-retained
   rows with a fresh complete read. The rows must match the exact proposal,
   identity and correlation key. Follow all dependency/design nodes and display
   the immutable Core preview. Neither a hash nor a local passed result is approval.
5. The preview must disclose: baseline drift is checked, but Data Loader does
   not provide a verified atomic If-Match guarantee while a load is queued.
   This is the existing declared loader consistency model, not a security waiver
   or a claim that concurrent edits are prevented. If the business request
   requires atomic conflict rejection, this route cannot satisfy it and must stop.
6. Obtain normal exact-preview approval. Immediately before approving the
   pending Core load, repeat the exact baseline read/check. On drift discard the
   preview and reassess. Core owns capture, approval, upload, submission and
   monitoring; never send direct REST PATCH or override a rejected action.
7. Retain terminal loader receipts and independently read the same profile.
   Use `reconcile` to verify changed values and preserve all omitted settings and
   children. Report loader/persistence/processing separately. Do not automatically
   rerun processing, retry a write, or claim delivery. Unknown or partial outcomes
   require reconciliation before any further write.

The earlier development draft imposed server-side expected-version support as a
blanket prerequisite. That requirement exceeded the task's existing declared
baseline-check contract and is superseded for this bounded route. No backend
version field, header or stronger concurrency guarantee has been invented.

### Comments set and explicit clearing

Use `{"comments":"text"}` to set a comment, or `{"comments":{"clear":true}}`
to clear it. Only the latter maps to the source-supported loader `#NULL` marker.
Literal marker text, implicit blank/null and comments over 4000 characters are
rejected. Omission preserves the comment. Captured rows must match the exact
proposal, including the marker for a clear; a blank cell never substitutes.

Verify setting the comment first. Then obtain a new complete baseline and prepare
a separate clearing preview/approval. A successful clear requires readback null,
with every other setting and complete child collection unchanged. Backend source
supports this encoding; live Comments qualification remains pending until the
actual load and readback succeed. Never translate an error into success or retry
an uncertain write. The existing baseline-check concurrency disclosure applies.

## Qualification route

For explicitly requested maintenance implementation/qualification, retain the
active project and Run Book and select Core Data Loader metadata discovery only.
After environment identity and metadata privileges are checked, use Core
`generate_sample_dat.py wlfRecommendationProfiles --operation update
--output-dir <private-project-artifacts>/metadata` to obtain the current registered
root/child update metadata. The helper can regenerate metadata through the
advertised finder; it does not upload or initiate a load. Core owns authentication.
Do not inspect token caches or copy credentials. Record catalog, authentication,
transport and persistence failures separately. Never substitute direct REST
mutation, a browser or a different business object.

Metadata or a generated PATCH sample alone does not qualify maintenance. Before
enabling execution, establish which root fields the loader accepts for update,
the exact identity key, sparse omission semantics, write-time concurrency
protection, and per-profile results/reconciliation. A pre-submit GET comparison
detects earlier drift but does not prevent changes while an asynchronous load is
queued. Do not claim that the local fingerprint is a server concurrency token.
Missing write-time protection remains a limitation that cannot be changed by a
readiness boolean. The bounded route above reports that limitation explicitly.

## Local business contract

Use one exact existing profile number and ID, a complete baseline containing all
configured root fields and all four complete child collections, and the exact
environment/host/principal/Run Book/task scope. The baseline must contain every
configurable root key required by the module, even when its observed value is
null, and complete child collections. Do not fill unobserved fields with null.
No-op proposals are reported separately. Omission always preserves a setting.
Include `recommendationObjects` unchanged, and complete `personListAttachment`
collections under every criterion. Missing or paginated nested evidence blocks
assessment. Criteria with attachments cannot be removed or replaced by this route.

| Change key | Local input and validation |
| --- | --- |
| `name`, `description`, `comments` | Nonblank text; limits 250, 4000 and 4000 respectively; no loader delimiter/control characters |
| `recommendAs` | Resolved code: ORA_RECOM_SELF, ORA_RECOM_LEGAL, ORA_WLF_SECURITY or ORA_RECOM_CEO_OFFICE; live privilege/lookup checks still required |
| `startDate`, `stopDate` | YYYY-MM-DD with explicit `context.operationDate` and `context.timeZone`; new starts cannot be backdated, stop cannot precede the effective start |
| `processingRule` | `One time` or `Recurring`; no ESS schedule is submitted or inferred |
| `matching` | Map of the six existing business switch names to exact Yes/No; validate applicability against the effective recommender/resource configuration |
| `audience` | Explicit mode add/remove/replace and resolved `profileCriteria` business rows |
| `resources` | Explicit mode add/remove/replace and `resourceConfig` business rows |
| `recommenders` | Explicit mode add/remove/replace and `recommenderConfig` business rows; includes objective recommender codes |

An explicit `{"clear": true}` is accepted as local intent only for description,
comments and stopDate. Plain null/blank values are rejected. The local candidate
compiler encodes explicit clears as `#NULL`, based on inspected backend source;
target deployment behavior still requires qualification.

Collection changes use `{"mode":"add|remove|replace","rows":[...]}`. Rows use
the existing creation contract's resolved field names and exact IDs/codes, never
titles as identities. Add rejects existing business identities; remove rejects
missing identities; replace preserves unchanged baseline rows and their IDs.
Removing every required child, duplicate identities, unsupported person audiences
and incompatible resource/recommender combinations are rejected through the
existing contract. Nested attachment changes, profile-type conversion, priority,
status/cancellation and deletion are outside this implementation.

Structural edits are validated against the entire effective profile. Metadata
edits alone do not reapply creation-only eligibility constraints to an existing
profile. A live execution host must still qualify operation-specific dependencies,
current privileges and tenant-supported editability; local rules prove none of
these. All four readback child collections and omitted root settings must be
preserved. New child server IDs may be present in readback, but unchanged child
identities and fields must match their baseline. Timestamp representations compare
by instant; user-supplied dates use the explicit business timezone.

## CLI and integration surface

`recommendation_maintenance.py --input <private-json> --dry-run --action assess`
returns a local proposal. `--action plan` returns semantic sparse root/add/remove
operations and unresolved transport contracts. These are not loader rows, an
approved artifact, or an executable import. `--action batch` accepts a list of
requests, rejects repeated profile IDs/numbers and mixed scopes, and returns no
partial batch when any request is invalid.

`--action compile-candidate` emits sparse root PATCH rows as JSON for review,
with proposal and row fingerprints. It includes only the existing profile ID,
an import correlation key and changed values. Explicit clears use `#NULL`;
literal text equal to that reserved marker is rejected. Combined root/child edits
produce explicit child POST and DELETE candidate rows. DELETE requires an exact,
unique baseline `criteriaId`, `relationId` or `recommenderConfigId`, according to
the collection; it never uses a title or invents an ID. Unchanged child rows are
omitted. Child-only candidates include an identity-only parent PATCH row; never
invent a root edit. This follows the inspected batch construction, but acceptance
of the identity-only parent by the deployed profile endpoint remains unverified.
No-op requests are rejected.
Its result is marked
`unqualified_loader_candidate` with `executionEnabled: false`; it is not a DAT,
approved workbook, Core session input or permission to submit. It does not
enable PATCH in the task rule. Backend source supports staged omission and null
serialization, but source inspection alone cannot establish deployed parity,
profile-specific update permissions or write-time concurrency.

For embedded hosts, `check_current` rejects changed scope or baseline; `verify`
compares exact persistence; `reconcile` separates unknown/pending/failed/partial
load outcomes from a succeeded load with matching readback. It never retries,
authorizes resubmission or infers processing/delivery. Supplied hashes detect
accidental drift, not forgery or authorization. A trusted host must obtain the
baseline/evidence through the declared Core route at qualification time.

The local proposal binds the full baseline, scope and requested fields. A fresh
baseline comparison before execution must reject drift and require a new preview;
it never authorizes a write. After a future qualified load, compare changed values,
all omitted configurable root fields, identity and complete children. Only known
server audit metadata is excluded from the comparison. Report loader, persistence
and processing results separately; preserve uncertain outcomes without retry.

Execution for categories beyond the bounded metadata route remains disabled
until operation-specific task integration and qualification are complete.
At that point Core's retained immutable load session and approval are mandatory.
Do not reconstruct approval from a persisted proposal or fingerprint.

## Maintenance support boundaries

Candidate child rows are grounded in inspected source
and captured key metadata, but profile-specific action exclusions, deployed
atomicity and the child-only parent envelope still need qualification. The bounded child routes below permit controlled live qualification; objective and automatic resource-category changes remain candidate-only. Previously inspected metadata advertised `MERGE_DELETE` for
the root and children; this generic flag does not expose or override the backend's
per-REST-action exclusions. Do not enable task PATCH acceptance while
these contracts remain missing for those categories. The profile VO marks ObjectVersionNumber hidden
and read-only; its existence does not supply a usable expected-version input.

## Recommend As execution qualification

Use an explicitly selected business attribution, resolved through the existing
Core lookup route to a supported code. Apply the bounded preflight below; a
locally accepted code alone is insufficient. Never infer an attribution from
its list position.
Use the same sparse workbook, exact captured-row binding, separate Core preview
approval and fresh-baseline checks described above. Clearing Recommend As,
changing dataSecurityPrivilege, child writes and unrequested fields are prohibited.
The update changes profile attribution only; it does not grant privileges.
Verify the exact saved code and all omitted root settings, all four complete
child collections and nested attachments. Local integration enables a controlled
live qualification; deployed update acceptance remains unverified until that
load and independent readback succeed. No processing or delivery claim follows.

### Attribution applicability preflight

Oracle's current cumulative [Learning lookup documentation](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/extensible-lookups-for-oracle-learning.html)
identifies `ORA_WLF_RECOM_ATTR_LOOKUP` as the specialist's Recommend As choices,
including Legal Department. The current Talent Management documentation hub
links to cumulative documentation; this reference is not pinned to an older
quarterly release. Recheck it when maintaining this contract. This documentation
establishes the lookup's purpose, not a tenant user's effective authorization.

For this bounded maintenance route, applicability means all of the following:

1. The authenticated principal and environment match the active project and
   the administrator-access evidence. Accept an existing explicit administrator
   confirmation plus a successful Data Loader maintenance receipt for this same
   profile and principal in the current project. Record that evidence and its
   age; it is prior access evidence, not an assertion that grants cannot change.
   If the receipt cannot be tied to that principal, or access has changed, stop
   for current access evidence rather than substituting metadata access.
2. A fresh exact item read succeeds for the selected profile with complete
   preservation collections. Current resource describe metadata marks
   `recommendAs` updatable. The current registered ADF_REST loader schema exposes
   the field and validates the sparse captured update.
3. The current declared lookup returns exactly the requested supported code and
   meaning, with complete pagination. An omitted, ambiguous or rejected value
   blocks. This is lookup availability evidence, not a separate privilege check.
4. No known tenant policy, field restriction or authorization failure conflicts
   with the requested attribution. When an actual restriction is identified,
   record its source and require the corresponding evidence before preview.

These are FSCR's preflight acceptance criteria. Do not invent a Legal-specific
privilege or require an undefined principal-by-code authorization service.
The generic Role Access Check manifest supplies no such reader. Preflight does
not certify future write authorization: Fusion enforces it during the separately
approved load. A rejection remains a failure and must not be waived, replayed or
worked around. The sparse payload, fresh-baseline check, exact-preview approval
and independent preservation verification above remain mandatory.

## Dates and processing-rule execution

The bounded metadata route accepts Start Date, Stop Date, explicit Stop Date
clearing, and One time/Recurring updates. Use the same exact proposal, sparse
workbook, retained Core approval and complete baseline/preservation checks.
Confirm current registered metadata exposes each requested field as updatable
and resolve the processing rule through the declared Core lookup provider.
Do not infer field editability from a successful text-field update. Apply existing
administrator/loader preflight evidence and any actual tenant restrictions; do
not invent an additional scheduling-authorization service.

Capture explicit YYYY-MM-DD dates, the business time zone, and the current
operation date in that zone. Before preview and submission, if that local date
has changed, reassess and rebuild the preview. New Start Dates cannot be backdated;
Stop Date cannot precede the effective Start Date, including an unchanged baseline
start. Unchanged past starts may be retained. Rule-only updates preserve dates.
`{"stopDate":{"clear":true}}` alone maps to loader `#NULL`; blank/null or
literal marker input is rejected, and Start Date cannot be cleared. Omitting
a date preserves it. A same-value request is a no-op, not a reason to submit.

Verify saved timestamps by instant using the declared business time zone, the
exact saved rule code, and null after clearing Stop Date. Verify all omitted root
settings and complete child collections. Treat these as configuration updates:
changing Recurring does not submit an ESS schedule or prove future delivery.
Report any observed automatic processing separately; never add a processing job
or retry an uncertain update. No atomic queued-write guarantee is provided.
Local integration is complete; live acceptance for these fields still requires
a separately approved load and independent readback.

## Matching-switch execution

The bounded route supports the six business switches in `matching-controls.md`
for compatible automatic resource profiles only. Use explicit Yes/No values,
never clear a switch or convert profile type. Validate the complete effective
resource/recommender combination with the existing matching restrictions. Leave
unchanged switches and all children out of the sparse update.

Before workbook preparation, capture SITE Skills Enrichment through the declared
Core Profile Options reader. Pass `matching_evidence` to `execution_request`,
`prepare_maintenance` and `validate_captured_update`. Its environment equals
`scope.environment`, context is the entire exact maintenance scope, and
`unitFingerprint` equals the proposal fingerprint. The existing `qualify_site`
requires a complete enabled SITE read no more than five minutes old. The host
must obtain this evidence through Core, not manufacture it. Refresh it before
preview and immediately before submission alongside the baseline check. Missing,
stale, disabled or wrong-scope evidence blocks; do not change global options.

Check current field editability and registered loader schema, then use the normal
exact-preview approval. Verify each requested saved Y/N value, all omitted root
settings and all complete child collections. Persisted switches do not establish
actual synonym matching, recipient outcomes or delivery. No processing job is
added by this route. Live update acceptance remains pending until the selected
load and independent preservation readback succeed. Separate bounded child routes are described below.


## Audience execution

For an explicitly requested single-profile audience add/remove/replace, use the
existing project, Run Book, Core GET reader and Core Data Loader. Keep this change
separate from root, resource and recommender edits. Resolve the business audience
through REC-LOOKUPS, including [name resolution](name-resolution.md) and its
[existing user-group discovery and exact resolution route](../ora-resource/ora_reference_lookups.md#existing-user-group-discovery-for-creation-and-audience-maintenance)
for a named or explicitly delegated suitable group; require compatible effective
profile configuration and its applicable audience/objective prerequisites. No
person-list expansion, attachment mutation or new audience creation is selected.

Capture every root setting, all four complete child collections and nested
attachments. Confirm current administrator/loader access, registered ADF_REST
root/criteria fields, and current REST describe support for the selected child
create/delete action. Retain actual action restrictions when exposed; a generic
MERGE_DELETE registration is not proof that each deployed action succeeds.
Unavailable metadata or an explicit exclusion blocks the affected action. The
inspected loader source supports an identity-only parent PATCH and separate child
batch parts; deployed acceptance must be established by this controlled load and
readback, not asserted from source inspection. The existing fresh-baseline model
applies; atomic queued-write conflict rejection and all-or-nothing child changes
are not guaranteed.

1. Assess explicit audience mode and resolved business rows with `assess`.
   Retained rows keep their IDs and attachments. Removing all criteria, unknown
   removals, duplicates and removal of a criterion with attachments are rejected.
2. `execution_rows` calls the existing candidate compiler only for an audience-only
   proposal, after scope and full baseline checks. It emits an identity-only root
   PATCH, additions as profileCriteria POST, and removals as DELETE with the exact
   unique baseline criteriaId. Replacement emits all audience POST additions before
   DELETE removals so the input sequence never removes the last criterion. Exact
   captured validation binds this order; a previously approved delete-first file
   must not be reused. Deployed execution order remains a controlled live check,
   not an atomicity guarantee. No artificial root edit or unchanged child write
   is added. `execution_request` remains the root-metadata-only API.
3. Use `prepare_maintenance` with the current registered schema. It maps these
   rows through Core's unchanged workbook writer. At REC-INPUT use
   `validate_captured_update`, not the generic creation validator. Every retained
   populated row, action, identity, import key and value must exactly match the
   proposal. Resource/recommender/object/attachment injection is rejected.
4. Show the exact profile, existing/added/removed audiences, immutable artifact,
   action rows and concurrency/partial-outcome limits in the normal Core preview.
   Obtain human approval. Refresh baseline and applicable prerequisites before
   submitting the captured load; drift requires reassessment and a new preview.
5. Monitor the single accepted request and independently read the complete profile.
   `reconcile` requires the intended complete audience set, unique returned
   criteria IDs, retained child identities/attachments and every other setting
   unchanged. Preserve partial successes or uncertain outcomes without replay;
   do not claim removal succeeded merely because addition succeeded. Record each
   missing/mismatched criterion and the original request ID for reconciliation.

No automatic processing submission is added. Report any observed automatic job
separately. Audience configuration persistence does not establish membership,
recommendation generation or delivery. Qualify add, remove and replace as separate
approved cases with fresh baselines; success of one does not prove the others.


## Resources and recommenders execution

Use the Audience execution sequence and existing Core Data Loader route for exactly
one changed child collection per operation. Do not combine root edits or other
child edits in the same load. Current action metadata, registered fields, access,
complete fresh baseline and normal human exact-preview approval are required.

- Resources: only SPECIFIC profiles containing Learning Items are executable.
  Resolve each proposed existing item through the qualified Catalog reader at
  REC-LOOKUPS, including [Course title resolution](name-resolution.md) when supplied.
  Career Roles and automatic resource-category changes remain
  candidate-only. Use relationId for exact removals.
- Recommenders: only RESOURCE automatic Learning Items profiles and supported
  resource recommender codes are executable. Resolve current exact
  ORA_WLF_RECOM_CATEGORY values and effective configuration compatibility.
  For intended skill-gap recommenders require fresh complete SITE Skills
  Enrichment evidence bound to this proposal and scope. Objectives remain
  candidate-only. Use recommenderConfigId for exact removals.

`execution_rows` compiles the identity-only parent PATCH and selected collection
POST/DELETE rows. `prepare_maintenance` uses the unchanged Core workbook writer;
`validate_captured_update` binds every retained row, action, key and value to the
proposal. All additions precede removals. Do not use generic creation validation
for these maintenance rows. Removing the last required row, duplicate identities,
unknown removals and unrelated child/attachment writes are rejected.

Independent full readback must prove the complete intended set, unique returned
positive child IDs, retained identities and all omitted roots, four child
collections and nested attachments unchanged. Reconcile partial or uncertain
results without replay or automatic compensation. Input ordering is not deployed
ordering or batch atomicity evidence. Fresh baseline checks do not provide atomic
queued-write protection. No ESS submission is added and saved configuration does
not establish processing or delivery. Add/remove/replace each require separate
live evidence; local tests alone establish no live acceptance.

### Specific resource readback representation

For a SPECIFIC resource change only, when complete baseline recommendationObjects
rows equal resourceConfig exactly and complete post-load rows still equal
resourceConfig exactly, verify the intended resource delta and allow that same
representation delta. This is observed identity equality, not a claim about shared
backend tables. Retained fields and IDs, unique new IDs, exact intended membership
and all other settings must still pass. Nonmatching collections retain the strict
unchanged check. Never write recommendationObjects or infer generation/delivery.

## Bounded bulk maintenance

`assess_batch`, `batch_execution_rows`, `prepare_maintenance_batch` and
`validate_captured_batch_update` support two to ten independent profiles, each
within an individually enabled maintenance route. Require exact complete fresh
baselines for every selected profile, one environment/principal/Run Book/task,
unique IDs/numbers and unique import keys. Each profile retains its own bound
prerequisites. Extra, missing, duplicate or cross-linked captured rows fail.
Core owns the immutable whole-workbook preview and human approval. No excluded
category becomes enabled through a batch.

Qualify current per-profile actions/access before preview. Disclose every exact
change and non-atomic partial-outcome risk. Recheck all baselines before submitting;
any drift requires a new whole-batch preview. Correlate terminal line outcomes and
independent complete readbacks per profile using `reconcile_batch`; unknown
attribution remains unknown. Preserve successful results alongside failed/unknown
peers. Never replay the batch or compensate automatically. Live acceptance remains
pending a separately approved multi-profile check.
