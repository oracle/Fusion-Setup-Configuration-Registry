# Input and target validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Header identity | BuName and DistributionSetName | Clarify the intended set | Request business unit and exact set name | Every design |  |
| Requested change | One or more explicit descriptions or allocation values | Clarify requested action and value | Preserve unspecified existing settings | Every update |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARDS.INPUT | decision | 10 | validate_input | valid->ARDS.DEPENDENCIES;invalid->ARDS.ERROR | none | stop | Validate identity and explicit operation |
<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_DISTRIBUTION_SET::Description -->
