# Guided Events creation

## Start with dialogue

For Linked to course, use `event_course_choices.COURSE_QUESTION`:
“Which course would you like to link? Enter the course name or part of its name,
or say **List all courses**. I'll show **10 courses per page**.”
Continue accepting an exact course number if supplied. Preserve an existing name
or fragment rather than asking for it again. A name fragment is a discovery request,
not an exact-title selection. Use `event_course_choices.discover` through the
Course owner's `FoundationReads(project, 'manage-courses', properties=...)` on
the selected active project/Run Book and environment. This declares read-only
Course Describe and collection GET for discovery. Core retains authentication
and transport ownership. Show accessible Active candidates with title and course
number; do not claim global availability or linkage eligibility from this list.
Use `event_course_choices.dialogue_page` to present exactly 10 courses per page
(fewer on the last page), with selection number, title and course number, total
matches and “Page X of Y”. Offer Next and Previous only when those pages exist.
Retain the complete result and stable selection numbers while navigating; do not
silently refresh or reorder between pages. A new search or List all courses resets
to page 1 and replaces the retained choices. Accept a displayed selection number
only against that retained result; never treat it as a Fusion course number.
Ask the returned question after displaying choices. Incomplete retrieval,
authentication failures and malformed paging are
blockers, never empty results. Zero matches invite another fragment or number;
multiple matches require explicit selection. Even one match must be confirmed.
After selection, retain its exact number and re-resolve through the existing
Course owner exact finder, checking current active state, access and the registered
Event/course relationship before preview. Do not substitute a Learning Path
selector, write a title/fragment as a key, or silently select the first result.

Ask: “Would you like to create one event or many events using an Excel upload?”
Use a short input dialogue, retaining earlier explicit answers. Do not turn a
title-only request into an assumed single in-person event. Explicit single/bulk
intent already in the conversation satisfies the choice. `event_guided_intake.next_questions`
provides mode and activity-delivery prompts, not a substitute for the remaining
business-input dialogue below.

At the last review stage, immediately before Core's approval/upload (not during
initial intake or template completion), ask: “Would you like to **Save as Draft**
(recommended) or **Create and activate**?” Retain an explicit answer already
given, including “directly activate” as Create and activate. “Save the event”
alone is ambiguous: present the two choices. Do not infer activation from
“create,” from profile enablement, or from approval of an index job.

Persist `creation_outcome` in the business intake, outside `inputs.event` and
technical loader columns. Save as Draft ends after verified Draft/activity
readback and the approved indexing follow-up. Create and activate still creates
the Draft and all activities together, verifies terminal results and readback
(plus complete learner audiences for Private), then prepares a fresh activation
session for the same persisted identity. Present its current prerequisites and
separate Core approval; this intent choice is not load approval. Never set
ORA_ACTIVE in a create payload or skip a blocker. If activation is declined,
cancelled, fails or becomes uncertain, preserve and report the Draft or observed
state; reconcile before any further write. Changing the choice never recreates
an already-created event. Keep indexing consent and checkpoints distinct for
each approved operation.

New templates exclude Creation Outcome, Numbering,
Event Number, Activity Number and Undefined Availability. The skill prepares
numbers and default CAP proposals, then obtains workflow choices and validates
availability through fresh lookups. Preserve explicit custom numbers and CAP
alternatives from chat or older workbooks; never silently replace them.
Legacy and previous business workbook layouts remain readable.

The default basic template contains event definition, capacity and delivery
details. Waitlist, completion, attendance and breakout policies are collected
separately when applicable. Descriptions, expected effort and external details
URLs remain activity definition/delivery fields. The reader also accepts older
detailed templates and preserves their explicit policies for current owner
qualification; a basic request does not require unrelated advanced LOVs.

Offer the separate Events/Activities template for a single event as well as
bulk, or accept equivalent natural language/readable files. Include Audience
for Private selections. Incomplete input may form a Draft proposal; execution
must still satisfy the create contract.

For one event, collect title, description if wanted, visibility, numbering,
CAP choice and capacity limits. Disclose Public, Draft, generated numbers and
verified default CAP proposals; preserve alternatives. Ask how many activities
and collect each title, start/end date/time and IANA timezone. Ask before copying
an event title to its activities. Resolve natural dates and offsets and confirm
the exact interpretation.

For **each activity**, ask explicitly:

1. In person, virtual instructor-led, or mixed delivery?
2. No online meeting, supplied meeting URL, or provider-managed VILT meeting?
3. For in person/mixed, which classroom? Offer current lookup results if needed.
4. For supplied URL, obtain the HTTPS meeting URL. For provider-managed meeting,
   obtain provider and account, then any instructor or settings required by its
   verified owner contract. Do not invent provider values or a generated URL.

Keep inconsistent answers and explain the correction needed; never silently
discard a classroom, URL or provider selection. In-person plus online meeting
requires clarification of mixed delivery. Capture unsupported choices, show the
specific qualification blocker and do not switch to another mode without consent.
Use `event_vilt_intake.prepare` to normalize explicit activity answers on the
resolved create graph. Use `event_delivery.collect` for URL/virtual/mixed
qualification and `event_provider_contract.collect` for selected Teams/Zoom
accounts. Select a Webinar parent for an entirely virtual event, or an In-person
parent when any activity is physical/mixed. The latter may also include virtual-only
activities. Each virtual activity requires a meeting and no physical classroom;
each in-person/mixed activity retains its own classroom checks. Preserve the
normalized `delivery_intent` through qualification and capture. Only current registered
fields and enabled meeting choices pass. Classroom selection never implies
“no meeting.” Existing meeting changes and template-based providers stay blocked
until their own contracts are qualified. Intake readiness never authorizes a load.

Ask whether advanced enrollment, waitlist, attendance, notification or related
material settings are needed. Collect applicable policy details separately through
their owning qualified contracts; do not default or drop explicit policy requests.
For Related Materials files/URLs and notification defaults/custom-request
boundaries, follow [Related Materials and notifications](related-materials-and-notifications.md).
For Private, collect Person/User Group audiences and apply private-audience-contract.md.
Fresh lookups still validate identities, access, capacity, availability and dates.
Undefined resource availability blocks execution; diagnose finder time formatting
and missing schedule inputs rather than requesting an acceptance override.

## Bulk Excel intake

### Versioned cache with fresh checks for every request

Deliver a clean workbook for single and bulk requests alike. A verified blank
cache entry may be copied when all current fingerprints match; user-filled files
and populated examples must never be cache sources. Before delivery, use the
selected project's declared read-only foundation route
to refresh live registration and UCM template, parent/activity Describe, applicable
lookup values and the Events/owner business rules for the intended operation.
Review newly added optional fields as well as required fields, removed fields,
changed types, allowed values, dependencies and relationship mappings.

`event_guided_intake.FIELDS` and `template_spec` are a business-layout scaffold,
not the authoritative field inventory. Reconcile that scaffold and the reader,
validator and supported source mapping with the fresh evidence before issuing a
template. Include newly supported business fields with readable labels and current
required/dependent/optional guidance. Keep transport, generated identifiers and
internal linkage controls out of business input columns. Use static dropdowns
only for genuinely static business choices; resolve target-owned LOVs through
their owners. Never infer a business rule merely from a REST field being writable.

If a new or changed field cannot be mapped safely, retain the exact metadata/rule
gap and resolve it before presenting an affected template as complete. Do not
silently omit optional fields, invent mappings, or claim that re-running the
unchanged generator refreshed the contract. If the live sources are unavailable,
report template preparation as blocked; do not substitute a stale deliverable.
An offline scaffold may be used for development tests, clearly labelled as such.

Record environment, operation, retrieval time, schema/template fingerprints,
rule source versions and reconciliation findings in the project evidence beside
the generated workbook. On return, refresh and compare that evidence again,
preserve every user-entered value, and resolve drift before preparing a load.
Header changes are reconciled explicitly; never drop newly supplied columns.
Use `event_workbook.prepare_cached_template(request, project, path, refresh=...,
qualify=..., rows=...)`. The trusted host's `refresh` adapter must perform fresh
owner reads on every invocation, even a hit, and return a current request-bound
envelope with `sources` for registration, ucm_template, describe, lookups and
business_rules. Each source has status `verified` and a fingerprint of relevant
complete canonical metadata or a reliably validated version/ETag. An unchanged
saved timestamp is not a fresh check. Resolve applicable owner sources from the
request; do not hash credentials, personal records or transient response links.

The cache also hashes local intake/reader/renderer/skill rules. It separates
environment, host, task, operation, request context and row count. It stores
immutable blank revisions under the project's artifacts/shared/event-template-cache.
The `qualify` adapter reconciles current metadata against business labels, rules,
reader and load mappings and returns a supported template spec; it raises on
unsupported changes. This remains a host/owner responsibility: neither a BO field
nor an arbitrary new field automatically becomes executable. No fallback to the
old workbook is allowed after failure or incomplete checks.

On a hit, verify cached content hash and blank rows before copying. On a miss,
qualify, render through Core, read back headers and blank input cells, and cache
the result with its fingerprints. Keep a provenance sidecar with each delivered
copy. Use `event_template_cache.check_returned` with fresh owner reads before
processing returned input; `reconciliation_required` preserves the filled file
and blocks load preparation pending explicit field reconciliation. A `current`
result is freshness evidence only, never load approval. Do not compare the filled
file's content hash to the blank hash; validate its inputs through the reader.

`write_bulk_template` is the offline scaffold helper; do not use it directly to
bypass cache qualification for a live template request. No new external client
is introduced: refresh/qualification callbacks use the existing routed owners.

Use the same template for one or many events. Enter one unique Title per Events
row; then select its title in the Event dropdown on each Activities or Audience
row. Any number of activity rows may select the same event. Event titles must
be unique ignoring case and surrounding whitespace. Renaming/deleting a title
requires correcting child selections; never guess an orphan's parent.

There are no user-entered event/activity reference columns in the new template.
The reader normalizes selections to internal intake references and retains
`business_rows`, including Course Link/Number. Persist the normalized proposal
and generated loader keys once; on resumed work reconcile changed or reordered
rows with that proposal instead of generating replacement import identities.
These intake references are not Fusion identifiers. Legacy reference-based
templates remain readable and receive the existing linkage validation.

Course Link (Standalone or Linked to course) is independent of activity linkage.
For linked events resolve Course Number through the owning read-only lookup and
qualify the exact registered relationship before preparing Core source rows.
Until qualified, retain the selection and block that event; never silently drop
the course or treat a course number as an event parent. Blank course intent must
be resolved before execution. Private audiences now require current qualification and a separate Core audience session; live association processing and learner access are not yet certified.

Prepare with `event_workbook.prepare_cached_template` (1–5000 entry
rows per sheet). Cache misses use the Core artifact serializer. Share the workbook and ask
the user to return the populated file. If 100 rows are insufficient, generate the
requested row count before entry rather than promising dropdowns beyond the range.

- Events: one row per event, unique title, descriptions, standalone/course linkage,
  visibility, CAP, generated/custom numbering and capacity settings.
- Activities: one or many rows per event, parent Event dropdown,
  activity title, explicit delivery/meeting choices, offset timestamps, IANA zone,
  classroom, URL/provider/account, instructor/custom number where applicable,
  and explicit unresolved-availability decision.
- Audience: optional sheet; Private requires exact Person numbers or User Group
  names/numbers. Learner access is independent of CAP administration.
- Instructions: input rules, defaults, capability limits and approval/recovery.

Row 1 is the stable column header, row 2 marks **Required / Dependent / Optional** and names the prerequisite fields/values
with distinct colors, and row 3 explains each dependency. Entry starts at row 4.
Static business choices have dropdowns. Dynamic identities and time zones are
validated by their owners, not encoded as stale static lists. Red fill highlights
missing required cells after the row's title or parent Event is entered. Blank unused
rows are ignored. No example fixture is prefilled for accidental creation.

`read_bulk_template(path)` returns retained business rows and correction/blocker
findings. Pasted values are rechecked; Excel validation is not authoritative.
Report sheet and row errors and continue dialogue to fill gaps. Preserve supplied
values on failure. Unknown columns/header edits are errors, never silently ignored.
Use existing registration-bound Events intake and capture validation to prepare
each corrected proposal; the business workbook is **not** passed straight to
Core as a learningEvents transport workbook. Review defaults and any additional
required target fields before preparing live sessions. Static schema is not live
qualification and `ready_for_live_validation` never means approved for execution.

Each event and all its activities form one create graph. Present the exact event
set to process and retain separate receipts/checkpoints in deterministic row order.
Use existing per-event live sessions and approvals; no new automatic bulk executor
or atomic multi-event guarantee is introduced. Partial/uncertain results stop
dependent writes for reconciliation. Never automatically replay creation.
Activation and qualified audience association remain distinct actions.

## Friendly input design

Every dependent field must name its controlling field and trigger value. Keep
all controlling business inputs in the same workbook (Event.Visibility is on
Events). Show those dependencies in the requirement band, with concise guidance
below. Highlight blank dependent cells only when their local trigger applies;
show policy-specific conditions as guidance until the owner can establish the
rule. Never invent an automatic business default to satisfy a missing dependency.
Use current dropdowns, nonnegative integer checks, duplicate event-title warnings,
frozen headers and parent-title columns, and restrained input shading. Entry rows
remain blank. Generated IDs, internal keys, status/load controls and skill-managed
proposals are not user input columns. Revalidate all values after upload.


### Ordered event details and REST coverage

For the four descriptive text fields, offer **Enter manually**, **Generate**, or
**Leave unspecified**. Use the [generation workflow](generate-descriptive-text.md)
for selection, missing context, current qualification, review and manual fallback.
Pending generation is resolved before activities and final review. New Excel
templates include optional Generate Fields intent; it is never a loader column.

Before activities ask: Summary, Learning Objective, Description, Ideal Learner,
Publisher, Instruction Language, Training Supplier, CAP, Cover Art, Trailer.
`event_detail_fields.questions` retains supplied answers in `event_details` and
explicitly skipped optional labels in `event_details_skipped`. Ask one field at
a time. CAP needs an explicit default/custom choice in chat; custom CAP requires
a name or number for owner resolution. Offer current owner lookups for publisher,
language and supplier. Media questions request image/video attachments; retain
files under the event intake directory for the Events asset stage.

Summary maps to `learningItemShortDescription`, Description to
`learningItemLongDescription`, Learning Objective to `learningItemObjective`, and
Ideal Learner to `learningItemIdealLearner`, only with fresh writable Describe
and current loader registration. `learningItemDescription` is a read-only plain
text rendering of the long description. Cover-art rendition links and
`learningItemTrailerLink` are also read-only. Retain unresolved publisher,
language, supplier and media answers and block upload until a separate
owner-qualified mapping exists; never silently omit these answers. Follow
[qualified Event details and media](event-details-and-media.md) for the live
reference mapper and the separate approved attachment stage after verified
Draft creation. Validated attachment plans stay outside loader columns and
must be uploaded and verified before activation.

Current Excel templates include ordered event details and CAP columns. Row 2
marks Required, Optional, or Dependent (conditionally required). Qualified
row 3 identifies the REST attribute, REST mandatory status and registration.
Business requirements still apply when REST Describe says optional. Generated
identities/defaults can be REST mandatory without requiring user entry.
Historical workbook headers remain readable. Use `event_detail_fields.coverage`
with current Describe/registration to account for every parent/child attribute
and loader-only fields, including read-only outputs and writable fields needing
a separate workflow. Coverage is not a promise of executable support.
