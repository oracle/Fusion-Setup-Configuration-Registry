# Manage Third-Party Administrators Reference Resolution

Use only read-only operations selected by the active workflow and declared core
services. Do not construct a direct REST write or use a different business
object or endpoint as a fallback.

| Resolver | Runs when | Required result | Failure behavior |
|---|---|---|---|
| `core.data-loader` Organization metadata | Before authoring or validating an HDL source | Current `Organization` and `OrgUnitClassification` sections, keys, required fields, and allowed values | Stop for missing, ambiguous, or incompatible metadata. |
| Locations LOV | Create or update has Task Location Name and Location Set Name but no explicit complete code pair | `GET /hcmRestApi/resources/latest/locationsLov`, effective on `EffectiveStartDate`, with `REST-Framework-Version: 9`, returns exactly one row whose `LocationName` and `SetName` exactly equal the supplied values | Map response `LocationCode` to DAT `LocationCode` and `SetCode` to DAT `LocationSetCode`; for HTTP 403, use the nonblocking policy below; stop on zero or multiple exact matches, missing mapped fields, or other failed effective-date reads. |

Always apply `ClassificationName=Third Party Administrator` in both applicable DAT rows and
validate through `core.data-loader`; no classification reference resolver is declared.
Do not ask for `ClassificationCode` or derive a code.

For the location LOV, send the organization start date through the endpoint's
live effective-date parameter and filter by the two supplied names. Comparison
is exact: no trimming, case-folding, partial matching, or fallback selection.
When both explicit `LocationCode` and `LocationSetCode` are supplied,
skip this resolver and use those values as-is. Every request to `locationsLov`
must include the exact header `REST-Framework-Version: 9`.

For update/inactivate operations, use the supplied HDL keys and effective-date intent. Do not perform an existing-record lookup or require application row-existence evidence before preview or handoff. Validate required keys against current loader metadata; Fusion HDL resolves the target during load.

## Reference LOV HTTP 403

For `locationsLov`, including a 403 on any response page, record
`unverified_forbidden` as a non-error warning for the affected row/reference.
Preserve supplied values and continue independent checks. Do not throw, append
a field-validation error, fail reference validation or a dependent gate solely
for this 403, refresh authentication, retry, switch endpoints, or claim verified.
Never interpret denial as no match or use incomplete results to populate codes.

A 403 alone is not a blocker; missing required location codes are a separate
source-readiness gap before DAT preparation or preview. Resume location
resolution after authorized access restoration, or revalidate a subsequently
supplied complete explicit code pair under the existing bypass rule.

This exception covers only the location LOV. Organization loader metadata and
loader key validation remain mandatory. A 401 follows core's permitted cached-token refresh policy, and other
failures retain their actual classification.

Retain supplied HDL keys internally for source row linkage. Do not expose credentials,
protected identifiers, or unnecessary source values in reports. Name uniqueness
for Create or an explicit rename is checked only within user input under
[design enforcement](ora_design_enforcement.md). Do not add an application name lookup or require existing-record evidence.
