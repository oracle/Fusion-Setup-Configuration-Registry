# Manage Revaluations Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task/project/context and schema | Confirm generated task identity and explicit validated template context under ora_input_validation.md before payload generation; absent or incompatible context requires fresh acquisition. |
| 2 | Target references | Resolve only required references using the named lookup contracts. |
| 3 | Definition identity | Establish no-op, conflict or absence before preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RV_CHART | Chart of accounts | Yes | Always | Lookup | Target public ADF | resolve_chart_of_accounts | Definition belongs to a chart | Provide chart name or code | StructureInstanceCode and chart identifier |
| RV_ACCOUNTS | Gain/loss accounts | Yes | Always | Verify | Target public ADF | resolve_revaluation_accounts | Accounts must belong to selected chart | Provide both account identities or all segment values | Validated segment tuples |
| RV_RATE | Conversion type | Yes | Daily or User rate mode | Lookup | Target public ADF | resolve_conversion_type | No tenant-specific rate default; User is also a resolved conversion type | Select an existing conversion type for the chosen mode | UserConversionType |
| RV_CURRENCY | Specific currency | Conditional | Explicit specific-currency scope | Verify | Target public ADF | resolve_specific_currency | Currency is required only for the selected specific scope | Resolve the requested currency; an unavailable lookup blocks affected inputs | Validated FromCurrencyCode |
| RV_SEGMENTS | Chart segment mapping | Yes | Account/filter generation | Verify | Explicit physical chart mapping corroborated by selected-chart target metadata | resolve_chart_segment_mapping | Correct positional fields and XML attributes | Supply missing physical segment mapping | Verified ordinal and attribute map |
| RV_IDENTITY | Current definition comparison | Yes | Create/update/verification | Verify | Current definition-read evidence per the named lookup contract | check_definition_duplicate | No silent duplicate/update | Resolve current-state conflicts | Exact-key comparison |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence matches exactly | Read only; no create |
| Lookup | Reference supplied but unresolved | Named GET or authorized baseline comparison only |
| Blocked | Missing, ambiguous or incomplete evidence | Stop dependent work |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RV.DEPENDENCIES | step | 30 | resolve_dependency | success->RV.DEFAULTS;failure->RV.RETURN_ISSUES | RV.LOOKUPS | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create Revaluation form and a saved synthetic definition re-opened in Manage Revaluations; required-field rejection, negative roll-forward error GL-781478, blank-currency display and account-filter selection were observed. Export evidence: compatible blank template plus before/after FSM package; parent/child paths and serialized fields were inspected. These observations contain no reusable tenant values.

Oracle sources: [26D Revaluation Process](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/revaluation-process.html), [26D income statement basis](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-income-statement-accounts-are-revalued.html), [26D GL_REVALUATIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevaluations-10151.html), [26D GL_REVAL_ACCOUNT_RANGES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glrevalaccountranges-10143.html), [chart of accounts GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html), [account combinations GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountcombinationslov-get.html), [conversion types GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-currencyconversiontypeslov-get.html). Resolve the latest applicable documentation and actual target release at runtime; REST version 11.13.18.05 is not a quarterly release.

Public ADF GETs for chart and conversion type were live-verified. Account combinations returns dynamic segment attributes and a chart identifier. Public documentation, observed FSM behavior and the specific indexed source conclusions below support these rules. Definition-read coverage is owned by ora_reference_lookups.md. Hierarchy operators, other unverified rate modes, primary-currency revaluation, renames and destructive range edits need additional contract evidence before import.

See the [verified code and runtime evidence](ora_input_validation.md#evidence-and-boundaries) for the task contract and revision limits.
