# Benefit Regulations Defaulting Rules

Do not request or accept EffectiveEndDate in Create mode. Ignore any supplied value before date validation or normalization, inform the user that EffectiveEndDate will be defaulted to end of time (4712/12/31), and proceed without blocking or asking for confirmation. Apply the default only when current section metadata exposes the field; do not add an unsupported column. Create effectiveOf remains RangeStartDate only, without RangeEndDate.

## Translation Child Defaults

For every included `benefitRegulations.translations` child row, always default
`RestAction` to `PATCH` and `effectiveOf` to exactly `RangeMode=CORRECTION`.
The translation child supports only this PATCH/CORRECTION pair. Replace any
caller-supplied action or effectiveOf with these defaults before validation and
artifact preparation. Do not inherit the parent operation or append
`RangeStartDate`, `RangeEndDate`, or any other directive to the child's
`effectiveOf`. Apply this pair in the prepared source and final DAT, including
a translation row submitted with a parent Create, Update, End date, or ZAP.
This section-specific rule takes precedence over the parent operation mappings
below. Retain current sample field, relationship, language, and required-key
checks; stop on a sample conflict rather than substituting another child action.
These defaults apply to included child rows and do not add a translation row.

## Date-Effective Defaults

When the user omits `EffectiveStartDate`, default it to today's date in the user's timezone at intake as `YYYY-MM-DD`, without asking for confirmation. Preserve a supplied valid date. Apply the default before validation, name lookups, and effectiveOf derivation for Create, Update, Correction, End date, and Delete (ZAP). Show and persist the resolved date and reuse it on resume rather than silently recalculating today. Do not add a start-date field to a section that does not expose it.

Apply the mapping only to a section whose current Data Loader sample confirms
`effectiveOf` availability and support for the requested
operation. Omit `effectiveOf` entirely from any included section that does not
expose it; stop when the section contract is missing or ambiguous.

First discard any user-supplied Create EffectiveEndDate under the rule above, then normalize the remaining user-provided dates under the Date Normalization Contract in
`ora_input_validation.md`; use only the resulting valid ISO source dates
(`YYYY-MM-DD`). Normalization preserves the supplied calendar date and is not
a default. Serialize the date inserted
into each `RangeStartDate` or `RangeEndDate` component of `effectiveOf` as
`YYYY-MM-DD` with zero-padded month and day; reject invalid or ambiguous dates.

For a supported date-effective Create row, or an Update or Correction row
with an omitted `EffectiveEndDate`, whose current section exposes the field, use the
end-of-time calendar date `4712/12/31`. Write it in the ISO DAT field as
`4712-12-31`; for Update or Correction, preserve an explicitly supplied valid ISO end date. An End date
operation requires an explicit `EffectiveEndDate` and never receives this
default. Do not apply it to ZAP, or add the field to a
section that does not expose it.

The following operation mappings apply to the parent regulation row; translations
use the Translation Child Defaults above.

| Requested operation | `effectiveOf` derivation | Required input | EffectiveStartDate default permitted? |
| --- | --- | --- | --- |
| Create | `RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | Supplied start date | Today when omitted, without confirmation |
| Update | `RangeMode=UPDATE;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | Supplied start date | Today when omitted, without confirmation |
| Correction | `RangeMode=CORRECTION;RangeStartDate=<EffectiveStartDate as YYYY-MM-DD>` | Supplied start date or today by default | Today when omitted, without confirmation |
| End date (`END_DATE`) | `RangeMode=END_DATE;RangeEndDate=<EffectiveEndDate as YYYY-MM-DD>` with `RestAction=PATCH` | Supplied start date or today by default; explicit end date | Today when omitted, without confirmation |
| ZAP | `RangeMode=ZAP` | Supplied start date or today by default; explicit destructive intent | Today when omitted, without confirmation |

For End date (`END_DATE`), set the loader field `RestAction` to exactly `PATCH`;
do not use `DELETE` or `UPDATE`. Keep the derived `effectiveOf` paired with this
action through source preparation and final DAT validation. This task-specific
mapping takes precedence over generic delete-sample action defaults.

`RangeMode` is part of `effectiveOf`; do not emit it as a separate DAT column.
For End date and Delete (ZAP), retain the resolved EffectiveStartDate in input context and emit it only where current section metadata exposes the field. Do not add RangeStartDate to their effectiveOf mappings.
Do not default a user key, required End date EffectiveEndDate, range, deletion scope,
or destructive choice. The EffectiveEndDate field default above does not
select an operation date. Reject DELETE_CHANGES as unsupported even if exposed by the sample. Apply only the remaining operations the current sample supports.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BEN_REG.APPLY_DEFAULTS | step | 20 | apply_default | applied->BEN_REG.CHECK_READINESS;blocked->BEN_REG.HANDLE_ISSUE | BEN_REG.VALIDATE_REQUEST | stop | Always default each included translations child to RestAction=PATCH and effectiveOf=RangeMode=CORRECTION only, replacing supplied values without inheriting parent range directives; derive operation-specific YYYY-MM-DD effectiveOf for parent rows only for sections that expose it, omit it elsewhere, default omitted EffectiveStartDate to today's date for Create, Update, Correction, End date, and Delete (ZAP) without confirmation before validation and lookups, and ignore any supplied Create EffectiveEndDate before validation, notify the user, and proceed; default supported Create rows and omitted Update or Correction EffectiveEndDate to 4712-12-31 |
