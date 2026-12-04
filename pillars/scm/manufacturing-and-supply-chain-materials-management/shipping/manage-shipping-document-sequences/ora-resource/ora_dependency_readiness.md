# Shipping Document Sequences Dependency Readiness

## Evidence Boundary

The effective catalog and inspected FSM export establish task identity and an
observed package format. Canonical FSM inputs can proceed to governed Data
Loader/Fusion validation without a blanket authoring-evidence gate. Source
values alone do not prove target validity, writability, or supported
operations.

This pack does not implement application, module, category, type, or method
name-to-code/name-to-ID conversion. A user must supply the native FSM values
when a conversion would otherwise be necessary. Do not create related Fusion
setup or infer a conversion from labels.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies when | Status | Value source | Resolver | Why | User guidance | Values to fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `DOCSEQ.CANONICAL_INPUT` | Local lookup applicability | Conditional | Preparing native FSM input with supplied `ApplicationId`, `ModuleId`, `CategoryCode`, `Type`, `MethodCode`, and other canonical values passed unchanged | Satisfied | Captured canonical values in the supplied FSM source | | No local name-to-ID or display-to-code resolver is needed for values passed unchanged | Continue to governed Data Loader/Fusion validation; retain its required-field, reference, and final import checks | |
| `DOCSEQ.FRIENDLY_INPUT` | Missing local resolver contract | Conditional | Preparing input requires converting an application, module, category, type, or method label/key into a native FSM ID or code | Blocked | No verified, approved callable resolver is implemented | | A UI display label, ADF model name, or exported field name is insufficient to execute a local lookup | Identify the field and missing conversion; require canonical input or separately approve a read-only lookup contract before authoring one; do not guess values | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| DOCSEQ.EVIDENCE | decision | 20 | resolve_dependency | passed->DOCSEQ.PREPARED;blocked->DOCSEQ.DIAGNOSE | DOCSEQ.INPUT_SCOPE | stop | Before preparation can complete; passed means canonical input needs no unimplemented local lookup |
