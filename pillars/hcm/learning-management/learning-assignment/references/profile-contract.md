# Profile lifecycle and audience contract

For scheduled Events, apply [the Event creation restrictions](event-create-contract.md)
with the administrator workflow: Once only and a specific Required deadline.

Read [sources and evidence limits](sources.md). These are Learning consumer
business rules, evaluated after Core captures the source and before a preview.
The current deployed schema is authoritative for field availability and loader
mapping. The APEX registration is supporting metadata, not proof of runtime
support. No payload or current learner data is persisted by this package.

## Identity, creation and edits

Use REST `learningAssignmentProfiles` under the generated task; do not use HDL
LearningRecord fields. Resolve a current profile with the exact, queryable
`assignmentProfileNumber` field using `q=assignmentProfileNumber='<literal>'`
and follow the returned same-origin item link. Escape a single quote in a
Fusion string literal by doubling it and pass query values through Core's
parameter encoding. Require complete pagination and literal equality, exactly one match for a change and
zero matches for a newly supplied number. Verify server identity again before
execution. Do not derive opaque REST item keys from a title or assume the
registered import key provides idempotency.

The REST resource selects `findByAssignmentProfileNumber` as its item-key finder.
Its public parameter is `assignmentProfileNumber`, not the internal bind-variable
name `pAssignmentProfileNumber`. A current target check verified that
`finder=findByAssignmentProfileNumber;assignmentProfileNumber=<number>` returns
the profile and its canonical item link. Omit `SysEffectiveDate` inside this
finder: the VO implementation removes that key-finder parameter, and supplying
it returned HTTP 400 even though Describe advertises it. Keep the separately
pinned ordinary `effectiveDate` query context. This supersedes the earlier
general conclusion that the number finder could not resolve a course profile;
an empty result still requires identity/date investigation, not a create retry.

`findByAssignmentProfileId` is a separate lookup finder with public parameters
`assignmentProfileId`, `dataSecurityPrivilege` and `SysEffectiveDate`. Successful
ID resolution does not make the numeric ID a valid item URL segment. Always
follow the returned canonical link. A successful lookup does not qualify Data
Loader's independently registered LOCAL/PARENT keys or its update URL mapping.
The existing exact-number field-query reader remains supported; a title search
never supplies update identity. These findings qualify reads, not a successful
PATCH or a complete root-and-child load.

### Generated numbers after a successful create

An import receipt's `RequestId` and `ContentId` identify the load, not the
created profile. Do not require a profile ID or profile item link in that
receipt. A known Fusion-generated `assignmentProfileNumber` uses the same
exact-number resolution above as a supplied number. Fully page that lookup,
require one logical profile identity, and follow its returned same-origin item
link with the pinned `effectiveDate` under the original target/principal.
Verify the number, positive saved profile ID, learning item, assignment type
and complete captured settings against that independent item response. Use
the saved ID for criterion/record parent joins; do not ask the user for it or
construct an item URL from it.

If the generated number is not yet known, retain a complete pre-load identity
baseline from this same Profiles collection, filtered by the independently
resolved, Describe-queryable `learningItemId`. After terminal successful load,
repeat that complete item-scoped read. Correlate a single new logical identity
to the captured create, including the learning item, title, creator and
creation timestamp within the accepted-load/completion window. Existing rows,
title alone, an incomplete baseline or several matching new profiles do not
establish correlation. Then resolve the discovered number by the exact-number
route and verify the independent item; collection settings are not the saved
baseline. Keep missing or ambiguous results unverified and reconcile the
original request without replaying it.

Pass the independently resolved number as `resolved_profile_number` to
`reconcile_configuration`, `reconcile_frequency` and `reconcile_evaluate_as`.
Keep the original private capture unchanged and the successful load receipt
separate. `receipt_profile_id` remains optional for a transport that actually
returns a profile ID; if supplied, it must agree with the saved profile, as must
any captured number/ID. A copied number from an arbitrary row is not independent
resolution. This readback path does not change loading, approval, processing,
audience verification or indexing prerequisites.

Source for the REST number/key behavior above (the correlation procedure is FSCR guidance): the live HCM Bronze REST resource key (maintainer source evidence retained outside distribution)
and key-finder implementation (maintainer source evidence retained outside distribution),
inspected 16 November 2026 with an index timestamp of 14 November 2026. Exact
source revision and deployed pod build correspondence remain unverified.

The original registration's RecommendationProfileImportKey query intentionally
returned no rows. The 28 October 2026 refresh instead exposes
AssignmentProfileImportKey as the user-key alternative to assignmentProfileId;
RecommendationProfileImportKey is no longer a valid source header. Use the
current registered key name and qualify its create/update behavior. The earlier
empty-query observation does not establish the new key's lookup semantics or
idempotency. Continue exact-number duplicate checks and independent identity
readback; qualify current root/child linkage through Core metadata.
For creation follow the [administrator catalog matrix](administrator-create-contract.md),
including its exact owner-item resolver, required initial/subsequent due rules and
Continuous withdrawal policy. Resolve the learning item, required/voluntary type, current applicable enums,
and assignment rules. Internal Y/N processing flags are not REST codes:
`ORA_WLF_ASSGN_PRULE_ONE_TIME` is one-time;
`ORA_WLF_ASSGN_PRULE_AUTOMATIC` is continuous.

The server permits ordinary edits of continuous profiles and rejects one-time
ordinary edits and inactive profiles. Submit sparse intended changes, preserving
unmodified identity, renewal and date fields from an independent baseline.
Review specific-versus-relative due-date groups together; renewals, expiry and
ongoing due fields form related groups. Apply current schema limits, specialist
catalog access, exact lookup meanings and effective dates. Current Describe can
expose processingRule length 1/default N despite the source external-code
translation. Read the processingRuleVA LOV link advertised by the same target
Describe, with complete pagination, and pass that response to
validate_profile_describe. Live qualification confirmed the external Continuous
and Once codes in that LOV. This resolves enum ambiguity; root/child loader
serialization and operation acceptance remain separate checks. Do not replace
the external code with Y/N.
A continuous profile also requires an explicit `withdrawOnProcessing` Y/N
setting on creation or when selecting continuous processing. Current Describe
marks it optional, but the target's loader rejects a continuous create when it
is omitted. N preserves enrollments for learners who leave the audience; Y
requests their withdrawal during processing. Preserve the selected value and
use the independent baseline for an unchanged update; do not infer a default.
The user clarified the profile subtype contract on 28 October 2026:
`ORA_EVT_SUBT_ADMIN` for an administrator assignment, `ORA_EVT_SUBT_MANAGER`
for a manager-initiated assignment, and `ORA_EVT_SUBT_SELF` for self enrollment.
Require an explicit initiating actor and assignmentSubType on creation; omission
must not bypass actor-specific attribution checks. Validate values against these exact codes; reject the previously
advertised `ORA_ADMIN` and `ORA_SELF` aliases. Preserve the selected initiating
actor; do not translate or default it. This explicit product clarification
replaces the former blanket PROFILE_SUBTYPE_MAPPING_PENDING check. The earlier
target load rejected ORA_ADMIN. A subsequent approved root-only create and
independent item readback accepted ORA_EVT_SUBT_ADMIN, the continuous external
processing code, the current import-key header and explicit Self attribution.
Manager and self-enrollment subtype execution remain unqualified. See the
[captured UI contract](captured-ui-contract.md) for separate browser evidence.
Administrator profile creation also requires an explicit `assignAs` choice unless
using the separately qualified community-attribution path. A controlled administrator create reached
this check and failed with `assignAs cannot be null`; metadata still marks the
field optional. Read the selected target's `assignAsLOVVA` link from Describe,
require a complete exact-code match, and let the user choose the attribution.
`assignAs=ORA_SELF` is the Self attribution option; it does not change
`assignmentSubType=ORA_EVT_SUBT_ADMIN` into self enrollment. Do not infer Self,
a department alias, or a default. The specialist creation helper rejects explicit
attributionId/attributionType unless the type is ORA_COMMUNITY. Community identity,
privileges and semantics need separate qualification; do not add these fields to
work around the missing Assign As choice.
A clean helper result
does not replace server group/date validation. Profile DELETE is disabled.

## Cancellation

Ordinary cancellation uses the child's
[Core Data Loader cancellation flow](../learning-assignment-profiles/references/data-loader-cancel.md).
Retain existing lifecycle readers and business rules, then use one root PATCH
capture and Core's single approval. Direct REST is separately selected only
on an explicit request; an unsupported loader mapping is a blocker, not a
transport fallback.

Cancellation requires an Active source and an Inactive requested target.
`targetAssignmentStatus` selects `ORA_ASSN_REC_WITHDRAWN` or
`ORA_ASSN_REC_INCOMPLETE`. The only cancellation business fields are:
`assignmentProfileStatus`, `statusChangeReasonCode`,
`excludeEnrollmentFromHistory`, `statusChangeComments`, and
`targetAssignmentStatus`. A nonblank enabled reason is required. Reject ordinary
edit fields in the same operation and cancellation fields in an ordinary edit.
If history exclusion is omitted, the server defaults N; show that effect in the
preview rather than silently changing transcript visibility.

The service passes through Cancelling and completes asynchronously. Verify the
final Inactive profile and affected assignment outcomes; acceptance of the
change is not completion. Capture the actual receipt/status route. Do not
resubmit an uncertain cancellation. Follow the child's declared timeout,
diagnostics and reconciliation workflow.

## Explicit processing

The source exposes a no-parameter `process` item action, POST with
application/vnd.oracle.adf.action+json, returning a Java `Long` request/job ID.
Observed Describe representations are `string`/`integer` with `format=BigInt`,
and `number` without a format. Run `validate_process_action_describe` only for
a separately qualified explicit Process request; retain method, media-type and
parameter checks. The create/reference check `validate_profile_describe` does
not inspect this action. See the [10 November source trace](profile-source-contract.md#creation-and-explicit-process-contract--10-november-2026).

Use `assignment_policy.process_request_id` on the Core action response, whose
`result` must be an exact positive integral Java Long ID. Preserve integer tokens
without floating-point conversion. Reject floats, booleans, null, fractional,
nondecimal and out-of-range values. An unusable response after dispatch is an
indeterminate result: reconcile the original action without resubmitting. The
source uses different processing jobs for assignment versus recommendation profiles.
Only required/voluntary assignment profiles are selected here. A reference to
an internal job does not qualify a public submission signature.

Verify the deployed Describe/action metadata, exact item and effective date,
request shape, response/status link, privileges, audience impact and readback
before showing the operation for immediate approval and invoking Core REST.
Track the returned job through Core ESS; never submit another job as a guessed
replacement. Separate saved-profile status, execution result, process result
and business readback. Bounded monitoring follows the child contract. On timeout
retain the original ID and resume path; do not repeat the action.

After verified processing, use [processing and incremental ingestion](processing-and-ingestion.md).
Track any applicable application-submitted bulk-ingestion job before submitting
one. The batch program name belongs in `submit.argument1`; the intended
`fa-hcm-learningrecord` index is not a replacement parameter. Processing success,
ingestion success and visibility in the Redwood course tab are distinct outcomes.

## Audience selection

| Method | Criteria types | Required current evidence |
| --- | --- | --- |
| Individuals | ORA_DEST_INDIVIDUAL | Exactly resolved eligible person ID/number and selected principal's visibility |
| Uploaded lists | ORA_DEST_PERSON_FILE; ORA_DEST_PERSON_NUMBERS; ORA_PERSON_EMAIL_LIST | Use the person-file preparation adapter for explicit IDs/numbers; validate Core-captured FILE bytes, current tenant limits and exact native create linkage; reconcile all learners after load. Inline adapters remain pending. |
| Filtered lists | ORA_WORKER_ASGN_FLTRD_LST; ORA_LEARNER_ASGN_FLTRD_LST | Exact ListId, ObjectName, Subscriber and Active=Y from the current HCM list |
| Manager hierarchies | ORA_DEST_DIRECT; ORA_DEST_ORG | Administrator required/voluntary Once/Continuous course/path/self-paced create with one ORA_DEST_DIRECT or ORA_DEST_ORG criterion is supported: current scoped root ID/number, native parent linkage and no supplied generated criterion ID. Preserve the selected type and verify exact criterion, server count and complete results under the [direct-report](direct-reports-contract.md) or [organization-hierarchy contract](organization-hierarchy-contract.md). Follow the administrator create matrix for item identity, due/withdrawal rules and initial-snapshot limits |
| User groups | ORA_LEARNING_ORGANIZATION | Existing accessible name/number under [user-group-contract.md](user-group-contract.md); show title/number/available participant count; complete active processed membership and a nonempty overall audience and private-group management rights. Retain native group reference for Continuous; no missing-group creation |
| Analysis reports | ORA_DEST_ANALYSIS | Exact reportName in the configured WLF_RBA_BI_FOLDER, principal access and a PersonID result column; source-qualified catalog lookup and native dynamic creation are connected. Strict secured result preview needs its own provider. See [report contract](analysis-report-qualification.md). |

A worker filtered list must identify WORKER_ASSIGNMENT_EXTRACT with LEARNING;
a learning filtered list must identify LEARNING_RECORDS with LEARNING_AUDIENCE.
Existing Worker lists now use [their connected contract](worker-filtered-list-contract.md)
for exact name/native number, current selection privilege, dynamic preparation and
complete initial outcome checks. Existing Learning list audiences use [their connected contract](learning-filtered-list-contract.md) with distinct selection access and Learning Records eligibility; creating list definitions remains unavailable.
The consumer may read the existing selected list through the declared Core
route. Creating or editing a shared list definition belongs to HCM Tool and is
not enabled by this consumer read.

The server resolves person/group numbers rather than treating them as opaque
criterion IDs. Do not send a synthetic ID for an analysis report: the server
resolves or creates its internal destination. The 28 October 2026 Core metadata refresh confirms the registered ancestry
learningAssignmentProfiles -> learningAssignmentProfileCriteria -> personAttachment
after the user's identifier correction and a subsequent fresh Core schema read.
The attachment uses AttachedDocumentId as its local surrogate key and
assignmentProfileCriteriaId as its parent key. FileContents, DatatypeCode,
FileName and uploaded-file metadata are present. Registration presence alone
does not establish encoding, size limits, generated-key linkage or completed
learner-list processing; qualify those before a file-based load.
The subsequent controlled individual-criteria load exposed
[LAP-CHILD-NAME](registration-findings.md): the registered criteria discriminator
was emitted as an invalid REST property. APEX Resource Name already matches
the public REST child. The subsequent full-name registration refresh resolves
the metadata mismatch; a subsequent scoped administrator course load and complete
readback verified one individual criterion and its matching Active learner
assignment. The 29 October 2026 administrator voluntary once/file run also
verified native attachment linkage and all four learner outcomes: three
Active/Created assignments and one explicit Duplicate assignment error.
The 30 October 2026 administrator voluntary Once/direct-report create also passed
with one correct manager criterion, a server audience count of five and five
unique Active/Created records. Its source omits the generated criterion ID; see
[direct-report preparation and acceptance](direct-reports-contract.md). A separate
Once organization-hierarchy run verified an Active profile, one exact ORA_DEST_ORG
root criterion and all 27 unique Active/Created records against server count; see
the [organization-hierarchy contract](organization-hierarchy-contract.md). Continuous
hierarchies, other unqualified audience combinations and attachment lifecycle
operations still require qualification.
Do not assume a local section rename alone repairs publishing.
Oracle's attachment POST contract exposes FileContents as string/byte and a FILE
attachment type. It does not establish the learner-list layout or registered
loader binary conversion. Do not infer roster delimiters, headers, charset or
size limits from those generic fields. The UI capture contains no attachment.
Read [person-file source findings](person-file-source-contract.md) for the
observed text parser, ambiguous-email handling and internal destination-key
mapping. These findings explain the mapping; live file acceptance and current
target metadata checks are separate evidence.
The [person-file preparation workflow](person-file-source-contract.md) now
parses the supplied single-row CSV shape, resolves person IDs/numbers using the
existing scoped reader, generates one base64 FILE child, validates Core-captured
content and reconciles the complete expected learner set. The helper alone does
not attest current native create-key linkage or tenant policies. The accepted
once/file scenario still requires fresh target checks and Core approval. Uploaded
rosters remain the requested file/list method; do not silently flatten them into
individual criteria. Inline person-number/email routes remain unqualified.

Read and validate every selected criterion and its complete component ancestry.
Do not truncate audience results, treat an inaccessible learner as absent, or
claim expansion from a saved root alone. Full target acceptance covers every
selected audience, mixed-criteria semantics, per-row errors and actual generated
assignment scope without retaining protected learner data in the project.

## Single-individual create acceptance

The controlled administrator voluntary course test passed the checks below.
Reuse them for that scenario after a successful Core load; they do not release
other actors, audiences, lifecycle operations or general task readiness.

1. Require terminal loader success and inspect Core's dataset, errors, failed
   lines and object results. An accepted request or an in-progress empty query
   is not a completed or failed business result.
2. Resolve exactly one profile by its exact supplied number and returned item
   link. Compare every supplied business field, the selected learning-item
   identity, generated profile ID and expected Active status.
3. Follow the returned criteria link, complete pagination, and require exactly
   one ORA_DEST_INDIVIDUAL criterion linked to that profile and the independently
   resolved intended person. Check for unexpected additional criteria.
4. Follow the returned assignment-record link and complete pagination. Require
   exactly one record linked to the same profile, person and course, with the
   intended voluntary type, generated record ID/number, Active assignment status
   and Created processing status. A saved criterion alone is insufficient.
5. If expansion is pending, report it separately and reconcile the original
   profile/receipt through the declared read route. Do not resubmit the load or
   invoke process/ESS solely because a child is not yet visible. Explicit
   processing retains its separate scope and approval contract.

`evaluate_outcome` compares only the fields supplied by its caller. Its VERIFIED
result does not attest complete child collections, audience coverage or target
authorization. Apply all checks above before calling the complete scenario
verified. Persist sanitized counts, comparison outcomes, statuses and receipt
references; keep protected learner values and raw responses outside project
artifacts. Root-only creation verifies the root and empty child collections,
without claiming a learner assignment was generated.

## Reused reference readers

For exact people in the Learning assignee scope, reuse the Audience
[person resolution contract](../../learning-audience/ora-resource/ora_reference_lookups.md)
and its person_lookup adapter with the explicitly selected person-number or ID
branch. The worker finder retains WlfLearningAssigneeByAdmin, complete bounded
pagination, literal number matching and fresh same-scope ID validation. Do not
broaden to a generic person service after a denied/empty scoped result.

For an existing group use [the connected group contract](user-group-contract.md),
which extends the Learning Audience identity contract with metadata-gated exact
name/number discovery, independent current ID/item verification, returned
@context.key encoded once and complete processed participant/manager child reads.
Raw managerCriteria/sourceId is not a substitute for processed manager membership.
The current processing principal must have the source-required private-group
management rights. These are bounded consumer reads; they do not release the
Audience provider's wider delivery contract or authorize group
creation, criteria changes or security grants.

For Framework-Version 9 readback, inspect returned @context.links as well as
resource-level links. Use the returned self and child URLs, verify same origin,
and complete pagination. Do not assume an absent top-level links property means
the profile or child collections are absent.
