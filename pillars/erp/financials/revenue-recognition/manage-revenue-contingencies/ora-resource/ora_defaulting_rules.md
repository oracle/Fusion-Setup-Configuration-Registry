# Revenue contingency defaulting rules

## Preservation

Preserve unrequested existing values. Clarify ambiguous omissions and clears before creating a package.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCONT.DEFAULTS | step | 40 | apply_default | reviewed->ARCONT.DESIGN | ARCONT.REFERENCE | stop | Disclose any default in the proposed design |
