# Benefit Reporting Groups Defaulting Rules

Do not request or accept EffectiveEndDate in Create mode. Ignore any supplied value before date validation or normalization, inform the user that EffectiveEndDate will be defaulted to end of time (4712/12/31), and proceed without blocking or asking for confirmation. Apply the default only when current section metadata exposes the field; do not add an unsupported column. Create effectiveOf remains RangeStartDate only, without RangeEndDate.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Optional reference fields | No default | Any of the nine requested reference fields is absent | No | |
| Child collections | Preserve absent as absent; do not synthesize empty or default child rows | A child collection is absent | No | |
| Lookup comparison | Exact equality | A named reference field is supplied | No | |
| reportingGroupForProgramsOrPlans.CompensationObjectType | PLN | PlanName is supplied and ProgramName is absent in the same child row | No; reject a conflicting supplied value | |
| reportingGroupForProgramsOrPlans.CompensationObjectType | PGM | ProgramName is supplied and PlanName is absent in the same child row | No; reject a conflicting supplied value | |
| Date-effective object EffectiveStartDate | Today's date in the user's timezone, as YYYY-MM-DD; resolve once per request | EffectiveStartDate is omitted on a supplied row whose current section metadata exposes the field; apply before date validation, lookups, and effectiveOf derivation | No; preserve and validate supplied dates; never inherit a parent or sibling date or synthesize rows | |
| Date-effective child EffectiveEndDate | 4712/12/31 | A supported create row, or an update or correction row that omits EffectiveEndDate, under regulations, regulatoryBodies, regulatoryPurposes, or reportingGroupForProgramsOrPlans, when current section metadata exposes the field | Yes for Create: ignore supplied value, notify, and proceed; for Update or Correction preserve a supplied valid value | |
| HDL operation and parent keys | No default until current selected-environment metadata confirms an operation-specific contract | Artifact preparation | No | |

## Date-Effective Defaults

Apply these derivations independently to each supplied `regulations`, `regulatoryBodies`, `regulatoryBodies.regulatoryPurposes`, and `reportingGroupForProgramsOrPlans` row only when current metadata confirms that its section exposes `effectiveOf` and supports the requested operation. Derive `effectiveOf` from that row's operation and date; never copy a date from a parent or sibling. Omit `effectiveOf` entirely from any section that does not expose it, including `translations` unless current metadata explicitly confirms support. Stop if the section contract is missing or ambiguous.

Before inserting a row's `EffectiveStartDate` or `EffectiveEndDate` into
`effectiveOf`, parse the source date using its documented input format and
serialize the calendar date as `YYYY-MM-DD` with zero-padded month and day.
Reject an invalid or ambiguous source date rather than guessing its format.
Every `RangeStartDate` and `RangeEndDate` component in the final `effectiveOf`
must use `YYYY-MM-DD` (for example,
`RangeMode=END_DATE;RangeEndDate=2026-10-05`).

| Requested operation | `effectiveOf` derivation | Required input |
|---|---|---|
| Create | `RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | That row's supplied or defaulted EffectiveStartDate |
| Update | `RangeMode=UPDATE;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | That row's supplied or defaulted EffectiveStartDate |
| Correction | `RangeMode=CORRECTION;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | That row's supplied or defaulted EffectiveStartDate |
| End date | `RangeMode=END_DATE;RangeEndDate=<EffectiveEndDate as YYYY-MM-DD>` | That row's EffectiveEndDate |
| ZAP | `RangeMode=ZAP` | Explicit destructive intent |

`RangeMode` is part of `effectiveOf`; do not emit it as a separate DAT column. An End date operation requires an explicit EffectiveEndDate and never uses the 4712/12/31 default. DELETE_CHANGES is unsupported for date-effective objects; reject it before derivation, artifact construction, or load, even if metadata exposes it. Do not default an identity, a range, deletion scope, or destructive choice. The EffectiveStartDate default above applies to every supported operation when omitted. A lookup result confirms a supplied value; it does not fill a missing one. A 403 does not trigger a fallback default.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_RPTG.APPLY_DEFAULTS | step | 20 | apply_default | applied->BEN_RPTG.DERIVE_EFFECTIVE_OF | BEN_RPTG.VALIDATE_INPUT | stop | Preserve absent child collections; default omitted EffectiveStartDate to today's date in the user's timezone for each metadata-confirmed date-effective object row before date validation, lookups, or effectiveOf derivation; preserve supplied dates; derive CompensationObjectType and ignore any supplied Create EffectiveEndDate before validation, notify the user, and proceed; default supported Create rows and omitted Update or Correction EffectiveEndDate to 4712/12/31 |
| BEN_RPTG.DERIVE_EFFECTIVE_OF | step | 23 | apply_default | derived->BEN_RPTG.CHECK_READINESS | BEN_RPTG.APPLY_DEFAULTS | stop | Derive YYYY-MM-DD effectiveOf per supported date-effective child row from its own operation and date; omit it from sections that do not expose it |
