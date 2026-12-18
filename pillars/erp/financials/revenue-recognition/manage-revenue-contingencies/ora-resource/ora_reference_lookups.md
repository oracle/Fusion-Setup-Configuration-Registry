# Revenue contingency reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_contingency_definition | Review of existing configuration | Fresh current task export and complete requested identity | Match exact SetCode and ContingencyName on the same row. Request target-qualified set and removal-event evidence for a new reference. | Matched business identity and current values | Report no baseline row or ambiguous identity; a template cannot establish absence. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCONT.REFERENCE | decision | 30 | evaluate_result | resolved->ARCONT.DEFAULTS;unresolved->ARCONT.ERROR | ARCONT.DEPENDENCIES | stop | Apply the local baseline match within the confirmed scope |
