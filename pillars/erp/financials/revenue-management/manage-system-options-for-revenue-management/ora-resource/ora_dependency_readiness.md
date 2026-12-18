# Required setup and evidence

Obtain both the exact-task template and a current-data export for the environment. Verify release, task, scope, CSV members, headers and row identity. Match processing and reference-currency settings at application level. Ledger accounting settings and source integrations require an exact ledger. Application sources also require a configured document type. Receivables sources require the source set and batch source. For dependent fields obtain the configured rate type, currency, chart of accounts, accounting period or account combination as applicable. Clarify missing business choices before proposing changes.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SYSOPT.READY | decision | 30 | resolve_dependency | ready->SYSOPT.DESIGN;missing->RETURN_ISSUES | SYSOPT.LOOKUP | stop | After reference evaluation |
