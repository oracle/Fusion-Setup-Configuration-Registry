# Contingency assignment rule reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_assignment_query | Review of existing configuration | Fresh current task export and complete requested identity | Match exact ApplicationId, ContextName, QueryGroupName and QueryName through their registered parent keys. Validate result linkage to the matching context result. | Matched business identity and current values | Report no baseline row or ambiguous identity; a template cannot establish absence. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARASSIGN.REFERENCE | decision | 30 | evaluate_result | resolved->ARASSIGN.DEFAULTS;unresolved->ARASSIGN.ERROR | ARASSIGN.DEPENDENCIES | stop | Apply the local baseline match within the confirmed scope |
