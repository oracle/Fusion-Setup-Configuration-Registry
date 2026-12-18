# Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| cgu_book | Existing asset book | Conditional | A book was selected | Verify | Owning Manage Asset Books reference workflow | resolve_cgu_book | Bind the CGU to the exact requested book | Select an existing accessible book; prerequisite creation belongs to its owner | Exact BookTypeCode and reference evidence |
| cgu_existing | Exact CGU state | Yes | Create, update or validate | Verify | Complete same-task current data export | resolve_cgu_existing | The importer resolves alternate keys before reading rows | Resolve current state before operation classification | Exact row or scoped verified absence |
| cgu_package | Current contract and immutable delta | Yes | Import delta requested | Verify | Fresh same-task template and parent-prepared artifact | resolve_cgu_package | Source XML is not a CSV serialization contract | Complete package validation before handoff | Validated contract and artifact fingerprint |

## Book Scope Readiness

For selected-book scope, resolve_cgu_book must return book_exists=true and
exact_match_count=1 with complete current evidence for the selected target.
CGU.CHECK_DEPENDENCIES must block package creation and handoff when that result
is false, missing or unverified. A previously supplied book code, an old project
artifact or a template header does not establish existence. Report a confirmed
missing book as a business prerequisite and ask the user to select another
existing book or explicitly request separate book setup; never create or
substitute one automatically. The resolver owns all retrieval and match rules. An explicitly unassigned scope needs no book lookup; retain null
rather than substituting the current book or a System Controls value. Missing
scope is an input question. Before packaging an unassigned unit, require that
the current target FSM metadata permits the nullable book representation.

The reviewed UI BookControlPVO LOV declares no Corporate-only or active-date
filter. Do not invent a CGU-specific book-class, ledger, impairment-setting or
KFF prerequisite. Surface actual target privilege/eligibility findings from
the owning book resolver. Missing setup returns to that owner without
creating it inside a CGU artifact.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Applicable exact references and current artifact contract verified | Declared read-only lookups; mutations remain parent/Data Loader gated |
| Missing | Book or business scope absent | Ask for selection or return prerequisite work to its owner |
| Unverified | Retrieval failed, scope incomplete or identity ambiguous | Stop; never treat technical failure as absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGU.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->CGU.CLASSIFY_OPERATION;blocked->CGU.HANDLE_ISSUES | CGU.RESOLVE_REFERENCES | stop | Apply Dependency Rules and Book Scope Readiness. |
| CGU.FINAL_READINESS | decision | 80 | resolve_dependency | ready->CGU.HANDOFF;blocked->CGU.HANDLE_ISSUES | CGU.CHECK_ARTIFACT | stop | Require applicable reference results and the immutable artifact to remain verified for the unchanged request. |
