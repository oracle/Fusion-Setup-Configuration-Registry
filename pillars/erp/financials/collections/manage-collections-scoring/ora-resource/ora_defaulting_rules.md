# Scoring default ownership



## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Operation-specific omitted input | Apply no inferred business default. Require explicit values for the adapter's required create inputs and preserve unchanged update values. EO/UI declarations and target examples do not establish FSM omission behavior; an unresolved omission or clear request must stop for clarification | An input is absent and the implementation would otherwise fill it | No |  |
| Unchanged update fields | Carry fresh baseline values required for preservation; a supplied blank is not an omitted change | Narrow update through the governed package assembler | No |  |

## Source Boundaries

| Source | Established Fact | Boundary |
|---|---|---|
| SRC-26D-UI-LOV; reviewed EOs | UI/EO annotations include Y and CLOSEST defaults | Application by FSM for an omitted field remains unresolved. No executable default is asserted. |
| SRC-26D-FILTER-DEFAULT-PATH | UI helper sets level-specific filter view/key, active Y, IEXSCORE and formula name | Reviewed FSM importer does not call that helper. Do not assume filter creation or import defaulting. |
| SRC-BIN-26D-HIERARCHICAL-CSV; SRC-BIN-26D-ADF-XML | CSV included-column null output differs from absent XML element | Preserve explicit business values and fresh baseline; clearing requires its own field contract. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCORING.DEFAULTS | step | 40 | apply_default | success->SCORING.DESIGN;failure->SCORING.RETURN_ISSUES | SCORING.DEPENDENCIES | stop | Requested create or update within this exact task |
