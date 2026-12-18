# Standalone sales pool exclusion rules — defaulting rules

## Rules

| Field or Group | Create | Update | Evidence Boundary |
| --- | --- | --- | --- |
| Context and query flags | Require evidence of each accepted value and its default owner. | Preserve the exported value outside the requested change. | Flag spelling and sample values alone do not establish a default. |
| Query SelectStatement and QueryGroupingLabel | Leave construction to the proven application mechanism. | Preserve the original expression while write semantics are unresolved. | No editable predicate syntax is qualified. |
| Setid, audit fields and identifiers | Require an explicit field-level import contract. | Preserve baseline identity, audit fields and parent references. | An exported column alone does not establish writability. |

## Task Nodes

Defaulting and preservation guidance is applied by the design gate.

## Workbook guidance

For **editor create** use Query Builder Behavior row 7. A new query starts enabled (`Y`) with `select * from dual`. It initializes assignments from group results. A criterion item starts with ATTRIBUTE on the left, LITERAL on the right, EQUALS, and the source value-set flag N. Apply the AND conjunction only under the documented insertion guard. Preserve existing state on unrelated updates.

For effective reads, the exact case-sensitive `UseContextMetadata=Y` selects three parent flags. Consult **QB Getter Rules v55** for missing parents, result type transformation and value-set fallback. Slot setters alone do not determine refreshed output. The workbook gives application defaults; separately establish any omission or explicit disabled-value behavior in an FSM import.
