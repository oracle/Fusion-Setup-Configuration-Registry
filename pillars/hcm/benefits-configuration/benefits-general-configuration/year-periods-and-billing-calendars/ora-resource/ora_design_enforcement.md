# Benefit Year Periods Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Object boundary | Keep the source limited to the benefitYearPeriods business object |
| 2 | Metadata boundary | Use current Data Loader metadata for the HDL schema and supported operation |
| 2a | Period type meaning | Record an exact-match result for each supplied PeriodTypeMeaning; a 403 is unverified_forbidden, not an invalid meaning |
| 3 | Date recommendations | For Create or an edit explicitly changing StartDate or EndDate, compare resulting pairs within user input and in the application, then present both applicable best practices and record decisions |
| 4 | Revalidation and final warnings | Stage exact selected Apply values, revalidate, refresh pair evidence, and accept only unacknowledged final warnings before loader preview |
| 5 | Import route | Hand off to core.data-loader for final artifact validation, preview, separate approval, upload, and initiation |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocker | | The source names another object or a substitute object | Use benefitYearPeriods only | Yes |
| Every import request | Blocker | | The source attributes, keys, dates, hierarchy, or operation have not been validated by current Data Loader metadata | Correct the source from the metadata validation result; do not guess the HDL contract | Yes |
| Every import request that supplies period type | Blocker | | `PeriodType` contains a display label, inferred code, or value not confirmed by the target lookup | Use the current `PeriodTypeMeaning` user-key alternative or a current-metadata-confirmed foreign-key value | Yes |
| A supplied PeriodTypeMeaning has zero or multiple distinct exact matches | Blocker | resolve_period_type | The supplied meaning is invalid or ambiguous | Correct the meaning or resolve the exact target value; do not select a candidate | Yes |
| A supplied PeriodTypeMeaning is unverified_forbidden | Load readiness blocker only; field validation continues | resolve_period_type | The meaning remains unverified after a 403 | Resolve access or use another workflow-approved authoritative check before live load | Yes |
| Every request | Blocker | | CSV, direct REST, browser entry, or another non-Data-Loader route is proposed for the HDL import | Use core.data-loader as the sole import route | Yes |
| Update or delete | Blocker | | Current-record user-key validation under ora_input_validation.md is missing, mismatched, ambiguous, or unverified, or the intended effect is not established | Correct the source and obtain approval for the exact operation | Yes |
| Create, or edit explicitly changes StartDate or EndDate | Advisory warning | resolve_year_period_pair | Only a pending decision or unacknowledged final warning pauses handoff; duplicate StartDate and EndDate combinations do not block load after explicit decision and warning acceptance | Suggest a unique combination using only user-supplied alternatives or confirmed business context; compare within user input and the application without partitioning by PeriodType | Apply only exact displayed selected values and recheck them; Keep as configured and Skip retain submitted values |
| Create, or edit explicitly changes StartDate or EndDate | Advisory warning | | Only a pending decision or unacknowledged final warning pauses handoff; StartDate greater than or equal to EndDate does not block load after explicit decision and warning acceptance | Suggest valid dates with StartDate strictly before EndDate using only user-supplied alternatives or confirmed business context | Apply only exact displayed selected values and recheck them; Keep as configured and Skip retain submitted values |

## Design Lookup Requirements

| Resolver | Required For | Lookup Rule |
|---|---|---|
| resolve_period_type | Supplied PeriodTypeMeaning | Use resolve_period_type in ora_reference_lookups.md; preserve the existing mandatory meaning verification gate |
| resolve_year_period_pair | Applicable date-pair uniqueness recommendation | Use the same-named resolver in ora_reference_lookups.md before review and refresh changed or stale final evidence after Apply |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify each affected benefitYearPeriods input row, operation, target environment, and original validated user key when applicable |
| Current state | Show submitted StartDate and EndDate and the resulting pair, distinguishing an omitted edit field from a supplied value; show input duplicates and application matches with completeness status |
| Why the recommendation is shown | Explain separately whether the pair is duplicated within input or the application, date ordering fails including equal dates, or advisory evidence is unverified; do not describe an unchecked pair as unique |
| Resolved context | Show the authoritative source of unchanged edit dates and current-record user-key validation, comparison scope across PeriodType values, lookup result and completeness, and any unresolved context |
| Exact recommended changes | Show original and exact proposed StartDate and EndDate per row and their uniqueness and ordering checks. Do not invent naming patterns or business values, move another row, or assume a year boundary or period duration. If no supported dates exist, ask for alternatives and check them before executable Apply; Keep as configured and Skip remain available |
| No change has been made | State No change has been made when presenting the recommendation. Apply stages only selected displayed values in a revised local artifact; Fusion changes require the separate loader preview and approval |
| Decision choices | Present Apply, Keep as configured, and Skip for each recommendation. Apply changes only the exact proposed values shown and selected, then rechecks them. Keep as configured and Skip retain submitted values and allow explicit acceptance of the displayed warning before loader preview |

## Decision and Resume Behavior

| Situation | Required Behavior |
|---|---|
| Applicability | Run both practices on Create or an edit explicitly changing StartDate or EndDate, even if the supplied date equals the current date. Skip Delete, read, and edits changing neither date. For partial edits use workflow-approved current-record evidence for the unchanged date; never guess a missing counterpart |
| Input comparison | Compare exact resulting StartDate and EndDate pairs across all submitted create/edit rows, including unchanged edit rows with known resulting dates. Exclude only the same logical edited record, never a different row just because it has the same PeriodType or dates. Unknown counterpart or unverified user key means unverified, not unique |
| Before a decision | Persist the displayed recommendation, exact proposal, supporting evidence, selected per-rule/per-row decision, and warning acknowledgement in the routed project's task record. A pending decision pauses handoff |
| Apply | Stage only exact displayed selected date values; preserve other attributes and original validated user key. Revalidate calendar format, metadata, keys, source integrity, strict ordering, and all input pairs; refresh application evidence for changed pairs. Do not silently apply a second correction or treat a best-practice failure as a mandatory validation failure |
| Keep as configured or Skip | Retain submitted values and record the decision. Permit explicit acceptance of the displayed warning before loader preview. A decision counts as acknowledgement only if that exact warning was displayed and acceptance was explicit |
| Final evidence and resume | Compare each final warning's rule, row, operation, environment, original validated user key, resulting dates, input comparison scope and conflicts, application matches, and lookup completeness with its acknowledged evidence. Refresh stale lookup evidence. Reuse matching acknowledgement and show a fresh warning only if its final evidence has not already been acknowledged |
| Still failing after Apply | Offer Keep as configured or Skip with explicit acceptance of any unacknowledged final warning. Another Apply starts a new persisted validation pass with a new displayed proposal; no loader handoff until final review completes |
| Loader handoff | An acknowledged duplicate pair, invalid ordering, or unverified advisory check does not block load. Mandatory schema, user-key validation, workflow and access gates remain independent. Bind final validation and preview to the resulting artifact; no recommendation decision authorizes upload or initiation or replaces Core Data Loader approval. Report actual loader/Fusion rejection without promising server acceptance |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_YR.ENFORCE_DESIGN | decision | 30 | design_enforcement | compliant->BEN_YR.LOOKUP_DATE_PAIR;blocked->BEN_YR.HANDLE_ISSUE | BEN_YR.LOOKUP_PERIOD_TYPE | stop | Enforce mandatory object, metadata, period-type, and HDL Data Loader route boundaries; date best practices are advisory |
| BEN_YR.REVIEW_PRACTICES | decision | 34 | design_enforcement | clear->BEN_YR.RECHECK_DECISION;apply->BEN_YR.RECHECK_DECISION;keep->BEN_YR.RECHECK_DECISION;skip->BEN_YR.RECHECK_DECISION;pending->BEN_YR.HANDLE_ISSUE | BEN_YR.LOOKUP_DATE_PAIR | stop | Evaluate both applicable date practices; display Recommendation Presentation Contract and record exact proposals and per-row decisions; clear only if inapplicable or no recommendation fails |
| BEN_YR.FINAL_WARNINGS | decision | 39 | design_enforcement | clear->BEN_YR.GATE_EXECUTION;acknowledged->BEN_YR.GATE_EXECUTION;pending->BEN_YR.HANDLE_ISSUE | BEN_YR.REFRESH_DATE_PAIR | stop | Evaluate final ordering, all input pairs and refreshed application evidence; require acceptance only of warnings whose final evidence is not already acknowledged before loader preview; another Apply starts a new persisted pass |
