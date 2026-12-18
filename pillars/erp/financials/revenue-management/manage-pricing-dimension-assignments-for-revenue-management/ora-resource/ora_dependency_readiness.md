# Pricing dimension assignments - Dependency readiness

## Dependency Rules

| Dependency | Required When | Readiness Check | If Missing |
| --- | --- | --- | --- |
| Header and children | Existing assignment | Match the requested parent and confirm ownership of each selected detail and translation | Hold the batch |
| Structure and source attribute | Mapping change | Resolve the structure, source document type and attribute in its object level | Request the missing business input |
| Target-release template | Candidate preparation | Verify exact ordered headers and same-task export on the target release | Hold candidate generation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PDA.READINESS | decision | 30 | resolve_dependency | ready->PDA.DESIGN;missing->RETURN_ISSUES | PDA.LOOKUP | stop | After applicable references have been evaluated |
