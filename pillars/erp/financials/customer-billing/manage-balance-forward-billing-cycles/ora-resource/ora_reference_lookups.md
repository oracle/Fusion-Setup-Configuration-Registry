# Balance forward billing cycle reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| inspect_cycle | Inspecting current configuration | Fresh exact-task export | Match CycleName exactly, then group dates and translations by parent name. | Schedule, billable date count and available languages | Reject missing, duplicate, or orphan keys. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARBFB.REF | decision | 30 | evaluate_result | resolved->ARBFB.DEFAULT;unresolved->ARBFB.ERROR | ARBFB.DEP | stop | Inspect parent and children |
