# Corporate Card Usage Policy Input Validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_SUBMISSION_LIMIT::BuName, EXM_SUBMISSION_LIMIT::ExpenseTypeCategoryCode, EXM_SUBMISSION_LIMIT::LimitAmount, EXM_SUBMISSION_LIMIT::WarningTolerancePerc, EXM_SUBMISSION_LIMIT::ErrorTolerancePerc, EXM_SUBMISSION_LIMIT::DisplayToUserFlag -->
<!-- fscr-update-fields: EXM_SUBMISSION_LIMIT::LimitAmount, EXM_SUBMISSION_LIMIT::WarningTolerancePerc, EXM_SUBMISSION_LIMIT::ErrorTolerancePerc, EXM_SUBMISSION_LIMIT::DisplayToUserFlag -->

Use exact package fields. A request identifies an operation and one or more business-unit/category pairs. Do not infer a category code from its display label. Validate the final merged row on updates, including preserved values, and every row of developer-supplied packages.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Business identity | BuName, ExpenseTypeCategoryCode | Stop and ask for both business keys | Use exact business unit name and enabled category code | Create and update |  |
| Requested policy change | LimitAmount, WarningTolerancePerc, ErrorTolerancePerc, DisplayToUserFlag | Ask what should change | Capture only explicitly requested changes; preserve omitted update fields | Update |  |


## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Identity | Require nonblank scalar BuName and ExpenseTypeCategoryCode; category maximum 30 characters. Reject duplicate business keys. | All rows |  |
| Numeric fields | Require finite decimals greater than or equal to zero for LimitAmount, WarningTolerancePerc, ErrorTolerancePerc when supplied. Zero is valid. Do not invent a maximum percentage. | Nonblank numeric value |  |
| Limit dependency | Reject a nonblank warning or error tolerance without a nonblank LimitAmount. | Either tolerance supplied or preserved |  |
| Tolerance ordering | Require WarningTolerancePerc strictly less than ErrorTolerancePerc when both are nonblank. SRC-EO field validators are stricter than its entity-level comparison. | Both tolerances nonblank |  |
| Display flag | Accept exactly Y or N, or blank. UI Boolean and Yes/No labels must map explicitly to Y/N. | DisplayToUserFlag supplied | resolve_display_flag |
| Read-only fields | Reject business input for CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin. Preserve archive columns; leave audit cells blank in import candidates. Retain baseline audits as evidence; Fusion owns audit updates. | Create and update |  |
| Operation boundaries | Create accepts six non-audit fields. Update accepts only four policy fields; business keys target the row and cannot be renamed. Delete, end-date and retirement are unsupported. | All requests |  |
| Package shape | Require the exact task metadata, EXM_SUBMISSION_LIMIT.csv, exact ordered headers, exact field count including trailing blanks, and safe archive paths. | Package validation |  |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_VALIDATE | step | 10 | validate_input | pass->CC_USAGE_DEPENDENCIES;fail->CC_USAGE_ERROR | none | stop | All requests |


## Sources

See [source evidence](../references/source-evidence.md) for the exact implementation and package contracts.
