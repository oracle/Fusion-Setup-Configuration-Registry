# Encumbrance Carry Forward Rules Defaults and Derived Values

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Name and Chart of Accounts | No default. Collect the intended Name and explicit chart | New rules and rule identification | No | |
| Description | Optional in the source model. Blank Description stayed blank on create and a 240-character ASCII Description saved exactly. A waived update with a blank Description cell cleared the saved text. Carry the saved value when an ordinary update leaves Description unchanged. Omission as distinct from a blank cell remains pending | Create and update | No | resolve_encumbrance_baseline |
| ApplicationShortName and KeyFlexfieldCode | Native GL and GL# identifiers from the qualified Accounting Flexfield context | Every rule | No. Reject conflicting values | resolve_encumbrance_segments |
| Audit values, IDs and resolved parent ID | FSM manages audit fields, generated IDs and internal reference IDs. Retain the native package schema. Do not collect or synthesize those values | Both native objects | No | |
| FilterDescription | Native transient display value derived from XML when absent in the model. The CSV omission contract remains unverified | Account-filter transport | No. Preserve qualified native representation | |
| Native segment projections | Native low, high and tree projections reflect the 30 segment positions. Keep evidence-backed transport consistency and let FSM own derivation | Every prepared child | No | |
| FlexFilter | No skill default. Blank XML may invoke a feature-controlled native fallback. Require the qualified full XML representation for new or changed filters until feature and omission behavior are verified | New or changed account filters | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ECF.DEFAULTS | step | 40 | apply_default | ready->ECF.DESIGN;blocked->ECF.DIAGNOSE | ECF.RESOLVE_REFERENCES | stop | Apply only qualified value handling and preserve omitted update values |
