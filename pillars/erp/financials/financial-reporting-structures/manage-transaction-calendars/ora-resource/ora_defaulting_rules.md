# Transaction Calendar Defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Business weekdays | Monday through Friday Yes; Saturday and Sunday No; serialize all seven flags explicitly as Y/N | Create with omitted workweek | No |  |
| Description | Omit when not supplied | Create | No |  |
| Date exception | No inferred holiday overrides | Create without exceptions | No |  |
| Date coverage | No fixed-year or assumed native-generation default. Require explicitly approved complete intended coverage or a qualified application coverage contract | Complete calendar creation or date initialization | No |  |
| Existing values | Retain exact current values, including all date exceptions | Update with omitted fields | No | resolve_transaction_calendar_snapshot |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TC.DEFAULTS | step | 40 | apply_default | success->TC.DESIGN;failure->TC.RETURN_ISSUES | TC.DEPENDENCIES | stop | Apply only defaults applicable to omitted inputs |

## Evidence and Boundaries

Monday–Friday is both [Oracle-documented in 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/set-up-average-balance-processing.html) and supported by the documented standard workweek. This is a skill-applied business default, not FSM blank-cell defaulting: individual omission of each weekday flag and omission of all seven failed native import with required-attribute errors. Write every chosen flag explicitly. All 128 explicit Y/N workweeks succeeded, including seven N values; saved defaults and a complete displayed seven-day sample matched each input. Do not substitute omitted-input defaults for an explicit all-N request.

Date coverage is environment-dependent. Display filters are not coverage/generation parameters. Earlier observations did not isolate native date initialization. A fresh parent-only FSM control reached native success but returned zero dates through BOSS without browser access, including with explicit SecurityFlag Y. Parent-only import is therefore qualified as definition creation only. Import the complete intended date collection explicitly, with the parent or as a separate initialization stage. An additional BOSS readback matched every submitted date and override. Sparse child rows initialize only their supplied scope; exceptions-only updates require an already complete baseline. Never open the UI to manufacture missing dates and then attribute them to FSM.

Oracle's product guide relates generated dates to existing accounting calendars. The public accountingPeriodsLOV exposes StartDate/EndDate, but its visible minimum did not match an existing generated calendar's first date in qualification. Do not silently use LOV extrema as the full application generation range. Resolve that contract or collect explicit intended coverage; do not copy another calendar's dates, assume a fixed current year, or invent generation parameters.

SecurityFlag is mandatory in the tested FSM path: blank failed; explicit Y and N were both accepted. Acceptance establishes neither a universal default nor equivalent security behavior. Preserve a qualified target/source policy or resolve the value explicitly; do not silently invent it. Description may be blank. Audit and unrequested DFF columns remain blank on create.
