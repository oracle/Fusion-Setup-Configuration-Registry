# Edit a Learning Assignment Profile with Data Loader

This task-owned route is `core-data-loader-profile-edit`. It selects the existing
Core Data Loader service for `update`. Creation retains its existing graph;
[cancellation](data-loader-cancel.md) uses `core-data-loader-profile-cancel`
through the same adapter with separate cancellation intent and full readback.
An explicit direct REST request can
still select the original lifecycle workflow before preparation; failure here
never authorizes switching transport or reusing approval.

## Project and Run Book handoff

For create, edit and cancellation requests, enter through the
[Implementation Router](../../../../../../router/implementation-router/SKILL.md).
Reuse the user's selected project; for a new project, delegate preparation to
[Prevalidation](../../../../../../shared/validation/prevalidation/SKILL.md) and the
[Project Workspace Initializer](../../../../../../core/project-mgmt/project-workspace-initializer/SKILL.md).
Retain the user's project choice, requested operation, profile reference, edit
areas and applicable readiness decision. For edits, the manifest's local
conversational entry precedes initialization.

After the declared prevalidation handoff, delegate initial creation from the
project's canonical persisted plan to
[Core Run Book](../../../../../../core/runbook/SKILL.md). Follow that owner's
current lifecycle, permission, approval and dashboard contracts; this task adds
no separate Run Book approval gate. A new-project choice or prevalidation skip
does not waive those contracts or an actual automatic approval rejection.

Continue profile-specific preparation only after the selected project's Run
Book is active and its complete creation dashboard has been delivered. Keep
tracking-record creation separate from profile changes:
[Core Data Loader](../../../../../../core/data-loader/SKILL.md) owns the later
preview and approval for the selected profile load. Creating a Run Book does
not approve a profile mutation or prove that profile checks have passed.

## User interaction

Retain one private draft across the conversation: project, environment, exact
profile, requested areas, audience action/reference, due scope and supplied
values. Reuse the user's existing project choice, skip-prevalidation decision
and completed sign-in when they remain applicable. Do not ask them again merely
because a new question or transport step starts. Authentication, project and
Run Book prerequisites still belong to the routed workflow.

### Explain a Run Book approval pause separately

A new-project edit must establish its active Run Book before profile-specific
checks. If actual automatic approval review rejects that creation, describe a
**tracking-setup permission request**, not a blocked renewal feature or an
audience metadata failure. The owning Run Book workflow normally resumes initial
creation without an additional business confirmation; do not add this prompt
unless an actual permission rejection requires it. Never infer a missing Fusion
role or unsupported edit from a rejection before dispatch.

Use the already prepared exact name, environment, task count and artifact in
plain language, for example:

> Before I can prepare your renewal changes, I need permission to create a Run
> Book—a tracking record for this new project—in **<environment>**. This step
> will not change your learning assignment profile. Create **<Run Book name>**
> with one **Learning Assignment Profiles** task and continue?

Link the existing prepared payload when available. Preserve the recorded review
reason in a short separate explanation, as required by the host. Explain that
approving tracking creation does not approve the later renewal update, whose
exact preview still belongs to Core Data Loader. Keep an earlier prevalidation
run/skip choice and all edit answers; do not restart intake. Reuse an existing
active Run Book only when it belongs to the user's selected project. A request
to explain a pause does not authorize creation or an edit retry.

A fresh user request uses the normal current checks and Core approval even if
a previous interaction failed on the same profile or audience. Historical
failure alone does not block preparation or submission, and the user need not
confirm a technical fix. Follow the
[request and incident distinction](#fresh-requests-and-recovery)
when an earlier attempt is relevant. Current failed checks, explicit active
operational holds and uncertain/in-flight submissions retain their gates.

Begin with the manifest's conversational edit entry: call
`profile_edit_dialogue.entry_questions` before any first prompt, reusing known
identity, project and areas. Use native multiple selection when available,
otherwise its `render_questions` checklist; a single-choice tool cannot represent
the edit-area checklist. Use `select_edit_areas` to retain all selected areas.

### Early registration preflight

After project/Run Book, identity, access and exact-current-profile checks, read
the exact schema with Core's strict read-only flags and call
`profile_edit_registration.preflight(config, schema, answers['areas'],
context=client.context)`. Do this **before** audience details, due values,
title/description and renewal questions. Pass the returned private observation
to `profile_edit_dialogue.next_questions(..., registration_preflight=observed)`.
It is bound to the target, principal, learning item, selected areas and five-minute
window. Refresh an expired check through the same selected reader; retain all
answers. This checks mapping evidence availability, not completed business
validation, exact saved-item addressing, approval or future load success.

For Audience, preflight checks the root mapping and the criteria component's
current Core schema, LOCAL/PARENT keys, supported actions and template controls.
A criteria hierarchy projection without a `MetadataOverride` attachment uses
`EvidenceSource: CORE_SCHEMA`; it is not a hard blocker. This evidence does not
invent URL defaults, exclusions or date-effectivity flags. Core Data Loader owns
execution routing. Render `EditSession.summary()` warnings before Core's
unchanged immutable preview. The live load plus independent readback qualify the
actual result. An advertised enclosure is still read and validated; malformed,
conflicting or unsafe evidence must not silently downgrade to schema routing.
Other selected areas need only the root. Missing or contradictory key/action
evidence still blocks the affected scope with exact component diagnostics.

Creation uses the normal schema/template and creation rule graph. It does not
run this edit-only mapping reader, so a successful create does not prove that
the mapping evidence required for an edit is exposed. Prevalidation accessibility
and Run Book creation are separate checks. Never use them as edit readiness.

If any selected area is blocked, stop dependent questions and report the owner
and next action while retaining the whole selection. Do not submit root changes
first to discover that a requested audience change cannot be prepared. A
root-only request can proceed through its normal gates; narrowing an existing
multi-area request requires the user's explicit scope change. Do not automatically
switch to source observation, a standalone child URL, direct REST or creation.
An explicitly selected source-verification route retains its existing fresh
observation and version-bound deployment-confirmation prerequisites, and can
supply its reader to `preflight`; the same reader remains mandatory at capture
and immediately before dispatch. No new external endpoint is introduced.

### Remaining business intake

Read the exact current profile and applicable lookup choices through the
existing declared lifecycle reader at the routed read step.
`profile_edit_dialogue.next_questions` combines independent missing choices
into batches of at most three questions, with every choice preserved in each
menu. It offers current due-rule and processing-frequency selections; after a
due-rule selection it asks only the applicable date or quantity and current
unit options. For renewal fields, use `lifecycle_intake.edit_questions` with
only the applicable current fields under the existing renewal contract. Title
and description values remain authored text. Readable current criterion removal
menus and report browsing remain with their existing owners.

When `removal_menu` returns `key: empty_audience`, render its explicit “Add
audience” / “Stop” choices and bind the reply with `select_empty_audience`.
Continue addition intake only for `add`; stop for `stop`. Do not pass this
decision to `select_removals`, invent a removable entry, or render an empty
multi-selection. The empty-state choice stays bound to the complete snapshot.

Pass pending question keys so asynchronous prompts are not repeated. Render
`current` values alongside each question when supplied. A date or duration
already volunteered by the user is retained through `due_answer` / `merge_due`
and `due_changes`; do not ask again for its mode or unit. A corrected answer
replaces only that group's values. Ambiguous numeric dates, impossible dates
and uncertain spellings need one targeted clarification; do not guess. Never
replace a denied, missing, expired or incomplete choice lookup with a request
for a typed code. Silence never supplies a keep choice or business answer.

An already supplied report name goes directly to the existing secured resolver.
If unresolved, retain it and offer the current `report_menu`, search and exact
name/path choices. Use `select_report` for a current menu selection and re-resolve
the selected identity. `profile_edit_dialogue.analysis_owner` adapts that owner
for lifecycle validation: it verifies the full timestamped evidence, then compares
stable report path, catalog owner and modification metadata. A later observation
timestamp alone must not force a new report selection or preview. A changed
report, catalog folder, principal or access result still blocks. The adapter
does not execute the analysis or claim the report's learner population is known.

After all choices are complete, show a concise before/after summary, report name,
effective withdrawal effect and **Data Loader** as the route. Use
`profile_edit_loader.capture_requests(request, current_profile, family=family,
now=now, time_zone=time_zone)` to plan the ordered captures. Use the independent
catalog owner's family and the lifecycle validation time/product zone; these
are required for structured renewal comparisons. The planner shares effective
delta detection with lifecycle validation, including explicit clears, numeric
and date representation equivalence, and renewal transformations.

Any actual root-profile change plus audience additions/removals uses two
captures: save all root changes first, then prepare all audience actions against
the verified updated profile. This includes title/description, due/start/end
dates, notes, processing settings and renewal changes. Unchanged inputs,
including unchanged renewal selections, do not create an empty first capture.
Renewal intent stays in the first request and is revalidated normally; it is
not lost or repeated in the audience request. Audience-only, root-only and
cancellation requests remain single captures.

Combined root/audience batches have failed during live qualification, while
isolated due and audience saves succeeded. A later title/hierarchy failure
exposed the former due-only planning condition. The generalized sequencing
protects this boundary without changing root PATCH/child POST/DELETE routing.
The precise server mechanism remains unproven, and the broader combinations
have offline regression evidence rather than universal live acceptance.
Explain that the two saves are not atomic and each may trigger processing;
failure of the audience save can leave the root change saved.

For each capture, render Core's immutable preview markdown verbatim and collect
its approval. An explicit user grant covering the current task remains applicable;
do not ask for the same approval again. Do not ask
for a separate lifecycle approval, ask for approval before preparing the result,
or reuse a direct REST approval for a loader capture.

Complete Core monitoring and require `configuration_verified` for the first
capture before preparing the next one. Re-read the profile, references, schema
and registration through the normal entry for the second capture. Preserve
partial success if a later stage fails; do not undo or resubmit the first save.
Report learner-processing findings separately, including whether they predated
the edit. Saved configuration alone cannot attest learner outcomes. The public
`open_session` rejects an unsplit root-change/audience request before workbook
capture with `SEQUENTIAL_PROFILE_AND_AUDIENCE_CAPTURES_REQUIRED`.
The low-level serializer's offline ability to encode a combined batch is not a
claim that the target service supports that combination.

Runtime access checking is not a business-intake question. Do not ask the user
to identify the background principal, certify a technical privilege, or confirm
that a security owner repaired access merely because an assignment reports a
permission reason. The observed reason establishes a failed runtime outcome,
not its root cause or a proven missing grant. The host owns the declared access
reads, processing correlation and authorized diagnostic investigation. Determine
the actual processing identity, security-context transition and failing check
from attributable runtime evidence. An edit operator, creator, saved Evaluate As
person or indexed source alone does not attest the identity used by a specific
job. Retain a user's statement that access is allowed as context; do not treat it
as either proof of effective runtime grants or a reason to dismiss the failure.
Ask the user only for a business decision or an authorization genuinely required
by the selected route. If a required diagnostic capability is unavailable,
report its exact evidence gap and responsible technical owner; do not convert
that implementation gap into a user certification request. Recommend an access
change only after evidence supports that change. Never broaden access, change
Evaluate As or replay the saved edit to test a permission hypothesis.

## Preparation and Core integration

1. Follow the implementation router and existing project/task, active Run Book,
   environment, identity, privilege and run-or-skip readiness gates. The request
   must explicitly be an update. The current profile must be an Active Continuous
   administrator Course, Learning Path or Self-Paced Learning profile. Existing
   immutable-field, due-date, renewal, audience and FILE boundaries are unchanged.
2. Use `LifecycleClient` with the current product calendar and the independently
   verified OAuth subject. Supply the existing catalog/audience owner callbacks.
   Its declared GET/Describe/lookup calls are read-only dependencies of this route.
   `open_session` invokes `LifecycleSession` for preparation only with no journal;
   it never calls that object's `approve`, `submit` or `batch` methods.
3. Read the current exact `learningAssignmentProfiles` schema through
   `data_loader_metadata.load_business_object_schema` under the normal Core
   metadata step, without aliases or attribute-schema fallback. Supply this
   schema, the ordinary Core `upload_and_initiate` parser arguments, selected task
   context/sequence and active-project `lifecycle.Journal` to
   `profile_edit_loader.open_session`. No custom CLI, auth cache, upload adapter
   or transport is introduced. No `--allow-readiness-override` is allowed.
   `profile_edit_registration.read_current` also uses Core's strict targeted
   read-only schema reader and returned `MetadataOverride` enclosure links when
   advertised. A child hierarchy projection can instead use the qualified
   [current child schema route](published-registration-defaults.md#current-child-schema-routing).
   It never invokes metadata regeneration for this
   inspection. The origin, component identities, REST context, schema and
   resolved update/child URLs must agree with the current lifecycle baseline.
   A registration-editor observation is supplementary source evidence, not
   proof of publication. `read_from_source(..., observe=...)` independently
   requires the deployed root **and child** mapping through Core and compares
   the observed child keys, URLs and payload exclusions with it. A matching root,
   component IDs, source timestamp or template does not qualify deployment of
   child settings. Read each advertised component's complete returned
   `MetadataOverride` enclosure. In that JSON document only, interpret absent,
   null or blank `PostUrl`/`PatchUrl` using the inspected server's
   [published URL default semantics](published-registration-defaults.md).
   The reader resolves those fields explicitly before qualification; arbitrary
   API projections or caller-provided dictionaries cannot supply these defaults.
   Require `ExcludeInPayload` independently. Reject
   mappings that exclude requested business fields from the payload. Reading a
   root metadata attachment alone does not establish the executed root URLs.
   A missing root enclosure or required key/hierarchy evidence still stops
   capture. A missing child enclosure uses current schema routing with the
   disclosed verification limit above, without source inspection or a route
   switch. For other missing evidence report the
   missing supported deployed-mapping reader to the Core Data Loader metadata
   owner. Do not select the editor, SQL, another endpoint or another submission
   route as a workaround. The separately selected confirmed-deployment route
   below is available only with explicit user confirmation, never as an automatic
   fallback after an API failure.
   When explicitly selected for source comparison, pass a live observer as
   `open_session(..., registration_observer=observe)`; do not also pass
   `registration_reader`. It must reread the complete hierarchy on every
   invocation, including pre-dispatch, with current identities, keys, URLs,
   flags and queries, and explicit empty custom sets. The observer
   must wait until the selected tree component **and its resource-name form
   value** match before reading fields. A selected tree row alone can precede
   the asynchronous form update. An expired APEX session must be renewed and
   the registration reopened; stale form fields do not qualify an observation.
   A timestamp refresh without a real browser read is not valid evidence. No
   Save, Generate JSON Script, source/application API or publication is selected.
   These observations never replace target evidence or constitute a complete
   publication candidate. Unknown or changed settings block before capture or
   consume the pending approval before submission.
   In addition to the requested delta, qualify the complete root body the loader
   would emit. `LifecycleClient.metadata` retains `root_attribute_contract` from
   the same current Describe read. `qualify_root_update_payload` subtracts
   synthetic controls and published payload exclusions from the physical root
   row. Like `course_field_update.collect_mapping`, it handles the unchanged
   LOCAL identity separately: its schema role, baseline value and exact item
   address must already match. It then requires `updatable=true` and
   `allowChanges=always` for each remaining business field. A missing contract,
   unknown attribute or non-updateable business field blocks before workbook/
   Core capture; the same qualification runs before dispatch. An `inCreate`
   identity alone does not require registration repair or prove a server error.

   Keep required keys in staging and in the verified item address. Do not drop
   them, coerce their type, add an invented loader directive or substitute a
   REST write to suppress an included key. A static registration exclusion can
   affect creation with supplied profile numbers as well as edits. The unchanged
   identity does not require that exclusion. Any independently justified mapping
   change must use the separately selected registration workflow; this task does
   not silently change or publish a shared registration. Neither an identity
   contract concern nor a passing local check identifies a historical 400 cause.
4. The adapter compiles only the validated delta into private XLSX business input
   using Core's workbook writer and private storage service. It calls the normal
   `load_session.create_session` factory, which independently checks project/host/
   Run Book binding, reads current schema, validates and captures the workbook.
   The staged file is removed once captured; failures cancel the retained session.
   No DAT/ZIP is generated until Core receives approval. Private payloads and
   replayable approvals never enter project artifacts.
5. At `awaiting_task_rules`, `profile_edit_loader.evaluate` runs the update branch
   of all six existing resources, in registry order. The current unwaived plan,
   target and independently captured schema must match. Only transient presentation
   IDs on unused SourceRef helper columns are ignored; their definitions and all
   real attribute mappings remain pinned. Compare actual captured
   rows with the full expected delta: one parent, selected additions/removals,
   no extra sources, native archives, SET commands, directives or changed values.
   This is an operation-specific evaluator, not a bypass of a failed create rule.
6. `session.preview()` sends accepted rule results to that same Core session and
   returns Core's exact preview. Render it with `session.summary()` as business
   context. After the user's approval, call
   `session.approve(previewId, user_authorized=True)`. Recheck access, full current
   baseline, references, REST metadata, published registration and freshness. Changed facts or expiry
   cancel this capture and require a fresh preview. A reserve failure prevents
   dispatch. Core alone verifies the frozen capture and performs one upload and
   initiation. Keep the session in memory; it refuses serialization.

The loader's five-minute response window starts when the complete Core preview
is ready to return, after capture and registration checks. If preparation has
aged observations, refresh them once before presenting the preview and require
the same baseline, access, references, metadata, registration and captured rows;
never rebase an existing capture on changed facts. On approval, require a response
within that window, then independently refresh all observations. At dispatch,
both the received approval and every observation must be no older than five
minutes, with the same product date, identity and immutable payload. Slow final
checks can still expire and cancel the capture; they do not extend stale evidence.
Core's own session expiry and submission checks remain authoritative. This timing
change applies to loader edits and cancellation; direct REST lifecycle approval is unchanged.

Profile comparison retains raw reads but normalizes the value of a sole nonempty
`__token__` query parameter on an HTTPS `learningItemCoverArtLink`. Live reads can
rotate this image credential without changing profile state. The image origin,
path and fragment, query shape, every other profile field and all version/ETag
evidence remain compared. Unrecognized URL shapes retain exact comparison. This
normalization applies both to bracketed item reads and baseline fingerprints;
it never changes a submitted field or suppresses a business-state difference.

Catalog owner callbacks must likewise fingerprint the independently read item
through `lifecycle_rules.comparable_catalog_item`. On the confirmed SPL target,
the three cover-art rendition links rotate a sole `__token__` parameter, and
the delivery, download and preview URLs rotate a sole `hdnts` parameter. The
comparison normalizes only those exact HTTPS field/parameter combinations;
origin, path, fragment, query shape, every other field and all version evidence
remain pinned. Keep raw responses private. This is catalog-reference comparison
for a profile edit, not authorization to fetch or change content. Current
operator, access and item-eligibility checks remain mandatory.

Live calls omit the optional fixed `now` used by offline tests. Follow the
existing read-progress hooks during bounded reads. Core schema/capture integrity
is immutable; changing source or mappings requires a new captured session.
Host-supplied owner callbacks must use the current Core authentication context
on each read. After token renewal, verify the OAuth subject still matches the
selected operator and refresh the callbacks' token reference before re-preparing.
An old token retained by a callback is not evidence that the new sign-in failed.
Keep token values in memory or the approved external cache only.

## Registered rows and business scope

| Component | Loader input | Required current mapping |
| --- | --- | --- |
| Profile | `RestAction=PATCH`, exact existing value in the currently registered profile key (`assignmentProfileNumber` for the number-key registration), `AssignmentProfileImportKey` from the returned item URL segment, `effectiveOf=RangeMode=UPDATE`, sparse changed fields | ADF_REST UCM template, MERGE support, exact LOCAL surrogate ID and import-key alternative; every selected field and effectiveOf registered; qualified item-address contract |
| Added audience | `RestAction=POST`, same registered parent key/correlation key and native resolved criterion | Criteria component beneath Profiles; exact PARENT surrogate mapping; no generated criterion ID |
| Removed audience | `RestAction=DELETE`, same parent binding, exact current `assignmentProfileCriteriaId`, `effectiveOf=RangeMode=DELETE_CHANGES` | MERGE_DELETE, exact LOCAL criterion key, explicit child `EffectiveDated=Y` and registered date-control column. Missing or contradictory mapping blocks removal. |

Read and qualify the component registration before compiling removal rows. The
parent's `EffectiveDated=Y` does not configure the child. Live removal acceptance
on 17 November 2026 established that the criteria service requires Effective-Of
for DELETE even though the confirmed loader registration said `N` and omitted
the column. That omission is a registration mismatch, not permission to remove
the control. Reject `N` with `PROFILE_CHILD_DATE_REGISTRATION_REPAIR_REQUIRED`
before capture. Require separately qualified registration maintenance, a fresh
template and a new approved live test; do not publish or replay automatically.
Keep the root PATCH's UPDATE control and the direct REST lifecycle rules.
Successful parent updates and child additions do not qualify child deletion.

For edits, the import key binds this captured parent/child group and can supply
the verified URL key; it is neither a database lookup nor an idempotency key.
Profile lookup remains exact number plus returned owner identity. Do not change
the registration, fabricate an ID or
fall back to POST if a mapping is missing. Audience additions precede removals
in the captured section; surviving criteria are omitted and verified on readback.
An audience-only edit resends the exact current title in its root PATCH to invoke
the profile processor without an empty parent patch or changed advanced rules.
Whole FILE criterion removal is allowed when the delete mapping qualifies; new
FILE uploads remain with the separately qualified upload workflow.

For Person, Direct reports, Org and User Group additions, carry the owner's
resolved `assignmentProfileCriteriaTypeId` together with the exact business
number. The number is not a substitute for that reference ID. Validate both
before capture and on captured rows; omit only the new criterion's generated
`assignmentProfileCriteriaId`. See [reference identity and value types](audience-reference-identity.md).

### Existing-profile address contract

For the number-key registration, `assignmentProfileNumber` is the root LOCAL
key and the matching direct-child PARENT key. The edit compiler reads those
fields from current Core schema and supplies the independently resolved profile
number in both sections. `assignmentProfileId` remains the saved business identity
in baseline checks, receipts and learner/criterion reconciliation; it is never
filled with a profile number. The import key remains a correlation key.

With blank root `PatchUrl`, the adapter URL-encodes the number once and requires
an exact match with the independently returned item link. It does not derive the
URL from the numeric ID or accept a mismatched opaque item key. The criteria POST
collection derives from that qualified parent path. Criteria DELETE still uses
its own registered `assignmentProfileCriteriaId` and must match the returned
criterion item link. A root rekey with a stale numeric-ID PARENT mapping blocks
before capture; do not disguise it by putting a number in an ID field.

The adapter also recognizes the earlier numeric-ID registration when its actual
item address qualifies. The separately supported explicit root
`PatchUrl=/learningAssignmentProfiles/<AssignmentProfileImportKey>` contract
requires the String user key to be excluded from payload; the compiler copies
the encoded returned item segment into that URL-only key. This compatibility
branch does not make the earlier default numeric URL valid.

Read the published registration again after capture and immediately before
dispatch. Source-editor changes without corresponding target publication and a
fresh matching template do not qualify. Missing, foreign-origin, ambiguous or
changed enclosures stop before upload. Any registration or real attribute-mapping
drift requires a new capture and preview. This workflow never changes registration.

These checks establish the intended addresses, not the URLs actually emitted by
the deployed loader. A terminal child `Not Found` after qualification requires
the actual outgoing child URL and deployed loader revision to distinguish URL
construction from a child-service failure. Indexed source can identify a
candidate difference, but cannot attest the pod's version. Preserve the failed
receipt and current readback; do not treat a matching preflight or another fresh
preview as evidence that the runtime failure is fixed. Do not automatically
replay that failed attempt or change registration to test an unverified
hypothesis. This recovery rule does not impose a fix-confirmation gate on a
fresh user request: run its current preparation and normal Core preview/approval,
then report the new attempt's actual outcome without claiming the old issue is
resolved. Investigating the runtime cause remains a support responsibility.

When the accepted load fails, complete its Core status/error retrieval and the
independent saved-profile read before reporting the result. A criterion-level
`Not Found` with unchanged requested fields is a failed edit, even when capture,
task rules and registration checks passed. Identify the audience component and
the failed request; do not present Core's generic “correct the source data” hint
as a proven diagnosis. Preserve the current draft and confirmed unchanged values.
Investigate the actual per-part request/response and deployed revision through
an authorized read-only diagnostic workflow before choosing a correction. A
local test pass or a recompiled registry does not establish that runtime problem
is fixed, and never authorizes replay by itself.

### Read-only lookup-context diagnosis after a failed load

For an explicitly requested edit investigation, select
`scripts/profile_edit_diagnostics.py:compare_lookup_contexts` after the failed
request's Core status/log retrieval. Reuse the active project, target, verified
operator and lifecycle client. It first repeats access and the dated exact-profile
snapshot, then compares the returned root and criteria links in default GET
context and GET-only batches. These compare the pinned resource version with
the loader's `/latest` alias, explicit framework version 9 with the server
default, and envelope `effectiveDate` context with the undated pinned batch.
Every batch part is constructed as `operation: get`; no caller payload, new
resource key, mutation, registration change, report execution or retry is accepted.
The seven comparison requests share a 120-second budget with bounded Core calls.
Stop on denied access. Retain only sanitized statuses, envelope shapes and hashes.
This diagnostic tests lookup-context hypotheses; its result does not qualify a
Data Loader change or prove that query context is honored on writes.

Public documentation checked 17 November 2026: the [HCM readiness index](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html)
lists 26D as the latest Learning documentation. The cumulative current
[Profiles PATCH contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-patch.html)
describes effective-range headers; the shared ADF
[batch protocol](https://docs.oracle.com/en/cloud/saas/sales/faaps/Perform_Batch_Actions.html)
documents GET batch parts. The Sales examples establish the framework shape,
not Learning deployment acceptance. Keep the target's observed development
release and public documentation release separate.

### Other operations after a root rekey

Native creation retains `RestAction=POST` and `AssignmentProfileImportKey`
correlation. The shared `profile_loader_keys.parent_key` check accepts the
currently registered profile parent key, including the number-based mapping,
and rejects an inconsistent root/child graph. A generated profile number stays
blank; a supplied number remains a literal string. FILE criterion/attachment
LOCAL/PARENT IDs and their independently qualified payload exclusions remain
separate from the profile key. A changed registration invalidates historical
FILE mapping reuse until its existing requalification checks pass.

Batch create collision checks treat profile numbers as strings, preserving
leading zeroes and case; numeric criterion/attachment keys retain their numeric
validation. Create duplicate checks, current MandatoryOnCreate rules and Core
schema validation still apply. Never manufacture a number or relax a missing
mandatory field to compensate for a registration inconsistency.

Loader cancellation and explicitly selected direct REST lifecycle operations
also use returned item links and keep numeric business identity separately. Processing, related
learner readback and search indexing retain their existing owners,
returned links, receipts and approvals. A registration change is not permission
to replay any prior request or submit those follow-ups.

Offline tests qualify code behavior, not target deployment or successful live
creation/cancellation. Record those evidence layers separately.

The lifecycle validator separates explicit clears from server-owned resets.
Enabled renewal edits omit derived validity-expiry fields. Changing the renewal
rule lets the server clear due-calendar fields for fixed-start/relative rules
and start-calendar fields for fixed-due/relative rules, even when populated.
Do not resend these calendar fields as null: their attribute-specific validators
can reject them under the new rule. Independent readback must still verify the
server's calendar clears. Other required clears remain explicit; for example,
yearly-to-monthly fixed-start edits clear the old start month. Explicit nulls become
the backend loader's `#NULL` marker; omitted
fields preserve their current values, and empty cells never mean clear. Literal
user-supplied loader markers and control characters are rejected. This reuses
the inspected ADF loader serialization contract documented in
[recommendation maintenance](../../../recommendations/manage-recommendation-profiles/references/profile-maintenance.md),
not a claim that every tenant's registration or asynchronous behavior has been
tested. All three renewal models, disable, calendar/range checks and preservation
of unrelated configuration reuse `lifecycle_rules` and the shared rule owners.

### Renewal transitions and live acceptance

Retain the user's selected renewal rule and calendar. Carry forward unchanged
cadence and start-offset settings from the current profile, disclose them in the
business preview, and ask only for missing applicable values. A fixed-due rule
requires a due month/day; do not ask for a fixed start-calendar day to compensate
for a generated-field failure. Follow the field-specific
[renewal transition evidence](renewal-transitions.md), rather than
removing every null or treating every populated obsolete field alike.

Fixed-start rules explicitly use the neutral `renewalOption=ORA_RENEW_NONE`
instead of a null clear. The non-null fixed-start renewal period keeps the
schedule enabled. Qualify this system-derived value against the current
`renewalOption` LOV through normal lifecycle metadata checks; missing/denied
choices block preparation, without a guessed value or alternate write route.
This neutral timing value does not ask the user to disable their renewals.

Before a live test, verify the actual Core-captured row and serialized headers:
the selected calendar must be present, server-managed expiry/calendar resets
must be absent, fixed-start timing must be neutral, and other required clears
must remain explicit. Use a fresh process after a code change; a retained session
can still hold the old functions, capture and approval. Reuse the selected
project and business answers, but repeat normal current-state, metadata,
registration, capture and Core approval checks. Do not replay the failed load.

Local validation and offline tests establish business/mapping behavior only.
Report live acceptance only after Core confirms successful import and an
independent read verifies the requested fields and preserved configuration.
Keep processing, learner overrides and future renewal outcomes separate.
For a rejection naming an unrequested field, retrieve Core diagnostics and
check the generated clears before blaming user input or requesting a value for
an inapplicable control. Stop after a failed or uncertain submission.

Public documentation rechecked 18 November 2026: the
[HCM readiness index](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html)
lists Learning 26D. The current cumulative
[Profiles PATCH schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-patch.html)
distinguishes `dueOnDay` and `reassignOnDay` and marks them nullable numbers.
That REST schema does not qualify a target Data Loader's `#NULL` conversion.
Keep the target's observed release and live result separate from documentation.

Data Loader queues the change and does not carry the REST batch's If-Match
versions. Disclose that fresh baseline comparison leaves a concurrency window.
Do not promise atomic persistence, unchanged queued state or learner success.

Before beginning live preparation, use Core's `processing_limits.read_limits()`
to check the local processing configuration. Missing limits are a local input
configuration failure, not a Fusion registration or profile problem. Restore
only missing repository-defined processing keys, retaining existing values and
the current Run Book binding, then rerun local validation. Never fabricate
limits or relax them in response to a failing business-data validation.

When embedding Core in a Python host, protect process startup and the input
loop with `if __name__ == '__main__'`; Core's parsing workers must be able to
import that module without starting another input loop. Use the persistent
interactive connection required by Core's session protocol. Complete shared
OAuth acquisition and private cache persistence before reporting sign-in
success; if a browser must be opened, open the authorization URL of that same
pending flow rather than starting overlapping sign-ins. These are host
preparation requirements, not additional questions for the implementer.

## Monitoring, evidence and recovery

Return the Core initiation report, then continue the existing
[Learning Data Loader monitoring](../../../learning-management-common/references/data-loader-monitoring.md)
and [processing/ingestion continuation](../../references/processing-and-ingestion.md)
in the same active turn. Poll at 30-second intervals for at most 30 minutes per
stage with interruptible waits; honor submit-only and stop. Track returned jobs;
do not submit Process or another ESS job merely to obtain a new ID. Existing
receipt-bound follow-up approval policy remains authoritative.

`session.receipt()` and the project attempt journal retain only route, environment,
profile ID, hashes, timestamps, status, uploaded content IDs and Core request IDs.
Persistence, transport uncertainty or job failure never authorizes replay. On
restart, use those IDs for Core read-only reconciliation; there is no restored
approval. Preserve failed job logs through Core's redacted diagnostic workflow.

After terminal import, `session.check()` independently compares saved values,
explicit clears, complete audience membership, surviving criterion IDs and
unrequested profile fields. It reports processing and learner verification
separately. Assignment-processing errors retain the current server's
`reasonCodeMeaning` as optional `reason_meaning` in the private check result.
Report that observed reason rather than guessing a role or treating load success
as learner success. Durable diagnostics retain sanitized codes/counts; do not
persist arbitrary learner messages or identities. Dynamic audience/advanced learner rules still need their secured
owner readback; neither a successful import nor an Active profile proves them.
Audience changes also check that existing non-active history is retained with
its original status. Profiles with renewals enabled require independent latest
renewal verification even for an Individual audience; a matching active-person
set cannot prove which renewal or override was affected.
Compare calendar-date fields by their validated calendar day: a REST timestamp
such as `2026-12-10T00:00:00+00:00` represents the requested date `2026-12-10`.
Accept valid timestamps on existing-state reads while keeping requested date
changes date-only. Preserve the complete raw baseline for drift checks, and
continue rejecting invalid dates or genuinely different saved calendar days.
Supply the existing trusted `outcome_reader` to `open_session` when selected;
its complete result must bind the exact preview and current snapshot digests.
Future renewals and search visibility remain unverified until their separate
checks run. Retain partial outcomes and errors with nonzero result status.




## Explicitly confirmed registration deployment

When the user explicitly confirms that the selected target uses the exact
registration version shown in the registration application, the host may select
`open_session(..., registration_observer=observe,
deployment_confirmation=confirmation, verification_scope="configuration")`
before preparation. This route is authorized by that explicit source/target
confirmation; it does not establish independently verified publication.

Use this task's [browser observer](../scripts/profile_edit_registration_browser_observer.js)
with the already selected
standalone browser tab. `observeRegistration(tab, context, selections)` clicks
only the requested tree labels and reads visible form controls. Each selection
contains its observed string `id`, exact `label`, and expected `resource`.
It waits for both selected tree identity and matching form resource, captures
the complete tree and all required root/child settings, and never saves,
generates, publishes or calls an application API. Reject login/error screens.
The host must invoke this function afresh on every observer request; do not
refresh timestamps on cached results or retain one snapshot as the callback.

Record the user's confirmation with `confirmed: true`,
`basis: explicit_user_confirmation`, the project `decision_ref`, exact
`source_origin`, `origin`, `environment`, `registration_id`, and
`configuration_sha256` from the task-local
[`profile_edit_registration_observation.configuration_digest`](../scripts/profile_edit_registration_observation.py)
of the confirmed current capture. Bind this once to that version. Do not silently
reconfirm if a later capture changes. This task's validator checks complete hierarchy/IDs,
freshness, explicit fields and unsupported custom mappings. Learning independently
refreshes target schema and root metadata, compares overlapping values, and
qualifies root/parent/child keys and every emitted operation address. A target
contradiction remains a blocker even with confirmation. Omitted target URLs can
only be filled from explicitly observed fields under this selected route.
The API-only and supplementary-source paths retain their existing checks.

For user-selected configuration scope, successful Core import plus verified
profile/criteria readback establishes the requested edit. Processing and learner
outcomes remain separate reported fields; pending dynamic-population verification
does not block configuration success. `readback_result_code` applies only to the
reported `verification_scope` and never proves import success by itself. Keep
`load_status: check_core_receipt` until the ordinary Core monitor confirms it.
The default `full` scope preserves independent processing/outcome requirements.

## Fresh requests and recovery

This distinction applies to Learning Assignment Profile edits. Classify the
user's intent before applying recovery rules. A fresh request, including a new
chat asking to edit the same profile with the same settings, starts the normal
supported workflow with current target, identity, access, metadata, reference,
duplicate and business checks. A historical terminal failure alone does not
establish an active incident hold, even when its target and operation match.
Do not require the implementer to certify a deployment, explain a runtime error
or confirm that a technical fix was made. Prepare the exact current change and
collect only Core's normal execution approval. If the new attempt fails, report
that attempt's failure and preserve its diagnostics.

An automatic retry, resuming an uncertain submission, or an explicitly requested
incident investigation/post-fix verification retains the shared
[incident recovery rules](../../references/target-incident-requalification.md).
A new chat does not authorize duplicating a still-running or indeterminate
submission: reconcile its status through the declared read route first. Current
failed preflight checks, unsafe duplicate effects and an explicit active
operational hold supported by current owner evidence still block submission;
report the concrete blocker and route technical remediation to support. Do not
infer such a hold solely from old failed receipts or blocked project records.
Fresh requests never restore old payloads, approvals or sessions, and never
establish that a historical defect is fixed.
