# WorkDay Definitions Defaulting Rules

## Source Basis

- Developer-provided Workday Definition Skeleton.
- Confluence page 22040252607, WorkDay Definitions UI defaulting and payload normalization behavior.
- User-confirmed write contract, 27 October 2026: always use DayStartTime for either active UI start-time input; do not substitute EarnedDayStartTime.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Explicit field-clear intent | No default | Input validation has accepted an explicit clear under its Field Validation contract; preserve #NULL in the provider-bound input. Treat this state separately from omission, incomplete input and current-value preservation, including when another default row would otherwise apply | No; never overwrite accepted clear intent | |
| DayStartTime | Derived internally as 1970-01-01T&lt;supplied-time&gt;:00.000+00:00 from DayStartTimeForWorkdayBoundary; always write DayStartTime, never EarnedDayStartTime | ETSameAsCalendarFlag is false and the non-midnight workday start time is supplied | Yes | |
| DayStartTime | Derived internally as 1970-01-01T&lt;supplied-time&gt;:00.000+00:00 from DayStartTimeForOvertimeBoundary; always write DayStartTime, never EarnedDayStartTime | ETSameAsCalendarFlag is true and OTSameAsCalendarFlag is false and the non-midnight overtime start time is supplied | Yes | |
| EarnedBreakThreshold | 0 minutes | EarnedDayBreakRule is ORA_HWM_START_DAY or ORA_HWM_STOP_DAY and the threshold is omitted | Yes | |
| EarnedBreakThreshold | Clear the value | EarnedDayBreakRule is ORA_HWM_SPLIT_START_TIME | Yes | |

These are mutually exclusive mappings for one payload field, not two independent
time defaults. Use only the active boundary's supplied clock time. For an update,
do not synthesize a start-time change from an omitted time or an inactive UI input.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WDD.APPLY_CREATE_DEFAULTS | step | 20 | apply_default | defaulted->WDD.SEARCH_CREATE_DEFINITION;not_applicable->WDD.SEARCH_CREATE_DEFINITION | WDD.RESOLVE_CREATE_EARNED_RULE | stop | A valid create request is prepared |
| WDD.APPLY_CHANGE_DEFAULTS | step | 21 | apply_default | defaulted->WDD.CHECK_CHANGE_DEPENDENCIES;not_applicable->WDD.CHECK_CHANGE_DEPENDENCIES | WDD.RESOLVE_CHANGE_EARNED_RULE | stop | A mutable existing definition is prepared for update |
