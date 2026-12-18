# Manage Historical Rates Dependency Readiness

Dependencies determine whether this candidate can be validated for the selected
environment. Their satisfaction does not authorize a mutation. Documentation
or APEX registration alone cannot establish target publication or privileges.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Candidate | After safe structural defaults for newly constructed rows, pass the exact 44-position CSV and package checks |
| 2 | References | Resolve every ledger, its calendar period and target currency |
| 3 | Importing identity and ledger access | Delegate role/membership, active grant and effective write-scope checks to the MDA and DAS owners before upload |
| 4 | Chart and DFF evidence | Verify physical segment roles and applicable flexfield requirements using the owning setup workflows |
| 5 | Audit condition | Establish update/delete audit prerequisites when application auditing is enabled |
| 6 | Recovery and capability coverage | Reconcile earlier loads and disclose unsupported pending/saved-state checks; block dependent create-only or unresolved recovery requests |
| 7 | Registration handoff | Bind the candidate scopes to the selected environment's Data Loader route; approval belongs to the later enclosing execution workflow |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ledger_identity | Exact ledger | Yes | Every distinct ledger | Lookup | Fusion ledgersLOV | resolve_historical_rate_ledger | Scope resolver joins interface ledger names to GL_LEDGERS | Supply exact ledger identity; do not use All or a ledger set in a row | Ledger identity, chart, currency, calendar |
| period_identity | Ledger-calendar period | Yes | Every distinct ledger and period | Lookup | Fusion accountingPeriodsLOV | resolve_historical_rate_period | Import arguments are ledger/period scoped | Correct a mismatched period within the ledger's calendar | Canonical period evidence |
| target_currency | Target currency identity | Yes | Every distinct target currency | Lookup | Fusion preferredCurrenciesLOV | resolve_historical_rate_currency | Rates require an exact target currency | Supply a resolvable exact code; unavailable LOV evidence is inconclusive | Exact currency evidence |
| importing_access | Importing identity, role and effective ledger write access | Yes | Before every upload | Blocked | Current identity evidence plus the existing MDA and DAS skills selected in SKILL.md | resolve_historical_rate_access | LOV accessibility is not permission to import; a set may include extra ledgers or only read access | Delegate the owning checks and approved setup; block missing/unknown evidence; never infer role membership or mutate grants in Task Hook | Importing principal, role membership, active exact set grant, all member ledgers and effective write scope |
| recovery_state | Earlier loads for the same ledger/period | Conditional | A prior upload/load is known or supplied for this scope | Blocked | Core Data Loader status, product execution report and qualified reconciliation evidence | reconcile_historical_rate_load | A skipped/unknown product job may leave pending data even after successful interface loading | Reconcile before a fresh upload; report unsupported interface inspection and stop retries with unresolved prior scope; no purge or automatic replay | Prior request IDs, terminal outcomes, skipped/rejected scopes and recovery evidence |
| technical_default_evidence | Required file values and technical defaults resolved | Yes | Before candidate readiness or package generation | Blocked | Captured candidate plus source receipts from the defaulting/input rules; target facts remain with their existing owners |  | Known technical values must be established before the first import | Retain per-field evidence and classify missing business decisions versus technical lookup gaps; never use a failed import as default discovery | Complete 44-position field inventory, default/source mappings, excluded loader fields and unresolved-value list |
| chart_roles | Physical chart-segment roles | Yes | Before claiming semantic account readiness | Blocked | Same-environment chart structure and structure-instance evidence from the owning Financial Reporting Structures workflows |  | The template requires natural account and primary balancing values; two arbitrary populated slots do not prove those roles | Obtain retained evidence through GL_MANAGE_CHARTS_OF_ACCOUNTS and GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES; block until it identifies the resolved chart and each physical SEGMENTn role | Chart identity, physical slots, natural-account and primary-balancing roles |
| configured_dff | Historical Rates descriptive flexfield rules | Conditional | Any DFF value is supplied, or an applicable target DFF requirement is positively known | Blocked | Target Historical Rates DFF configuration from its owning authorized setup workflow |  | Worksheet length limits alone do not establish context, enabled segments or configured requiredness | When applicable, retain target context/value-set evidence and block missing or invalid required values; when all six fields are blank with no known applicable requirement, mark not_applicable without a mandatory export; never invent another object's DFF rules | Applicable category, enabled attributes, requiredness and validation evidence |
| audit_prerequisite | Historical Rates audit configuration | Conditional | Application auditing is enabled and a row updates/deletes or has an existing or unverified INSERT key | Blocked | Same-environment Audit Setup API evidence for the exact object, or attributed evidence that application auditing is disabled |  | Oracle requires Historical Rates auditing before update/delete when application auditing is enabled | Use core.fusion-api.audit-setup; require semantic enabled-state evidence for affected rows; WARNING or unknown is unresolved; manual-only controls require explicit user intervention outside this workflow; a qualified exact-key absence baseline makes a new INSERT not_applicable | Application audit state and conditional Historical Rates audit enablement |
| registered_route | Published Manage Historical Rates registration | Yes | Before FBDI preview/execution readiness | Blocked | Exact same-environment metadata retained by core.data-loader's filename routing step |  | APEX registration does not establish a published route or adapter identity | Require both exact discriminators Manage Historical Rates, GlHistoricalRatesInterface prefix, fin/generalLedger/import account and a nonblank consistent live adapter ID; do not use the registration BO ID as the adapter | Selected discriminator/account/adapter, environment and captured routing evidence |

Before this node returns ready, also apply the capability-coverage table in
SKILL.md. Input duplicate validation is supported; target pending-row checks
and native saved-row/absence reads are unsupported. Record those checks as
NOT CHECKED/UNSUPPORTED, never Satisfied or absent. They do not prohibit an
ordinary authorized upsert merely because readback is unavailable, but they
block an unsupported create-only proof or unresolved earlier-load recovery.

Blocked rows are runtime dependencies: mark them Satisfied in the run evidence
only after their stated source evidence passes, or not_applicable with evidence
when their condition is false. Do not edit the reusable resource to record a
customer's dependency status. Missing source guidance remains blocked.

## Conditional DFF Evaluation

1. Always enforce the CSV width and DFF length limits; these local checks do not
   require a configuration export.
2. If ATTRIBUTE_CATEGORY or any ATTRIBUTE1–ATTRIBUTE5 value is populated, validate
   that supplied context/value against the applicable target rules. Missing
   required validation evidence blocks those supplied values.
3. If current, applicable evidence identifies a required DFF field, enforce it
   even when every DFF input is blank. Do not ignore retained requirements.
4. Otherwise, when all six inputs are blank, record `configured_dff` as
   `not_applicable` with the reason "No DFF values supplied and no applicable
   required-field rule known." Unknown configuration alone does not trigger a
   whole General Ledger DFF export or block the non-DFF import.
5. This scoped outcome is not a declaration that all target DFFs are optional.
   Preserve any later Fusion validation failure and correct a fresh candidate.

## New-Record Audit Applicability

A baseline qualifies only when it is a successful, complete application read for
the exact target and full ledger/30-segment-vector/period/currency key in this
run, observed before the planned import and retained with its source and time.
There is no documented native Historical Rates fetch service in the reviewed
26D guides. This skill does not obtain that baseline using browser, Excel,
JDBC or SQL; accept only attributed exact-key evidence or a separately qualified
executable repository read contract. Without it, INSERT remains a possible upsert.
An empty interface table, preferred-currency result, generated test marker or
unknown/failed read is not absence evidence. A proven-absent INSERT does not
require object auditing merely for creation. Existing keys, DELETE, mixed batches
with affected rows, and unverified INSERT keys retain the audit check. Recheck a
stale baseline before execution; no server-side create-only guarantee is implied.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence matches the current environment, chart, candidate and scope | No additional call needed |
| Lookup | A documented read-only resolver can supply identity | Declared GET only |
| Blocked | Required evidence is absent, ambiguous, stale or unsupported | No guessed lookup or create; route to owning workflow |
| Not applicable | A conditional dependency is demonstrably false | No call needed |

## Registration Evidence

The live registration must identify Manage Historical Rates in both BO
discriminators, FBDI, General
Ledger, the GlHistoricalRatesInterface prefix and fin/generalLedger/import
account. The expected registered adapter derives LEDGER_NAME and PERIOD_NAME,
executes sequentially, stops on error and fails warnings. Its request scope uses
GROUP_NUMBER, LEDGER_ID and PERIOD_NAME. Resolve current target configuration
through core.data-loader; these expectations are not deployment proof or a
saved-row query service. ZERO_OR_MORE does not allow a nonempty source to be
silently omitted.

See Oracle 26D [Historical Rates processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-historical-rates-import-data-is-processed.html)
for the conditional audit prerequisite and process sequence. No audit changes
or direct SQL execution are authorized by this skill.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MHR-030-CHECK-DEPENDENCIES | decision | 30 | resolve_dependency | ready->MHR-050-ENFORCE-DESIGN;blocked->MHR-070-RETURN-ISSUES | MHR-020-RESOLVE-REFERENCES | stop | Verify references, delegated access and audit evidence; reconcile prior loads and report capability gaps; no dependency mutation occurs in Task Hook |
