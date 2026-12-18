# Manage Historical Rates Reference Lookups

Fusion is authoritative for reference identity. Execute these GET contracts only
inside the routed task workflow through core/fusion-api/rest-api-client, with
REST-Framework-Version 9. This file does not authorize independent live calls.
Within this node, resolve each distinct ledger first, then its periods, then
the requested currencies. Reuse results only for the same environment and run.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_historical_rate_ledger | After candidate field checks and before period resolution | Exact LEDGER_NAME from each distinct candidate ledger | /fscmRestApi/resources/11.13.18.05/ledgersLOV | Name, LedgerId, LedgerTypeCode, ChartOfAccountsId, CurrencyCode, PeriodSetName, AccountedPeriodType | GET q=Name='{ledger name}'; page completely; require one exact Name with LedgerTypeCode `L` (the one-character ledger code in the 26D REST response) and nonblank ledger/chart/calendar identity; reject any other type, including ledger sets | Canonical LEDGER_NAME, LedgerId, chart identity, ledger currency, calendar and accounted period type | Zero is unavailable in this access scope, not global absence; many or a ledger set blocks; failures remain unresolved |
| resolve_historical_rate_period | After that row's ledger is resolved | Exact PERIOD_NAME and resolved ledger PeriodSetName | /fscmRestApi/resources/11.13.18.05/accountingPeriodsLOV | PeriodNameId, PeriodSetNameId, PeriodType, StartDate, EndDate, AdjustmentPeriodFlag | GET finder=PrimaryKey;PeriodNameId={period},PeriodSetNameId={calendar} with each value encoded by the shared client; page completely and require one exact calendar/name match; retain returned PeriodType as context, but do not compare it directly with ledger AccountedPeriodType or infer an open-period requirement | Canonical period name, calendar and period evidence | Zero or many blocks this row; auth/transport/parse/pagination failure is unresolved rather than a missing period |
| resolve_historical_rate_currency | After ledger and period identity resolve | Exact TARGET_CURRENCY_CODE from candidate | /fscmRestApi/resources/11.13.18.05/preferredCurrenciesLOV | CurrencyCode, CurrencyName, EnabledFlag, StartDateActive, EndDateActive | GET finder=PrimaryKey;CurrencyCode={code} using shared encoding; page completely and require one exact CurrencyCode; retain enablement/date evidence without inventing a historical effective-date policy | Exact target currency identity and available eligibility evidence | Zero means unavailable in this preferred/access-scoped resource, not global nonexistence; many or incomplete evidence blocks; never change preferences to obtain a match |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Query construction | Escape ADF string-literal apostrophes and pass query values separately to the shared client for URL encoding; never concatenate an unescaped identifier into a URL |
| Pagination | Start at offset 0 with a bounded limit, follow hasMore until false and detect empty/repeated pages before evaluating cardinality |
| Missing fields | Require the identity and scoping fields used by each match rule; do not synthesize IDs, calendar names or chart values |
| Access | LOV identity resolution does not prove ESS import privileges or the registration's publication; the enclosing Data Loader workflow checks these separately |
| Account semantics | No accountCombinationsLOV query is defined here: historical-rate rows may intentionally leave nonrequired segments blank. Use chart structure evidence from its owning workflow, not an invented full-CCID requirement |
| Errors | Preserve the failure class; a failed GET never means the ledger, period or currency does not exist. Apply the shared client's permitted auth refresh only; no import retry follows a lookup failure |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_historical_rate_access | Before dependent upload readiness | Current environment, importing principal, candidate ledger/period and bound request IDs as applicable | The authentication, MDA and DAS skills linked in SKILL.md; use their current declared APIs and pagination/identity semantics | Owner-returned identity, access or execution evidence only | Evaluate the owner contract without adding transport or mutation logic | Bind the actual importing principal and target, verify eligible role membership, active exact set grant, effective write permission and full ledger/restriction scope | Report an access/identity capability gap or auth/authz blocker with owner and next action. Do not substitute browser identity, an unfiltered empty assignment collection or ledger LOV visibility. Delegate authorized setup outside Task Hook, then reevaluate. |
| reconcile_historical_rate_load | Known earlier load in the same ledger/period | Current environment, importing principal, candidate ledger/period and bound request IDs as applicable | core.data-loader status/error workflow for each known earlier request in the same ledger/period, followed by the exact product output when available | Owner-returned identity, access or execution evidence only | Evaluate the owner contract without adding transport or mutation logic | Reconciled interface versus product outcome, skipped/failed scopes and evidence supporting the selected retry | Unknown/partial/skipped scope is not empty staging. Do not invent a target-interface GET, run SQL, purge data or replay an upload. Request supported recovery or attributed reconciliation evidence. |
| retrieve_historical_rate_execution_output | Explicit result/error request for the selected load | Current environment, importing principal, candidate ledger/period and bound request IDs as applicable | On an explicit result/error request, use core Data Loader first; if its selected route omits output, delegate the documented GET below to core.fusion-api.rest-api-client | Owner-returned identity, access or execution evidence only | Evaluate the owner contract without adding transport or mutation logic | Exact returned product request's execution report and rejection output, associated with its initiating load | Preserve completed status and available artifacts; report missing output/artifact-handling capability as a diagnostic gap, not no errors. This read does not change the load route or submit another job. |

For the supplementary output read, use
`GET /fscmRestApi/resources/11.13.18.05/erpintegrations` with
`finder=ESSJobExecutionDetailsRF;requestId=<product-request-id>,fileType=ALL`.
Take the positive product request ID only from the selected load's returned
hierarchy/log linkage, never an unrelated example or guessed ID. Use the same
explicit environment/profile through the core REST client. The response may
contain a base64 DocumentContent archive; never print that content. Delegate
private artifact persistence and safe archive handling to the owning core
services. If their exposed contract cannot handle this output safely, retain
the metadata and report the exact diagnostic capability gap instead of adding
a pillar transport/decoder or a UI download. Error-CSV interpretation must use
the documented error column, report distinct messages with occurrence counts,
and avoid exposing rejected record values. Keep headers/error columns out of a
new 44-position import candidate; never resubmit a rejection file unchanged.

No lookup in this file queries pending interface rows or saved Historical Rates.
Those are explicitly unsupported native-read checks. A registered FBDI route,
preferred-currency match, daily conversion-rate resource or empty audit history
does not establish target absence or a stored rate.

## Existence Evidence Boundary

Ledger, period and currency existence uses the declared reference resolvers;
access and prerequisite setup use the selected owners. These are target facts,
not authority for an unqualified Historical Rates absence claim. No native
saved-rate resolver is defined because the qualified API contract is absent.
Use separately attributed exact-key evidence only under the design gate; report
UNSUPPORTED rather than inventing an endpoint or a local existence authority.
The EDM schema diagrams describe relationships and do not provide query access.

## Sources

Oracle Financials 26D REST contracts, reviewed 2026-12-03:
[ledgersLOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html),
[accountingPeriodsLOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountingperiodslov-get.html),
[preferredCurrenciesLOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-preferredcurrencieslov-get.html).
The exact-match and fail-closed rules are FSCR preparation policy; the resource
paths and returned field identities are Oracle-documented contracts.

The supplementary [execution-details GET](https://docs.oracle.com/en/cloud/saas/financials/26b/farfa/op-erpintegrations-operationname-get.html)
is documented in 26B and was qualified as a read on a test target. The current
Financials landing identifies 26D, but the corresponding 26D operation page was
inaccessible during review; this older operation contract is an explicit
documentation gap, not a claim of universal tenant/release compatibility.
Resolve target failures without trying unadvertised operations.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MHR-020-RESOLVE-REFERENCES | decision | 20 | reference_lookup | resolved->MHR-030-CHECK-DEPENDENCIES;unresolved->MHR-070-RETURN-ISSUES | MHR-010-VALIDATE-INPUT | stop | Candidate passes local checks; resolve all ledger, period and currency lookups in documented dependency order |
