# Resolve references

## Local Lookups

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- |
| resolve_system_option | Updating application settings | VrmSystemOptions | Read current exact-task export | Exactly one row for the baseline alternate key | Existing row identity | Request a fresh scoped baseline |
| resolve_ledger_option | Updating accounting or thresholds | LedgerName | Read current ledger-option rows | One exact primary ledger | Matching baseline row | Clarify ledger |
| resolve_application_source | Selecting a source document integration | LedgerName, DocumentTypeCode | Read application-source rows | Exact ledger and source document type | Existing integration identity | Clarify source and ledger |
| resolve_receivables_source | Selecting a transaction source | LedgerName, SetCode, Name | Read Receivables-source rows | Exact ledger, source set and transaction source | Existing integration identity | Clarify scope or report missing update target |

## Live Lookups

The import service resolves rate-type display names, ledger names, document type codes, reference-data sets and batch sources. For clearing and accounting combinations it resolves the flexfield structure and the combination. Use environment-qualified evidence before handing these values to the import. Preserve the baseline reference where the request leaves it unchanged.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SYSOPT.LOOKUP | decision | 20 | reference_lookup | resolved->SYSOPT.READY;missing->RETURN_ISSUES | SYSOPT.INPUT | stop | After input validation |
