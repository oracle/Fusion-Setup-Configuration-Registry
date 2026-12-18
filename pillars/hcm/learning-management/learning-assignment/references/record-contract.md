# Native LearningRecord lifecycle

Use the current native `LearningRecord` template through Core Data Loader, not
the REST profiles object. The generated manifest's blank REST businessObject
is correct for this HDL task. Sources and limits are recorded in [sources.md](sources.md).

Create/update use the native keys, required fields, status-dependent reasons,
comments and lifecycle dates. Preserve LearningItemNumber, AssignmentType,
AssignmentSubType and AssignmentAttributionNumber on changes. Use HDL subtype
codes ORA_EVT_SUBT_ADMIN and ORA_EVT_SUBT_SELF for their applicable origins.
Manager-origin records use ORA_EVT_SUBT_MANAGER and verified person attribution.
Required assignments need origin-appropriate attribution and a due date. Active records with renewal cannot transition to
another status. New externally assigned record numbers cannot start with OLC;
existing Oracle identities remain valid update targets.

Follow `validate_record` for supported field/date checks, with the independently
read item effective interval, renewal configuration and selected target business
date. The published HDL contract requires historical dates and ordered effective,
start, due, approval, completion, withdrawal and expiry dates. Completed required
learning needs valid-from and, with renewal, expiry. Actual effort uses hours;
CPE points require a type. Use UTC for supported completion/withdrawal timestamps.
An Active enrollment may have a current or future start or due date under LR-04.
Use the selected target business date to evaluate historical completion fields separately.

Read the exact administrator baseline and complete duplicate/child-assignment
scope before loading. Do not create an active course assignment over an existing
active/preactive child offering assignment. An authoritative native export must
bind all required identity/invariant fields; the learner/manager REST view alone
cannot establish this baseline.

## Logical deletion and permanent purge

Withdrawal and logical deletion are MERGE status changes. Preserve the existing
identity and require applicable reason, comment and lifecycle date. Independently
verify the resulting status after the load succeeds; learner transcript absence
is insufficient. See the [purge guidance](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-purging-oracle-learning-assignments.html).
Native DELETE with LearningRecordPurgeFlag=Y permanently removes assignment
history and related records. That separate operation is outside this selected
logical-delete workflow and must never be inferred or retried automatically.

## Operation completion

Use only Core-captured rows and exact current header/section order. The helper
cannot attest source capture, current lookups, authorization or a complete
administrator export. It does not build DAT/ZIP files or call Fusion.

Prepare through the existing persistent Core session only after the compiled
rule plan is complete. Return its ordered ruleResults, show the exact immutable
preview, use Core's contextual approval, and leave upload/processing/status
handling to Core. Classify failed rows separately. Retain no replayable load
approval or sensitive source/payload snapshots in the project. Track accepted
initiation, final loader status, affected row errors and independent business
readback separately. A qualified operator export supplies baseline and readback for the selected operation. An existing Deleted control is required for logical deletion. Hold that operation whenever the export or its scope is missing. [Report contract](../learning-records/references/coverage-qualification.md)
