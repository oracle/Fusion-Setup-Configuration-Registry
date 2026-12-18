# Benefit Year Periods Reference Lookup

## Conditional Period Type Meaning Check

Run this read-only check for each `benefitYearPeriods` row that supplies
`PeriodTypeMeaning`, only when the active project workflow selects reference
validation through `core.fusion-api.rest-api-client`. Use the selected
environment and `REST-Framework-Version: 9`. This check validates the
supplied meaning and populates `PeriodType` from the matched `LookupCode` without changing the meaning or
authorizing an HDL load.

| Resolver | Supplied field | Read-only Fusion request | Exact-match rule | Result |
|---|---|---|---|---|
| resolve_period_type | `benefitYearPeriods.PeriodTypeMeaning` | `GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV?finder=LookupTypeFinder;LookupType=BEN_PERD_TYP` | Require one distinct row with `LookupType=BEN_PERD_TYP` and `Meaning` exactly equal to the supplied value. | Validation status and matched LookupCode mapped to PeriodType; preserve PeriodTypeMeaning. |

Send only the declared `LookupTypeFinder` request, without a `q` predicate.
Read all response pages and compare returned `Meaning` exactly, including
case, within `BEN_PERD_TYP`. Zero exact matches means `invalid`; multiple
distinct exact matches mean `ambiguous`; one means `valid`. Do not choose the
first candidate or overwrite `PeriodTypeMeaning` with `LookupCode`. If
`PeriodTypeMeaning` is omitted, skip this lookup without an error; the
current Data Loader metadata still governs any supplied `PeriodType` code.

An HTTP 403 records `unverified_forbidden` for only the affected row and
field. Do not fail field validation, mark the meaning invalid, or stop other
independent checks. It does not prove the meaning valid: resolve access or
use another workflow-approved authoritative check before live load. A 401
may use the selected client's permitted one-time cached-token refresh;
classify a remaining denial as auth/authz. Classify other failures separately,
without treating them as no matches. If no read-only route is active, record
a workflow blocker; do not call REST directly or silently mark the meaning valid.

Oracle REST contract: [commonLookupsLOV](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-commonlookupslov-get.html).

## Period Type Output Mapping

After one distinct exact Meaning match across all pages, require its LookupCode
to be present and nonempty. Copy that exact LookupCode into the same input row's
PeriodType before final metadata validation, user-key validation, DAT preparation,
and preview. Preserve PeriodTypeMeaning as supplied; do not infer, translate,
case-fold, or generate a code. When both fields are supplied, require PeriodType
to equal the matched LookupCode; stop on a conflict rather than silently overwrite
it. Missing LookupCode is a catalog_or_metadata_mismatch and blocks readiness.
Zero matches, ambiguous matches, a 403, incomplete responses, or other unresolved
lookup failures must not populate PeriodType or reuse a code from another row or
environment. Continue independent checks for a 403 as already specified.

Carry the resolved PeriodType into the current-metadata-supported loader artifact
and preview; validate the final source through core.data-loader. Retain safe
per-row lookup provenance and mapping status in existing task diagnostics.
If the mapping changes an existing artifact, revalidate it and invalidate any
preview or approval bound to the previous content. A changed meaning or target
environment requires fresh lookup evidence before reusing the mapping.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_period_type | A row supplies PeriodTypeMeaning | benefitYearPeriods.PeriodTypeMeaning | GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV?finder=LookupTypeFinder;LookupType=BEN_PERD_TYP | LookupType, Meaning, LookupCode | Use the Conditional Period Type Meaning Check above; exact distinct match across all pages | Populate PeriodType from the uniquely matched LookupCode; preserve PeriodTypeMeaning | Zero invalid, multiple ambiguous, 403 unverified_forbidden |
| resolve_year_period_pair | Create or edit explicitly changes StartDate or EndDate; refresh changed or stale evidence after Apply | Resulting StartDate and EndDate; original validated user key; workflow-approved current-record dates for omitted edit fields | GET /hcmRestApi/resources/11.13.18.05/benefitYearPeriods?q=StartDate='<StartDate>' and EndDate='<EndDate>' | YearPeriodId, StartDate, EndDate, PeriodType | Require exact equality of both dates across all pages; exclude only the current record after validating that it satisfies the original user key; no separate exact record identity or YearPeriodId is required; do not filter by PeriodType | Sanitized matching-pair evidence and completeness only; never populate loader IDs or change dates | Zero complete non-self matches means application pair unique; one or more means duplicate; missing context, denied access or incomplete evidence means unverified |

## Date Pair Lookup Discipline

Use only the workflow-selected core.fusion-api.rest-api-client, target environment,
and REST-Framework-Version: 9. URL-encode the complete q parameter using the
selected client's query encoder. Validate exact YYYY-MM-DD calendar values
before query construction and join the StartDate and EndDate predicates with
`and`, not a semicolon. For example, use
`q=StartDate='2042-01-01' and EndDate='2042-12-31'`.
Always read all result pages and compare both dates again.
For partial edits, obtain the omitted date using the original validated user key from
workflow-approved current-record evidence. Do not identify an edit by the new
dates, exclude every matching pair, or assume another PeriodType makes it unique.
If context is unavailable, mark unverified; do not invent a lookup to resolve it.

This resolver checks application uniqueness only; the design rules also compare
the resulting pairs within user input. Query every applicable resulting pair,
including after Apply, and refresh stale evidence on resume. Retain original
validated user key even when Apply changes primary user-key dates. An advisory
duplicate or unverified result flows to the recommendation, not a load blocker.
If no read-only route is selected, make no call and disclose the unverified
advisory check. Classify auth/authz, transport/environment, or Fusion API errors
without treating them as zero matches. Use only the selected client's permitted
one-time cached-token refresh for a cached-token 401/403; do not introduce an
independent retry policy. An accepted advisory warning does not override any
independent mandatory access or workflow gate or the existing meaning check.

Oracle REST contract: [Get details of year period records](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-benefityearperiods-get.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_YR.LOOKUP_PERIOD_TYPE | decision | 25 | reference_lookup | matched->BEN_YR.ENFORCE_DESIGN;skipped->BEN_YR.ENFORCE_DESIGN;forbidden->BEN_YR.ENFORCE_DESIGN;invalid->BEN_YR.HANDLE_ISSUE | BEN_YR.CHECK_READINESS | continue | Validate each supplied benefitYearPeriods.PeriodTypeMeaning through BEN_PERD_TYP and populate PeriodType from the uniquely matched nonempty LookupCode under Period Type Output Mapping; missing or conflicting codes fail; 403 records unverified_forbidden without populating PeriodType |
| BEN_YR.LOOKUP_DATE_PAIR | decision | 32 | reference_lookup | checked->BEN_YR.REVIEW_PRACTICES;unverified->BEN_YR.REVIEW_PRACTICES;skipped->BEN_YR.REVIEW_PRACTICES | BEN_YR.ENFORCE_DESIGN | continue | Run resolve_year_period_pair for Create or an edit explicitly changing StartDate or EndDate; disclose unavailable advisory evidence; skip other operations |
| BEN_YR.REFRESH_DATE_PAIR | decision | 38 | reference_lookup | checked->BEN_YR.FINAL_WARNINGS;unverified->BEN_YR.FINAL_WARNINGS;unchanged->BEN_YR.FINAL_WARNINGS;skipped->BEN_YR.FINAL_WARNINGS | BEN_YR.RECHECK_DECISION | continue | Requery changed or stale final pairs through resolve_year_period_pair after Apply; retain unchanged evidence only while current; unresolved advisory evidence continues to final warnings |
