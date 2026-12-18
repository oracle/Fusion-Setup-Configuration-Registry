# Input validation

Sources: ../references/lookup-contract.md, ../references/apps-common-workflow.md, ../references/fsm-import-workflow.md and ../references/fsm-package-contract.md.

## Input Rules

| Field | Accepted Fields | If Missing | How to Resolve | Next Action |
|---|---|---|---|---|
| Identity | Exact task/type/view/code/set | Clarify exact identity | Business owner and current Core reads | Stop preview until complete |
| Values | Only contract scalar fields; real ISO dates | Clarify required Meaning and explicit EnabledFlag for create | Business request and field contract | Validate all rows; reject unknown fields and clears |
| Bulk | Nonempty operations with distinct natural keys | Ask for complete request | Offline validator | Reject whole preflight on any invalid row |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TSL_INPUT | step | 1 | validate_input | success->TSL_REFERENCES;failure->TSL_RETURN_ISSUES | none | stop | Every request |
