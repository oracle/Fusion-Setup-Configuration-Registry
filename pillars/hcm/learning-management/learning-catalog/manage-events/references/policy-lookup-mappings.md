# Events policy mappings

Verified source bindings on 2026-10-30, series FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64.
Code Search index timestamp: 2026-10-29 16:13:06 GMT. Series evidence is not proof
of deployment to configured target; recheck its Describe and registration on every use.

- LearningEventActivitiesVO.xml, lines 79–195, 214–390: completion type `ORA_WLF_ACTIVITY_COMPLETION`, rule `ORA_WLF_EVENT_ACT_COMPL_RULE`, attendance unit `ORA_WLF_EVENT_AUTO_COMPL_UOM`, processing/breakout `YES_NO`, learner statuses `ORA_WLF_LI_ASSIGN_TASK_STATUS`.
- LearningEventsVO.xml, lines 70–77, 164–179: waitlist joining `ORA_WLF_EVENT_WAITLIST_RULE`, waitlist/limit `YES_NO`.

`event_policy_mappings.py` maps readable workbook labels to registered fields.
`event_workbook.qualify_policy_template` checks the current field/accessor metadata
and reads configured choices through `event_live_values.policy_choices`.
Its default spec is the basic definition/delivery template. For separately
requested advanced policy intake or an older detailed workbook, explicitly use
`include_policies=True` and qualify those values before applying them. The basic
template does not request unrelated advanced LOVs.
Use the qualified spec in the existing freshness/cache workflow. Never mark a
complete template qualified from these policy checks alone: retain the basic
fields, resource, audience, course, numbering and delivery checks.

For the two attendance outcome fields, the generic status type is restricted by
the UI's Event context. Use [attendance dropdown discovery](attendance-dropdowns.md)
and `event_attendance_choices.discover` for dialogue. `policy_choices` applies the
same restriction to workbook and preflight paths; the full seven-code common
lookup must not be presented as these dropdowns' choices.

On returned input, pass freshly qualified policies to `read_bulk_template` or
`validate_rows`. Keep `business_rows` unchanged; `policy_values` contains exact
wire values aligned with retained Events/Activities rows. Merge these values
into their same-parent normalized proposal before capture, rejecting conflicting
existing values. Core continues to own conversion and approval. A changed
selection must be recaptured, never patched into an approved session.

Blank means omitted, not clear/default. Unknown, ambiguous, disabled, expired,
or unavailable lookup evidence blocks the affected proposal. Do not invent
learner-status codes. Attendance threshold/unit must be paired; waitlist maximum
requires both switches enabled. Additional provider-specific applicability,
percentage bounds and learner-impact checks remain required by the owning
contract before execution; mapping support alone does not certify them.

configured target Describe exposes `attendanceConfirmationURL` as non-writable. It is an
output/readback field and is deliberately excluded from business input columns.
Do not use registration presence to make generated attendance URLs editable.

Implemented mappings and offline tests do not establish live processing,
persisted readback, or learner outcomes. No policy-bearing mutation was performed
as part of the mapping implementation.

configured target read-only qualification passed on 2026-10-30: completion types 3,
completion rules 4, attendance units 2, learner statuses 7, waitlist joining rules
3, yes/no controls 2. These counts are observations, not seeded allowed values.
Evidence: project run `20261030-events-policy-mappings.json`. The complete
Events test selection passed 113 tests; six focused mapping tests also passed
following exclusion of the generated attendance confirmation URL.


The current activity policy owner now applies registration/Describe/LOV qualification during preflight, validates attendance percentage and scheduled-duration bounds, and preserves policies through activation and Draft updates. Provider-specific and learner-effect acceptance remain separate. See [current gates](remaining-capabilities.md).


## Online attendance applicability: live correction (2026-11-06)

Field registration and enabled LOV values alone do not establish applicability.
previously observed target request 213051 failed with zero loaded lines because automatic completion
settings were supplied on two in-person-only activities. Fusion required
`onlineMeetingType=ORA_INSTRUCTOR_ACCOUNT`. Exact-title reconciliation found no
event; no creation replay, activation or indexing occurred.

Current Describe defines attendance processing as automatic online attendance,
minimum attendance as an online meeting threshold, and nonattendance/insufficient
attendance statuses as online meeting outcomes. `event_activity_policies` requires
an instructor-account meeting when automatic processing is enabled or any of
those threshold/outcome controls is supplied. The provider/account/instructor
owner checks remain separate and mandatory. A fixed URL is insufficient.

Keep manual `completionRule=ORA_ATTENDANCE` separate: the rule alone, with
automatic processing omitted or disabled and no online threshold/outcome controls,
does not require a provider account. Preserve supplied optional values after a
validation failure; ask for corrected delivery/provider details or explicit removal.
Never add a meeting, change a completion rule or clear values automatically.
Attendance confirmation/QR URLs remain generated, non-writable readback fields.
The failed configuration is not a successful persistence or learner-outcome test.


Events Draft update enrollment mode is bound to `LearningItemEnrollConditionLOVVA`
and configured lookup `ORA_WLF_DL_ENROLL_CONDITION` through LearningEventsVO.xml
118-124 and 3680-3694. `event_dates` qualifies this consuming binding and current
enabled/effective choices, rejects ambiguous meanings, preserves explicit choices,
and revalidates the selection before submission. This does not certify create-time
enrollment policies. Latest live qualification is blocked by HTTP 503; no choices
are fabricated or seeded into the business template.
