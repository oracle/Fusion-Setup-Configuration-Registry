# Check assignment readiness

Require a current baseline for the same task, environment and scope. Associate proposed assignment and price rows with their parent. Compare their periods with existing assignments for overlaps and evaluate the service end-date restrictions. If the applicable boundary or parent identity cannot be established, record the unresolved period or reference and hold the change.

### Workbook behavior and evidence boundaries

Traced Profile Rules, rows 2–6, describes FromPeriodId as insert-only at the assignment entity and requires FromPeriod.StartDate to precede ToPeriod.EndDate when a To period is present. SSP Import Rules v39, rows 8–12, resolves a period using its start and end dates. The import overlap predicate uses strict comparisons, so touching endpoints pass that particular check. The historical end-date check compares against the latest pricing document date for the item and profile. Record the existing and proposed dates and evaluate these checks separately. Select the predicate for the operation being reviewed.

Use the [assignment and UI action rules](../references/product-rules.json) to select the applicable overlap check. The ordinary and bundle entity checks, cross-profile UI save and FSM preprocessing use different target sets and exclusions. FSM overlap binds item ID, excludes matching period/template text and uses strict date comparisons; an empty end uses 9999-12-31. Its historical-end check compares against the maximum pricing document date for item and template. Use the workbook's precise entity-state and cursor qualifications for other modes.

No selected ESS consumer or field-to-consumer path is qualified for SSP. The task is registered as a UI flow. Unknown ESS relationships remain open. Planning or reading a profile must not submit, retry or reset a process.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSP.READY | decision | 30 | resolve_dependency | ready->SSP.DESIGN;missing->RETURN_ISSUES | SSP.LOOKUP | stop | After reference resolution |
