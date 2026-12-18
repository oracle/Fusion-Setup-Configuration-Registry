# Import outcomes and recovery

Record environment, task, immutable candidate hash, process ID and terminal result. Retrieve the process log for failures. The migration service may exclude an invalid row and accumulate recoverable errors. Reconcile each requested change and untouched sibling against a fresh exact-task export even when the job completes. An empty Receivables-source export supplies no update target. For timeouts or uncertain persistence, poll the original request and compare with the baseline before creating a replacement. Restore only via an approved reverse change using verified previous values.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SYSOPT.END | terminal | 50 | terminal | none | SYSOPT.DESIGN | stop | Checks passed |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | Failed checks |
