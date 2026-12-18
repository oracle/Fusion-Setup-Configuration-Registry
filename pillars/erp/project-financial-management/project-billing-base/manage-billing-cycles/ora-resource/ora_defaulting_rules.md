# Billing Cycle Defaults and Preservation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.BC.DEFAULTS | step | 40 | apply_default | resolved->PJB.BC.DESIGN;issues->PJB.BC.ERROR | PJB.BC.DEPENDENCIES | stop | Apply documented create system-date default and preserve explicit/update intent |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Type | 15TH_AND_MONTH_END | New task-form row only. Native preparation requires an explicit Type | No | |
| From Date | Calendar date of one current system-clock snapshot in the selected execution system IANA timezone | Create only when StartDateActive is omitted from normalized business input. Record original absence, system capture instant with UTC offset, IANA timezone and ISO date once for the whole batch, then emit the explicit native date using qualified serialization. Never infer this default from an exported record or claim Fusion applied it | No; explicit dates win; explicit blank/null is invalid; update omission preserves baseline | read_billing_cycle_system_date |
| Other native fields | No task-form event is presumed to run during import | English-only native preparation; do not invent frequency, interval, weekday, optional dates or translation defaults, add translation data rows, or change source-language relationships | No | |
| Existing configuration | Never include existing rows in create packages. For eligible updates preserve every omitted field and translation; only explicit reviewed changes and required slot clears are submitted | Create/update and readback preservation comparison | No | read_billing_cycle_baseline |

## Form Events

| Situation | What Happens |
|---|---|
| Different type selected and popup opened | Save prior five slots, then clear all five for the changed type. Reselecting the same type retains values |
| Fixed type selected | For 15TH_AND_MONTH_END, ALWAYS_ELIGIBLE, FIRST_DAY_OF_MONTH, FORTNIGHT, LAST_DAY_OF_MONTH or PROJECT_COMPLETION, clear all five slots and disable Value |
| Popup OK for BILLING_CYCLE_DAYS | Keep BillingValue1; clear BillingValue2–5 |
| Popup OK for a weekday type | Keep BillingValue3; clear BillingValue1, 2, 4 and 5 |
| Popup OK for DATE_OF_MONTH or INTERVAL | Keep BillingValue1–3; clear BillingValue4–5 |
| USER_DEFINED popup OK | No additional cleanup; retain all five entered optional values. This task stores configuration only and does not define or test custom billing eligibility logic |
| Popup Cancel | Restore prior five slots. The Type is not restored by this handler. Confirm Type/value consistency or cancel the unsaved task transaction |
| Task Cancel before save | Roll back the unsaved task transaction and clear cached rows; this does not undo a previously committed save |
| Displayed Value | Display non-null slots in order separated by commas. It is not a separate persistent native input |

Form events are explanatory task behavior, not native normalization rules. Do
not use them to promise hidden-slot cleanup on import. Installed-language row
creation and source-language propagation require current-target qualification:
verify every returned affected language row rather than adding Language=US
input or synthesizing translations. The selected English scope is context, not
a generated child row. Only eligible non-seeded updates are supported. Description changes require the reference baseline language guard; Type/value/date changes preserve all text and language relationships. Independent translation maintenance remains unsupported. Never advertise blanket translation preservation.

## System-Date Snapshot Discipline

The system-date default is an explicit preparation policy requested by the user,
not an inferred native-import default. Resolve its authority once for an
unchanged batch, before preview, and retain the same date for every omitted
create From Date even if preparation crosses midnight. Preserve explicit dates
and update omissions. A resumed or newly prepared batch obtains a new snapshot;
an already prepared immutable ZIP keeps its recorded date and is never silently
rewritten during Task Hook evaluation or submission. A separate numeric application date is not required for defaulting or the
declared server-filtered active-choice check. If the system date and an
independently supplied application date differ, disclose both and keep this requested system
date policy; never silently substitute the application date. If timezone or clock
authority is unavailable, stop defaulting rather than guess. Apply the owning
input date/range checks to the resulting values before handoff.
