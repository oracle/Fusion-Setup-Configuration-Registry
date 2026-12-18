# Tolerance Rule Input Validation

<!-- fscr-create-fields: CE_RECONCILIATION_TOLERANCE::ActiveFlag, CE_RECONCILIATION_TOLERANCE::AmountAbove, CE_RECONCILIATION_TOLERANCE::AmountBelow, CE_RECONCILIATION_TOLERANCE::AmountEnabledFlag, CE_RECONCILIATION_TOLERANCE::DateEnabledFlag, CE_RECONCILIATION_TOLERANCE::DaysAfter, CE_RECONCILIATION_TOLERANCE::DaysBefore, CE_RECONCILIATION_TOLERANCE::Description, CE_RECONCILIATION_TOLERANCE::PercentAbove, CE_RECONCILIATION_TOLERANCE::PercentBelow, CE_RECONCILIATION_TOLERANCE::PercentEnabledFlag, CE_RECONCILIATION_TOLERANCE::ToleranceRuleName -->
<!-- fscr-update-fields: CE_RECONCILIATION_TOLERANCE::ActiveFlag, CE_RECONCILIATION_TOLERANCE::AmountAbove, CE_RECONCILIATION_TOLERANCE::AmountBelow, CE_RECONCILIATION_TOLERANCE::AmountEnabledFlag, CE_RECONCILIATION_TOLERANCE::DateEnabledFlag, CE_RECONCILIATION_TOLERANCE::DaysAfter, CE_RECONCILIATION_TOLERANCE::DaysBefore, CE_RECONCILIATION_TOLERANCE::Description, CE_RECONCILIATION_TOLERANCE::PercentAbove, CE_RECONCILIATION_TOLERANCE::PercentBelow, CE_RECONCILIATION_TOLERANCE::PercentEnabledFlag -->

<!-- fscr-supported-operations: create, update -->

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Exact target | ToleranceRuleName | Ask for the exact rule name; create no candidate | Use one exact name; no implicit rename | Create and update | |
| Operation | create or update | Ask which operation | Do not infer deletion, end-date or a different task | Every row | |
| Complete numeric intent | Both sides for each enabled tolerance dimension | Ask for omitted side; zero is a business answer, never an inferred default | Clarify or invoke the separately governed application-validation decision for one-sided input | An enabled dimension has an omitted side | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| ToleranceRuleName | Required exact string; maximum 100 characters; reject rename through changed identity | Every row | |
| Description | Optional string; maximum 360 characters; do not truncate | Supplied | |
| ActiveFlag, AmountEnabledFlag, PercentEnabledFlag, DateEnabledFlag | Accept fixed Y or N codes from the reviewed UI bindings | Supplied | |
| AmountAbove, AmountBelow, DaysAfter, DaysBefore | Require integer scalar values; reject booleans, decimal fractions and nonfinite values | Supplied | |
| PercentAbove, PercentBelow | Require finite decimal values; no source-backed 100-percent cap is imposed | Supplied | |
| CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin | Service-owned exported history; reject business overrides | Every operation | |
| Package shape | Exact task metadata, member inventory, ordered 17-column header and full row width, including trailing blanks | Every package | |
| Bulk and mixed input | Validate every row atomically; reject conflicting operations for one exact identity and any invalid row before build | Multiple rows | |

Input contract sources: SRC-FSM-PACKAGE, SRC-CE-SERVICE-VO, SRC-CE-EO, SRC-CE-UI-FLAG-BINDINGS. Entity field scope is CE_RECONCILIATION_TOLERANCE. Numeric business relationships belong exclusively to ora_design_enforcement.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CETOL.INPUT | decision | 10 | validate_input | valid->CETOL.IDENTITY;blocked->RETURN_ISSUES | none | stop | Exact task create or update design is supplied |
