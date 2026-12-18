# Community workbook additions through Core sessions

This is the current intake and session bridge for Official Communities, Topics
and Categories. It uses the existing Community resolvers, Learning Audience person
lookup, Catalog launcher, Core Data Loader and conditional Process User Access
runner. The workbook is optional; equivalent reviewed chat input is supported.

## Business flow

```text
Chat or completed workbook
  -> account for every populated row and explain errors
  -> resolve parent and learning item identities
  -> prepare compatible parent loads, if requested
  -> Core preview -> approval -> upload -> verify each parent
  -> bind generated identities for dependent links and members
  -> consolidate compatible additions (up to 20 total rows per load)
     + learning associations -> communityLearningCatalogItems section
     + Required / Voluntary -> membershipCriteria section
     + Managers             -> userAccess section
  -> one DAT -> one Core preview/approval/load per compatible task/Run Book
  -> verify every link and requested role
  -> one conditional Process User Access decision for all pending roles
  -> report each source row as verified, no-op, waiting or failed
```

Batching reduces approval prompts within a compatible load. Existing parents and
different addition components may share one DAT. Different tasks, project/Run Book
bindings, dependency stages or conflicting column shapes for the same component
remain separate. No-op rows require no upload. The whole request must be valid,
or the user must explicitly select a revised scope. A batch is not atomic.
Unknown outcomes are reconciled before another submission; no automatic retry.

Core expires a pending preview after 30 minutes of inactivity. Approval must
reach that same live session within its validity window. If the preview or
authentication expires before upload, retain completed work, renew authentication
when needed, and validate the remaining rows again. Present the replacement
preview for approval; an older preview's approval cannot approve its replacement.
An accepted load is recovered through its receipt, never by uploading it again.

## Input compatibility

Use the existing `assets/community-intake-template.xlsx`, now v4 with Member Groups.
V1, v2 and v3 files remain accepted. The consultant Category/Topic workbook has a
separate explicit header mapping in `community_business_workbook.py`. Read the
[intake contract](community-workbook-intake.md) for supported choices and limits.
Required and Voluntary User Groups use the separate capability-checked group session below.
Manager groups use the one-time individual expansion described below. Open, Closed
and Secret visibility use the current registered mapping; never silently substitute
another visibility. Do not save populated workbooks,
person selectors or execution sources in the repository/project.

The consultant Official workbook defaults to parent-first execution. All learning
targets are resolved before the parent preview, then rechecked against their
saved identities after parent verification. Generated parent numbers release the
dependent content units for consolidated additions. Individual members and User
Groups retain their source rows and existing preparation routes. Missing targets,
duplicate resolved links or changed identities block the affected request;
successful parents are retained when later additions need correction. The standard
operational workbook stages Self-paced Learning and Community child targets (Category-to-Official and Topic-to-Official/Self-service)
the same way. Its qualified Course/Path and Category-to-Topic combined requests
retain their existing route; explicit single-DAT requests are never silently split.

For combined creation with content selected by name, initialization retains the
business selector and allocates the parent import key once. Resolve the exact
content identity through its owner before applying the combined loader contract.
An ambiguous or missing title blocks preparation; it must never become a guessed
item number. Number-based requests retain their existing validation path.

## Host integration

### Consolidated additions (preferred)

For resolved existing-parent Add work, call `community_addition_batch.prepare`.
It reuses both association and membership preparation, accounts for no-ops and
lists operations that retain their separate routes. Do not discard that list.
Each batch contains `sections`, with distinct parent-number mappings retained
for each component; the total limit is 20 rows across all sections and parents.

Stage `batch['sections']` using `catalog_intake_source.stage`. Start the existing
`community_membership_session_runner.py` with `--consolidated-additions` and the
same project, task, task context, properties, Run Book configuration and unique
checkpoint used by the normal runner. No `--community-number` is needed. Send
the private prepared plan through the attached process's stdin:

```text
{"command":"start","prepared":<in-memory prepared plan>,"batch_id":"additions-1"}
```

The host compares the complete captured source before projecting any row group.
It invokes the existing association and membership validators for every selected
row, presents one unchanged Core preview and the exact conditional Expansion
proposal when memberships are included, and revalidates before approval dispatch.
The same explicit approval covers the load and its disclosed conditional job.
Content-only batches have no ESS proposal. Discard the private staged source as
soon as Core capture is confirmed; retain no execution source or preview on disk.

After acceptance, loader counts cover every content and access row. Independent
readback reports each content link and the requested active roles. Required,
Voluntary and Manager groups feed one existing Expansion decision, preserving
the no-duplicate-submission journal. Failed or partial loads never trigger ESS or
automatic retries; report independently observed effects for reconciliation.
Use `--resume --consolidated-additions` with the accepted checkpoint to resume
readback/processing. Recovery cannot approve or resubmit a Data Loader load.

Parent creation, sparse updates, removals, member type changes, featuring and
unresolved parent dependencies retain their existing routes. Cross-type loads
remain separate because each Core session is bound to one selected task.

### Existing component-specific adapters

These remain compatible for callers that explicitly select a single component.

1. Parse and plan with `community_workbook`; initialize once and resolve with
   `community_workbook_workflow`. Use the selected project's normal authorized
   read route. Retain the complete private manifest and original source mapping.
2. Handle parent units with `community_workbook_workflow.parent_batches` and the
   [parent session flow](parent-batch-import.md). Date-free combined creation and
   featuring/removal units retain their existing adapters; a separate-unit list
   is outstanding work, never a list of rows to discard.
3. For new-parent dependencies use `community_hierarchy_session.prepare` before
   submission to retain private candidate baselines and validate the dependency
   graph. After the normal Core preview/approval/load, call `accept` with that
   same session's actual acceptance event and exact parent references. Pass the
   unmodified Core status responses to `reconcile`. It correlates the receipt
   and Run Book, requires successful loading, and independently checks parent
   fields, subtype, generated identity and creator-manager role. Each failed or
   ambiguous branch remains pending while other verified results are retained.
   `bind` supplies only the currently verified identity map to
   `community_workbook_sessions.bind_dependencies`
   for a new Category → new Topic link. Both records must pass parent readback;
   a missing identity produces `awaiting_parent_identity`. An unresolved load is
   never retried to obtain a key.
   This continuation uses no saved ZIP, Core preview or replayed approval. A
   unique new candidate establishes current business identity, not exact
   load-to-generated-row attribution. Retained identity pins prevent a changed
   record from being silently relinked after recovery. Reconciliation can be
   repeated without any write. Explicit `dependent_content` units can retain
   date-free supported additions to a new Official/Topic/Category; after parent verification they
   become ordinary number-based associations for the existing consolidated
   adapter. Existing combined-create and staged featuring routes are unchanged.
4. Existing-parent Add units use `community_workbook_sessions.associations`.
   V3 intake explicitly selects the existing number-based addition contract:
   `ParentCommunityNumber` identifies the parent and `learningItemNumber` the
   child. The owner must confirm the shared-key registration and writable child
   number; no fallback to ID-based submission is allowed on failure. V1/v2 and
   date-free combined creation retain their existing contracts. Consultant
   Category-to-new-Topic links select this same number route after identity checks.
   Its plan groups compatible rows and retains each source row/proposal. Use
   `catalog_intake_source.stage(task, [selected_batch['section']])` for Core's
   temporary input, then discard it after Core confirms capture. The plan and
   source are not approval artifacts.
5. At `awaiting_task_rules`, call
   `community_workbook_sessions.evaluate_associations(event, prepared, batch_id,
   project)`. It checks every captured row with the original relationship
   evaluator, including current mapping, identity, permission and parent-update
   dependencies. Send its actual `ruleResults` into that same Core session.
   Display Core's preview unchanged and obtain approval for that exact batch.
6. After the accepted load, correlate the receipt with Core's load status and
   use `verify_associations` for independent per-row readback. It checks parent,
   target, relationship effect and preserved links without altering historical
   attempt records. Partial readback results stay separate from loader counts.

### Members and Managers

Call `community_workbook_sessions.memberships(manifest, project, identities=...)`
after parent dependencies are verified. The helper delegates current person and
role resolution to `community_membership_live.inspect`, uses the deployed
mapping, excludes explicit no-ops, and groups at most 20 additions for the same
parent and component. It returns typed runner intents and native sections in
memory. `blocked` results cannot be submitted. `awaiting_dependencies` requires
completion of the stated parent stage. Empty/no-op groups do not start a session.

For each prepared group, stage its sole planned section with
`catalog_intake_source.stage`, then start the existing
`community_membership_session_runner.py` using the parent number, task, project
and current Catalog/Core configuration. Send `{"command":"start", **intent}`.
The runner independently resolves people again and compares every captured row.
Do not replace its validation with the preparation helper's result.

Supported intent examples (synthetic values):

```json
{"members":[
  {"person":{"kind":"person_number","value":"1001"},"member_type":"required"},
  {"person":{"kind":"email","value":"person@example.test"},"member_type":"voluntary"}
]}
```

```json
{"operation":"add_manager","people":[
  {"kind":"username","value":"example.user"}
]}
```

The original `names` and mixed `members[].name` formats remain accepted. Names
must resolve exactly; person number, ID, email and username use the same owner
lookup. Required and Voluntary use `membershipCriteria`; Managers use `userAccess`.
Do not substitute one component for another. Existing different member types
need the explicit type-change operation. Removal and type-change limits remain
unchanged, and they are not workbook Add operations.

Display the exact conditional Expansion proposal with the Core preview. The
existing combined approval covers that job only if needed. The runner retains
receipt-bound authorization, prevents duplicate submission, and independently
checks active roles for every requested person. This change adds no ESS payload,
parameter, alternate lookup, approval envelope or retry path.

## Qualification

### Existing User Group capability

Current metadata discovery reports `group_capabilities` independently from
individual-member mappings. The direct UI route uses `membershipCriteria`,
`membershipCriteriaType=ORA_LEARNING_ORGANIZATION`, the selected
`learningOrganizationId` as `membershipCriteriaTypeId`, and `membershipType`.
It also sends `processingRule`; Continuous sends an explicit
`withdrawOnProcessing` choice. Do not substitute the separate `memberGroup`
resource, flatten groups into individual rows, or discard evaluation settings.

Discover the current registered DAT component and REST Describe separately.
Continuous requires both `processingRule` and `withdrawOnProcessing` in the
loader contract. If REST exposes them but generated metadata does not, investigate
reconciliation before proposing registration changes; an available APEX field
does not prove deployed loader support.

The backend fallback for an omitted wire processingRule is Once with withdrawal
disabled. Business intake instead defaults to Continuous/Yes and sends both fields
explicitly. Use the backend fallback only through the dedicated explicit Once
qualification route, verify the resulting
criterion and expanded roles, and preserve existing roles. Never silently replace
a requested Continuous evaluation with Once.
Existing individual and Manager adapters remain available. The versioned Member Groups
sheet and its preparation adapter preserve earlier workbook parsing.
Continuous requires the two registered fields and separate behavior verification.
No Core, registration or backend change is part of the pillar implementation.

`community_group_membership_live.inspect` provides the read-only identity step.
It resolves an exact existing User Group name or number through the Learning
Audience owner, follows returned links, and reads a complete bounded participant
snapshot. The source group must be active and processed; its active participant
count must agree with the complete readback. Keep participant identities in
private memory. A verified group snapshot neither submits a criterion nor
establishes that its people have Community membership. The `prepare_membership`
entry point reuses current Community manager/access, Run Book and loader checks
before producing private row evidence. It does not open a Core load session or
authorize submission.

The separate `community_group_membership_preparation` and
`community_group_membership_readback` modules provide locally tested preparation
and result comparison. Preparation keeps one group criterion as one loader row;
it does not turn the group's people into individual rows. A missing
`processingRule` can be omitted only for an explicit Once-default qualification
trial against the exact assessed contract. Continuous never uses that exception.
Readback checks the criterion's evaluation settings, expected active roles and
preservation of existing roles separately. Existing individual membership does
not make a missing group criterion a no-op. These preparation/readback modules
do not submit loads or authorize processing.
`community_group_membership_session.GroupSession` integrates them with the
existing Core runner using `--group-membership --community-number <number>`.
Its start command contains `intent` (the normalized group, role, evaluation and
withdrawal choices) and an optional explicit `qualify_once_default: true` for
source-backed Once-default qualification. Stage the prepared section
through the normal private source helper and discard it after Core capture.
The host makes this explicit capability choice only for a resolved Once
operation and the exact current default-compatible contract. It is not a new
business choice or a separate approval. Metadata discovery itself does not infer
deployment acceptance from a historical test or enable Continuous by omission.
Use the same Core preview, exact approval, accepted receipt and `--resume`
workflow; never reuse an individual or consolidated session for a group row.
The adapter binds the complete participant snapshot, checks configuration and
preserves existing roles. It distinguishes one loaded criterion from the number
of expanded participants. Source `UserAccessGroupVOImpl.afterCommit` calls
`LearnModelEssJob.submitProcessUserAccessESSJob`, which selects Expansion through
`submit.argument3`. Only an exact NEW criterion with eligible missing roles
permits the disclosed conditional job, after existing processing is reconciled.
An active-role result alone cannot declare a missing group criterion complete.
Likewise, an active criterion with a missing or nonactive expected role requires
reconciliation and is never reported as a completed no-op.

For workbook input, call `community_workbook_sessions.group_memberships` after
resolving the complete manifest and verifying any parent dependencies. Each
returned group retains its source row, exact intent and prepared section for the
dedicated session. Handle pending/errors before upload; discard no source rows.
An existing verified criterion and all expected active roles produce a no-op
without another Core session. Group rows remain separate from consolidated
individual/content additions because their verification counts differ.

All six group trials loaded one criterion each with zero failed rows. Conditional
Process User Access Expansion was used while the participant role was pending.
Independent readback confirmed each criterion and requested active role. A repeat
Category Required request returned a verified no-op without another upload.

| Community type | Required / Once | Voluntary / Once |
|---|---|---|
| Official | Live verified | Live verified |
| Topic | Live verified | Live verified |
| Category | Live verified | Live verified |

These results cover the tested one-person groups. Larger expansion has local
test coverage; it is not part of this live acceptance. For Continuous join/leave
and withdrawal, verify the current registration and test future group changes
separately; a Once result does not establish those behaviors.

Verify every requested link and role after each consolidated load. Keep cross-task
loads separate, preserve unrelated associations, and report pending processing
independently from accepted rows. Earlier component-specific outcomes do not
qualify the consolidated multi-section route or larger batches automatically.

### Group evaluation defaults and overrides

For Required/Voluntary User Groups, default omitted evaluation to Continuous and
omitted Continuous withdrawal to Yes, with source-row disclosure. Preserve explicit
evaluation and withdrawal choices independently. A withdrawal-only choice retains
that choice with Continuous. Once still requires blank withdrawal.

To apply an explicit business override, the host may pass `--group-evaluation Once` or
`--group-evaluation Continuous --group-withdraw Yes|No` to the workbook workflow's
`plan` command. These options fill omitted settings only; explicit cells take precedence.
Once keeps blank withdrawal. Existing invalid combinations remain subject to validation. Manager rows accept only
Once for the explicit one-time individual expansion route. The plan records each applied choice with its
source row. No workbook edit, upload or approval occurs during this step.
Continuous still requires its deployed metadata and capability checks; an intake
choice does not establish backend support. If different rows need different
settings, use the operational Member Groups sheet instead of a shared choice.

### One-time Managers from a User Group

Role Manager with Evaluation Once and blank withdrawal creates a
`manager_group_expansion` unit. The ordinary `memberships` preparation function
reads the existing Audience-owner group snapshot after parent dependencies are
verified, expands active participants to person-ID Manager intents, and reuses
the individual Manager loader mapping. Overlapping selected groups are deduplicated
per community/person. Empty groups produce a disclosed no-op. Already-active
Managers are excluded by ordinary membership inspection. No group criterion is
created and later group changes do not add or remove Managers.

Consolidated approval events include `manager_group_expansion` separately from the
unchanged Core validation Markdown. Present its group, community, selected Manager
count, existing-Manager no-ops and rows deferred to other loads. Counts for overlapping
groups may overlap; `manager_row_count` is the unique total for the selected load.
State explicitly that future group changes and automatic withdrawal are excluded.

Keep the returned `manager_expansions` disclosure with the private preparation:
source rows, participant counts, snapshot fingerprint and one-time semantics.
Present those details with each exact Core preview, including its individual
additions and existing-manager no-ops. Capture the generated intent once. Changes
to the selection after approval require a fresh preview; do not expand again
inside submission or recovery. The normal Manager session owns row validation,
approval, load monitoring, conditional Expansion and independent active-role
readback. An accepted load alone does not establish completion.

Continuous evaluation or withdrawal for Manager selection is rejected. Existing
Required/Voluntary group criteria and their Once/Continuous capability checks are
unchanged. Existing individual Manager instructions remain valid.


## Default workbook batching

Use `community_execution_batches.prepare` after resolution, or run the workbook
workflow's `batches` action with the private resolved manifest. The schedule
returns ready batches, pending dependencies, no-ops and explicit reasons for
specialized sessions. It neither uploads nor approves. Compatible parents use
one Core load; existing-parent content/person additions share the consolidated
adapter. Tasks, targets, Run Books and incompatible column sets remain separate.
The limit is 20 physical rows per load. Never count expanded people as loader rows.

For multiple User Group criteria use `community_group_membership_batch.prepare`,
stage each selected batch's sections through the existing private intake helper,
and launch the membership runner with `--group-membership-batch`. Its start command
contains `prepared` and `batch_id`. The exact captured source is checked globally,
then every criterion is revalidated through the existing single-group evaluator.
One load approval covers the disclosed conditional Expansion. No-op criteria are
excluded with their source references; errors are not silently skipped.

Readback verifies each criterion and pinned group population independently.
Overlapping groups retain their separate criteria while duplicate expected roles
are checked once. Receipt recovery never resubmits the load. New parent dependencies
and combined parent/content requests retain their existing staged/combined rules.

Blank Required/Voluntary evaluation defaults to Continuous; blank Continuous
withdrawal defaults to Yes, with source-row notes. Explicit choices and current
capability checks remain enforced. Manager expansion remains Once with blank withdrawal. Create descriptions are omitted
when optional; a required missing description defaults to the exact title unless
`generate_summary=false`, and is disclosed before approval. Update blanks preserve
existing values. Do not edit original workbook cells to apply these defaults.

The shared Community adapter sends the full public `processingRule` code for
Once or Continuous. For this exact field, a reported `DataLength=1` can describe
the internal storage flag that the service converts to and from those codes.
Preparation therefore accepts the two supported codes with that length while
preserving the original metadata. Other insufficient or invalid lengths, a
non-string field, missing registration and incompatible mappings still require
investigation. Never truncate the code, substitute `N`/`Y`, or omit a present
field through the missing-field Once fallback. Other field limits and individual
member/Manager checks remain enforced. Initial Continuous configuration and
later population changes/withdrawal require separate live verification.

See [membership intake defaults](community-membership-defaults.md) for the shared
Continuous/Yes policy, source evidence and Manager exception.
