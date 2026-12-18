# Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ds_book | Existing selected asset book | Yes | Every set | Verify | Owning Manage Asset Books read-only resolver | resolve_ds_book | Bind the requested set to the real book | Select an existing eligible book; do not create prerequisites implicitly | book_exists, unique identity and class |
| ds_ledger | Selected book ledger and COA | Yes | Every set | Verify | Book result and ledger LOV | resolve_ds_ledger | Prevent cross-ledger/COA account use | Resolve the book's own accounting context before accounts | Ledger, COA and coherence evidence |
| ds_account | Existing full expense account for every line | Yes | Each proposed or retained line | Verify | COA-scoped account result | resolve_ds_accounts | Required line account and ledger eligibility | Supply an existing eligible combination in the selected book context | account_exists, COA match and eligibility flags |
| ds_location | Existing full Assets location for every line | Yes | Each proposed or retained line | Verify | Owning Manage Asset Locations read-only resolvers | resolve_ds_locations | Required existing location reference | Supply a complete eligible Assets location combination | location_exists, selected structure and eligibility |
| ds_person | Optional employee | Conditional | Explicit employee assignment | Verify | Public person evidence and current field mapping | resolve_ds_person | Prevent invented or ambiguous person references | Supply a person number or listed name; respond to the resolver's clarification when needed | Unique person with verified primary-assignment/effective-date context and supported import reference |
| ds_current | Current set and all owned lines | Yes | Create/update/compare | Verify | Complete same-task populated export | resolve_ds_existing | Global Name and line alternate keys may update existing state | Resolve exact current state first | Existing state or confirmed absence |
| ds_contract | Current artifact contract | Yes | Import delta proposed | Verify | Same-task template and parent-prepared package | resolve_ds_package | Bind header/line scope to actual metadata | Complete all artifact checks before handoff | Contract and immutable artifact result |

## Book and Ledger Eligibility

Require book_exists=true and exactly one current target match. Require the
UI-supported Corporate book class and one coherent ledger/COA bridge; a supplied
book string alone cannot pass. The UI book LOV binds findByBookClass to CORPORATE.
A defensive TAX branch in the row setter does not establish Tax-book eligibility
for this workflow. A missing book or missing accounting context blocks; never
choose another book or a caller-supplied replacement ledger.

## Account Eligibility

For each line require account_exists=true, exactly one full-combination match
in the selected book's ledger COA, Expense type E, enabled state, non-summary
status, detail posting allowed and effective-date eligibility. Individual segment
validity or a matching combination in another COA cannot satisfy this gate.
Consume the returned account evidence; lookup mechanics belong only to
resolve_ds_accounts. Business-input rejection and technical lookup failures use
the separate responses in ora_error_handling.md.

## Location Eligibility

For each line require location_exists=true, exactly one full combination in the
resolved System Controls-selected Assets LOC# instance, enabled and effective
for the resolved validation date. Valid segment values without an existing
combination are insufficient. A missing, inactive, ambiguous or differently
structured location blocks; no implicit location creation or alias substitution.
Lookup mechanics belong only to resolve_ds_locations.

## Employee Eligibility

An explicitly assigned employee requires one uniquely resolved person and verified
primary-assignment/effective-date context for the requested validation scope.
Consume resolve_ds_person findings; identity alone cannot waive missing eligibility
evidence. Unassigned lines need no person lookup. Lookup, disambiguation and field
mapping mechanics belong only to Employee Resolution in ora_reference_lookups.md.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | All applicable existence, context, eligibility and contract checks passed | Declared read-only lookups; mutations remain parent/Data Loader gated |
| Missing | Required business inputs or prerequisite records absent | Ask for a corrected selection or separately authorized owning-task work |
| Unverified | Auth/transport failure, incomplete visibility, unsupported metadata or ambiguity | Stop; never convert failed retrieval to absence or allow an import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DS.CHECK_BOOK | decision | 30 | resolve_dependency | ready->DS.RESOLVE_LINES;blocked->DS.HANDLE_ISSUES | DS.RESOLVE_CONTEXT | stop | Apply book/ledger dependency rules and Book and Ledger Eligibility. |
| DS.CHECK_LINES | decision | 50 | resolve_dependency | ready->DS.CLASSIFY_OPERATION;blocked->DS.HANDLE_ISSUES | DS.RESOLVE_LINES | stop | Apply Account Eligibility, Location Eligibility and conditional Employee Eligibility using completed resolver results. |
| DS.FINAL_READINESS | decision | 100 | resolve_dependency | ready->DS.HANDOFF;blocked->DS.HANDLE_ISSUES | DS.CHECK_ARTIFACT | stop | Require all applicable dependencies and the unchanged approved scope/artifact to remain verified. |
