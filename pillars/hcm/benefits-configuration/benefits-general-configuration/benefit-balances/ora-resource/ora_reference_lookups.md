# Benefit Balances Reference Lookups

## Conditional Read-Only Checks

Run a resolver only when its field is supplied in a `benefitBalances` row and
the active project workflow selects read-only reference validation through
`core.fusion-api.rest-api-client`. Use the selected environment and
`REST-Framework-Version: 9`. These checks validate values; they do not change
the supplied value, choose an HDL key, or authorize a load.

## Execution and Result Rules

- For `commonLookupsLOV`, send only the declared `LookupTypeFinder` request; do
  not add a `q` predicate. Compare the returned `Meaning` exactly, including
  case, within the requested lookup type.
- For `legalEmployersLov` and `currenciesLOV`, send the supplied name in the
  `q=Name` equality predicate. URL-encode the complete query parameter and
  escape apostrophes using the endpoint's documented query syntax. Compare
  returned `Name` again for exact equality; do not rely on server filtering
  alone. If effective-date filtering is supported, use the exact row's
  `EffectiveStartDate`, never a parent or sibling row's date.
- Follow every response page before deciding whether there are zero, one, or
  multiple distinct matches. Zero means `invalid`; multiple distinct matches
  mean `ambiguous`; one exact match means `valid`. Do not coerce names into
  codes or pick the first returned candidate.
- If a field is omitted, skip its lookup without an error. An HTTP 403 means
  `unverified_forbidden` for that field: do not fail field validation, mark the
  value invalid, or stop other independent checks. It is not proof of a valid
  value. Require another workflow-approved authoritative verification before
  live load.
- An HTTP 401 may use the selected client's permitted one-time cached-token
  refresh. Classify a remaining denial as auth/authz. Classify other request
  failures separately; do not turn them into a no-match result. If no active
  read-only route exists, record a workflow blocker and do not call REST
  directly or silently mark a value valid.

Oracle REST contracts: [common lookups](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-commonlookupslov-get.html), [legal employers](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-legalemployerslov-get.html), and [currencies](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-currencieslov-get.html).

## Required Row Identity for Mutations

For Update, Correction (Correct), End date, and Delete (ZAP), run resolve_benefit_balance_identity through the workflow-selected core.fusion-api.rest-api-client before final DAT preparation. Use /hcmRestApi/resources/latest/benefitBalances in the selected environment with REST-Framework-Version: 9. Use the affected row's supplied or current-date-defaulted EffectiveStartDate, serialized as YYYY-MM-DD. Preserve a supplied valid date.

- BenefitBalanceId supplied, with or without BenefitBalanceName: query and exactly compare BenefitBalanceId only. Do not add a name predicate, require the supplied name to match, or fall back to name if the ID has no match.
- BenefitBalanceName supplied without BenefitBalanceId: query and exactly compare BenefitBalanceName, including case.
- Neither supplied: block the affected row; do not infer an identity.
- Follow every response page and compare the selected returned field again; require exactly one matching record effective as of the resolved start date. This is an as-of check, not equality against the returned EffectiveStartDate; a record may have begun before the provided date.
- Zero exact matches, multiple matching records, incomplete responses, unsupported query/date filtering, unavailable route, or denied access block identity validation. The optional LOV 403 continuation and advisory name warning override do not waive this requirement.

Escape query literals and URL-encode complete parameter values. Confirm the current resource query contract; do not substitute another endpoint or omit the as-of date. Retain verified identity, date and environment as safe evidence separate from any proposed rename. For a rename without an ID, the identity name identifies the existing row; keep the proposed new name separate. Refresh identity evidence if its selector, date, or environment changes. A proposed rename alone does not change the target. Retain current-schema HDL key validation. This resolver does not alter input or authorize a mutation. Source: user-provided Benefit Balances identity contract; runtime metadata must confirm query support.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_benefit_balance_identity | Update, Correction (Correct), End date, or Delete (ZAP) | BenefitBalanceId takes precedence over BenefitBalanceName; resolved EffectiveStartDate | GET /hcmRestApi/resources/latest/benefitBalances?q=BenefitBalanceId=<BenefitBalanceId>&effectiveDate=<EffectiveStartDate as YYYY-MM-DD> when ID is supplied; otherwise GET /hcmRestApi/resources/latest/benefitBalances?q=BenefitBalanceName='<BenefitBalanceName>'&effectiveDate=<EffectiveStartDate as YYYY-MM-DD> | BenefitBalanceId, BenefitBalanceName, EffectiveStartDate, EffectiveEndDate and resource identity | Exactly match only the selected field across all pages as of resolved start date; require one matching record | Verified identity, selected field, date, environment and safe evidence references; preserve input | Block zero, multiple, missing, or unverified identity; no ID-to-name fallback |
| resolve_balance_usage | BalanceUsageMeaning is supplied | benefitBalances.BalanceUsageMeaning | GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV?finder=LookupTypeFinder;LookupType=BEN_BNFTS_BAL_USG | LookupType, Meaning | Require one distinct exact Meaning match within BEN_BNFTS_BAL_USG across all pages | Validation status only; preserve BalanceUsageMeaning | Zero invalid; multiple distinct matches ambiguous; 403 unverified_forbidden |
| resolve_nonmonetary_units | NonMonetaryUnitsMeaning is supplied | benefitBalances.NonMonetaryUnitsMeaning | GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV?finder=LookupTypeFinder;LookupType=BEN_NNMNTRY_UOM | LookupType, Meaning | Require one distinct exact Meaning match within BEN_NNMNTRY_UOM across all pages | Validation status only; preserve NonMonetaryUnitsMeaning | Zero invalid; multiple distinct matches ambiguous; 403 unverified_forbidden |
| resolve_legal_employer | LegalEmployerName is supplied | benefitBalances.LegalEmployerName | GET /hcmRestApi/resources/11.13.18.05/legalEmployersLov?q=Name='<LegalEmployerName>' | Name | Require one distinct exact Name match across all pages; use the row's effective start date when the endpoint supports effective-date filtering | Validation status only; preserve LegalEmployerName | Zero invalid; multiple distinct matches ambiguous; 403 unverified_forbidden |
| resolve_currency | CurrencyName is supplied | benefitBalances.CurrencyName | GET /fscmRestApi/resources/11.13.18.05/currenciesLOV?q=Name='<CurrencyName>' | Name | Require one distinct exact Name match across all pages | Validation status only; preserve CurrencyName | Zero invalid; multiple distinct matches ambiguous; 403 unverified_forbidden |
| resolve_benefit_balance_name | Create, or edit explicitly changes BenefitBalanceName; supported candidate proposals and final refresh after Apply | Resulting or proposed BenefitBalanceName; resolved start date from the affected row's EffectiveStartDate; verified exact edit identity; selected environment | GET /hcmRestApi/resources/11.13.18.05/benefitBalances?q=BenefitBalanceName='<BenefitBalanceName>'&effectiveDate=<EffectiveStartDate as YYYY-MM-DD> | BenefitBalanceName and the current resource's documented identity and effective-date fields | Follow all pages and compare BenefitBalanceName exactly, including case, as of the resolved start date; exclude only the exact edited record using verified identity, never all same-name records | Checked name, resolved start date, environment, safe conflict references, completeness, and unique, duplicate, or unverified status; preserve input and loader keys | Zero complete exact matches means no application conflict; one or more other matches means duplicate, an advisory warning; unavailable or incomplete evidence means unverified, never unique |

This name resolver is separate from the four LOV field-validity checks above.
Run it only at the workflow-selected read-only name-check step through
core.fusion-api.rest-api-client with REST-Framework-Version: 9. Escape
apostrophes using the endpoint's documented query syntax and URL-encode each
complete query value. Parse the resolved start date using its documented input
format and serialize it as YYYY-MM-DD; use the supplied or current-date-defaulted EffectiveStartDate from ora_defaulting_rules.md. Never overwrite a supplied date or use a parent/sibling row's date. Confirm the current resource supports the
declared query and as-of parameter; unsupported contract or missing date means
unverified evidence, not a guessed query or unique result. Do not add a legal
employer scope restriction or infer business scope.

Check each applicable resulting name and supported candidate. Use only
workflow-approved current-record evidence for edit identity. Missing identity,
401/403 after the selected client's permitted refresh, malformed responses,
transport failures, unsupported date filtering, or incomplete pagination produce
an unverified advisory warning with safe failure classification. They do not
become invalid reference-field results or the LOV load-readiness blocker.
Permit the name recommendation decision and warning acceptance while retaining
independent identity, schema, reference, and workflow gates. Without a selected
read route, make no call and record the workflow gap; do not use direct REST
or a browser fallback.

After Apply changes a name, rerun this resolver as of the same provided start
date, and refresh changed or stale evidence. Reuse evidence only while current
for the same name, start date, environment, and exact edit identity. The design
rules own comparisons across submitted rows. No lookup changes application
data or authorizes loading. Source: the developer-provided Benefit Balances
best-practice contract; runtime resource metadata must confirm its query shape.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_BAL.LOOKUP_IDENTITY | decision | 19 | reference_lookup | matched->BEN_BAL.LOOKUP_USAGE;skipped->BEN_BAL.LOOKUP_USAGE;invalid->BEN_BAL.HANDLE_ISSUE;ambiguous->BEN_BAL.HANDLE_ISSUE;unverified->BEN_BAL.HANDLE_ISSUE | BEN_BAL.CHECK_READINESS | stop | Run resolve_benefit_balance_identity for Update, Correction (Correct), End date, and Delete (ZAP) as of resolved EffectiveStartDate; exactly match BenefitBalanceId only when supplied, otherwise BenefitBalanceName; skip only Create and Read/verify |
| BEN_BAL.LOOKUP_USAGE | decision | 21 | reference_lookup | matched->BEN_BAL.LOOKUP_UNITS;skipped->BEN_BAL.LOOKUP_UNITS;forbidden->BEN_BAL.LOOKUP_UNITS;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.LOOKUP_IDENTITY | continue | Validate supplied BalanceUsageMeaning through BEN_BNFTS_BAL_USG; 403 records unverified_forbidden |
| BEN_BAL.LOOKUP_UNITS | decision | 22 | reference_lookup | matched->BEN_BAL.LOOKUP_LEGAL_EMPLOYER;skipped->BEN_BAL.LOOKUP_LEGAL_EMPLOYER;forbidden->BEN_BAL.LOOKUP_LEGAL_EMPLOYER;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.LOOKUP_USAGE | continue | Validate supplied NonMonetaryUnitsMeaning through BEN_NNMNTRY_UOM; 403 records unverified_forbidden |
| BEN_BAL.LOOKUP_LEGAL_EMPLOYER | decision | 23 | reference_lookup | matched->BEN_BAL.LOOKUP_CURRENCY;skipped->BEN_BAL.LOOKUP_CURRENCY;forbidden->BEN_BAL.LOOKUP_CURRENCY;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.LOOKUP_UNITS | continue | Validate supplied LegalEmployerName against legalEmployersLov Name; 403 records unverified_forbidden |
| BEN_BAL.LOOKUP_CURRENCY | decision | 24 | reference_lookup | matched->BEN_BAL.DERIVE_EFFECTIVE_OF;skipped->BEN_BAL.DERIVE_EFFECTIVE_OF;forbidden->BEN_BAL.DERIVE_EFFECTIVE_OF;invalid->BEN_BAL.HANDLE_ISSUE | BEN_BAL.LOOKUP_LEGAL_EMPLOYER | continue | Validate supplied CurrencyName against currenciesLOV Name; 403 records unverified_forbidden |
| BEN_BAL.LOOKUP_NAME | decision | 31 | reference_lookup | checked->BEN_BAL.REVIEW_NAME;unverified->BEN_BAL.REVIEW_NAME;skipped->BEN_BAL.REVIEW_NAME | BEN_BAL.ENFORCE_DESIGN | continue | Run resolve_benefit_balance_name for Create or explicit rename and supported candidates as of the resolved start date; skip other operations and disclose unavailable advisory evidence |
| BEN_BAL.REFRESH_NAME | decision | 34 | reference_lookup | checked->BEN_BAL.FINAL_WARNINGS;unverified->BEN_BAL.FINAL_WARNINGS;unchanged->BEN_BAL.FINAL_WARNINGS;skipped->BEN_BAL.FINAL_WARNINGS | BEN_BAL.RECHECK_DECISION | continue | Recheck resolve_benefit_balance_name after Apply changes names or context or evidence is stale; retain unchanged evidence only while current for the same start date; skip inapplicable operations |
