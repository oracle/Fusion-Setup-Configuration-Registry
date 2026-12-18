# Edit and cancel Learning Assignment Profiles

This document owns shared lifecycle rules and the explicitly selected
`core-rest-profile-lifecycle` route for source requirement, source requirement and source requirement
under source requirement. Ordinary updates use
[Data Loader profile edits](../references/data-loader-edit.md); ordinary cancellation
uses [Data Loader profile cancellation](../references/data-loader-cancel.md).
Both adapters reuse these business rules and read-only preparation without
calling REST submission. Select direct REST only when explicitly requested,
before preparation; a failed load never selects it as a fallback.
Creation, explicit Process and registration maintenance retain their
existing routes. This is a declared workflow, not a fallback for a failed load.
Do not call the sibling create-only `validate_execution_scope` for this route.

## Supported operations

| Request | Implemented behavior | Boundaries |
|---|---|---|
| Cancel | Active administrator profile to Inactive, with Withdrawn or Incomplete, enabled reason, optional comments and explicit history effect | Once and Continuous; no root DELETE, mixed ordinary changes, repeat cancellation or non-Active source |
| Edit metadata | Sparse title, description, notes, start/stop dates, initial/ongoing due groups, minimum days, processing frequency, withdrawal policy and prerequisite flag | Active Continuous administrator Course, Learning Path or Self-Paced Learning; item, number, actor, assignment type, processing mode and Evaluate As are immutable here |
| Add audience | Independently resolved Person, Direct reports, Org, existing User Group, existing Worker/Learning filtered list or Analysis report | Preserve native reference types and all existing criteria; no group/list/report authoring |
| Remove audience | Exact selected current criterion IDs, including a whole existing person-file criterion | Remove an individual criterion to remove an explicit Person. Removing a criterion does not exclude a person still selected by another source. Editing membership inside a group, report or uploaded file is not criterion removal |
| Change renewals | Enable, disable, change cadence/quantities/calendar/timing, or switch among all three supported rules | Required Continuous profiles; current schema/choices and calendar validation; clear obsolete fields, preserve unrelated prior-completion policy and learner overrides |

Adding a **new person-file upload** is still owned by the existing separately
qualified person-file create/upload workflow; its loader-local file keys are
not valid REST async tracker IDs. Do not substitute raw file IDs, URLs, file
bytes, one criterion per file member, or an invented upload endpoint in an edit.
Return `AUDIENCE_BUSINESS_REFERENCE_REQUIRED` for an unselected upload input.
Whole-file removal and retaining existing FILE criteria are supported.

## Guided interaction

Carry the user's objective and answers through one private intake. Reuse the
existing project and configured environment when they unambiguously identify
the requested profile; historical project evidence is a discovery anchor, not
current state. Ask for a profile name/number first if missing. Ask for the
environment only when it cannot be resolved or conflicts. A name found in
existing project evidence can supply its number for independent exact-number
verification; no new live title-search endpoint is selected here. If genuinely
distinct profiles remain, offer name, number, learning item and environment for
selection. Repeated rows for one verified resource are not multiple profiles.

After the project/task, authentication, access and exact-profile checks below,
read the applicable current choices **before** asking a lookup-backed question:

- Cancellation: call `client.cancellation_options(identity, today=product_date)`.
  It returns fully paged reason codes and meanings, verified against the matching
  Common Lookup setup records and excluding disabled or ineffective rows, and the
  supported Withdrawn/Incomplete outcomes, restricted by an advertised outcome
  LOV when present. Reason choices always come from the current advertised
  reason LOV; do not hardcode a reason list or assume that Other exists.
  The compact LOV need not expose enabled/date fields: the declared setup reader
  below supplies them. `reason_eligibility_fields_exposed` describes the LOV only;
  `reason_enabled_flags_verified` and `reason_eligibility_source=common_lookup_setup`
  describe the independently checked choices. Menu discovery and strict session
  validation use the same reader. Missing setup eligibility, denied reads and
  conflicting evidence block both; never offer unverified choices or ask the user
  to certify flags. Preserve an already supplied reason when it is still eligible.
- Pass that private observation and the retained native-field business answers
  to `scripts/lifecycle_intake.py:questions`, with the independently selected
  client context, product date and pending question keys. Render its full menus
  using the available selection tool, or a numbered list when necessary. Long
  lists may be presented in pages; do not silently omit options or replace the
  list with a free-text prompt. Repeated meanings need the helper's disambiguated
  labels. Keep native codes out of ordinary questions unless disambiguation
  requires them. The reason Other, if actually offered, is an ordinary lookup
  value, not the question tool's generic free-text alternative.
- Reuse an already supplied display meaning or code only when it maps uniquely
  to a current option. For example, a prior Withdrawn / Other answer needs no
  repeat question if both remain current options. Refresh expired choices, preserve
  other answers, and ask again only for an unavailable or ambiguous selection.
  Denied, absent or incompletely paged choices are a lookup blocker, not permission to
  ask users to guess a code. Do not select a sole reason without explicit intent.
- Offer at most three related missing decisions together. Mark dispatched
  asynchronous question keys as pending until their replies arrive; do not
  repeat the questions in commentary or a final reply while they are pending.
  A preselection, silence or successful lookup is never the user's answer.
- Preserve history by default (`excludeEnrollmentFromHistory=N`) and disclose
  it in the preview. Ask about hiding history only when the user requests it or
  the business intent is unclear; explain that Y produces logical Deleted
  instead of the chosen Withdrawn/Incomplete outcome. Preserve any explicit
  history choice. Comments are optional unless current metadata requires them;
  selecting Other alone does not introduce a mandatory comment question.
- Edits: retain unchanged settings. For requested lookup-backed changes such as
  frequency, due units or renewal rules, use the current declared choice readers
  in `ora_reference_lookups.md` and show their displayed meanings. Ask only the
  applicable conditional quantities/dates afterward. Optional details remain
  optional; do not restart creation intake or audience selection for cancellation.

When required answers are present, use `lifecycle_intake.request` to resolve
them to native cancellation intent. For ordinary cancellation pass that request
to `profile_edit_loader.open_session` under the Data Loader cancellation route.
It internally constructs `LifecycleSession` for current-state, access, reference
and metadata validation, then uses only Core's captured preview and approval.
Do not approve or submit that internal REST session. An explicitly selected
direct REST request instead retains the exact lifecycle preview and immediate
approval below. Intake answers never approve a mutation. Keep observations,
answers and pending keys in memory, not project artifacts or approval files.

Use short business progress updates. Report fresh affected-record counts and
distinguish them from historical counts. If a reader fails, explain what failed
without asserting duplicate business objects from response row counts. Do not
ask users to resolve an implementation defect as though it were a data issue.

### Guided edit dialogue

Use `scripts/lifecycle_intake.py` for the edit as well as cancellation dialogue.
All drafts, lookup pages, displayed-label mappings, answers and pending keys
remain private in memory. The helpers perform no I/O and grant no permission.
Their returned `values`, context and fingerprints are private bindings; render
only the title, readable options and any current-value label to the user.

1. Before the first prompt, call `profile_edit_dialogue.entry_questions` with
   retained `profile_reference`, `project_choice` and explicit `areas`. Render
   its complete multi-selection menu; if the host supports only single-choice
   questions, use `profile_edit_dialogue.render_questions` as a numbered
   checklist. Use `select_edit_areas` to retain every selection. Do not substitute
   a generic free-text change request. This local intake needs no live access.
   Reuse the profile identity, requested changes, configured/selected environment,
   project decision and readiness choice. Ask only what remains unresolved,
   grouping at most three related questions. If project choice is genuinely
   missing, present **New project** / **Use an existing project** rather than
   guessing the newest project or asking an open-ended project question. For
   multiple locally evidenced profiles/projects, present their actual names
   and distinguishing item/environment for selection. This creates no live
   profile/environment search route; ask for a name/number when there are no
   qualified candidates. Keep Run Book creation in its existing owner workflow.
   After current-profile/access checks, the default Data Loader edit route must
   complete the [early registration preflight](../references/data-loader-edit.md#early-registration-preflight)
   before the business questions below. Pass its private observation to
   `profile_edit_dialogue.next_questions` as `registration_preflight`;
   `entry_questions` never asks dependent audience questions. Keep source
   observation explicitly selected and retain the full scope on failure.
   Creation success does not establish that edit mappings are readable.
2. Retain explicit intent in `edit_scope_questions` answers: `areas` contains the
   requested local change areas; `add`/`remove` contain already supplied audience
   deltas. An explicit “add an analysis report” does not need another add/remove
   or method question. When missing, show the complete supported edit method
   menu. Existing FILE removal is supported; new FILE addition keeps its separate
   workflow and must not appear as an available lifecycle addition. Preserve
   multiple additions/removals; do not reduce a complete explicit request to
   the first audience. Additional free-form audiences use the parent retained
   list/Done discipline; a complete explicit delta needs no redundant Done.
3. For Analysis, retain any supplied name/path and run its existing exact owner
   resolution at the declared reference step. When the reference is missing,
   offer **Browse/search reports** / **Enter exact name or catalog path**. Use
   `analysis_reports.browse`, then `report_menu` to show all returned report
   names plus **More reports**, **Search reports**, or manual reference entry.
   Keep the returned folder/offset/seen names for paging. `select_report`
   returns only business intent; it must still pass the independent two-read
   `analysis_reports.resolve`. Refresh an expired/wrong-context page. Never
   choose the first or sole report automatically. An empty page is inconclusive,
   not proof a report is absent; retain the user's original reference and explain
   a catalog/access failure without asking them to guess a native code or
   repeating a request for a name they already supplied.
4. For removal, render `removal_menu` from the independently verified current
   snapshot, using readable type/reference labels. `select_removals` maps actual
   selected labels to exact criterion IDs only while the full snapshot/context
   binding still matches. Rebuild on drift; do not ask the user for criterion
   IDs. Whole-file removal is one entry, not a request to edit its members.
5. If “due date” is ambiguous on a Continuous profile, offer **Initial
   assignments** / **People added later** / **Both** after reading current state.
   Show the existing initial and later-joiner due rules with their readable
   lookup meanings alongside this question. Reuse an explicitly stated scope.
   A confirmed calendar date already expresses a specific-date rule: do not ask
   specific-versus-relative again when the target offers that rule. Dates and
   quantities are user inputs, not lookup values. Confirm an ambiguous or
   impossible date (including a suspicious year); never silently correct it.
6. Before a lookup-backed question, call `client.edit_options(identity, fields,
   today=product_date)` for only the applicable due rules/units, frequency or
   renewal fields. This reuses current Describe, the exact existing LOV readers,
   complete paging, access checks and the pinned product date. Pass the private
   result with current answers to `edit_questions`; for due changes use
   `edit_due_questions` to ask the rule first and only then its applicable date,
   duration/unit and conditional minimum-days question. Read a missing unit
   menu through the owner before dispatching the dependent question. Do not
   fetch every unrelated choice list or restart creation intake.
7. Present full current display meanings, with the current saved setting when
   available. Duplicate meanings are disambiguated; reuse earlier explicit
   meanings/codes only on a unique current match. A sole option still needs
   intent; a preselection is not an answer. Refresh stale/missing/denied choices
   internally and retain other answers. An unavailable lookup blocks that
   selection instead of becoming a free-text code question.
8. `resolve_edit_choices` returns only selected native lookup fields, not a
   complete executable request. Combine due modes/units with the retained
   confirmed dates/quantities and explicit obsolete-field clears under the
   existing due contract. Feed renewal selections through the existing structured
   renewal helper, not ordinary root changes. Then construct the normal
   `LifecycleSession`, which repeats all owner, metadata, date and state checks.
   Keep at most three missing questions in each dispatch and track their pending
   keys until actual replies arrive. An empty helper question list is not proof
   that all business/reference prerequisites passed.

Show a short accumulated change summary before the session's exact payload
preview. Correct only an unresolved choice; do not reconfirm each earlier answer
or interpret a menu selection as approval. Obtain one immediate approval for
that exact preview. Retain the existing refresh/change/expiry approval rules.

For example, an already supplied profile number, report name and confirmed
calendar date should lead only to a due-scope menu if needed. It should not
restart with “what should change?”, “add or remove?”, “which audience type?” or
“what is the report name?”. If the report lookup fails, display the actual
catalog/recovery choices while retaining that report intent.

## Selection, preflight and authority

1. Start from the implementation router, active project and approved Run Book
   task `CUSTOM_LEARNING_ASSIGNMENT_PROFILES`. Confirm the selected environment,
   operator and requested operation. The host must establish task readiness and
   the configured target before constructing a client. A Python API is not a
   substitute for this workflow selection.
2. Retain partial business intent during intake; a missing reason is not a
   reason to reject the request before offering its current options. Use
   `scripts/lifecycle_rules.py:validate_request` for the completed native request.
   `scripts/lifecycle_client.py:LifecycleClient` reuses Core properties, OAuth,
   HTTPS, target binding and pagination. Authenticate before preparation and
   preview. Keep credentials/tokens in Core's approved storage, never in task
   arguments, source records, previews, logs or project files.
3. Bind the operator to the verified OAuth subject. The client reads exactly
   that operator's complete SCIM role set and checks the existing reviewed
   Profiles role chain. Report this as an access assessment; it is not proof of
   deployed effective grants. Never widen the principal on denial.
4. Resolve today's calendar date in the selected product/user IANA time zone
   and construct `LifecycleClient(..., effective_date=<datetime.date>)` before
   profile discovery. The client sends the documented `effectiveDate=YYYY-MM-DD`
   on the exact-number collection, every returned profile item, and every
   criteria/record page. Keep that one date through preview, pre-write checks
   and readback; `LifecycleSession` rejects a different product date. This is
   the as-of read context, not the assignment start date or requested due date.
   Describe, SCIM and lookup reads keep their existing contracts. Read the
   profile by exact-number field query, independently compare the
   result, and follow its returned same-origin item link. Use the identity
   handling below; one resource may occur in multiple collection rows. Fully page its
   `learningAssignmentProfileCriteria` and `assignmentProfileRecords` links.
   Never derive an opaque REST key from a numeric ID. Bind the exact profile,
   catalog item, baseline, child keys, record snapshot and ETag when available.
5. Invoke the existing catalog and selected audience owners from
   `ora_reference_lookups.md`. Apply their current security, identity, active
   state, selection-access and Evaluate As requirements for the selected
   operation. Cancellation requires current item identity/access, not the
   creation-only publication and new-assignment eligibility checks. Do not infer access
   from a business reference or supply `resolved=true` from user input.
6. Read current Profiles Describe. Require PATCH and every selected writable
   field; require child POST/DELETE only when used. Read the advertised reason
   LOV, its exact Common Lookup setup records, and all selected configuration
   choices with complete pagination. Reuse
   `profile_choices` source mappings for fields without their own LOV. Any
   changed, denied, unknown or incomplete contract blocks before approval.

The lifecycle client declares only exact profile/child/Describe GETs, exact
operator SCIM GET, current advertised commonLookupsLOV GETs, the reason-only
Common Lookup owner reads below, and the one batch POST below.
Other owner reads keep their existing Core adapters. No loader
registration, import/export, direct database operation, new ESS submission or
browser mutation is selected by this workflow.

### Cancellation reason setup qualification

This operation selects [Apps Common Lookups](../../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
and its Common Lookup read contract through the existing Core REST transport.
Only `statusChangeReasonCode` selects these additional reads, after the ready-task,
identity, access and profile checks above. Other lifecycle choices retain their
existing readers. No lookup create/update, alternate lookup view or broader
principal is selected.

1. Follow the reason field's exact current Describe `LookupCode` mapping and
   same-origin `commonLookupsLOV` / `LookupTypeFinder;LookupType=<type>` link.
   Fully page the LOV; this is the offered reason set, not enabled-state proof.
2. Read `/fscmRestApi/resources/11.13.18.05/commonLookups` with that exact
   `LookupTypeFinder;LookupType=<type>`. Require one exact parent LookupType.
   Follow its returned same-origin self link, independently recheck its type
   and self identity, then follow its returned `lookupCodes` child link.
   Support ordinary and Framework 9 `@context.links`; never construct an opaque
   item key from a lookup name. The adapter authorizes only these exact paths
   and finder/paging queries for the duration of this read.
3. Fully page the setup codes. Reject duplicate or blank codes, a supplied
   conflicting LookupType, missing matching definitions or incomplete reads.
   For every LOV reason require explicit `EnabledFlag` Y/N and both
   `StartDateActive` and `EndDateActive` keys. Null dates are open boundaries;
   non-null values must be valid ISO calendar dates with start no later than end.
   Apply the established Learning lookup calendar rule: start <= product date
   <= end. Exclude N, future and expired reasons. Any eligibility fields also
   returned in the LOV must agree with setup; disagreement requires a fresh read.
4. Preserve the LOV's readable meaning and exact code. Setup-only codes never
   enter the menu. Bind a digest of type, returned setup path, code/meaning and
   enabled/date evidence into session metadata. Repeat both reads in the existing
   immediate pre-write revalidation; changed eligibility invalidates the preview.
   The existing exact approval and at-most-once write boundary are unchanged.

Missing setup fields return `CANCEL_REASON_ELIGIBILITY_REQUIRED`; missing parent
or code identity, malformed eligibility and conflicting evidence have specific
diagnostics. Access/transport failures retain their original class and never
trigger another view or an inferred enabled flag. Sanitized project diagnostics
may retain stage/code/counts; keep raw lookup rows and business answers in memory.

This uses the same two-source pattern as Self-Paced Learning deactivation and
Course field validation. Current official contracts checked 16 November 2026:
[26D Common Lookups collection](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-commonlookups-get.html)
and [26D lookup-code collection](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-commonlookups-lookuptype-child-lookupcodes-get.html).
The latter exposes the enabled/date fields absent from the compact LOV. Current
target access and exact lookup identity remain runtime checks; successful
synthetic tests are not live cancellation acceptance.

### Collection rows and profile identity

`LifecycleClient.snapshot` fully pages the date-scoped exact-number query before deciding
identity. Multiple candidates may represent the same profile only when every
row has the exact requested number, the same positive profile ID, the selected
learning item and one validated same-origin self path. Explicit resource keys,
when present, must agree. A key conflict is `PROFILE_DISCOVERY_CONFLICT`;
distinct profile identities or paths remain ambiguous. Collection business
fields, timestamps and ETags may reflect different effective-dated versions;
they are not the edit baseline and are never merged or sorted to select one.
Identical candidates within a page are allowed; identical rows replayed across
pages, invalid offsets/counts and incomplete paging remain failures.

Do not compare unscoped historical rows and conclude that Fusion data is corrupt.
The older adapter omitted `effectiveDate`; that omission must be corrected
before interpreting multiple collection rows. Date-scoped identity conflicts
still block: never choose the first/latest collection row or construct an
opaque key. The snapshot fingerprint includes its effective date.

The current cumulative [Oracle HCM REST guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/index.html),
last updated October 2026 and checked 16 November 2026, documents `effectiveDate`
for the [Profiles collection](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-get.html)
and [criteria collection](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-child-learningassignmentprofilecriteria-get.html).
HCM publishes this guide at a cumulative URL rather than a release-specific
26D URL. The inspected ADE VO also declares `IsEffectiveDated=true` and marks
its effective-start/end attributes; one custom SQL predicate alone is not proof
of the complete framework-generated date filter or target behavior.

Always GET that returned item with the pinned effective date and verify its
number, ID, learning item, self path and any explicit resource key against
discovery. Use this independently read item as the baseline. Read its complete
criteria and record collections under the same date, then GET the item again.
Require the entire item response (including version metadata and timestamps)
and HTTP ETag to be unchanged across those reads. A difference produces
`PROFILE_CHANGED_DURING_READ` before preview or dispatch. Immediate pre-write
revalidation repeats this snapshot and compares the original full fingerprint.
Collection history is tolerated; item-state drift and concurrency are not.

Read both resource-level `links` and Framework 9 `@context.links`. Equivalent
links may occur in both representations, but all selected links must be safe
and identify one path. Conflicting paths, malformed metadata, external origins
or a child link under another profile block. Follow the exact advertised opaque
key without deriving it from the numeric ID. Child reads retain complete
pagination and the existing duplicate/error guards.

## Request and owner-reader contract

Use the in-process `scripts/lifecycle.py:LifecycleSession`; there is deliberately
no command-line `--approved` switch and no approval file. Capture input once.
The host supplies `client`, `identity`, `owners`, `Journal(active_project)`, the
current product/user IANA time zone, and this request:

```json
{
  "operation": "update",
  "profile_number": "EXAMPLE_PROFILE",
  "changes": {"assignmentNotes": "Updated instructions"},
  "add": [{"type": "ORA_DEST_INDIVIDUAL", "reference": "EXAMPLE_PERSON", "identifier_kind": "Person number"}],
  "remove": ["123456789"],
  "renewal": {
    "rule": "Due relative to most recent completion",
    "due": {"number": 12, "unit": "Months", "when": "After most recent completion date"},
    "start": {"number": 1, "unit": "Months", "when": "Before due date"}
  }
}
```

Omitting `renewal` preserves it. Explicit `renewal: null` disables renewals and
sets expiry to Never; show that consequence. Other structured rules reuse
`../../scripts/profile_renewal.py`: fixed due uses `cadence`, annual `calendar`
and `start`; fixed start uses `cadence`, `calendar` and `due` with `when="After
start date"`. Monthly fixed start has a day without a month. Do not use raw
native renewal fields in `changes`. Native update groups include explicit nulls
for populated obsolete renewal values; omit inapplicable fields already empty
in the current baseline. The independent expiry reset remains separate;
GET-derived expiry columns must not be copied into writes.
An unchanged group is omitted to avoid unnecessary advanced-rule processing.

Cancellation uses `operation="cancel"`, the profile number and `changes` with
`statusChangeReasonCode`, `targetAssignmentStatus`, optional
`statusChangeComments`, and optional `excludeEnrollmentFromHistory` (displayed
default N). `assignmentProfileStatus` is explicitly Inactive in the preview.
No audience, renewal or other metadata change can share this request.

Keep these three fields separate in intake, preview and result reporting:
`targetAssignmentStatus` is the selected learner assignment status (Withdrawn
or Incomplete); `statusChangeReasonCode` is the independently selected current
cancellation reason; `assignmentProfileStatus` is the profile's Inactive target.
Show status and reason with explicit labels, never as a single status transition.

The trusted host adapts existing owner-reader results, without rereading user
source rows, to these private in-memory observations:

- The `owners` catalog callback receives `(current_profile, context)` and returns `owner` equal to
  `resolve_assignment_learning_item`, the exact `context`, `learning_item`,
  independently resolved `family` and aware `observed_at`.
- Each selected owner in `lifecycle.OWNER` receives `(business_reference,
  context, current_profile)` and returns its exact `owner`, `reference`,
  `context`, aware `observed_at`, `status="resolved"` and native `criterion`.
  Person/hierarchy/group supply both the verified number and its independently
  resolved `assignmentProfileCriteriaTypeId`; preserve both in the new criterion.
  This reference ID is distinct from the generated `assignmentProfileCriteriaId`,
  which must not be supplied on an audience addition. Filtered lists use the
  verified stable ID; Analysis uses the exact accessible report name.
- These adapters must run the existing owner validation and current reads;
  these observation envelopes cannot attest their own provenance. They are
  trusted workflow integrations, never JSON accepted as a user assertion.
  Readers are invoked again immediately before dispatch. A changed reference,
  population-sensitive access decision, schema, choice set or baseline requires
  a new preview. Reference and preview freshness is five minutes.

Live calls omit the optional fixed `now` test argument. Check observation age
against the clock after each owner read and again after all preparation or
pre-submit reads. Do not compare a newly read observation with the time captured
before its read, backdate evidence, or relax the nonnegative age check. Preview,
approval and reference expiry and product-date changes still block before the
attempt reservation and write. A fixed timestamp in an offline test does not
exercise this ordering; use moving-clock tests for both preparation and submission.

## Exact preview, approval and submission

This section applies to an explicitly selected direct REST operation only.
Default update and cancellation execution use their Core Data Loader previews,
approval, attempt journal and import monitoring; a REST approval is not reusable.

`session.preview()` returns a copy of the exact target, operation, profile,
native payload, metadata/role assessment, baseline/reference fingerprints,
warnings, effective date context and digest. Show the changed fields and their
old/new values using the retained baseline, criteria additions/removals and
current withdrawal policy. Also show the complete request for review; keep
person values out of durable diagnostics. Explicitly disclose:

- History exclusion changes the requested outcome to logical Deleted; it is
  not a physical profile delete.
- Criterion overlap, the current/enhanced withdrawal-policy dependency, and
  the possibility of all-withdrawal suppression for an empty final audience.
- Advanced rules apply according to latest-renewal selection and preserve
  learner-owned overrides. Saving does not verify future renewal generation.
- Absence of an ETag leaves a concurrency window despite fresh comparison.

After explicit immediate user approval, and only then, call
`session.approve(displayed_sha256)` followed by `session.submit()`. Recheck
access, target, full baseline, references, Describe and choices. The session
reserves an exclusive durable attempt before sending one request through Core:

```text
POST /hcmRestApi/resources/11.13.18.05
Content-Type: application/vnd.oracle.adf.batch+json
```

The root part uses `operation=update`, the returned item path and
`effectiveOf=RangeMode=UPDATE`. Additions are nested under
`learningAssignmentProfileCriteria`. Each removal uses its returned opaque
child item path, `operation=delete`, `effectiveOf=RangeMode=DELETE_CHANGES` and
an empty payload. A removal-only request resends the unchanged title to invoke
the root update processor without unnecessarily sending advanced-rule fields.
Use If-Match where the server exposes a version. Never delete the profile,
recreate it via upsert, or split a combined edit into independently committed
root/child calls. Framework batch atomicity covers persistence; asynchronous
per-learner processing may still have partial failures.

The UI uses `upsert`; this workflow intentionally uses the framework's existing
item `update` operation so a vanished item cannot become a new profile. The
current PATCH contract and deployed batch behavior remain tenant acceptance
checks. A batch response must account for every expected part; detect errors
even with a successful outer status. Empty/malformed/partial responses, HTTP
errors or timeouts after dispatch are reconciled without automatic replay.
No login, refresh or retry occurs during a write.

## Processing, readback and recovery

Call `session.check()` or `session.monitor()`. Default monitoring is 30-second
checks for at most 30 minutes, with progress each check and user-stop support.
The client bounds each snapshot/metadata read sequence to 60 seconds and defaults
each individual request to 30 seconds. Supply `read_progress` when constructing
the client to keep the user informed during paged reads; it receives no private values.
The same Core client performs complete independent root/criteria/record reads.
Keep these results separate:

1. Batch acceptance or uncertainty.
2. Saved fields, explicit clears and exact surviving/added criteria.
3. Final Active (edit) or Inactive (cancel), with a newer attributable
   last-processed timestamp for edits. An old Active state is not completion.
4. Affected learner outcomes, preserved history/overrides, errors and pending
   observations. Missing records never prove logical deletion.
5. Future renewal generation and search visibility, both unverified until their
   independent acceptance steps actually run.

The default record reader verifies observable cancellation transitions,
metadata-only preservation, and exact direct-person additions/removals with
observed preservation or withdrawal. It flags malformed/duplicate/errored or
pending records, and keeps dynamic-population/advanced-rule outcomes pending.
For full dynamic-audience or renewal
acceptance, supply `outcome_reader(preview, baseline, current)` from the selected
secured population/Learning Records owner. It must independently compare the
before/after eligible union, additions/reactivations, overlap survivors,
withdrawal policy, latest applicable renewal and learner-owned overrides. It
returns `complete=true`, `preview_sha256`, `snapshot_sha256`, `errors` and
`pending` arrays. No assertions from user input, incomplete paging or stale
security context may satisfy this reader. A missing reader produces an honest
partial result after storage/processing, never fabricated business completion.

If a real `processId` is returned, retain its exact integer string and track
that existing job through Core ESS under the existing continuation. Do not call
Process to obtain an ID or submit a guessed replacement job. The application
may submit its own ingestion; search visibility is a separate check and does
not trigger a duplicate index job from this lifecycle workflow.

The sanitized journal is under the active project's task artifacts in
`lifecycle-attempts/`. It contains target, profile/request IDs, timestamps,
digests, status and error codes, not payloads, learner rows, tokens or approval.
An existing attempt reservation stops any duplicate submission, even after a
crash. `LifecycleSession.resume` restores **read-only** reconciliation from the
exact original private preview, baseline and journal receipt. It cannot restore
approval. Without original evidence, inspect the saved profile/journal and
report the limits; do not synthesize a baseline. A failed journal reservation
prevents dispatch; a failed post-dispatch journal update leaves the reservation
in place and requires reconciliation.

Classify failures as input validation, catalog mismatch, auth/authz,
transport/environment, Fusion API, process timeout/failed, artifact persistence
or approval blocker. On timeout report environment, operation, task, profile,
actual request ID if available, last status, elapsed wait and read-only resume
path. Keep partial successes and errors with nonzero result status. Never retry
an uncertain write, processing request or ESS submission automatically.

## Evidence and acceptance status

PM issues source requirement (maintainer source evidence retained outside distribution),
source requirement (maintainer source evidence retained outside distribution) and
source requirement (maintainer source evidence retained outside distribution) were Open at review;
their descriptions did not add detailed cases beyond their operation titles.
The additional edge cases above come from inspected product source.

- Profiles UI (maintainer source evidence retained outside distribution): root batch, sparse new criteria, native audience shapes, opaque child deletion. Reviewed main revision `50eaa763e7883e0e3f452c2edcf3f84182eb0d89`, index 16 November 2026.
- Profiles row implementation (maintainer source evidence retained outside distribution): current status/access, Continuous-only ordinary edits and renewal transitions.
- Validation utility (maintainer source evidence retained outside distribution): cancellation whitelist, target status, dates and advanced-rule field-presence behavior.
- Reconciliation worker (maintainer source evidence retained outside distribution) and assignment reconciliation (maintainer source evidence retained outside distribution): overlap/reconciliation, advanced rules, latest renewal/override behavior, logical deletion, partial failure and final state. Server index 14 November 2026; individual file revisions and target deployment equivalence unverified.
- Latest HCM readiness rechecked 16 November 2026: [26D](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html). Current [Profiles PATCH contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-patch.html) supplies resource/update metadata and requires collection-returned keys; source and current Describe resolve stale public enums. The shared ADF [batch protocol](https://docs.oracle.com/en/cloud/saas/sales/faaps/Perform_Batch_Actions.html) documents update, response envelopes, If-Match and transaction behavior; its Sales examples are framework evidence, not a Learning tenant acceptance run.

Read-only qualification on 16 November 2026 found differing expiry values and
ETags in multiple collection representations of one identity, even with an
explicit `effectiveDate`. The dated singular item returned stable current
business/version data across the bracketing reads and complete child paging.
This qualifies the identity-discovery/current-item baseline contract, not a
guarantee that repeated rows are equivalent or a proven Fusion SQL defect.
The underlying service/database cause of the collection variations remains
unverified. Neither current metadata nor this read-only qualification
establishes live batch/cancellation acceptance.

Current target metadata, permissions, exact approval and independent readback remain required.
