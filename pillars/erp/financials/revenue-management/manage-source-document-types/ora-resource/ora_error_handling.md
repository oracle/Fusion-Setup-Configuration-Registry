# Manage Source Document Types Error handling

Reject the whole candidate for a mixed valid and invalid batch. Report the entity, identity and failed check. Retain the baseline on conflicts, rejected jobs or uncertain outcomes. Record external request identifiers and status, obtain available logs and reconcile the exact task export before considering a retry.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SDT.END | terminal | 50 | terminal | none | SDT.DESIGN | stop | All applicable checks passed |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | A check failed |
