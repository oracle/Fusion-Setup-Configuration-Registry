# Configure Default Benefits Relationships Best Practices

Source: user-provided best practices and the enclosing skill's existing FSM
CSV workflow. These rules are advisory. Neither failure blocks loading after
an explicit decision and acceptance of the displayed final warning. Independent
input, identity, reference, access, artifact, and loader approval gates remain.
Edit means update; evaluate resulting values against the exact current row.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Evidence | Use validated submitted rows, resolved country and usage, and exact edit identity where needed. Uniqueness evidence consists only of the current user-input rows; application configuration and exported setup-data rows are outside this check. |
| 2 | Recommendation | Evaluate applicable rules and display each failure through the Recommendation Presentation Contract before asking for a decision. |
| 3 | Decision | Record Apply, Keep as configured, or Skip for each displayed recommendation; a missing decision remains pending. |
| 4 | Revalidation | Apply only exact selected proposal values, then revalidate changed inputs and recheck affected rules and evidence. |
| 5 | Final warnings | Compare final evidence with prior acknowledgements; display and obtain acceptance only for unacknowledged final warnings. |
| 6 | Handoff | Pass final values, decisions, and warning evidence to core.data-loader before its preview and separate approval. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create, or edit explicitly changes country or usage | Advisory warning | | Only a pending decision or unacknowledged final warning pauses handoff; duplicate country and usage within the current user input is overridable | Combination of country and usage must be unique among submitted rows only. Do not provide suggestions or replacement business values | No suggested changes; Apply records an explicit no-change proposal and rechecks the same submitted pairs |
| Create, or edit explicitly changes from_date or to_date | Advisory warning | | Only a pending decision or unacknowledged final warning pauses handoff; from_date greater than or equal to to_date is overridable | from_date must be strictly before to_date. Suggest exact valid dates supported by supplied dates and verified context | Apply only the exact displayed date values selected by the user |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify Configure Default Benefits Relationships, operation, affected row, and relevant fields using supplied or verified values. |
| Current state | Show submitted values and, for edit, current and resulting values. For uniqueness, identify only conflicting rows in the current user input; never include application or exported setup-data records. |
| Why the recommendation is shown | Name the failed best practice and display the duplicate country/usage pairs within the submitted rows or the strict date-order comparison. Missing application data is not a warning condition. |
| Resolved context | Show selected environment, resolved TerritoryCode and LookupCode for submitted rows, exact edit-row context, current input scope, and sanitized evidence references. State that uniqueness is checked only within the user input. Do not invent naming patterns or business values. |
| Exact recommended changes | For uniqueness state No changes proposed and show the unchanged country and usage; provide no suggestions. For dates show original and exact proposed from_date and to_date with the reason the proposal is valid. If context cannot support dates, request the intended dates or allow Keep as configured or Skip; never offer an unspecified Apply. |
| No change has been made | State exactly: No change has been made. Display before the initial decision. After Apply, distinguish staged input changes from application changes, which still require Core Data Loader approval. |
| Decision choices | Present Apply, Keep as configured, and Skip. Apply stages only the exact proposal displayed and rechecks it. For uniqueness it changes nothing. Keep as configured and Skip retain submitted values and allow explicit acceptance of the displayed warning before loader preview. |

## Evaluation and Resume Rules

| Situation | What Happens |
|---|---|
| Applicability | On create check both rules. On edit check uniqueness only when country or usage is explicitly changed, and ordering only when from_date or to_date is explicitly changed. Use current values for the unchanged half of each comparison. Delete and read-only requests have no applicable recommendations. |
| Uniqueness evidence | Compare each applicable submitted row's resolved LegislationCode and ProductCd only with the other rows in the current user input. Exclude the same input row from its own comparison, but include separately submitted duplicate rows even if they refer to the same edit target. For edit, use the resulting pair, including an unchanged field from the exact current row when necessary; never add other application rows to the comparison set. A single row passes. Date ranges do not make duplicate pairs unique. Do not query or compare application configuration or exported setup-data rows for this check, and do not claim application-wide uniqueness. |
| Date proposal | Parse valid YYYY-MM-DD calendar dates and require from_date < to_date; equality fails. When dates are reversed, propose swapping the two submitted dates if verified context supports that interval. For equality, propose to_date one calendar day after the submitted from_date only when representable and consistent with verified context. Show both exact values and explain the proposal before Apply. If context does not support the proposal, obtain intended dates; never silently infer a business-effective date. |
| Persisted decision | Record displayed recommendation and warning text, rule, operation, row, original and resulting values, exact proposal (including no-change), selected decision, environment, resolved context, evidence completeness, sanitized evidence references, and explicit acknowledgement in the invoking project's decision/run record. |
| Apply | Stage only the selected exact proposal; never adjust another row or field. Revalidate every changed value through ora_input_validation.md and the enclosing reference/default contract. Recheck all affected best practices against final values; recompute duplicate pairs only within the current user input. Uniqueness Apply changes no values and leaves any submitted-row conflict requiring warning acceptance. A different proposal always requires a new decision. |
| Keep as configured or Skip | Preserve submitted values. Record the choice and allow explicit acceptance of the displayed warning before loader preview. A choice alone counts as acknowledgement only when the exact warning was displayed and acceptance was explicit. |
| Final review or resume | Match acknowledgements by rule, operation, row, resulting relevant values, resolved context, environment, current input scope, and conflicting submitted-row evidence. Reuse matching acknowledgements without another prompt. Recompute duplicates if input rows or pairs change. Show a fresh warning only if final evidence has not already been acknowledged. Historical application-data uniqueness warnings are outside this rule's scope: retain their audit history, but do not carry them forward as warnings, blockers, or acceptance requests. |
| Still failing after Apply | Allow acceptance of the remaining displayed warning and proceed. If the user requests a different Apply, persist a new proposal and begin a new validation pass; no loader handoff until revalidation and final warning review complete. |
| Application data and matching | The enclosing skill requires data export for create/update matching and exact edit context. Export or identity failures are independent blockers, not advisory uniqueness warnings. Evaluate uniqueness only among submitted rows; do not treat an existing matched application row as a duplicate-input warning. |
| Loader boundary | Recommendation decisions and warnings finish before core.data-loader preview. Pass final values and decision/evidence references and rebuild changed artifacts. Best-practice acceptance grants no upload or initiation authority and never replaces Core Data Loader's separate approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEFAULT_REL.REVIEW_PRACTICES | decision | 20 | design_enforcement | clear->DEFAULT_REL.REVALIDATE;apply->DEFAULT_REL.REVALIDATE;keep->DEFAULT_REL.REVALIDATE;skip->DEFAULT_REL.REVALIDATE;pending->DEFAULT_REL.HANDLE_ISSUE | DEFAULT_REL.CHECK_INPUT | stop | Evaluate applicable Design Rules with uniqueness scoped only to current user-input rows; display the presentation contract for failures and persist exact proposals and decisions; clear when no applicable warning fails, without an application-data uniqueness check or missing-application-data warning |
| DEFAULT_REL.FINAL_WARNINGS | decision | 40 | design_enforcement | clear->DEFAULT_REL.HANDOFF;acknowledged->DEFAULT_REL.HANDOFF;pending->DEFAULT_REL.HANDLE_ISSUE | DEFAULT_REL.REVALIDATE | stop | Recheck final values and input-only duplicate evidence; reuse matching acknowledgements, exclude historical application-data uniqueness warnings, and display only unacknowledged applicable final warnings; another Apply begins a new persisted validation pass |
