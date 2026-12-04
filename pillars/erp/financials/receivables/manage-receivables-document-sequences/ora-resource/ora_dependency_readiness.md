# Receivables document sequence dependencies

This task owns definitions and assignments. Category creation, ledger/legal-entity/business-unit configuration, system options, module setup and downstream transactions remain separately routed work. A requested dependency is not authority to create it.

## Required Dependencies

| Resolver | Runs When | Value Source | Values to Fill | If Missing |
|---|---|---|---|---|
| find_document_sequence_by_exact_name | Before create, update or assignment | Fresh complete same-task export and workflow-bound exact-name REST evidence | Intended canonical name, observed application and verification identity, or current absence | Ask for identity/context; do not invent an ID or choose the first result |
| find_document_sequence_category_by_code | An assignment is requested | Selected read-only category response | Exact category Code and its ApplicationId | Resolve the existing category or route prerequisite work separately |
| verify_document_sequence_assignment_scope | Before an assignment | Complete relevant-scope read-only evidence cross-checked with the exact full task export | Category, application, method, determinant and every relevant interval | Stop absence/overlap claims until coverage is complete |

An optional key field in the CSV can be an explicit empty string. That says nothing about its import default, applicability or whether the requested determinant context has been resolved. Retain valid preexisting nonblank determinant values. This helper never allocates a sequence number.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCSEQ.DEPENDENCIES | step | 20 | resolve_dependency | satisfied->DOCSEQ.REFERENCES;blocked->DOCSEQ.ERROR | DOCSEQ.INPUT | stop | Before selecting dependencies or a reference scope |
