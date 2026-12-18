# Assignment input validation

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and operation | Exact task identity, target/principal, requested operation, Core captured row identity | Stop the affected request | Select the declared task and operation; preserve full input | All requests |  |
| Current schema | Current exact loader object and native section/field mapping | Block before preview | Read the declared Core metadata contract | Any load | resolve_assignment_loader_schema |
| HDL record fields | Exact native component fields, MERGE action and supplied effective dates | Return row-specific errors | Apply the object-specific workflow and the current template, then compare all Core-captured rows with record_capture.review_capture | All load rows |  |
| Authoritative current record | Exact native identity, invariant values and renewal evidence | Block non-create and unqualified duplicate/readback checks | Use the qualified administrator batch result or optional BI report for the applicable stage and prerequisites | Any native stage or result verification | resolve_learning_record_baseline |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Record lifecycle | Run validate_record for create/update/withdraw/logical delete; MERGE status changes are separate from permanent purge | LearningRecord rows. Attempts and prerequisite items use their own native stage checks |  |
| Existing values | Require unchanged LearningItemNumber, AssignmentType, AssignmentSubType and AssignmentAttributionNumber and a matching record identity | Update/withdraw/delete | resolve_learning_record_baseline |
| Reason and dates | Validate required status-specific reason, comments, event dates, required-assignment due dates, CPE type and exact HDL enum codes. Read the full Oracle date constraints through record-contract.md; the helper is not the complete metadata validator | All applicable rows | resolve_learning_record_lookups |
| Renewal restriction | Do not transition an Active record to another status when renewal is configured or its state cannot be established | Status changes | resolve_learning_record_baseline |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Reference/schema/current-state evidence is missing, ambiguous, stale or denied | Blocked | Refresh through the owning declared read; no write or guessed substitution |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LR.VALIDATE_INPUT | decision | 1 | validate_input | passed->LR.CHECK_DEPENDENCIES;blocked->LR.RETURN_ISSUES | none | stop | Selected task request; apply only the documented operation and conditional rules |
