# Manage Capitalized Interest Rate Schedules input validation

## Field Validation

| Field | Input | Applies When | Validation |
| --- | --- | --- | --- |
| Schedule | Exact schedule name, explicit start date, optional end date and description | Create or update | Schedule names are required and at most 30 characters. Description is at most 250 characters. |
| Version | Exact version name, explicit start date, optional end date, hierarchy override and Hold from Build | Version create or update | Version names are required and at most 30 characters. Hold from Build accepts Yes or No. |
| Multiplier | Exact version, target organization, existing interest rate name and decimal multiplier | Multiplier create or change | Require one finite decimal of zero or greater per version, organization and rate. Reject duplicate submitted keys. |
| Date ranges | Schedule and version start/end dates in YYYY-MM-DD | Any date change | Start must be on or before end. Version start must be on or after schedule start and strictly later than the previous version start. |

Name the exact operation and target. Accept an explicit None hierarchy choice. Blank, omitted or null hierarchy input cannot stand for None. A None schedule uses the target-supported no-hierarchy version and All Organizations start value. Hold implicit clear, delete and rename requests. Collect independent malformed or missing fields together.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIRS.INPUT | decision | 1 | validate_input | valid->CIRS.DEPENDENCIES;invalid->CIRS.HOLD | none | stop | Every local proposal |
