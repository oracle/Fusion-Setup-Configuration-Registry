# Revenue policy reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_policy_business_unit | Review of existing configuration | Same-task target data export and requested BUName | Match the complete BUName exactly within the target environment. Confirm the export scope includes the requested BU. | The matched business unit and its existing policy settings | Report no baseline row or ambiguous identity; a template cannot establish absence. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPOL.REFERENCE | decision | 30 | evaluate_result | resolved->ARPOL.DEFAULTS;unresolved->ARPOL.ERROR | ARPOL.DEPENDENCIES | stop | Apply the local baseline match within the confirmed scope |
