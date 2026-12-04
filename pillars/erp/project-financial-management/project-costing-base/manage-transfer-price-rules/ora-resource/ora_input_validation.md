# Transfer Price Rule Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Identity and operation | Target/project, operation create, TpRuleName | Stop before packaging | Supply one exact new name; existing changes need a separate request | Every request | |
| Calculation intent | Explicit Labor/Nonlabor Type and explicit Raw Cost/Burdened Cost/External Recognized Revenue Basis | Missing input; no inferred Type/Basis | Obtain explicit choices | Every new rule | |
| Effective start | StartDateActive as a supplied ISO calendar date, or an independently verified target database calendar date disclosed in preview | Missing input | Request a From Date if target date is unavailable | Every new rule | |
| Burden reference | IndSchName | Missing conditional input | Supply one eligible existing standard burden schedule | Method Apply Burden Schedule | |
| Rate reference | RateScheduleName | Missing conditional input | Supply one existing compatible rate schedule | Method Apply Rate Schedule | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and description | Name is nonblank text of at most 50 characters; Description is optional text of at most 240. Preserve exact supplied text; do not silently truncate or rename | Supplied text | |
| Method and enum labels | Accept only the supported Type, Basis and method choices or their verified stored codes. Blank or explicit null required values are invalid | Supplied choices | |
| Percentage | A supplied value is an exact decimal from 0 through 99999.9999 with at most four fractional digits; reject negatives, nonfinite values and precision loss. Zero is supplied, not missing | Percentage supplied | |
| Dates | Parse real YYYY-MM-DD calendar dates; a supplied To Date must be on or after From Date. Equal dates are permitted | Effective dates | |
| Presence and raw packages | Omitted logical method/percentage may be defaulted; materialize native mandatory fields. Refuse raw omission/null/clear/replay variants, missing native headers and unsupported attributes | Every native package | |
| Batch identity | Validate every row before preview and reject duplicate requested names; do not submit a known-invalid subset silently | Multiple new rules | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Conditional schedule field is supplied | Requires exact reference resolution before preview | Apply the owning reference and dependency rules | |
| Existing name conflicts, identity is ambiguous, or baseline failed | Unsupported or failed | Preserve current state and stop; no upsert | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTPR.INPUT | step | 10 | validate_input | valid->PJFTPR.DEFAULTS;issues->PJFTPR.ERROR | none | stop | Every selected create or no-op request |
