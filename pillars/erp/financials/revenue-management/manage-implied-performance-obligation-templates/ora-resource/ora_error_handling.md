# Reconcile outcomes

Record the external process ID and last status. Obtain available process logs, inspect warnings and verify zero failed rows. After an uncertain outcome, compare a fresh export with the exact baseline before retry. Verify requested fields, all sibling details and languages, and unrelated templates. Reverse an update only with a separately approved candidate. Route create requests to local preparation and validation. A translated value outside the confirmed design is a preservation failure even when the import succeeded. Preserve the forward evidence. For cleanup, compare the fresh export with the original baseline and list every changed value before requesting approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IPOB.END | terminal | 50 | terminal | none | IPOB.DESIGN | stop | All checks passed |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | A check failed |
