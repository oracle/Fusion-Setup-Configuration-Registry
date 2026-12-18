# Courses Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| learningItemType | ORA_COURSE | Create omits type | No; preserve a supported explicit value | |
| learningItemStatus | ORA_DRAFT | Draft-first creation is requested | No; send ORA_DRAFT explicitly and validate it rather than accepting the target ORA_ACTIVE default | resolve_course_lifecycle_values |
| learningItemVisibility | PUBLIC | Create omits visibility and the user approves Public visibility | No; never widen visibility silently | |
| Activation behavior | Separate operation | Every create or update | No | |
| Course number | Omit and let Fusion generate it | Create without a user number | No; preserve an explicit number only when the selected route supports it and uniqueness is verified; show generated-on-create in proposal and actual number in readback | resolve_course_identity |
| effectiveOf | RangeMode=UPDATE | Parent PATCH with absent date or normalized current intent | No; an explicit calendar date adds RangeStartDate=YYYY-MM-DD; no implicit end date or correction mode | |
| Effective-date preview | Effective on Fusion's current date when processed | Current-date parent PATCH | No; no separate date question or laptop-clock calculation; explicit dates remain fixed | |
| Batch failure scope | Block only the affected row | Some rows are invalid | No; preserve valid independent rows for preview | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.APPLY_DEFAULTS | decision | 4 | apply_default | applied->CRS.ENFORCE_DESIGN;preserved->CRS.ENFORCE_DESIGN;blocked->CRS.HANDLE_ERROR | CRS.RESOLVE_REFERENCE | stop | Validated Course rows omit only a documented safe default |

## Combined creation routing key

For the optional create_with_activities route, course_write_handoff.py initialize
generates and persists CourseImportKey once before approval-bound evidence. Resume
with that same request and key; omit the Course number so Fusion generates it.
The key is loader routing data, never a REST business attribute or retry guarantee.
Always send Draft explicitly. No SPL, Event or Course activation is implied.

Current Course extension behavior and remaining blockers are defined in the
[capability matrix](../references/capability-matrix.md) and
[field maintenance contract](../references/field-update.md). Apply these conditions
under this file's existing task nodes; no additional transport or approval owner is introduced.

## Course Copy execution

For Copy, use the [source-qualified Copy workflow](../references/copy-course.md)
and its separate live approval session. Its copy snapshot owns exact action
parameters, source/destination scope, title baseline, current route qualification
and fixed copy effects; parent PATCH and Data Loader capture checks do not apply.
No source activities or learner assignments are copied. Preserve uncertain
attempts because the server can commit the Course before profile copying fails.

## Audience-only additions

For the standalone audience load described in [Private Course audiences](../references/private-audiences.md), resolve exact Person/User Group references and the current Private Course through `course_audience.prepare`. Preserve all existing members and propose only missing ORA_COURSE associations; never apply parent creation/status/visibility defaults, invent person/group IDs, or run the parent DAT checker on an audience section. Header/row comparisons use `self_paced_audience_load.validate_capture` with task=manage-courses. The shared loader remains the sole writer.
