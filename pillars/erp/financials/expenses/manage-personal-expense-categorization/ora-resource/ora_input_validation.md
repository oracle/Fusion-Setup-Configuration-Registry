# Input validation

Read the two input sheets from row 5. Require a literal lookup code and a Personal choice on every populated row. A sheet determines the lookup type. Reject duplicate type/code pairs, formulas, unsupported columns and unknown sheets. Preserve leading zeros.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PE_INPUT | step | 1 | validate_input | success->PE_DEP | none | stop | Read the two input sheets from row 5 |
