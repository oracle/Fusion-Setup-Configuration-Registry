# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Parent source | Verify source identity or the intended isolated new source before its document |
| 2 | Parent document | Verify document/source relationship before its entry |
| 3 | Document entry | Verify entry/document relationship and expenditure type class |
| 4 | Requested coded business choices | Resolve only native representations needed by the input; Fusion validates feature eligibility and business combinations |

This describes business relationships, not permission to submit separate parent and child loads. Use the reviewed single parent-task package.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PTXS.HIERARCHY | Source → document → entry | Yes | Package planning | Verify | Current exact-task setup-data export from the selected target through shared.setup-export.task-level-export; acquisition and tuple reconciliation belong to resolve_transaction_source_hierarchy | resolve_transaction_source_hierarchy | Each dependent row must identify the intended parent; export absence does not prove importer create behavior | Supply source, document and entry names; hold ambiguous identities and keep unverified importer matching blocked | Exported hierarchy, per-level existing/predefined state and absence from the verified export; no inferred importer create/update classification |
| PTXS.INPUT_CODES | Native representation of requested expenditure class, accounting choice or commitment type | Conditional | A requested business value needs a native code | Lookup | Verified field mappings and an authoritative name/code source when conversion is required | resolve_transaction_source_input_codes | Preserve business-user input without asking for internal codes or inventing a representation | Pass names directly for name-valued fields. Resolve only coded fields; unknown mapping holds preparation, while Fusion evaluates business eligibility | Requested label, exact native value, authority and evidence |
| PTXS.NATIVE_SCHEMA | Task-owned native package | Yes | CSV construction | Verify | Target-bound exact-task template obtained through shared.setup-export.task-level-export; acquisition mechanics belong to verify_transaction_source_package | verify_transaction_source_package | Eligibility alone does not prove the package contract | Use the selected FSCR export workflow and retain native metadata; acquisition availability is not importer qualification | Package identity, schema and task ownership |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required hierarchy and serialization evidence verifies the selected request | Read-only verification only |
| Missing | Required value or authority is absent | Only the declared read workflow; no implicit create |
| Blocked | Input cannot be mapped unambiguously or requested scope is unsupported | No configuration write |
| Failed | Read request or persisted evidence failed | Stop and diagnose; do not treat failure as absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PTXS.CHECK_DEPENDENCIES | step | 4 | resolve_dependency | evaluate->PTXS.RESOLVE_HIERARCHY;missing->PTXS.RETURN_ISSUES | PTXS.APPLY_DEFAULTS | stop | Classify hierarchy and input-code resolution needs; do not evaluate Fusion product rules |
