# Credit scoring model reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_existing_model | Review of existing configuration | Full current task export and requested Name | Match Name exactly and require one current record. | Matched header and original description | Report no baseline row or ambiguous identity; a template cannot establish absence. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCSM.REFERENCE | decision | 30 | evaluate_result | resolved->ARCSM.DEFAULTS;unresolved->ARCSM.ERROR | ARCSM.DEPENDENCIES | stop | Apply the local baseline match within the confirmed scope |
