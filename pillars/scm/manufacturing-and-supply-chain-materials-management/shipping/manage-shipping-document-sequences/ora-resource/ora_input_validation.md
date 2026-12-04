# Shipping Document Sequences Input Validation

## Scope and Evidence

This task uses Data Loader mode FSM only, as explicitly selected by the author.
The effective catalog identifies `WSH_MANAGE_SHIPPING_DOCUMENT_SEQUENCE` under
Shipping and confirms CSV export/import support. REST business-object
registration is not required for this route.

The native FSM package contains `FND_APP_DOCSEQ.csv` and, when assignments are
in scope, `ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv`. The package metadata identifies
the parent FSM business object as `FND_APP_DOCSEQ`; it is not a registered Data
Loader REST business-object discriminator.

Keep populated exports and run-specific evidence in the active project's
untracked workspace. The observed export format does not establish a complete
import contract or support for every operation.

## Observed Package

| Member | Role | Observed columns |
| --- | --- | --- |
| `FND_APP_DOCSEQ.csv` | Parent document sequence; metadata NodeSequence 1 | `Name`, `ApplicationId`, `AuditTableName`, `CreatedBy`, `CreationDate`, `EndDate`, `InitialValue`, `LastUpdateDate`, `LastUpdateLogin`, `LastUpdatedBy`, `MessageFlag`, `ModuleId`, `StartDate`, `TableName`, `Type`, `ValidateTransactionDate` |
| `ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv` | Child assignment; metadata NodeSequence 2 | `FND_APP_DOCSEQ.Name`, `ApplicationId`, `CategoryCode`, `DeterminantValue`, `MethodCode`, `StartDate`, `CreatedBy`, `CreationDate`, `EndDate`, `LastUpdateDate`, `LastUpdateLogin`, `LastUpdatedBy` |
| `ASM_SETUP_CSV_METADATA.xml` | Native FSM loader and parent/child metadata | Preserve the package metadata and member relationship for governed FSM handling |

The child CSV carries the parent reference in `FND_APP_DOCSEQ.Name`. Preserve
the parent/child package structure; do not flatten it into independent REST
business objects.

## Field Validation

| Check | What happens | Applies when | Resolver |
| --- | --- | --- | --- |
| Task and route identity | Require the selected task to be `WSH_MANAGE_SHIPPING_DOCUMENT_SEQUENCE`, with Data Loader mode FSM; stop on a different task or route | Before evaluating task rules | |
| Backend validation boundary | Delegate required fields, lengths, uniqueness, dates, domains, keys, audit handling, parent/child enforcement, and supported operations to the governed Data Loader/Fusion contract; do not infer them from export columns | Preparing task input | |
| Canonical input boundary | Preserve supplied canonical IDs, codes, values, and blanks unchanged; no local friendly-value normalization, defaults, or resolver is approved | Preparing task input | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| DOCSEQ.INPUT_SCOPE | decision | 10 | validate_input | passed->DOCSEQ.EVIDENCE;failed->DOCSEQ.DIAGNOSE | none | stop | Before task preparation; passed means the exact FSM task and route are selected |
