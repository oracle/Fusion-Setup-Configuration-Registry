# Validate the profile request

Match exactly one header by Name for an existing profile. Ask for the exact name on zero or multiple matches. Keep the original name as identity. For a new profile, capture the proposed name and check for conflicts before design review.

Check ASM_SETUP_CSV_METADATA.xml and the header, assignment, price-assignment and translation CSVs against the exact-task template for the target release. Check member names, column order and every row width, including trailing empty fields. Report the member and row on mismatch.

### Header fields

The header entity declares DataSelectionTimeSpan as a required positive whole number (precision 18, scale 0). MinimumLineCount maps through the import view to MINIMUM_LINE_COUNT with the same numeric shape. The MinimumLineCount adapter accepts a positive whole number with at most 18 digits and requires a unique existing Name. Report an invalid value without rounding or truncating it.

### Workbook behavior and evidence boundaries

SSP Constraint Rules v37, rows 2–5, describes positive spans and counts on assignments, inclusive 0–100 bounds for TolerancePctRangeHigh, TolerancePctRangeLow, ToleranceRangeCoverage and SspRangeTolerancePercent, and mandatory header Name and the first three tolerance fields. Check requiredness separately on the child entity. The workbook gives Attribute1 through Attribute20 a declared length of 150 and calls for deployed flexfield context checks. Apply each declaration in its documented layer and mode.

Use the BO-specific [field contracts](../references/field-contracts.json) and [validation design](../references/validation-design.json) to identify direct, trigger-group and row validators. Null handling, mandatory checks, integer conversion and final commit are separate stages. Do not apply a write constraint as a read-literal restriction. Record unresolved DFF segment deployment and runtime activation explicitly.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSP.INPUT | decision | 10 | validate_input | valid->SSP.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every profile request |
