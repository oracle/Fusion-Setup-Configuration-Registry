# Manage Capitalized Interest Rates input validation

## Field Validation

| Field | Input | Applies When | Validation |
| --- | --- | --- | --- |
| Rate identity | Exact rate name, explicit start date, optional end date, description and posting expenditure type | Create or update | Name is required and at most 30 characters. Description is at most 250 characters. Use YYYY-MM-DD and check date order. |
| Business unit rule | Business unit, organization source, threshold basis, current period convention, calculation method and spread | Each rule detail | Require exact business unit identity. Accept only verified values for the target. |
| Thresholds | Project and task cost thresholds and project and task duration thresholds | When supplied | Require finite nonnegative numbers. Use the business unit ledger currency for costs and days for duration. |
| Exclusions and budget | Existing expenditure type names and, for Budget, the financial plan type | When supplied | Resolve exclusions within their exact business unit detail. Hold Budget unless the target plan type and basis transition are verified. |

Name the exact operation and target. Hold implicit clear, delete and rename requests. Collect independent malformed or missing fields together.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.INPUT | decision | 1 | validate_input | valid->CIR.DEPENDENCIES;invalid->CIR.HOLD | none | stop | Every local proposal |
