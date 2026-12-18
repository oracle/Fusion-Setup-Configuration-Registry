# Reference resolution

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| resolve_distribution_set | Existing header change | Exact-task current export, BuName, DistributionSetName | Exact pair on a single row | Header identity and existing business fields | Ask for an unfiltered current export and exact key. |
| resolve_distribution_account | Planning an allocation change | Ledger name, ledger chart, original ordered segment payload | Existing enabled GL combination and matching parent are required | Verified ledger, BU and existing account segments | Stop until an exact authorized existing combination is established. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARDS.REFERENCE | decision | 30 | evaluate_result | resolved->ARDS.DEFAULTS;unresolved->ARDS.ERROR | ARDS.DEPENDENCIES | stop | Resolve exact baseline identity |
