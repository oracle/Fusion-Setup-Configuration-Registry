# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Requested final state | Use approved input plus verified preserved update state |
| 2 | Allocation | Apply the final owned-line total rule before package work |
| 3 | Scope and operation | Apply Design Rules before returning to the parent's artifact workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Final line allocation | Blocker |  | Sum of the complete resulting line set is not exactly 100.000, or no lines are requested for Create | Return the exact total and require corrected business percentages; the line EO doDML raises FA_DISTSET_BAD_UNIT_PERCENT | No automatic allocation or rebalancing |
| Create conflict or immutable identity | Blocker |  | Proposal overwrites a conflicting Name, renames a set or changes its book | Consume Operation Classification; require a supported explicit operation | No inferred upsert/rename/book move |
| Maintenance scope | Blocker |  | Proposal deletes/rekeys/replaces child lines or cannot preserve omissions under the current contract | Resolve a separately supported plan before changing identity or clearing data | No guessed delete behavior |
| Customer account selection | Blocker |  | Proposal constructs an account from inferred segment values or substitutes another account for the customer's full combination | Retain the exact supplied combination for validation; require a corrected customer selection when rejected | Customer-supplied correction only |
| Prerequisite existence | Blocker |  | Proposal creates an account, Assets location, book, ledger, KFF or person to make a line pass | Keep the Distribution Sets artifact scoped to its own headers and lines; return missing setup to its owner | No automatic cross-task changes |
| Artifact business scope | Blocker |  | Proposal includes unrelated sets, existing baseline rows as new data, impairment or transaction changes | Package only the approved delta and required supporting parent rows | Reviewed scope correction only |

The parent and shared services own package, preview, approval, retry and
verification policy. These design rules do not duplicate those mechanisms.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DS.ENFORCE_DESIGN | decision | 80 | design_enforcement | passed->DS.CHECK_ARTIFACT;blocked->DS.HANDLE_ISSUES | DS.APPLY_DEFAULTS | stop | Apply Enforcement Order and Design Rules; return accepted design to parent before package creation. |
