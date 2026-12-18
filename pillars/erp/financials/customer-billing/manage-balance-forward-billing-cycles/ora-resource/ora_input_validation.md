# Balance forward billing cycle input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Schedule identity | Cycle name | Return missing identity | Ask for the exact cycle name | Inspecting one existing cycle |  |
| Recurring schedule | First billing date, frequency, repeat interval and frequency-dependent day choice | Ask which setting is intended | Collect explicit business inputs | Planning a recurring schedule |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARBFB.INPUT | decision | 10 | validate_input | valid->ARBFB.DEP;invalid->ARBFB.ERROR | none | stop | Review the task and requested operation |
