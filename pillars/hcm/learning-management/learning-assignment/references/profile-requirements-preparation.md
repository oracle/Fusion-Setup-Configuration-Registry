# Profile business preparation

Source: implementation requirement requirements, Profiles LAP-01 through LAP-08,
reviewed version 7, 2 November 2026. Delivery story: implementation requirement.

## Intent and identity

Create profiles for existing Courses, Learning Paths/Specializations and Self-Paced
Learning, plus existing Events under [the Event contract](event-create-contract.md). Initiatives and profiles name the same object; Continuous evaluates
membership and does not imply renewal. Offerings remain excluded. Events use Once only and a specific due date when Required;
Event renewals and capacity increases retain their separate qualification blockers.
Retain a user-provided Assignment Name per profile, the exact resolved Learning,
and intended audience. A generic UI name is not an acceptable generated name.
Creation does not include maintenance of an existing profile.

Collect answers independently for each Profile Reference under
[per-profile intake and explicit sharing](friendly-intake.md#per-profile-answers-and-explicitly-shared-values).
Use the private `ProfileIntake` through proposal selection, even when item
contexts require separate proposals. Copying an audience, rule, accepted default
or other business answer to additional profiles requires explicit confirmation
of the concrete values and named profiles. Repeated values explicitly supplied
in individual workbook rows already have per-profile scope. Do not fill blank
rows from another profile or a global conversation answer.

## Workbook and readable-source intake

Offer [the business intake workbook](../assets/learning-assignment-profiles-intake.xlsx).
Follow [bulk template preparation](bulk-template.md). Profiles contains the
business fields including Assign As; Audience holds one or more rows per
temporary Profile Reference, manager inclusion and optional roster sheet/column.
Processing supplies conditional due rules; Required needs a complete deadline
unless valid defaults supply it. Renewal and Validity are optional and support
structured choices plus ordinary-language rules. Instructions, Field Guide and
Choices are reference-only, never submitted rows.
Profile Reference is not a generated profile number or server key. Do not ask
users to complete irrelevant optional sheets.

Use [profile_intake.py](../scripts/profile_intake.py) `read_xlsx` for captured XLSX
bytes or `csv_table` for a captured CSV with its explicit sheet role. Pass tables
to `collect`, including all extraction findings. It retains file/sheet/row data,
joins all audience/rule rows, and identifies missing identities, duplicate links,
orphan rows, conflicting rule rows and unreadable cells. Numbers used as identities
must remain text; numeric identifier cells require correction because zeros may
already have been lost. Supported Excel date cells and ISO date text retain the
calendar day. Formula/error cells cannot provide required business values.

For conversation, structured tables, documents, presentations, PDFs and images,
use the host's applicable readable-content capability, then pass extracted
`{sheet, records:[{fields, source:{file,sheet,row,page}}]}` tables to `collect`.
Keep page/region information when there is no physical row. Explain unreadable,
password-protected or ambiguous portions and retain successfully extracted
portions. Never claim that this XLSX/CSV reader parses other binary formats.
Never discard an extraction finding because another independent row is readable.
Resolve and correct affected rows before calling them Valid.

Use `business_requests` after `collect` to prepare the business-to-native handoff.
It maps Assignment Name, Start Date and Note to Learners, treats blank optional
workbook cells as omissions, and retains source/origin details. Learning and
lookup/rule inputs stay with their declared interpreters; supplied advanced or
unknown fields remain in pending_interpretation. Resolve every pending supplied
instruction before finalizing a row; never silently omit it or mark it Valid.

Intake returns Draft/Needs input, not execution eligibility. Resolve each Learning
through its catalog owner; one resolved item becomes one named proposed profile.
Do not interpret several learning numbers as one item, generate missing names, or
guess an audience link. Preserve explicit rules and source references privately
through corrections, default resolution and Core capture. The workbook is not a
Data Loader template and must not be uploaded as profile learning material.

For a sanitized local check, run `profile_intake.py --input <source.xlsx> --dry-run`.
It prints counts/codes, not extracted people or business data. A blank distributed
template correctly reports NO_PROFILES. Rebuild the reusable blank asset with
[build_profile_workbook.mjs](../scripts/build_profile_workbook.mjs) using
the [Learning spreadsheet runtime](../../learning-management-common/references/spreadsheet-runtime.md);
`--help` and `--dry-run` disclose local generation. Existing
output paths are refused. No generator step selects a Fusion operation.

## Roster normalization through the existing owner

For an explicitly selected FILE audience from quoted/multi-column CSV, spreadsheets
or readable extracted attachments, use [profile_roster.py](../scripts/profile_roster.py).
Select the roster sheet, identifier column and explicit person_id, person_number,
email, full_name or partial_name meaning. `read_roster_xlsx` reuses bounded cell
extraction; CSV can use `csv_table(..., require_profile_reference=False)`.
Pass extraction findings into `normalize_roster`. Other attachment extractors
supply the same fields/source rows. Preserve every position and source reference.

The callback is the existing Learning Audience person lookup/select adapter,
bound to the selected target/principal and Learning assignee scope. Preserve
literal matches, complete pagination, returned candidate versions and explicit
selection; never pick the first name match or switch privilege/resource on failure.
Fresh ID/number consistency (and work email when selected) is required. No partial
submission file is returned while any row is unresolved. Correct the source or
present an explicit corrected subset in a new proposal, retaining excluded counts.

After all approved rows resolve, `prepare_file_roster` calls the existing
person-number attachment preparation and independently revalidates the identities.
It detects changed source or resolution content. Explain conversion and duplicate
counts before Core capture. FILE remains FILE; this adapter never flattens a
hierarchy/group/filter/report or silently changes Person selection to a file.
Continue with the exact existing native attachment linkage, retained private
CapturedPersonFile context, Core approval, and full learner readback. Keep rosters,
private candidates and digests in memory, not the project workspace.

## Defaults before capture

Use `scripts/profile_defaults.py` relative to this functional area to combine
explicit user values, applicable selected-item defaults, tenant/business-rule
defaults, then delivered defaults. Inputs to that pure helper must already be
bound to the current target, principal, selected item and assignment type by the
host's declared authorized readers. A caller-provided dictionary does not prove
that a default was observed. For selected-item validity/renewal settings, use
`profile_preparation.review_with_item_defaults` at the declared
`resolve_assignment_learning_defaults` step under
[selected-item inheritance](profile-item-defaults.md). This connects the Core
item read to default merging, structured configuration validation and proposal
origins. A failed or incomplete selected read blocks; explicit nulls mean no item
value and allow the remaining precedence layers. Tenant/business-rule evaluation
still needs a separate declared reader. Ask unresolved business choices using
current verified choices and present resolved defaults for the named profile's
acceptance under the per-profile intake contract; do not invent defaults or start exploratory calls.
Explicit user configuration remains valid under its normal checks.

Use the current product-context date when Start Date is omitted, unless a higher
priority configured date applies. Preserve date-only values. Include default
origins together for that profile's acceptance without asking per-field approval.
Accepting the values for one profile does not apply them to other profiles.
Product labels
observed in the requirements (Required, Continuous, Learning Department, Default frequency,
authorized logged-in Evaluate As, withdrawal checked, initial relative 30 Days)
are guidance for discovering current defaults, not reusable native codes or
permission to assume another target's configuration.

Pass independently resolved learning/actor identities using `resolved` (or
`resolved_values` in connected preparation) so their origin is Resolved, distinct
from User-provided and Inherited/defaulted. Resolved data cannot generate an
Assignment Name, profile number, system ID or process state. Explicit conflicting
user identities remain visible for current reference validation.

For a missing Minimum Days value on a Required Continuous specific new-assignee
deadline, the resolver can recommend the established initial relative window
only when it is already expressed as 1–9999 Days. It records Recommended origin,
basis and acceptance in the exact proposal. It never converts months/years to an
arbitrary number of days, overrides supplied input or adds separate approval.

Only a justified recommendation is marked Recommended. Recommendations and
defaulted business settings require scoped intake acceptance as described above;
their source origins remain distinct. Never fabricate an Assignment Name, audience,
calendar anniversary or missing identity. Leave optional fields absent. Preserve
explicit invalid optional values until correction or explicit omission.

Remove inherited inapplicable fields in the business preparation, preserving
explicit conflicting values as blocking findings. Voluntary has no due/renewal
rules. Once has no Continuous-only controls. A rule switch removes only obsolete
inherited dependent fields; explicit conflicting instructions require correction.
After learning/type/mode changes, re-resolve relevant defaults and invalidate the
affected approval. Do not reuse a resolved prior draft as explicit user input.

## Validation and release boundary

Use [connected audience/business preparation](profile-audience-preparation.md)
and [profile_preparation.py](../scripts/profile_preparation.py) before constructing
the current business proposal. Multiple Person rows have a concrete current-schema
builder and full criteria/learner readback adapter. Combinations of Person, FILE,
Directs and Org use the [mixed-audience contract](mixed-audience-contract.md) with
one root, retained attachments, exact capture and combined native-union readback.

Run `assignment_policy.validate_profile` on the effective captured business
fields. It requires the name and Start Date; enforces native documented name and
description lengths, valid date-only input, initial due on/after start and stop
after start, and rejects Voluntary due/renewal conflicts. Conditional fields
still require their exact metadata and complete rule group.

Run `validate_execution_scope` before selected reference reads and again on
captured rows. Empty ordinary audiences are blocked. The currently qualified
routes include Person, person file, Directs, Org and existing User Group criteria, alone or combined
in one profile through their selected adapters.
For full requirements compliance, nonempty criteria alone do not prove an eligible
population: use complete secured pre-submit evidence. For ordinary single or mixed
Directs/Org creates, the [released policy](released-create-compatibility.md)
preserves native Fusion expansion with a fresh manager reference and mandatory
post-load reconciliation, explicitly marking advance counts unverified and requirements
audience compliance partial. Strict/explicit advance-count requests still block
without their reader. Failed or empty evidence cannot be discarded for this route.
Existing groups follow the [user-group contract](user-group-contract.md) for
title/number/count display, current nonempty membership and retained native
references. Missing groups route to Learning Audience / Manage User Groups;
do not create them here. Existing Worker filtered lists use [their connected contract](worker-filtered-list-contract.md). Existing analysis reports use [their connected catalog/native-expansion contract](analysis-report-qualification.md); pass supplied definitions through `review_for_proposal(report_definitions=...)`. Existing Learning filtered lists use [their connected contract](learning-filtered-list-contract.md), including distinct selection access and retained native criteria. Mixing an unsupported method with these methods does not release the unsupported component.

For renewal/validity groups, follow [the configuration preparation and capture contract](profile-renewal-business-rules.md).
Supply the structured models, current schema/Describe/choice observations and
validation time zone to connected preparation; bind the prepared configuration to
its source root, check actual Core-captured rows and verify saved settings after
load. Missing evidence stays blocking. Advanced groups, processing schedule/Choose
Run As and DFFs must not pass simply because a pure scalar validator returns no errors.
Require supported current native mappings and their complete operation-specific
validation/readback. Do not serialize UI labels as guessed payload attributes or
silently omit an unsupported requested configuration. Related Materials files and URLs are unsupported; do not offer them. Explicit requests require a revised scope, not a Direct REST or unqualified loader fallback.

## Proposal and execution

Use [profile_proposal.py](../scripts/profile_proposal.py) `build_proposal` after
assembling per-profile business data, source references, origin/recommendation
information, audience evidence/count/time, complete rules, optional data,
warnings and row issues. Context binds environment, principal and relevant
current observation identities. The host is responsible for authoritative,
current evidence; this pure helper does not attest supplied flags.

`duplicate_review` classifies exact business numbers, probable identical intent,
repeated input intent and similar names against the authorized existing baseline.
Similar names alone warn; other matches require a recorded user decision to
use/skip or deliberately create distinct work, with a unique business number.
Never convert a request to use an existing profile into an update operation.

Build a new version after edits, removals, corrections or fresh observations.
Call `select_for_core` with only the exact requested current Valid references and
the displayed proposal digest. It rejects stale/edited drafts and blocked,
excluded, unresolved or repeated references. The selected-content digest changes
for changes to its rows or context; independent row corrections do not alter an
unchanged subset's content. Neither digest is an execution approval. Revalidate
current identity/default/security/audience/duplicate evidence before Core capture;
changed observations require revision and Core's applicable current approval.

Retain per-row source references and user/default/recommendation origins privately
through Core capture and readback. Show Valid, Needs input, Blocked, Excluded or
Already exists accurately. Similar names are not exact duplicates. Ask whether to
use/skip an existing object or create a distinct profile; do not maintain it.
Only independent valid rows may be included in an exact approved subset. The
business review accompanies Core's immutable preview; it does not replace or
reconstruct Core approval. A changed scope or payload invalidates affected approval.

Use only the declared Core route. Keep persistence, audience processing and
assignment outcomes separate. Preserve successes, reconcile uncertain outcomes,
and never replay a create or process request to repair missing assignments.
No new audience adapter or execution capability is released by this reference.
