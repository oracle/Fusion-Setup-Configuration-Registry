# Credit case folder template reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_existing_template | Review of existing configuration | Full current task export and requested CfTemplateName | Match CfTemplateName exactly and require one current record. | Matched header and original description | Report no baseline row or ambiguous identity; a template cannot establish absence. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCFT.REFERENCE | decision | 30 | evaluate_result | resolved->ARCFT.DEFAULTS;unresolved->ARCFT.ERROR | ARCFT.DEPENDENCIES | stop | Apply the local baseline match within the confirmed scope |
