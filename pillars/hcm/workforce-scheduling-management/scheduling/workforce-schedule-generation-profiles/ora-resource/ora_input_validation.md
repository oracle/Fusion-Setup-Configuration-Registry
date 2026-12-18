# Schedule Generation Profile Input Validation

Source: user-provided authoring instruction, 19 October 2026: pass null when explicitly clearing or removing a field value. This changes field-value semantics only; existing operation scope and execution routes remain authoritative.

Source clarification, 2 November 2026: when removing or clearing an existing field value through Data Loader, send the string #NULL in the DAT field. This encoding applies to all supported editable fields of this task, not only dates.

## Discovery Input Contract

Standalone List requires no profile configuration. Standalone Search accepts an exact name, partial-name text, or exact reference code; reject empty search text and clarify ambiguous search intent. For these read-only requests, validate only the discovery input and return discovery_requested from SGP.VALIDATE. Skip all configuration Required Groups and Field Validation checks below. Other operations retain their existing validation route. Update accepts a profile name or reference code, or a selection from partial-name results, separately from requested field changes.

## Generation-Window Create Intake

Source: WFM-82579, Schedule plan, windows, and automation; user clarification that only the close value is required for persistence.

During SGP.VALIDATE for Create, if GenerationWindowOpens or GenerationWindowEnds is omitted, ask how many days before the shift or schedule cycle the generation window opens and closes, requesting only the missing values. Preserve supplied values, including zero. Explain that the close value is required and the open value is optional. If the user leaves the open value unspecified, omit it without inventing a default or blocking solely for that omission. Do not persist until the required GenerationWindowEnds value is supplied and validated. Validate a supplied open value using the existing field checks; do not replace an invalid value with omission or a default.

This intake prompt applies only to Create. For Update, retain omitted current window values and validate requested changes against the fresh baseline; do not repeat the Create prompt for unchanged values. Standalone discovery continues to skip configuration intake.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Basic Details | Explicit or derived Name and ScheduleProfileCode; explicit or defaulted ActiveStartDate | Stop | On Create, allow omitted name and code to be derived by SGP.DEFAULTS; require department context or an explicit name. Validate the resolved/defaulted start date under ora_defaulting_rules.md. On Update, retain omitted values from the fresh current baseline. All three values must be resolved before approval. | Create or Update | |
| Schedule | CycleInWeeks, StartDate, GenerationWindowEnds | Stop | Provide the required schedule values | Always | |
| Self-scheduling rotation enablement | SelfScheduledOpens, SelfScheduledEnds, and at least one selfSchedulingRotations child row | Stop | Provide both self-scheduling window values and at least one rotation row, or disable self-scheduling rotations | SelfSchedRotationEnabledFlag is true | |
| Staffing row | DepartmentId, TimezoneCode | Stop | Resolve department and time zone | A staffing or float-pool row is supplied | resolve_staffing_department |
| Person filter row | JobPositionMemberType and JobId or PositionId | Stop | Select a Job or Position and resolve its ID | A person filter is supplied | resolve_job_or_position |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Start Date equals Active Start Date | Reject conflicting values | Always | |
| Date format | Accept profile and child date values only in YYYY-MM-DD format | A date value is supplied | |
| Boolean serialization | Always convert every Boolean value to the exact lowercase literal true or false before generating a REST payload, workbook, DAT file, or upload archive. Never emit Python-style True or False values. | Any Boolean field is supplied or preserved in generated output | |
| Update baseline | Reject an update payload that was not constructed from a fresh resolve_current_schedule_profile result. Require the current parent ID and preserve every updated existing child's REST ID and surrogate user code. | Any update is requested | resolve_current_schedule_profile |
| Create duplicate check | Before requesting approval or creating a new profile, require `find_identical_schedule_profile_configuration` to compare the complete resolved and defaulted create configuration with current profiles and their populated child collections. Stop for an exact configuration match until the user explicitly chooses whether to create a separate profile. Do not run this check for an explicit duplicate operation. | Any create operation | find_identical_schedule_profile_configuration |
| Generation and self-scheduling windows | Reject GenerationWindowOpens, GenerationWindowEnds, SelfScheduledOpens, or SelfScheduledEnds when the value is less than 0 | Any generation or self-scheduling window value is supplied | |
| Draft or Submit action maps to status | Set IsDraftFlag to true for Draft; set IsDraftFlag to false for Submit or active mode | A create or update action includes a save mode | |
| Method Type requires auto-generation | Reject MethodTypeCode when AutoGenerateScheduleFlag is not true | MethodTypeCode is supplied | resolve_method_type |
| Notification reminder offset requires notification | Reject editable reminder offset when EmailNotificationFlag is not true | EmailNotificationDaysOffset is supplied | |
| Grace period mapping | Map Number of Minutes unchanged to GracePeriod. It is the minutes before and after scheduled start and end times that do not create time-card exceptions. | Grace period is supplied | |
| Start period, minutes before mapping | Map Number of Minutes Before unchanged to StartEarlyPeriod. | Start period, before value is supplied | |
| Start period, before violation mapping | Map Violation Type to StartEarlyViolationType. | Start period, before violation type is supplied | resolve_violation_type |
| Start period, minutes after mapping | Map Number of Minutes After unchanged to StartLatePeriod. | Start period, after value is supplied | |
| Start period, after violation mapping | Map Violation Type to StartLateViolationType. | Start period, after violation type is supplied | resolve_violation_type |
| End period, minutes before mapping | Map Number of Minutes Before unchanged to EndEarlyPeriod. | End period, before value is supplied | |
| End period, before violation mapping | Map Violation Type to EndEarlyViolationType. | End period, before violation type is supplied | resolve_violation_type |
| End period, minutes after mapping | Map Number of Minutes After unchanged to EndLatePeriod. | End period, after value is supplied | |
| End period, after violation mapping | Map Violation Type to EndLateViolationType. | End period, after violation type is supplied | resolve_violation_type |
| Shift-deviation period minute values | Accept non-negative whole-minute values for GracePeriod, StartEarlyPeriod, StartLatePeriod, EndEarlyPeriod, and EndLatePeriod. | Any mapped period value is supplied | |
| Allowed time-deviation requirement | Reject DeviationAllowTimeFlag=true when both DeviationAllowStartMinutes and DeviationAllowEndMinutes are blank. These allowance fields are independent of the Grace, Start period, and End period UI mappings. | DeviationAllowTimeFlag is true | |
| Coverage equals one day | Reject rows whose IntervalInMinutes times NumberOfIntervals do not total 1,440 minutes | Coverage intervals are supplied | |
| Include or Exclude code is resolved | Reject an unresolved IncludeExcludeRuleCode | Person filters are supplied | resolve_include_exclude_rule |
| Float-pool self-scheduling flag | Accept a Boolean IncludeFloatPoolForSelfSchedulingFlag; omit it when no value is supplied | Float-pool self-scheduling is configured | |
| Self-scheduling rotation requirements | Reject SelfSchedRotationEnabledFlag=true unless both SelfScheduledOpens and SelfScheduledEnds are supplied, each is 0 or greater, and at least one selfSchedulingRotations child row is included | SelfSchedRotationEnabledFlag is true | resolve_rotation_type |
| Rotation rows require enablement | Reject selfSchedulingRotations child rows when SelfSchedRotationEnabledFlag is not true | Any selfSchedulingRotations child row is supplied | |
| Explicit clear or remove-value intent | Normalize an explicit request to clear or remove an existing field value to an explicit null (semantic clear) for that named field. Retain the field in the requested change set. For the existing Data Loader DAT route, pass the exact string #NULL as that field's source value so the generated DAT contains #NULL, without quote characters around the marker. Do not pass a language-level null that becomes a blank cell; do not omit the field or replace the clear with empty text, a default, false, zero, or the text null. A blank cell alone is not clear intent. Preserve the distinction between an omitted field, an explicit clear, empty text, an empty selection, false, and zero. | An existing field value is explicitly cleared or removed | |
| Clear marker validation | Treat #NULL as the transport encoding of an explicitly requested clear, not as a date, number, Boolean, lookup value, or ordinary replacement text. Apply required-field, conditional-required, editability, and scope checks to the semantic null before encoding. Use the marker only for explicitly cleared fields; do not insert it into omitted fields, ordinary updates, or record-deletion actions. This DAT encoding does not establish an encoding for another provider or authorize another route. | A Data Loader update explicitly clears a supported field | |
| Required and read-only field clearing | Validate explicit null against the same field's existing required, conditional-required, type, and editability checks. Reject clearing a required or read-only field or an out-of-scope edit; this contract does not make a protected field optional or editable. | An explicit null is requested | |
| Omitted update field | Retain the current value when a field is omitted from the requested update; never infer null from omission, a missing readback attribute, or a blank source cell without explicit clear intent. | An existing record is updated | |
| Field clear versus record removal | Treat removal of a field value as null. Treat deletion of a parent, child row, or membership as a distinct operation subject to the task's existing delete and relationship rules; do not encode a record deletion as null. Preserve separately documented empty-selection behavior. | A request uses clear, remove, delete, or an empty selection | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SGP.VALIDATE | step | 1 | validate_input | valid->SGP.DEPENDENCIES;discovery_requested->SGP.DISCOVERY;invalid->SGP.ERROR | none | stop | Always |
