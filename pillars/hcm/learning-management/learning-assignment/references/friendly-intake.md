# Guided learning assignment intake

Use this guide for administrator catalog-assignment creation. It changes how
business choices are collected; the [create matrix](administrator-create-contract.md),
captured task validation and Core approval remain authoritative.

For existing-profile edits or cancellation, use the Profiles task's
[lifecycle guided interaction](../learning-assignment-profiles/ora-resource/ora_lifecycle_execution.md#guided-interaction)
instead of this creation questionnaire. It provides current cancellation reason
menus, retains earlier answers and avoids repeating pending questions.
Edits also have an executable
[guided edit dialogue](../learning-assignment-profiles/ora-resource/ora_lifecycle_execution.md#guided-edit-dialogue):
reuse supplied intent, offer local audience/due-scope choices, read current
configuration menus before asking, browse actual report choices and select
current removal entries by readable labels. Do not ask users for lookup codes,
criterion IDs or another report name when one is already retained.

## Collect choices before asking for codes

Reuse answers already supplied for the same profile or explicitly confirmed
shared scope; do not treat a reply for one profile as an answer for another. An item
number identifies its family when the user has explicitly said it is a course,
learning path, self-paced item or Event; do not ask for that family again. Accept natural
phrases such as required, one-time, ongoing and today. Resolve today in the user's
timezone and show the resulting date. Keep external codes out of ordinary questions.

Use the available question/selection tool, such as `request_user_input_async`,
for missing business decisions. Use clickable choices when supported; otherwise
show a short numbered list. Ask one decision per question and group at most three
related questions at a time. Do not combine attribution, manager inclusion and
environment into one free-text answer. A preselected option is not an answer.
Selections collect intent and never authorize a load.

Use `assignment_intake.ProfileIntake.questions` for each profile to group missing
learning identity/target answers, then unresolved assignment choices using
current lookup meanings. The underlying `next_questions` accepts one profile's
answers only. Keep
pending question keys so an asynchronous question is not sent twice. An empty
question list is not readiness: choice discovery or conditional business checks
may still be pending. Collect Assignment Name with other local setup information
when practical, so Required/Voluntary, Once/Continuous and Assign As can share one
three-question batch after their readers are ready. Preserve the existing project
and prevalidation decisions; do not repeat them for the same target and scope.

### Per-profile answers and explicitly shared values

Create one private `ProfileIntake` for the complete requested set, identified by
stable Profile References. Ask for each profile's applicable information and
name that profile (and learning number/title when known) in every question.
Collect one profile at a time, in batches of at most three questions. Use
`scope_questions` for conditional owner questions as well as `questions` for the
basic choices; retain their profile-specific pending keys.

This applies to learning/type/name, the complete audience and manager inclusion,
Required/Voluntary, Once/Continuous, Assign As, dates and initial/later-joiner due
rules, withdrawal, frequency, Evaluate As, renewal/validity/prior-completion
rules, notes and optional DFF choices when applicable. Do not infer
common settings from a list of learning items, identical defaults, or one reply
such as "Full reporting hierarchy" or "30 days". "Same unless you specify
otherwise", a preselection, silence and generic "proceed" are not shared-input
confirmation. Project, environment and readiness choices can be collected once
with explicit whole-request scope; keep that scope distinct from profile settings.

Record actual profile-scoped replies with `record(reference, values,
user_confirmed=True)`. Recommendations and inherited defaults stay proposals
until the user accepts the displayed values for that named profile. A compact
"Use these shown defaults for Profile A" choice is sufficient; do not require
one confirmation per field. Preserve each default's original source separately
from the user's acceptance. Reuse already explicit per-profile answers without
asking them again, including populated source rows linked to that Profile Reference.

To reuse any values across profiles, call `propose_shared(values,
profile_references=[...])`. Display **every value being shared and the exact named
profiles**, including any existing answers it would replace. Render
`sharing_question` with readable owner meanings; its title includes the concrete
values, targets and replacements for text-only question tools. Custom rendering
must preserve that information. Apply it through
`confirm_shared(..., user_confirmed=True)` only after an explicit response such
as "Apply these values to Profiles A, B and C" or a contextual affirmative to
that concrete confirmation. A user instruction that already names the values
and profiles is sufficient confirmation; do not ask twice. Partial or unclear
scope requires clarification. Only the named fields/targets inherit those values.

Changing a proposed value, an existing target answer or the target list requires
a fresh shared proposal and confirmation. Later profile-specific changes stay
local; newly added profiles receive no earlier shared answers. Sharing audience
intent still requires a separate `AudienceDraft` and owner/context bindings for
each profile. Do not share live audience drafts, resolved observations or captures.

After each profile's applicable owner questions resolve, call `finish` with
their `required_fields` and the current `revision`. This is a local completeness
check, not another user approval. Build business requests from that profile's
`answers` only; finish must not promote unconfirmed recommendations. Pass the
same live `profile_intake` to `profile_proposal.build_proposal` and
`select_for_core`, including when different item contexts require one proposal
per profile. They bind its per-profile review and reject missing/stale input
state before Core capture. Keep this state private, as with audience drafts.
Shared-input confirmation never replaces Core's single load approval.

Use `assignment_intake.optional_detail_questions` to offer only No additional
details, Note to learners, and Other settings, scoped to the current profile.
Reuse supplied answers and earlier declines. Do not offer Related Materials
files or URLs; [Related Materials are unsupported](related-materials.md).
An explicit request requires a revised scope before proceeding.

A title containing “Course” does not establish the learning family. If the answer
provides only a title, retain it and ask the family with the supported choices;
do not run a course-only lookup first. Request a number only when the selected
owner route requires it or authorized title resolution cannot resolve the item.

### Build the audience with selections

For the first audience question, offer the complete `Selection Method` list in
`references/profile-workbook-schema.json` (relative to this functional area),
not a few examples in a free-text question. These are local supported routing
choices; presenting them needs no tenant lookup. Accept one or several selected
types and retain all of them. If the host supports only single selection, collect
one entry and offer **Add another audience** / **Done** after its details.
Do not describe that host limitation as a single-audience restriction.

Collect each entry separately, including multiple entries of the same type.
Ask only that type's missing details: learner, file, manager and inclusion,
existing group/list, or analysis selection. Keep one editable audience list for
one assignment; allow entries to be added, corrected or removed without losing
the remaining answers. Show each entry's type and business reference before
approval. Preserve cross-source overlap for native union processing; identical
resolved criteria are still subject to the existing duplicate checks. A selection
does not establish reference access or execution readiness.

### Retain and check the complete audience

Use [assignment_intake.py](../scripts/assignment_intake.py) `AudienceDraft` from the
first audience answer, including for one recipient. Its entries are private
in-memory business intent, not a Fusion payload. Keep one draft per profile.

1. Use `question()` for the complete type menu. Call `add` for **every** selected
   type, including selections with missing details; never retain just the first.
   Collect and `edit` only the selected entry's missing reference/inclusion.
   For report references, reuse the report browse/search and exact-name owner.
2. Show the current list with `entries()` and present the `audience_action`
   question returned by `question()`: **Add another audience / Edit or remove an
   audience / Done**. Pass the user's actual answer and the displayed revision to
   `respond`. Add another reopens the full type list; edit/remove preserves the
   other entries. A selected report, successful lookup, silence or a preselected
   option is never Done. Ignore stale replies and display the current draft.
3. `finish(expected_revision=...)` may also record an explicit initial “only these”
   instruction or all rows of a user-supplied complete audience table. Do not ask
   an extra Done question when that intent is already explicit. Never reconstruct
   a complete audience from the subset that happened to resolve successfully.
   Keep original source rows and any extraction findings; unreadable/unsupported
   entries stay unresolved in the existing intake checks.
4. Before each declared owner lookup, retain `resolution_request(key, context=...)`
   beside that request and return it unchanged with the result. After reference
   checks, call `bind_resolved` with a mapping from **every entry key** to
   `{request: original_request, criteria: [...], sources: [...]}` and the current
   environment/principal/learning/Evaluate As context, including the verified
   origin/host whenever present. Never generate a new request envelope around an
   old result after the business reference changes. Unchanged entries may reuse
   still-fresh same-context results. Each entry retains its
   native method. “Manager and reports” binds both the hierarchy and that same
   manager's Person criterion. Keep FILE digest/attachments and dynamic report,
   group and list references through their existing owners; do not flatten them.
5. Pass `audience_draft=draft` to `review_for_proposal`. A missing/open draft is
   Needs input; missing, changed or incomplete bindings block preparation. The
   returned `intake_review` includes all business entries for the final review.
   Pass `audience_drafts={profile_reference: draft}` and the independently current
   `current_context` to `select_for_core`; it rechecks the live draft and target
   before capture. Do not fill current context by copying the old proposal. An
   edit invalidates completion and the
   previous review. Finish the revised list, rerun the affected reference checks,
   rebind it and rebuild the proposal. Other answers remain available.

Keep the draft alive through exact Core capture checks and the immutable preview.
If a user changes an audience after capture, discard the stale preview and
prepare a new one; do not apply approval to the earlier version. `Done` is intake
completion, **not** permission to submit. Core still owns execution approval.
Call `close()` when the private context is released. Do not write drafts,
bindings or `intake_review` to project artifacts. On memory loss, report what is
missing and reacquire only the necessary private inputs; do not infer them from
sanitized count summaries. These local guards do not authenticate a host's claim
about what the user selected or replace any owner/readiness/permission checks.

When analysis is selected, offer **Browse/search reports** or **Enter exact name**.
Use the declared catalog browsing step in the report contract only after its
normal project/task/target/access gates. The selected catalog name must still
pass independent exact-name resolution. Do not require an exact name merely to
ask which selection method the user wants.

An explicit family prefix such as `SPL - <title>` can identify Self-Paced Learning
separately from its title. Retain the original text and use the extracted title
through the existing owner discovery route when the intent is clear; confirm
ambiguous prefixes. Discovery never replaces independent number/item verification.

### Resolve an Event supplied by title

Accept an exact Event title without first asking for its number. At the selected
item-reference step, use [Event title discovery](event-title-lookup.md) through
Core after the normal task, target and read-access checks. A unique match is
independently verified and needs no extra identity confirmation. For multiple
matches, show Event numbers and schedules/time zones and ask which Event the user
means; repeat the current lookup with that selection. No exact match calls for a
corrected title or Event number. Failed, denied or incomplete reads mean the
check could not be completed, not that the Event is absent. Preserve supplied
numbers/IDs and use their existing exact owner route directly.

### Resolve an existing User Group

Accept the group name or number. At the declared group-reference step use the
[user-group contract](user-group-contract.md). Show its title, number and available
participant count, then the complete current active count and observation time.
Offer explicit number choices for duplicate names; do not choose the first match.
Retain the native group reference for Continuous, without converting it to people
or a file. An empty group cannot establish a nonempty audience on its own. A missing group is a dependency owned by
Learning Audience / Manage User Groups; do not create it here. Failed/denied reads
mean the check could not be completed, not that the group does not exist.

### Clarify person identity with a simple follow-up

A person's name expresses whom the user means; it is not proof of a unique
current identity. If only a learner or manager name is supplied and no current
verified match or permitted candidate list is available, ask one short question:
"What is the manager's work email address or person number? This will help me
identify the right person." For an individual assignment, say "learner's" instead.
Make clear whose identifier is needed: for direct reports, ask for the manager's,
not every report's or the requester's. Either identifier is enough to continue
identity resolution; do not require both or ask for an internal person ID.

Reuse a supplied email/person number and current verified identity. A name that
already resolved uniquely through the authorized owner needs no extra question.
If an authorized search returns several candidates, present the minimal permitted
distinguishing details for selection, or ask for work email/person number. Never
choose the first match. If a complete successful search returns no match, say
"I couldn't find a matching person. Could you provide their work email address
or person number?" Do not claim no match or multiple matches before a search,
or interpret denied, incomplete or failed reads as no match.

Collecting an identifier is conversational intake, not authorization for an
external read. Resolve and revalidate it only at the selected workflow's declared
person-reference step after its scope, readiness, target and access checks.
Preserve the requested audience and keep personal values in memory under the
existing persistence rules.

### Separate missing answers from workflow limitations

Ordinary FILE creates use Core Data Loader with current text LOCAL/PARENT
mappings and nonnumeric staging keys under the
[person-file contract](person-file-source-contract.md#collision-protection-and-evidence-reuse).
A new machine needs no successful historical run or deployment confirmation.
Keep integration checks internal; never ask the business user to supply database
rows or interpret hidden payload flags. Current metadata failures and unsupported
mappings remain workflow findings, with the exact sanitized diagnostic retained.
Do not substitute a direct REST creation route or change the selected audience.

Use **Needs input** for a missing person identifier, Assignment Name or other
business answer the user can supply. Ask the smallest useful follow-up and retain
everything already known. Do not present an internal validation report as the
first response to an ordinary missing answer. For a missing Assignment Name,
ask "What would you like to name this assignment?" rather than inventing one.

A missing secured audience-preview reader is separate from an identity
ambiguity. Apply [the released policy](released-create-compatibility.md) before
reporting a blocker: an ordinary single or mixed Directs/Org create can use its established
Fusion-expanded route. Ask for a missing manager identifier, resolve it through
the declared owner and disclose: "Fusion will determine the reports during
processing. I will check the resulting assignments afterward; the eligible count
is not verified in advance." Do not ask for an extra waiver.

If the user requires the eligible count before creation or strict requirements compliance,
retain that requirement. Explain: "I can identify the manager, but this workflow
cannot yet verify the eligible reports in advance. That check needs to be added
before I can create an assignment with this requirement." Do not claim that an
email/person number fixes the missing check or that Fusion rejected creation.
Failed, denied, stale or known-empty evidence and unsupported audiences still
retain their own blockers. Preserve all personal values in memory.

For a failed person lookup, explain that the check could not be completed and
give the actual recovery action; ask for a corrected identifier only when the
evidence supports it. Do not ask the user to provide a code or resolve an
internal provider, schema or adapter issue.

### Apply effective defaults before asking configuration questions

The [requirements preparation contract](profile-requirements-preparation.md) supersedes older
instructions below to ask separately for every missing configuration value.
Use explicit user input, then selected-learning, tenant and delivered effective
defaults after authorized item/type selection. Record each origin. Resolve
Start Date in the user product context. Present applicable defaulted settings
together for each named profile and record the user's acceptance or changes.
Reusing them across profiles requires the explicit shared-value confirmation
above, even if every selected item currently has the same default. Final Core approval of
the exact create plan remains authoritative. Never infer default codes from
the observed UI labels or another target's examples.

Use the declared [selected-item reader](profile-item-defaults.md) for configured
validity and renewal settings. Preserve explicit overrides and show inherited
values together in the proposal; refresh them when Learning or Assignment Type
changes. The tenant metadata-rule reader gap in
[the source contract](profile-source-contract.md) still applies. Describe/server
fallback values do not establish those effective defaults. Batch unresolved
choices instead of inventing values or promising a fixed number of questions.
An unsuccessful item read is a reference failure, not evidence that it has no defaults.

### Bounded choice discovery

For released administrator creation, follow the Profiles skill's access handling:
no separate Role Access Check provider is required. The declared Core clients
use the authenticated principal; denied, failed or incomplete reads stop that
operation. A missing standalone privilege reader is not a create-intake blocker.

Before lookup-backed questions, select the project, exact Profiles task and
administrator create intent. Reuse an already confirmed environment; ask once
early if the target is unresolved. Check the active Run Book, actual unwaived
Core task-plan readiness, target/principal binding and reference-read access.
Reject any already-known unsupported actor, item family, audience or operation
locally, preserving its requirement and named blocker.

This intake phase selects only the current Profiles Describe and its declared,
same-origin LOV reads through the existing Core client and
[lookup owners](../learning-assignment-profiles/ora-resource/ora_reference_lookups.md):
`resolve_assignment_processing_mapping`, `resolve_assignment_assign_as` and
`resolve_assignment_due_lookups`. Missing business choices are the reason to
discover options, not a reason to invent placeholder profile fields or mark
`validate_execution_scope` passed. Do not resolve catalog/person/profile state,
scan a learner population, obtain populated samples or start a load during this
limited discovery phase. Those operation-specific reads still require the
selected scope check in the Profiles workflow.

For a selected Analysis report audience, this bounded discovery phase also
selects `analysis_reports.browse` through the same Core catalog POST in the
report contract. Candidate browsing requires the active Run Book, ready task,
verified target/principal and Evaluate As context, but not a report name or
resolved learning item. This exception permits catalog choices only; it does not
mark `validate_execution_scope` passed. Exact resolution, definition preparation
and loading still require the completed scope and selected item context.

Display current lookup meanings and retain their exact codes privately. Follow
complete pagination, enabled/effective checks where advertised and existing
ambiguity/error handling. Never copy a tenant's attribution list into this guide,
reuse another environment's choices or select the first returned value. Reuse
fresh observations for the same target and principal; revalidate on context
changes without asking the user to repeat answers that remain valid.

Where Describe supplies an explicit enum/description but no LOV, present only
those verified values intersected with the supported create matrix. Do not invent
a LOV endpoint. If a necessary live lookup fails or is incomplete, retain the
draft and report the unresolved choice; asking for a raw code does not repair it.

## Which fields should offer selections?

| Business decision | Presentation | Source and mapping |
| --- | --- | --- |
| Assign As | Current attribution names, with no spelling or code entry required | Current advertised `assignAsLOVVA` through `resolve_assignment_assign_as`; retain the selected `LookupCode` |
| Assignment type | **Required** — completion is expected and needs a due rule; **Voluntary** — optional learning | Current Describe and the supported `assignmentType` values; use an advertised LOV only when its reader is declared. Retain the verified required/voluntary code |
| Assignment frequency | **Once** — evaluate the audience once; **Continuous** — keep reevaluating who matches | For Events offer Once only; retain an explicit Continuous request as `EVENT_ONCE_REQUIRED`. Complete current `processingRuleVA` through `resolve_assignment_processing_mapping`; preserve its external code, never a Y/N substitute |
| Learning family | **Course**, **Learning path**, **Self-paced learning**, **Event**, only if unresolved | Supported local routing choices, not a new Fusion lookup |
| Audience | **Individual**, **Person-list file**, **Direct reports**, **Full reporting hierarchy**, **User group**, **Worker assignment filtered list**, **Learning assignments filtered list**, **Analysis report criteria**, as applicable | For User group accept its name/number and show title/number/count under user-group-contract.md. For Worker assignment filtered list accept its exact name/native number and apply worker-filtered-list-contract.md, including current selection permission; keep the list dynamic. For Learning assignments filtered list use its exact name/native number and learning-filtered-list-contract.md with the distinct Learning action and Learning Records category. Explain hierarchy versus a saved Learning group when ambiguous; preserve explicitly requested unsupported methods and their blockers |
| Include the manager? | **Reports only** or **Manager and reports**, when a manager hierarchy is selected | Local scope decision, not a lookup or an assumption about the Org criterion; see the coverage rule below |

| Start date | **Today** with its resolved date, or **Choose another date**, only if missing | User's date choice; accept a supplied date without asking again |
| Initial due rule | **On a specific date** or **After a set period** | Required Events offer a specific date only; never infer it from the Event schedule. Other families use verified current `assignmentDueDateType` modes. Then collect only the date, or the positive quantity and supported unit |
| Due-period unit | Current readable units, such as the returned meaning for days or months | Current advertised `assignmentDueInUnitsVA` or `ongoingDueInUnitsVA` through `resolve_assignment_due_lookups`; do not invent units |
| Due rule for people added later | **After a set period** or **On a specific date**, only for Continuous | Verified current `ongoingDueDateType` modes, with the subsequent-run fields kept separate from the initial due fields |
| People who stop matching | **Keep their assignments** or **Withdraw their assignments**, only for Continuous | Explicit local policy choice mapped to `withdrawOnProcessing=N` or `Y`; use the effective product default when omitted and disclose its effect |
| Processing frequency | For Continuous, use an explicit current choice or the validated Default on omission; show its origin without per-field confirmation | Follow [frequency preparation](profile-processing-frequency.md), current Describe/LOV, exact Core capture and saved-value checks. Once/Events have no frequency; do not promise an exact run time |
| Evaluate As | For Continuous, accept a person reference or default to the verified logged-in user; offer a choice for ambiguous names | Follow [secured Evaluate As](profile-evaluate-as.md): verify eligibility through EvaluateAsSearch, rebuild audience evidence under the effective context, and check capture/saved ID. Once/Events have no Evaluate As |

For **Analysis report criteria**, retain the exact analysis name or full catalog
path in Reference, with Identifier Kind **Report name**, **Report path**, or blank
to infer a path from a leading slash. Preserve case, spaces and the original
input. The declared resolver must verify the supplied parent path against the
service-returned configured folder before binding the native report name; another
folder or nested subfolder is not supported. Do not ask for a report ID, browser
URL, roster or manager inclusion. Creation requires
the declared current catalog lookup and normal loader checks; an intake draft
alone is not execution-ready. Keep the report dynamic and disclose unverified
advance population. See [report contract](analysis-report-qualification.md).

Offer current due-period units as selectable meanings; accept an unambiguous
phrase such as "15 days" without asking for the unit again. Initial and later
periods remain independent. Group verified defaults for one acceptance, preserve
earlier answers and ask only unresolved business decisions.

Dates, quantities, item identifiers and search terms can need free text; lookup
labels do not. A date picker can be used if the host provides one. If a list is
long, offer search or further pages rather than truncating it into an apparently
complete shortlist. Distinguish duplicate meanings with minimal supported context
and a code only when needed. If a typed abbreviation is not an exact current
meaning, offer matching available choices for explicit selection rather than
silently translating it. Preserve exact code inputs from technical users after
the same current validation.

## Ask only the next relevant questions

1. **Learning and people.** If neither is known, ask what to assign and to whom.
   For an unresolved named learner or manager, use the simple person-identity
   follow-up above; reuse verified identities and supplied identifiers.
   Resolve an ambiguous hierarchy/group meaning and manager-inclusion intent
   before preparing an audience. Keep names and lookup search terms in memory.
2. **Assignment choices.** After authorized item/type selection, resolve effective
   assignment type, Once/Continuous and Assign As defaults. Show those values
   with origins for this profile and collect its choices or acceptance together.
   Preserve explicit user choices; share only within confirmed named scope.
3. **Dates.** Use the product-context current/configured Start Date when omitted.
   Show that date for this profile's acceptance. Required creates need a complete effective initial due rule. Ask for a missing
   specific date only when no supplied/inherited value exists. Voluntary has no
   due rules; reconcile incompatible supplied instructions without converting
   the assignment type or offering unsupported due-date configuration.
4. **Continuous follow-ups.** For Required Continuous, establish the separate
   effective due rule for later entrants and its date or period; present valid current
   defaults for this profile's acceptance alongside unresolved policy inputs. Do not assume that
   the initial fixed date also applies to future joiners, or propose 30 days as
   policy merely because an example used it. Use the effective keep/withdraw
   default as a proposal for this profile when omitted. Skip these questions for Once. Voluntary
   due rules are inapplicable; reconcile explicit incompatible instructions.
5. **Review and load.** Resolve the selected scope and perform normal independent
   reference reads, Core capture and all task checks. Show a compact business
   review with the learning title/number, target, audience and manager inclusion,
   type, frequency, start, initial due rule, later-joiner due rule when applicable,
   attribution and withdrawal choice. Correct only unresolved fields. Present
   this context alongside Core's unchanged preview; do not add a second generic
   confirmation of the same load or treat an earlier intake answer as approval.

Continuous audience reevaluation does not mean annual renewal or reassignment
after completion. Explain that distinction only if the request is ambiguous.

## Make manager inclusion visible before approval

Do not promise that a full Org criterion includes its root. Establish coverage
from the selected contract and attributable target evidence. If inclusion is
unresolved, disclose it before approval rather than presenting it as verified.
When the user requests the manager too, keep an explicit Person criterion for that
resolved manager alongside the hierarchy in the same profile, using the
[mixed-audience contract](mixed-audience-contract.md). If the hierarchy also
includes the manager, preserve the overlap for native union processing. Show this
selection in the ordinary Core preview; do not silently add a manager, split the
requested profile or submit another load. Resolve only missing identities and
retain any unresolved selection as an actionable finding.

Readback must check manager inclusion when requested and report the combined
scope accurately, preserving successful reports if the manager remains unresolved.
Never turn a verified hierarchy count alone into proof that everyone requested
received an assignment.

## Keep the conversation readable

Do not repeat a pending question in a separate final response. Retain the current
draft, ask only missing answers, and continue independent preparation while
waiting. Keep routine project, metadata and source handling in concise progress
updates; preserve mandated Core dashboards and immutable approval output.

Use short progress updates about the business result or an actionable blocker.
Keep schema names, native keys, token/cache details and routine internal repair
steps out of intake questions. Keep internal blocker codes in sanitized diagnostics;
tell the user what is missing, whether they can supply it, and the next action.
Maintain the prescribed token log and report its
estimate once with the outcome, not between each question. Report creation,
observed assignments and future-processing/search limits accurately, using
counts rather than dumping learner records.

Use [assignment_outcome.py](../scripts/assignment_outcome.py) `summarize` with the
actual sanitized readback to distinguish creation, confirmed learner successes,
audience coverage and search visibility. For example: “The assignment was
created, and 3 successful learner assignments were confirmed. Fusion shows an
audience criterion total of 6, while the learner check returned 3 records. The
counts have not been reconciled, so I cannot confirm full audience coverage.
This does not prove anyone was missed. Appearance in Learning search has not
been verified.” Keep real errors/pending results visible. Never describe an
unperformed search check as a failure or treat successful ingestion as verified
search visibility.

For the automatic profile-index follow-up, use the
[index outcome messages](profile-search-indexing.md#user-facing-index-outcome):
report the actual job ID and ESS outcome, ending with "Search visibility was not
checked." Finish this branch after monitoring; do not start a profile search or
UI check unless the user separately requests it. Keep learner-record search
evidence separate from profile search and preserve actual creation, audience and
unsupported-scope findings in the overall response.

Reuse the existing preparation, capture and monitoring helpers in one active
host context. Load the runtime and task resources once per unchanged context;
refresh only stale or changed evidence. Use Core's current public interfaces and
the installed artifact tool's documented byte export when an in-memory workbook
is needed. Do not rediscover API shapes by printing private results or create an
alternate serializer/execution route. Keep Core's required preview and progress
reports, but omit extra dashboards and a second generic approval question.

Assess optimization with observed question rounds, questions, repeated questions,
completion of all requested audiences, and elapsed preparation time. Do not use
file-size token estimates as measured model usage or claim live latency gains
from local tests. A shorter conversation is not a success if it drops intent.
