# Course field creation and sparse maintenance

Use the [Course live-session workflow](session-workflow.md); historical acceptance does not certify this migrated route.


Use the existing Data Loader route for one new Draft/Public Course or one
existing Draft/Active Public Course. Multiple existing Courses use the same
per-item contract in [one combined update session](batch-and-monitoring.md). This scope updates defaults/settings;
it does not enroll, withdraw or reconcile learners. See the
[capability matrix](capability-matrix.md) for field-dependent conditions.

## Inputs and field groups

For update, retain operation update, exact object_key (Course number), verified
object_id, existing cap_number, row_id, target, principal and Run Book. inputs
contains only supplied changes plus optional learningItemNumber and
effectiveDateIntent. The number identifies the existing Course; it cannot
change. Omitted dates use RangeMode=UPDATE (Fusion's processing date); an
explicit ISO date uses the established RangeStartDate policy.
For the four publication/feature date fields, current Describe may advertise
`datetime`; retain the existing calendar-date `YYYY-MM-DD` input contract and
date/UTC-midnight readback comparison. Other datetime fields remain unsupported.

| Group | Wire fields / implementation | Required validation and evidence |
|---|---|---|
| Definition | learningItemTitle, learningItemShortDescription, learningItemLongDescription, learningItemIdealLearner, learningItemObjective, learningItemFormat, learningItemPublisher, learningItemLearningLevel | Independent exact text, current writable metadata and lengths; title collision search excluding only this exact ID; ORA_COURSE format; target enabled LOV codes. Never write derived learningItemDescription |
| Effort | learningItemMinimumEffortInSeconds, learningItemMaximumEffortInSeconds | Canonical nonnegative integers; resulting minimum at most maximum |
| Pricing | learningItemMinimumPrice, learningItemMaximumPrice, learningItemCurrency | Finite nonnegative decimals, ordered complete bounds, exact active currency |
| Publication/feature dates | learningItemPublishStartDate/EndDate, learningItemFeatureStartDate/EndDate | YYYY-MM-DD, actual calendar dates, ordered resulting interval; independent date/midnight readback equivalence |
| Capacity/waitlist | courseDefaultCapacityEnabled/Minimum/Maximum; courseDefaultWaitlistEnabled/MaximumEnabled/Maximum/Rule | Y/N flags, nonnegative integer bounds, enabled/effective target rule, retained counterparts; disabling that requires null clearing blocks |
| People/default resources | Author/instructor person numbers and types, coordinator person number, courseDefaultFacilitatorNumber/Type, courseDefaultInstructors | Exact owner-resolved identity, active state and compatible type/data scope; no display-name inference |
| Visibility/conversation settings | learningItemCommunityOverridesVisibility, learningItemLearningPathOverridesVisibility, learningItemConversationOverride/OnCatalog/OnEnrollment | Y/N values and current field mappings; no private-audience association |
| Validity/renewal/due periods | assignment fields enumerated in course_fields.py | Typed numbers, units/day/month counterparts, enabled target codes where LOV metadata exists, source-backed compatibility of the resulting settings |
| Enrollment/completion settings | assignmentInitialStatus; learningItemApprovalRuleESS/MSS; learningItemApprovalESSAutoActivate/MSSAutoActivate; learningItemEnrollmentVisibilityMSS; learningItemMarkCompleteMSS; learningItemLearnerDataCollectionTypeESS/QuestionnaireCodeESS; learningItemCompletionWorkflowEnabled; learningItemSupportedEvents; learningItemCompletionSignalCondition (legacy completionWorkflowEnabled/raiseCompletionSignal only when advertised); certificate enabled/file name | Target codes/flags and exact questionnaire/certificate reference; source-backed compatible settings. No actual learner operation |
| DFF | dff_values keyed by deployed child, separate from scalar inputs | Both WLF_LEARNING_ITEM and WLF_LI_COURSE metadata validation; DFF serialization remains blocked as documented in the capability matrix |

The exhaustive allowlist is [course_fields.py](../../scripts/course_fields.py)
plus the existing effort/capacity/waitlist fields in
[course_field_update.py](../../scripts/course_field_update.py). Unknown fields,
parent/association/lifecycle combinations, read-only fields and unmapped fields
block; no requested value is silently dropped. The historical combined create
route keeps its basic definition scope. Use parent-only creation followed by
separate association for expanded create fields.

## Instructor intent and clearing

Supply either a complete nonempty courseDefaultInstructors string or
instructorChanges with add/remove lists, or a replace list. Values are exact
instructor resource numbers. The source handler synchronizes the complete list,
so resolve the current full baseline first, apply the intent, resolve every
desired instructor, then serialize the complete comma-separated result.
The approval preview contains before/after lists and explicit added/removed
numbers. Never serialize instructorChanges itself or infer a writable list
from read-only detail rows. Duplicates, conflicting intents and removal of an
absent instructor block. Removing all instructors returns CRS-CLEAR.

Omission preserves values. Explicit null, blank and null sentinel values block
until source semantics and the existing loader encoding are both established.
The HAR contains null echoes, not evidence of intentional clearing.

## Current foundations and owner findings

catalog_foundations.collect delegates to course_field_update.collect_observation
using FoundationReads and unchanged shared clients. It resolves the exact
number/item, complete baseline, current loader/Describe mapping and bounded
activities, whereUsed, changeRequests and metrics. Lookup-decorated fields use
the current returned LOV or canonical lovResourcePath, with complete enabled
and date-effective lookup definitions. Counts cannot be missing, negative or
unknown. Scope flags cannot suppress applicable evidence gates.

The session assesses an unchanged, already-associated CAP when the complete
current field snapshot passes and independent Course permission and exact CAP
scope are established. [CAP integration](cap-integration.md) covers Active default
profiles and Active, successfully processed custom profiles with Everyone or
Contributors only visibility. Require the same exact CAP number from the Course
and owner read, and retain observed processing separately. A CAP read does not
establish contributor membership. Replacement uses its separate destination
eligibility checks; the Draft-create processing exception is not an update rule.

The Catalog's assisted owner-evaluation model is used for references and
behavior that its automatic readers cannot establish. The active workflow must
obtain and review the declared source/read evidence before retaining a finding;
a user-provided ready flag is insufficient. Store findings in foundations:

- field_references: exact desired identity list per field, with exact_identity,
  active_state and compatible_scope findings. Use the existing person,
  instructor, facilitator, currency, certificate or questionnaire owner route;
  unresolved routes remain LC-REFERENCES rather than invented REST calls.
- field_semantics: exact submitted values for validity, renewal, due and
  enrollment/completion settings, with compatible_settings and source_contract
  findings for the resulting state, including preserved counterparts.
- field_impact: one finding per changed field (activities uses its exact added
  number list), with history_preserved and no_reconciliation findings whenever
  metrics or existing activities/where-used are nonzero. Unknown impact blocks.
  Required reconciliation or pending change requests remain LC-RECONCILE.

Each finding envelope uses the existing request binding, checked_at/expires_at,
provider learning-catalog.manage-courses, source reviewed_owner_evaluation and
a nonempty report_reference. fields maps each field to value, result=pass,
evidence_ref and checks. Every named check contains result=pass and its own
evidence_ref. Failure/missing findings block. For updates, field_references
and field_semantics also bind baseline_fingerprint to fingerprint(course);
field_impact binds fingerprint({course, collections}). Recollect after baseline
or intent changes. These evidence records are not write permissions.

## Preparation, approval and readback

Use `course_session_runner` to validate captured sparse PATCH rows and all
business gates before Core's single approval. Parent changes, association and
activation remain separate requests. Preapproval observation does not close the
postapproval concurrency limitation CRS-AT-08.

On requested verification, use `course_readback` with the versioned Course
submission and original snapshot. Independently resolve the
same Course number and ID. Report load, identity, changed fields, preserved
fields and impact separately. Compare numeric representations without rounding
tolerance, dates only against date or UTC-midnight forms, instructor sets and
exact descriptions. Observe derived plain text separately. Existing membership,
usage/change requests and counts must agree with the approved baseline; drift
requires investigation and fresh evidence, never replay.

For a versioned session receipt with an explicit effective date, apply that date
to the independent Course finder, returned item and all child reads using the
documented `effectiveDate` query parameter. Bind the observed date context to
the approved request; current-date reads cannot verify a future-date update.
An omitted/current date retains Fusion's current context. This read context
does not prove stored effective boundaries or change the original baseline.
See [Oracle date-effective reads](https://docs.oracle.com/en/cloud/saas/human-resources/farws/Manage_Date_Effective_Objects.html).

Accepted/in-progress is pending. Failed/uncertain loads cannot become verified
from matching fields. Follow [batches and monitoring](batch-and-monitoring.md)
for 30-second polling, a 30-minute deadline, stop and resume.

## CAP replacement

`learningItemCatalogProfileNumber` is a supported update field under the
[CAP replacement contract](cap-replacement.md). The existing CAP remains the
current-course scope; the payload contains the resolved destination. Its dedicated
CAP owner and security checks replace generic LOV/reference inference for this
field. Existing field-impact, date, capture and readback checks still apply.

## Private Course and visibility maintenance

General field maintenance remains Public-only. Draft/Active Private Courses accept
CAP and/or explicit learningItemVisibility updates under the
[access effects contract](private-cap-replacement.md). PUBLIC/PRIVATE is validated
against current enabled target values and submitted mapping. Switching to PUBLIC
deactivates related audiences; include that effect in the preview. CAP changes may
create administration relationships independently of learner audiences.

Every update uses a current Describe-derived preservation baseline. Missing
advertised fields block; unsupported fields are absent from the contract, and
explicit null remains null. Loader mappings are checked only for submitted fields.
