# Create values and default ownership

Only the following entity defaults are source-backed. Serialize them explicitly into a new row; do not depend on CSV blank/default behavior. An explicit valid user value takes precedence (SRC-COTO-FPH-EO).

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| CtrlEffOvrdCalcLinesFlag | Y | Create when omitted | No | | SRC-COTO-FPH-EO |
| AllowTaxParamExtnFlag | N | Create when omitted | No | | SRC-COTO-FPH-EO |
| AllowUserApiExtnFlag | N | Create when omitted | No | | SRC-COTO-FPH-EO |

## Explicit required controls

Require explicit values for EnabledFlag, DefaultRoundingLevelCode, RecordTypeCode, AllowManualLinRecalcFlag, AllowManualLinesFlag, AllowOffsetTaxCalcFlag, AllowOverrideFlag, EnforceTaxFromAcctFlag, EnforceTaxFromRefDocFlag, EnterOvrdInclTaxLinesFlag, PerfAddnlApplForImprtFlag and ProcessForApplicabilityFlag. UI initial values may be proposed and confirmed as a complete business design; they are not automatic FSM defaults. Do not copy another owner's settings. ApplicationShortName and ApplicationId1 are resolved application context, not separate writable application identities. Audit fields stay blank in new CSV rows and are system-managed by source-declared history columns; native saved-value verification remains required.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COTO.DEFAULTS | step | 4 | apply_default | ready->COTO.DESIGN;unresolved->COTO.BLOCKED | COTO.DEPENDENCIES | stop | Serialize only source-backed entity defaults; require explicit mandatory business values and independently resolved application context |

## Update preservation

Apply none of the create defaults to updates. Overlay explicit requested changes on the exact existing baseline row. Omitted values stay unchanged; explicit blanks clear optional values only. Required controls cannot be cleared.
