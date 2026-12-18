# Revenue scheduling rule reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_scheduling_rule_by_set | Review of existing configuration | Same-task target data export with header and schedule rows, rule name and set code | Match header Name and SetCode. Join children by the same name and set, distinguishing children by PeriodNumber. | Matched header, set and sorted period rows | For an update, request a scoped baseline on zero matches. Duplicate header or period identity blocks the design. For a new rule, verify absence against a complete fresh baseline. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARSCH.REFERENCE | decision | 30 | evaluate_result | resolved->ARSCH.DEFAULTS;unresolved->ARSCH.ERROR | ARSCH.DEPENDENCIES | stop | Apply the local baseline match within the confirmed scope |
