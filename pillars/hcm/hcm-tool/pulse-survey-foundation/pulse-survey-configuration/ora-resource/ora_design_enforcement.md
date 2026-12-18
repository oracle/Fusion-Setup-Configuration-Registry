# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Approved route | Use core.data-loader for Checklist Templates import work |
| 2 | Immutable source | Bind approval to the exact validated source archive |
| 3 | Submission gate | Submit only after the Data Loader approval lifecycle completes |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A Checklist Templates import is requested | Blocking | | The request bypasses core.data-loader | Route the work through core.data-loader | Yes |
| Upload or initiation is requested | Blocking | | The source changed after validation or lacks approval for the exact archive | Revalidate and obtain approval for the final archive | Yes |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHKT.ENFORCE_ROUTE | step | 40 | design_enforcement | compliant->CHKT.DONE_VALIDATED;blocked->CHKT.HANDLE_ISSUE | CHKT.CHECK_DEPENDENCIES | stop | Before an import preview or submission |
