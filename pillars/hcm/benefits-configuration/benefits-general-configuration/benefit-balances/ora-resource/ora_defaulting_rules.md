# Benefit Balances Defaulting Rules

Do not request or accept EffectiveEndDate in Create mode. Ignore any supplied value before date validation or normalization, inform the user that EffectiveEndDate will be defaulted to end of time (4712/12/31), and proceed without blocking or asking for confirmation. Apply the default only when current section metadata exposes the field; do not add an unsupported column. Create effectiveOf remains RangeStartDate only, without RangeEndDate.

## Date-Effective HDL Operation Mapping

Apply this mapping only after the current Data Loader sample confirms, for
each included section independently, that it exposes
effectiveOf and supports the requested row operation. Omit effectiveOf
entirely from a section that does not expose it; stop if metadata is missing
or ambiguous.
Derive effectiveOf independently for each row's exact operation; never accept a
caller-authored range string. Default an omitted EffectiveStartDate before validation or lookups to today's calendar date in the user's timezone, for Create, Update, Correction, End date, and Delete (ZAP), without asking for confirmation. For End date and ZAP, use the resolved start date as input and effective-date context; do not add RangeStartDate to their effectiveOf mappings. End date still requires an explicit EffectiveEndDate, and ZAP still requires explicit destructive intent and immutable Data Loader approval. Preserve a supplied valid date and reject invalid or ambiguous supplied dates; never overwrite them with today. Resolve once per row and reuse the date for lookups, effectiveOf, preview, and the immutable artifact. For Update, Correction (Correct), End date, and Delete (ZAP), validate exact row identity through GET /hcmRestApi/resources/latest/benefitBalances as of the resolved EffectiveStartDate. Exactly match BenefitBalanceId only when supplied, even when BenefitBalanceName is also supplied; otherwise exactly match BenefitBalanceName. Require one exact matching record; block missing, mismatched, ambiguous, or unverified identity. Follow resolve_benefit_balance_identity in ora_reference_lookups.md and retain current Data Loader sample key checks. This default does not resolve an ambiguous user key or select an operation, range, deletion scope, or destructive decision. The
EffectiveEndDate field default below does not select an operation date. RangeMode is a
component of effectiveOf, not a separate DAT column.

Before interpolating `EffectiveStartDate` or `EffectiveEndDate` into `effectiveOf`,
parse the required source date using its documented input format and serialize
the calendar date as `YYYY-MM-DD` with zero-padded month and day. Reject an
invalid or ambiguous source date rather than guessing its format. Every
`RangeStartDate` and `RangeEndDate` component in the final `effectiveOf` must
use `YYYY-MM-DD` (for example, `RangeMode=UPDATE;RangeStartDate=2026-10-05`).

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EffectiveStartDate | Today's calendar date in the user's timezone | EffectiveStartDate is omitted for Create, Update, Correction, End date, or Delete (ZAP); resolve before validation, reference lookups, and DAT preparation; retain as input and effective-date context for End date and ZAP | No; preserve a supplied valid date and reject invalid or ambiguous supplied dates | |
| EffectiveEndDate | 4712/12/31 | A supported date-effective Create row, or an Update or Correction row that omits EffectiveEndDate, and the current section exposes that field | Yes for Create: ignore supplied value, notify, and proceed; for Update or Correction preserve an explicit valid user value | |
| effectiveOf | RangeStartDate=<EffectiveStartDate as YYYY-MM-DD> | Create a date-effective row | No; use the supplied or current-date-defaulted EffectiveStartDate | |
| effectiveOf | RangeMode=UPDATE;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD> | Update a date-effective row | No; validate exact row identity as of the resolved start date and current-schema user keys and require supplied or current-date-defaulted EffectiveStartDate | |
| effectiveOf | RangeMode=CORRECTION;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD> | Correct a date-effective row | No; validate exact row identity as of the resolved start date and current-schema user keys and require supplied or current-date-defaulted EffectiveStartDate | |
| effectiveOf | RangeMode=END_DATE;RangeEndDate=<EffectiveEndDate as YYYY-MM-DD> | End-date a date-effective row | No; use supplied or current-date-defaulted EffectiveStartDate for effective-date context, validate exact row identity as of the resolved start date and current-schema user keys and require explicit EffectiveEndDate; do not add RangeStartDate | |
| effectiveOf | RangeMode=ZAP | ZAP a date-effective row | No; use supplied or current-date-defaulted EffectiveStartDate for effective-date context, validate exact row identity as of the resolved start date and current-schema user keys and require explicit destructive intent and immutable Data Loader approval; do not add RangeStartDate | |

Treat `4712/12/31` as the end-of-time calendar date. Serialize the defaulted
`EffectiveEndDate` in the current section's required DAT date format, for
example `4712-12-31` where ISO `YYYY-MM-DD` is required. Do not add the field
to a section that does not expose it. An End date operation requires an
explicit `EffectiveEndDate` and never receives the end-of-time default;
ZAP does not receive it either. DELETE_CHANGES is unsupported and must be rejected before preflight; do not translate it into ZAP.

Verify the final immutable DAT contains the derived effectiveOf for every
included date-effective row. Do not add effectiveOf to a section for which the
current sample does not expose it, and do not copy an UPDATE or CORRECTION
RangeMode from a parent row onto a newly created child row.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_BAL.DEFAULT_START_DATE | step | 5 | apply_default | defaulted->BEN_BAL.VALIDATE_REQUEST;invalid->BEN_BAL.HANDLE_ISSUE | none | stop | Default omitted EffectiveStartDate to today in the user's timezone for Create, Update, Correction, End date, and Delete (ZAP), without confirmation before validation or lookups; retain start-date context without adding RangeStartDate to End date or ZAP effectiveOf; preserve supplied valid dates, reject invalid or ambiguous supplied dates, and reuse the resolved date for each row |
| BEN_BAL.DERIVE_EFFECTIVE_OF | step | 25 | apply_default | derived->BEN_BAL.ENFORCE_DESIGN;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.LOOKUP_CURRENCY | stop | Ignore any supplied Create EffectiveEndDate before validation, notify the user, and proceed with end of time; default supported Create rows and omitted Update or Correction EffectiveEndDate to 4712/12/31; derive and verify YYYY-MM-DD effectiveOf per supported row and omit it from unsupported sections |
