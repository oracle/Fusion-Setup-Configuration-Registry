# Item Groups Dependency readiness

## Dependency Rules

| Dependency | Required When | Readiness Check | If Missing |
| --- | --- | --- | --- |
| Parent item group | Updating a group or assigning a member | Match exactly one parent by Name in the scoped current export | Clarify the target or stop |
| Inventory reference | Adding or changing a membership | Require release-appropriate resolution of both organization and item | Block this membership operation |
| Translation and flexfield configuration | Changing a translation or descriptive flexfield | Require applicable language or segment configuration and proven write semantics | Preserve existing values and block the requested edit |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IG.READINESS | decision | 30 | resolve_dependency | ready->IG.DESIGN;missing->RETURN_ISSUES | IG.LOOKUP | stop | After applicable references have been evaluated |
