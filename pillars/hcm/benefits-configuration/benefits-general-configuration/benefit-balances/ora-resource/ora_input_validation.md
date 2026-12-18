# Benefit Balances Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | Create, Update, Correction, End date, ZAP, or Read/verify | Block before preflight | Supply one supported operation and its resolved effective-date or explicit deletion scope when applicable | Every request | |
| HDL artifact | A nonempty immutable benefitBalances DAT that passed core.data-loader preflight | Block the mutation | Generate a current sample and validate the artifact | Create or merge, Update, or Delete | |
| Target context | Exact target environment and active Run Book context | Block the mutation | Select the target and activate the routed project Run Book | Create or merge, Update, or Delete | |
| Record prerequisites | Balance name, source identity, and every other fact required by the current sample | Block the affected record | Correct the source row from authoritative implementation data | Create or merge, Update, or Delete | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A request changes benefit balance data | Continue only after every record has a validated artifact, target context, and active Run Book | Continue to dependency readiness | |
| An identity or prerequisite has more than one candidate | Block the affected record | Provide an exact identifier; do not choose a candidate | |
| A supplied reference field has an authorized LOV lookup | Validate that field for its own benefitBalances row using ora_reference_lookups.md | Record valid, invalid, ambiguous, or unverified_forbidden per field and row | |
| A supplied reference field's LOV returns 403 | Do not fail field validation or mark the value invalid; record unverified_forbidden | Continue independent checks; retain the unverified status for load readiness | |

Optional-field override: CurrencyName, BalanceUsageMeaning, NonMonetaryUnitsMeaning, and LegalEmployerName are optional for this task even when live Fusion metadata marks them mandatory. Do not require or invent omitted values, or reject an omitted value solely because of that metadata flag. Preserve the generated header and column order, using an empty cell for an omitted value when the column is present; keep all other current-schema checks. Validate supplied values through their conditional reference lookups.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| DateEffectivity metadata | Ignore the DateEffectivity property regardless of value, including null or absence; do not block, request an override, or require warning acknowledgement for this property. Continue validating required section fields and supported operations | Every request | |
| Unsupported operation | Reject DELETE_CHANGES (Delete changes) before preflight; do not substitute ZAP | Every request | |
| EffectiveStartDate | Apply ora_defaulting_rules.md before required-date validation or lookups; use the supplied or current-date-defaulted date for Create, Update, Correction, End date, and Delete (ZAP), and require exact row identity through resolve_benefit_balance_identity as of that date for Update, Correction (Correct), End date, and Delete (ZAP). For End date and ZAP, retain the resolved date as input and lookup context without adding RangeStartDate to effectiveOf; require an explicit end date for End date and explicit destructive intent and Data Loader approval for ZAP | Create, Update, Correction, End date, Delete (ZAP) | |
| Business object | Reject any object other than benefitBalances | Every request | |
| DAT schema | Reject a header, component, action, or attribute not accepted by the current Data Loader sample | Create or merge, Update, or Delete | |
| Per-section effective contract | Confirm effectiveOf availability and requested operation separately for every included section from the current sample; reject missing or ambiguous metadata and effectiveOf on any section that does not expose it | Every included DAT section | |
| Date-effective controls | When the current sample marks an included benefitBalances section date-effective and exposes effectiveOf, require the derived value for the exact row operation; parse each required date using its documented source format and require every date component in effectiveOf to be valid YYYY-MM-DD; reject caller-authored, missing, mismatched, invalid, or ambiguous values | Create, Update, Correction, End date, or ZAP | |
| EffectiveEndDate default | Before validating dates, ignore any supplied Create EffectiveEndDate and follow the notice-and-proceed rule in ora_defaulting_rules.md; do not reject its format or range. After section metadata confirms the field, always default Create to end of time 4712/12/31 in the section's required DAT format. For Update or Correction, preserve a supplied valid value and default only when omitted. Require an explicit EffectiveEndDate for End date; do not default ZAP | A date-effective benefitBalances row is prepared | |
| Record key | For Update, Correction, End date, and Delete (ZAP), require BenefitBalanceId or BenefitBalanceName and exact row identity through resolve_benefit_balance_identity as of resolved EffectiveStartDate, using BenefitBalanceId only when both are supplied; retain current Data Loader key checks and block missing, mismatched, ambiguous, or unverified identity. For Create, retain current-schema key requirements; do not infer missing values | Create, Update, Correction, End date, Delete (ZAP) | |
| Required prerequisites | Require the balance name, source identity, and all other facts when the current sample requires them | Create or merge, Update, or Delete | |
| Conditional reference values | Match each supplied BalanceUsageMeaning, NonMonetaryUnitsMeaning, LegalEmployerName, and CurrencyName through its declared read-only REST resolver; do not infer, translate, or overwrite the supplied value | Any included benefitBalances row that supplies one of these fields | |
| Artifact integrity | Reject an empty, malformed, changed, or unvalidated DAT | Create or merge, Update, or Delete | |
| CSV route | Reject FSM CSV export/import as a substitute route | Every request proposing CSV | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_BAL.VALIDATE_REQUEST | decision | 10 | validate_input | valid->BEN_BAL.CHECK_READINESS;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.DEFAULT_START_DATE | stop | Ignore the DateEffectivity metadata property; reject DELETE_CHANGES; apply the CurrencyName, BalanceUsageMeaning, NonMonetaryUnitsMeaning, and LegalEmployerName optional-field overrides even when live metadata marks them mandatory; validate the resolved EffectiveStartDate, operation, object, artifact, target context, record prerequisites, identity selector presence and current-schema keys for Update, Correction, End date, and Delete (ZAP); mandatory REST identity validation follows readiness, per-section effectiveOf availability and unsupported CSV routing |
| BEN_BAL.RECHECK_DECISION | decision | 33 | validate_input | valid->BEN_BAL.REFRESH_NAME;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.REVIEW_NAME | stop | Stage only exact displayed selected Apply BenefitBalanceName values and revalidate changed shape, length, current-schema keys, date context, and artifact integrity; rebuild changed immutable DAT for loader validation; Keep as configured and Skip preserve submitted values; input uniqueness remains advisory and the next lookup rechecks application uniqueness |
