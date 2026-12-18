# Benefit Year Periods HDL Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | A declared create, update, delete, or validation-only intent | Stop before preview | Provide the intended operation | Every request | |
| HDL source | A nonempty source for the registered benefitYearPeriods object | Stop before preview | Provide the exact DAT or loader artifact | Every import or validation request | |
| Task and target context | Task code BEN_MANAGE_PROGRAMS_PLAN_YEARS and the target environment | Stop before a side effect | Select the target through the routed workflow | Every import request | |
| Current metadata validation | A successful core.data-loader validation of the exact artifact | Stop before approval | Validate the source against current Data Loader metadata | Every import request | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A benefitYearPeriods row supplies PeriodTypeMeaning | Validate that row's value through the selected commonLookupsLOV resolver | Record valid, invalid, ambiguous, or unverified_forbidden per row and field | |
| The PeriodTypeMeaning lookup returns 403 | Do not fail field validation or mark the meaning invalid; record unverified_forbidden | Continue independent checks; retain the unverified status for load readiness | |

## Date Normalization

Before required-date and metadata validation, user-key checks, reference lookups,
date-pair comparisons, or DAT preparation, normalize every populated StartDate,
EndDate, LimitationYearStartDate, and LimitationYearEndDate to YYYY-MM-DD.
Apply the same normalization to proposed Apply dates and dates in current-record
evidence before comparison. Preserve the calendar date; normalization changes
representation only and does not count as a business-date change.

- Preserve valid YYYY-MM-DD values and zero-pad the month and day in unambiguous
  year-first inputs such as 2042-1-5 or 2042/01/05 to produce 2042-01-05.
- Convert explicit month-name dates such as 5 Jan 2042 or January 5, 2042 to
  2042-01-05. Numeric day/month/year or month/day/year values may be converted
  when a supplied source-format declaration resolves their order, or only one
  order forms a valid calendar date. For example, 31/12/2042 becomes 2042-12-31.
- If both numeric orders are valid and produce different dates, require the
  intended format before proceeding; do not guess from device or user locale.
  For example, 01/02/2042 needs DD/MM/YYYY or MM/DD/YYYY clarification.
- Reject impossible dates, incomplete dates, two-digit years, and unsupported
  representations without guessing missing parts. Do not silently discard a time
  or timezone or interpret an undeclared spreadsheet serial as a calendar date.
- Preserve omitted optional dates. Reuse normalized dates consistently in user
  keys, lookups, recommendations, previews, and the immutable loader artifact.
  Show converted values in the preview. If normalization changes an existing
  artifact, revalidate the revised artifact and invalidate approval bound to the
  previous content; retain the existing Core Data Loader approval workflow.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Business object | Reject a source whose top-level object is not benefitYearPeriods | Every request | |
| Unsupported CSV route | Reject CSV export or import as a replacement route because catalog support is N | Every request proposing CSV | |
| HDL contract | Reject missing, malformed, changed, or unvalidated source content | Every import request | |
| Benefit year period dates | Normalize populated StartDate, EndDate, LimitationYearStartDate, and LimitationYearEndDate under Date Normalization before validation; require a valid calendar date in YYYY-MM-DD after conversion; reject invalid or unresolved ambiguous dates | Every benefitYearPeriods record that supplies any listed date | |
| Period type foreign key | Reject a `PeriodType` display label or inferred code. The current live contract marks `PeriodType` as a foreign key and provides `PeriodTypeMeaning` as its user-key alternative; require a target-validated key form and exact lookup value. When PeriodTypeMeaning is supplied, use the Period Type Output Mapping contract in ora_reference_lookups.md and validate the resulting PeriodType against current metadata. | Every benefitYearPeriods record that supplies a period type | |
| PeriodTypeMeaning lookup | When supplied, require one exact Meaning match through commonLookupsLOV with LookupTypeFinder;LookupType=BEN_PERD_TYP; preserve the supplied meaning and require PeriodType mapping under Period Type Output Mapping in ora_reference_lookups.md | Every benefitYearPeriods row that supplies PeriodTypeMeaning | |
| Update and delete user key | For Update and Delete, validate whether the current record satisfies the supplied user key defined by current Data Loader metadata using workflow-approved current-record evidence. Do not require separate exact record identity or YearPeriodId when the user key is sufficient. Block missing, mismatched, ambiguous, or unverified user keys; do not infer key values. For an update changing user-key dates, validate and retain the original user key before applying proposed values. | Update or Delete | |
| Required operation | Reject a source that omits `RestAction`; current live metadata marks it mandatory. | Every import request | |
| Attribute and operation contract | Require current Data Loader metadata to validate attributes, keys, dates, hierarchy, and the requested operation; do not infer any of them | Every import request | |

## Task Nodes

Date-pair uniqueness and StartDate strictly before EndDate are advisory design
checks, not calendar-format blockers. Run them through ora_design_enforcement.md
for Create or an edit explicitly changing either date. Mandatory calendar shape,
current metadata, original validated user key, and source integrity still apply.
Preliminary metadata validation must not create a loader preview or request load
approval before recommendations finish. After Apply, validate the revised exact
artifact, invalidate any prior preview/approval bound to different content, and
hand off only the final artifact for Core Data Loader preview and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_YR.VALIDATE_REQUEST | decision | 10 | validate_input | valid->BEN_YR.CHECK_READINESS;invalid->BEN_YR.HANDLE_ISSUE | none | stop | Normalize supplied dates under Date Normalization before date validation, user-key checks, lookups, or artifact preparation; validate task scope, target context, business object, and the resulting exact HDL source; for Update or Delete validate whether the current record satisfies the supplied user key without requiring separate exact record identity |
| BEN_YR.RECHECK_DECISION | decision | 36 | validate_input | valid->BEN_YR.REFRESH_DATE_PAIR;invalid->BEN_YR.HANDLE_ISSUE | BEN_YR.REVIEW_PRACTICES | stop | Stage only exact displayed selected Apply dates; normalize selected dates under Date Normalization and revalidate calendar format, metadata, original validated user key, keys and source integrity; recheck ordering and all input pairs as advisory evidence; Keep as configured and Skip preserve input |
