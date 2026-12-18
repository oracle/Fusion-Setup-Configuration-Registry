# Statement cycle input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Cycle identity | Cycle name and intended operation | Missing | Collect the exact name and distinguish a new calendar from an existing one | Each design | |
| Calendar | Interval and proposed statement dates per business unit, including exceptions | Missing | Collect the horizon, units and actual dates to review | New calendar or calendar change | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Customer-defined name | Require a nonblank name up to 15 characters. Reject the ORA_ prefix case-insensitively for new customer-defined names | New cycle | |
| Description | Allow up to 50 characters, including spaces | Description supplied | |
| Date | Require an unambiguous valid calendar date. Reject contradictory skip choices for the same cycle, unit and date | Any proposed date | |
| History | Keep the observed date printed separate from the requested skip choice | Schedule review | |

The reviewed StatementCycleEO.xml lines 237–349 specify the name, reserved
prefix, description precision and non-null interval. Dates and business units
are reviewed at the nested date level.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| STCY.CHECK_INPUT | decision | 10 | validate_input | valid->STCY.CHECK_DEPENDENCIES;invalid->STCY.HANDLE_ERROR | none | stop | Review the proposed cycle and each scheduled date |
