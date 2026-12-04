# Shipping Legal Entity Document Sequences Dependency Readiness

## Boundary

This file determines whether the supplied input requires a task-local resolver. It does not reimplement Fusion dependency, relationship, or reference validation. The parent sequence and child assignments remain one governed FSM package; Run Book owns dependencies between setup tasks.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SHIPLEGAL.CANONICAL_INPUT | Local lookup applicability | Conditional | Preparing a native FSM package with canonical input values | Satisfied | Captured canonical values in the supplied FSM source; no local resolver is needed for values passed unchanged | | Canonical packages do not need an invented friendly-name conversion | Continue to Data Loader/Fusion validation; source presence is not proof that values are valid in the target environment | |
| SHIPLEGAL.FRIENDLY_INPUT | Missing local resolver contract | Conditional | An application name, module name/key, category display name, legal-entity display name, type meaning, or method meaning must be converted before handoff | Blocked | No approved callable REST contract | | ADF view names and displayed labels are insufficient to execute a local lookup | Identify the exact input requiring conversion, verify and approve its complete read-only REST contract, then author and compile it before preparing that input | |

Category selection in the UI derives both ApplicationId and CategoryCode. Do not assume the assignment's application can be taken from a sequence row without confirming the intended context. Fusion owns the final category/application consistency check.

The assignment loader accepts LegalEntityIdentifier and derives its determinant value through its own LOV. Preserve that identifier in the native CSV; do not require the end user to supply LegalEntityId or add a second local identifier-to-ID lookup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|
| SHIPLEGAL.LOOKUP_READINESS | decision | 20 | resolve_dependency | passed->SHIPLEGAL.PREPARED;blocked->SHIPLEGAL.DIAGNOSE | SHIPLEGAL.INPUT_SCOPE | stop | After input-scope validation; passed means supplied input needs no unimplemented local resolver, blocked means a needed conversion lacks its verified approved contract |
