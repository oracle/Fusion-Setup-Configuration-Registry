# Schedule Generation Profile Defaulting Rules

## Source Basis

- WFM-82579, Create intake and AC1; user-selected scope: naming guidance, omitted Active Start Date, and Create-only application of all defaults. No Active End Date default is introduced.

## Operation Scope for All Defaults

Apply every default in this file only for Create and only when the corresponding value is omitted. Presence, not truthiness, determines omission: preserve explicit false, zero, blank, empty collections, and invalid values for validation rather than replacement. Do not apply these defaults to Update, Delete, or Duplicate.

On Update, use the fresh current profile and child collections resolved by resolve_current_schedule_profile as the baseline. Retain every omitted parent value and existing child row; apply only explicitly requested changes. Evaluate conditional requirements against that effective configuration. Missing required values must be requested or reported, never filled with Create defaults. SGP.DEFAULTS returns not_applicable for non-Create operations.

## Create Identity and Start-Date Defaults

Before required-field validation, use the session's current calendar date and time zone at preparation time as the candidate for an omitted ActiveStartDate. Record that date and time zone for review, and use the same date as the candidate for an omitted StartDate. Validate the candidate as an explicit date, including weekday resolution; SGP.DEFAULTS finalizes it only after applicable validation and reference checks. Never reuse the date of an earlier run or recompute an approved date during submission. If the current date cannot be established, request an explicit Active Start Date.

SGP.DEFAULTS derives omitted identity and description values after department references are resolved. If Name is absent and neither staffing nor float-pool department context is available, ask for an explicit name or department context; do not invent departments or a generic fallback name. Derive a concise descriptive name summarizing the supplied staffing and float-pool departments. No mandatory prefix, separator, or length is specified by Jira. Derive an omitted ScheduleProfileCode from the proposed name using supported code formatting (alphanumeric, without spaces), and validate against the applicable metadata constraints. Preserve an explicitly supplied code. Show the name and code together for review; changing the name requires reviewing the derived code again. The identity phase of SGP.CREATE_DUPLICATE_CHECK verifies uniqueness before approval. Do not silently rename a colliding user-supplied identity.

Derive an omitted Description from supplied departments, dates, float-pool departments, operating shifts, open-shift groups, self-scheduling groups, and included or excluded jobs or positions. Include only supplied or resolved facts; do not imply that deferred group capabilities were configured. Do not require optional configuration just to write a description.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Name | Descriptive name summarizing supplied staffing and float-pool departments | Create only; Name omitted and department context available | No | |
| ScheduleProfileCode | Code derived from the proposed profile name, validated for supported format and uniqueness | Create only; ScheduleProfileCode omitted | No | |
| Description | Concise summary of the supplied and resolved configuration | Create only; Description omitted | No | |
| ActiveStartDate | Current calendar date at preparation time, recorded with its time zone | Create only; ActiveStartDate omitted | No | |
| StartDate | ActiveStartDate | Create only; StartDate omitted | No | |
| StartOfWorkWeekCode | Weekday derived from StartDate | Create only; StartOfWorkWeekCode omitted and effective StartDate resolved | No | resolve_start_day |
| Weekend flags | Saturday and Sunday true; Monday through Friday false | Create only; the entire weekend selection is omitted | No | |
| DayStartTime | 00:00:00 | Create only; DayStartTime omitted | No | |
| profileCoverageIntervals | Create one child row: StartTime 00:00:00; Interval Length 4 hours mapped to IntervalInMinutes 240; NumberOfIntervals 6; StopTime derived as StartTime plus Interval Length times Number of Intervals, resulting in next-day 00:00 | Create only; profileCoverageIntervals omitted | No | |
| EmailNotificationDaysOffset | 7 | Create only; EmailNotificationFlag is true and EmailNotificationDaysOffset omitted | No | |
| SelfSchedRotationEnabledFlag | false | Create only; SelfSchedRotationEnabledFlag omitted | No | |
| SelfSchedRotationType | ORA_HTS_ROTATION_STATIC | Create only; SelfSchedRotationEnabledFlag is true and SelfSchedRotationType omitted | No | resolve_rotation_type |
| Any explicitly cleared field | No default; retain the explicit null defined in ora_input_validation.md | An update explicitly clears a field value; run existing validation rather than filling it from a current value or a create default | No | |

A partial weekend selection is explicit input: do not replace it with the Saturday/Sunday default or fill its omitted flags from that default. Validate the supplied selection. Resolve a Create-only rotation-type candidate through resolve_rotation_type before finalizing it. For weekday resolution, validate an explicit or retained StartOfWorkWeekCode without replacing it; use the derived weekday only when the Create default applies.

## Complete Summary Default Reporting

Include a default in Defaults Applied only when this task actually applied it. Preserve every user-provided business value as a selected value and never label it as a default. Retained Update baseline values are not defaults; do not report them in Defaults Applied.

## Default Coverage-Interval Construction

On Create only, when profileCoverageIntervals is omitted (not explicitly empty), materialize one profileCoverageIntervals child record. Send StartTime 00:00:00, IntervalInMinutes 240, and NumberOfIntervals 6. StopTime is derived and read-only; do not require user input for it. The resulting end time is next-day 00:00.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SGP.DEFAULTS | step | 17 | apply_default | applied->SGP.CREATE_DUPLICATE_CHECK;not_applicable->SGP.CREATE_DUPLICATE_CHECK | SGP.LOOKUP.VIOLATION_TYPE | stop | After applicable reference resolution; apply only on Create, otherwise return not_applicable |
