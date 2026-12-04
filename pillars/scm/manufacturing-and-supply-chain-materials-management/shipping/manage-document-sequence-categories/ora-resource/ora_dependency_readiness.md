# Document Sequence Categories Dependency Readiness

## Evidence Boundary

The effective catalog and inspected export establish task identity and an observed CSV format. Canonical FSM inputs can proceed to governed Data Loader/Fusion validation without a blanket authoring-evidence gate. Source values alone do not prove target validity, writability, or supported operations. No application, module, or database-table prerequisite is asserted from the field names alone.

The source package and its scope are described in ora_input_validation.md. Evaluate whether the supplied input needs a task-local lookup; do not invent a conversion or create related Fusion setup. Cross-task sequencing remains owned by Run Book.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DOCSEQCAT.CANONICAL_INPUT | Local lookup applicability | Conditional | Preparing canonical FSM input with supplied ApplicationId, ModuleId, and other canonical values passed unchanged | Satisfied | Captured canonical values in the supplied FSM source | | No local name-to-ID resolver is needed for values passed unchanged | Continue to governed Data Loader/Fusion validation; retain its required-field, reference, and final import checks | |
| DOCSEQCAT.FRIENDLY_INPUT | Missing local resolver contract | Conditional | Preparing input requires converting an application name/code or module name/key into an internal ID | Blocked | No verified approved callable resolver is implemented | | An ADF model name or display label is insufficient to execute a local lookup | Identify the field and missing conversion; verify and approve its read-only lookup contract before authoring and compiling the resolver; do not guess IDs | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|
| DOCSEQCAT.EVIDENCE | decision | 20 | resolve_dependency | passed->DOCSEQCAT.PREPARED;blocked->DOCSEQCAT.DIAGNOSE | DOCSEQCAT.INPUT_SCOPE | stop | Before preparation can complete; passed means canonical input needs no unimplemented local lookup, blocked means a required conversion lacks its verified approved resolver |
