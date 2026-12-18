# Manage Revaluations Defaults

UI-observed initialization is evidence for the tested form, not proof of a universal product default. Preserve explicit supported user choices. Values in populated reference rows are never default sources.

On update, preserve every unspecified current parent field and existing child value from the fresh complete baseline. The create defaults below apply only to new parents or genuinely new child fields; they never reset retained fields. Explicit supported changes override the preserved value. Missing baseline values remain unresolved rather than being filled from a similar definition.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| DaysToRollForward | 0 | Omitted in verified daily-rate mode; fresh UI initialization | No |  |
| IncomeStmtAccountsRule | PTD | Omitted; fresh UI initialization, user may explicitly select YTD | No |  |
| AutomaticPostFlag | N | Omitted; fresh UI initialization | No |  |
| ConversionRateOptionCode | D | Daily-rate mode explicitly selected and conversion type resolved | No |  |
| User-mode mapping | U; User; DaysToRollForward 0 | User mode explicitly selected and resolved; rate is required user input, never defaulted. Disabled days export 0 under the verified UI contract | No |  |
| KeyFlexfieldCode; ApplicationShortName | GL#; GL | Compatible task metadata confirms these technical literals | No |  |
| RangeModeFlag | Y | Verified flexfilter range representation | No |  |
| ExpandBalancingFlag; ExpandNaturalAccountFlag | N; N | Simple equality filters only; matched UI/export evidence | No |  |
| SecurityFlag | Y under the verified compatible FSM create contract | Blank was rejected as required; explicit Y passed import and independent parent/child read-back and matches the UI-created export. It enables definition access set security, as documented for SECURITY_FLAG. It is an explicitly verified UI-equivalent create policy, not a universal product default. Revalidate target policy/compatibility; do not infer access assignments | No |  |
| Currency, accounts, chart and rate name | No default | Always collect the requested scope and resolve references | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RV.DEFAULTS | step | 40 | apply_default | success->RV.DESIGN;failure->RV.RETURN_ISSUES | RV.DEPENDENCIES | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create Revaluation form and a saved synthetic definition re-opened in Manage Revaluations; required-field rejection, negative roll-forward error GL-781478, blank-currency display and account-filter selection were observed. Export evidence: compatible blank template plus before/after FSM package; parent/child paths and serialized fields were inspected. These observations contain no reusable tenant values.

Oracle sources: [26D Revaluation Process](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/revaluation-process.html), [26D income statement basis](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-income-statement-accounts-are-revalued.html), [26D GL_REVALUATIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevaluations-10151.html), [26D GL_REVAL_ACCOUNT_RANGES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevalaccountranges-10143.html), [chart of accounts GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html), [account combinations GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountcombinationslov-get.html), [conversion types GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-currencyconversiontypeslov-get.html). Resolve the latest applicable documentation and actual target release at runtime; REST version 11.13.18.05 is not a quarterly release.

Public ADF GETs for chart and conversion type were live-verified. Account combinations returns dynamic segment attributes and a chart identifier. Public documentation, observed FSM behavior and the specific indexed source conclusions below support these rules. Definition-read coverage is owned by ora_reference_lookups.md. Hierarchy operators, other unverified rate modes, primary-currency revaluation, renames and destructive range edits need additional contract evidence before import.

See the [verified code and runtime evidence](ora_input_validation.md#evidence-and-boundaries) for the task contract and revision limits.
