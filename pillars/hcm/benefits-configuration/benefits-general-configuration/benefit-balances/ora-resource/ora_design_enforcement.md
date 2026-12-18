# Benefit Balances Design Enforcement

Name uniqueness is an advisory best practice for Create, or an edit that
explicitly changes BenefitBalanceName. Edit includes supported Update or
Correction renames; skip unchanged-name edits, End date, ZAP,
and Read/verify. A duplicate or unverified name does not block loading after
an explicit user decision and acceptance of the displayed warning. Schema,
validated user keys, prerequisite verification, and Core Data Loader
approval remain separate requirements.

Apply the optional-field overrides in ora_input_validation.md when evaluating current-schema requiredness. An omitted CurrencyName, BalanceUsageMeaning, NonMonetaryUnitsMeaning, or LegalEmployerName is not a missing prerequisite.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Restrict the request to the Benefit Balances task and benefitBalances HDL business object. |
| 2 | Live schema | Obtain the current Data Loader sample and validate its DAT structure before any artifact is approved. |
| 3 | Identity and prerequisites | Confirm the balance name and current-sample-required configuration facts. For Update, Correction, End date, and Delete (ZAP), require resolve_benefit_balance_identity to exactly match BenefitBalanceId when supplied, otherwise BenefitBalanceName, as of resolved EffectiveStartDate; retain current-schema key checks. |
| 3a | Reference values | Record each supplied lookup field's exact-match result; a 403 is unverified_forbidden, not an invalid value. |
| 4 | Date-effective operation | Derive effectiveOf independently for every included date-effective row from its exact operation and supplied or current-date-defaulted required input. |
| 4a | Name recommendation | Check input uniqueness and resolve_benefit_balance_name as of the resolved start date; present recommendations and record Apply, Keep as configured, or Skip. |
| 4b | Revalidate and acknowledge | Apply only exact displayed selected changes, revalidate changed values, refresh affected name evidence, and accept any unacknowledged final warning before loader preview. |
| 5 | Mutation gate | Require a reviewed immutable artifact and current Data Loader approval; treat Delete as destructive. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| DELETE_CHANGES is requested | Blocking | | Delete changes is unsupported | Reject before preflight; do not substitute ZAP | No |
| Every request | Blocking | | The request names another object or substitute route | Use benefitBalances through HDL only | Yes |
| Create or merge, Update, or Delete | Blocking | | The artifact has not passed current-schema core.data-loader validation | Generate a current sample and validate the immutable DAT | Yes |
| Create or merge, Update, or Delete | Blocking | | A required source identity or prerequisite is missing, ambiguous, or inconsistent with the sample | Correct authoritative source data; do not infer an identity or field value | Yes |
| Supplied BalanceUsageMeaning has zero or multiple distinct exact matches | Blocking | resolve_balance_usage | The supplied value is invalid or ambiguous | Correct the value or resolve its identity; preserve the original input until reviewed | Yes |
| Supplied NonMonetaryUnitsMeaning has zero or multiple distinct exact matches | Blocking | resolve_nonmonetary_units | The supplied value is invalid or ambiguous | Correct the value or resolve its identity; preserve the original input until reviewed | Yes |
| Supplied LegalEmployerName has zero or multiple distinct exact matches | Blocking | resolve_legal_employer | The supplied value is invalid or ambiguous | Correct the value or resolve its identity; preserve the original input until reviewed | Yes |
| Supplied CurrencyName has zero or multiple distinct exact matches | Blocking | resolve_currency | The supplied value is invalid or ambiguous | Correct the value or resolve its identity; preserve the original input until reviewed | Yes |
| Supplied BalanceUsageMeaning is unverified_forbidden | Load readiness blocker only; field validation continues | resolve_balance_usage | The value has not been authoritatively verified after a 403 | Resolve access or use another workflow-approved authoritative check before live load | Yes |
| Supplied NonMonetaryUnitsMeaning is unverified_forbidden | Load readiness blocker only; field validation continues | resolve_nonmonetary_units | The value has not been authoritatively verified after a 403 | Resolve access or use another workflow-approved authoritative check before live load | Yes |
| Supplied LegalEmployerName is unverified_forbidden | Load readiness blocker only; field validation continues | resolve_legal_employer | The value has not been authoritatively verified after a 403 | Resolve access or use another workflow-approved authoritative check before live load | Yes |
| Supplied CurrencyName is unverified_forbidden | Load readiness blocker only; field validation continues | resolve_currency | The value has not been authoritatively verified after a 403 | Resolve access or use another workflow-approved authoritative check before live load | Yes |
| Update, Correction (Correct), End date, or Delete (ZAP) | Blocking | resolve_benefit_balance_identity | Exact identity as of resolved start date is missing, mismatched, ambiguous, or unverified, or current schema action/key checks fail | Use a documented supported action or correct the source data | Yes |
| A date-effective benefitBalances section is included | Blocking | | effectiveOf is caller-authored, omitted, differs from the exact row-operation mapping, or contains a date component other than valid YYYY-MM-DD | Derive it from ora_defaulting_rules.md, format source dates as YYYY-MM-DD, and inspect the final immutable DAT; do not use inferred or sample values | Yes |
| A date-effective Create, Update, or Correction row exposes EffectiveEndDate | Blocking | | A Create row did not receive end of time, an omitted Update or Correction end date was not defaulted to 4712/12/31, a supplied Update or Correction value was overwritten, or the emitted date violates the section's DAT format | Apply ora_defaulting_rules.md: ignore supplied Create end dates, notify, and proceed without blocking on the supplied value; preserve valid supplied Update or Correction dates and inspect the final DAT | Yes |
| End date or ZAP | Blocking | | The 4712/12/31 EffectiveEndDate default was applied; or an End date operation lacks an explicit end date | Remove the inapplicable default and require the requested end date for End date | Yes |
| Any included section | Blocking | | Its effectiveOf availability is unconfirmed, or the DAT includes effectiveOf on a section that does not expose it | Confirm the current per-section contract and omit effectiveOf from unsupported sections before preflight | Yes |
| Delete | Blocking | | The target effect is not explicitly approved | Use the core.data-loader approval workflow for the exact delete artifact | Yes |
| Every request | Blocking | | FSM CSV export/import is proposed | Use the selected HDL route; CSV support is not catalog-supported | Yes |
| Create, or edit explicitly changes BenefitBalanceName | Advisory warning | resolve_benefit_balance_name | Only a missing decision or unacknowledged final warning pauses handoff; duplicate or unverified names within input or against the application as of the resolved start date are overridable | Suggest a unique name using user-supplied alternatives or an explicitly supplied naming convention; show exact proposed values and checks; never invent naming patterns or business values | Apply only the exact displayed selected proposal; Keep as configured and Skip retain submitted values |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_benefit_balance_identity | Update, Correction (Correct), End date, or Delete (ZAP) | One exact matching record as of resolved EffectiveStartDate; BenefitBalanceId only when supplied, otherwise BenefitBalanceName | ora_reference_lookups.md |
| resolve_benefit_balance_name | Create or explicit rename; candidate checks and refresh after Apply or stale evidence | Checked name, resolved start date, exact edit identity, selected environment, conflicts and completeness | ora_reference_lookups.md |
| resolve_balance_usage | BalanceUsageMeaning is supplied | Exact-match field status | ora_reference_lookups.md |
| resolve_nonmonetary_units | NonMonetaryUnitsMeaning is supplied | Exact-match field status | ora_reference_lookups.md |
| resolve_legal_employer | LegalEmployerName is supplied | Exact-match field status | ora_reference_lookups.md |
| resolve_currency | CurrencyName is supplied | Exact-match field status | ora_reference_lookups.md |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify Benefit Balances, the operation, affected row, and BenefitBalanceName using supplied or verified values. |
| Current state | Show the submitted name and, for edit, verified current and resulting names; identify conflicting submitted rows and application records with safe references. |
| Why the recommendation is shown | Explain the uniqueness best practice and show duplicate-name evidence; distinguish a confirmed conflict from an unavailable check. |
| Resolved context | Show the selected environment, exact edited-record context when applicable, resolved start date (EffectiveStartDate), input comparison result, application lookup status, completeness, and sanitized evidence reference. Do not invent names, IDs, naming patterns, or business values. |
| Exact recommended changes | Show each affected row's original and proposed BenefitBalanceName and its uniqueness evidence. Use only user-supplied alternatives or an explicitly supplied naming convention. If no supported value is available, ask for a candidate and check it before offering Apply; Keep as configured and Skip remain available. |
| No change has been made | State exactly: No change has been made. Show this before the initial decision; after Apply distinguish staged input changes from application changes, which still require loader approval. |
| Decision choices | Present Apply, Keep as configured, and Skip. Explain that Apply changes only the exact proposal shown and rechecks it; Keep as configured and Skip retain submitted values and allow acceptance of the displayed warning before loader preview. |

## Evaluation and Resume Rules

| Situation | What Happens |
|---|---|
| Input uniqueness | Compare resulting BenefitBalanceName values across all submitted rows, including unchanged rows that could conflict with an applicable create or rename. Report all conflicting row references. Do not trim, case-fold, rename, or otherwise rewrite submitted values silently. |
| Edit scope and identity | Compare an explicitly submitted name with the verified current name to establish a rename. Exclude only the exact edited application record from its own matches. Unresolved current-record evidence means unverified, never an assumed rename or a unique result. Validate the current record against the user key separately; exact identity evidence is required by the mandatory mutation identity resolver. |
| Supported proposal | Check a user-supported candidate against the submitted resulting names and application through resolve_benefit_balance_name before presenting it as unique. An unavailable check must be disclosed; never claim unverified uniqueness or offer an unspecified Apply. |
| Persisted decision | Record the displayed recommendation, exact proposed changes, original and resulting values, selected decision, rule, affected row, environment, resolved start date, sanitized evidence references, and explicit warning acknowledgement in the invoking project's decision/run record. Respect project data-redaction rules; never persist protected application payloads or secrets. |
| Apply | Stage only the exact displayed and selected BenefitBalanceName changes. Revalidate changed input shape, length, live-schema keys and artifact integrity; recheck input and application uniqueness as of the resolved start date. Do not change descriptions, employer values, other rows, or other fields. A new proposal requires a new decision; never auto-adjust again. |
| Keep as configured or Skip | Retain submitted values and record the choice. Allow explicit acceptance of the displayed warning before loader preview. A decision counts as acknowledgement only when the exact warning was displayed and acceptance was explicit. |
| Final review or resume | Refresh changed or stale evidence. Compare the final warning's rule, row, operation, resulting names across the input, exact edit identity, environment, resolved start date, conflicting record references, and lookup status/completeness with the acknowledged evidence. Reuse acknowledgement only when these match; do not prompt again for unchanged acknowledged evidence. Show a fresh warning and obtain explicit acknowledgement only for new or changed final evidence. |
| Still failing after Apply | Permit acceptance of the final duplicate or unverified warning without blocking the load for this best practice. If another Apply is requested, persist a new proposal and start a new validation pass before handoff. |
| Lookup unavailable | Record an explicit unverified warning with the safe failure class and next action, never a unique result. Permit a decision and acknowledgement for this best practice while retaining independent workflow, identity, supplied-reference, and loader gates. |
| Core Data Loader handoff | Finish recommendations, decisions, revalidation, and final warning acknowledgement before core.data-loader preview. Pass final values and safe decision/evidence references; regenerate and validate any changed immutable HDL artifact. These choices authorize no upload or initiation and never replace or duplicate Core Data Loader's separate approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_BAL.ENFORCE_DESIGN | decision | 30 | design_enforcement | compliant->BEN_BAL.LOOKUP_NAME;blocked->BEN_BAL.HANDLE_ISSUE | BEN_BAL.DERIVE_EFFECTIVE_OF | stop | Reject DELETE_CHANGES and enforce the four task-specific optional-field overrides, object scope, current schema, identities, and prerequisites; leave name uniqueness advisory and mutation approval to core.data-loader |
| BEN_BAL.REVIEW_NAME | decision | 32 | design_enforcement | clear->BEN_BAL.RECHECK_DECISION;apply->BEN_BAL.RECHECK_DECISION;keep->BEN_BAL.RECHECK_DECISION;skip->BEN_BAL.RECHECK_DECISION;pending->BEN_BAL.HANDLE_ISSUE | BEN_BAL.LOOKUP_NAME | stop | Evaluate input and application name uniqueness for Create or explicit rename as of the resolved start date; display the Recommendation Presentation Contract and record the exact proposal and decision; clear only when no recommendation applies or fails |
| BEN_BAL.FINAL_WARNINGS | decision | 35 | design_enforcement | clear->BEN_BAL.GATE_EXECUTION;acknowledged->BEN_BAL.GATE_EXECUTION;pending->BEN_BAL.HANDLE_ISSUE | BEN_BAL.REFRESH_NAME | stop | Evaluate final input and application uniqueness after revalidation; show only unacknowledged final evidence and accept explicit acknowledgement of remaining best-practice failures before loader preview; another Apply starts a new persisted validation pass |
