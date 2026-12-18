# Dependency readiness

Task: Manage Accounting and Reporting Sequences. Source-backed create and matching update are supported; field certainty is independent. Run Book owns task inputs and orchestration; core.data-loader owns payload processing, preview, approval and writes.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Reference readiness | Resolve applicable references before accepting a target design. This is within-task validation, not cross-task execution order. |
| 2 | Coupled context representations | ORA_GL_ACCOUNTING_SEQ_PARENT and GL_ACCOUNTING_SEQ_OPT map to the same SeqContextEO. Coordinate shared values and preserve unrelated baseline rows. SRC-CODE-IMPORT-AM; SRC-CODE-BO-SEED. |
| 3 | Parent assignment linkage | Resolve the intended parent before child exception/exclusion matching. Ambiguity blocks the affected design. SRC-CODE-RESOLVER-DUPSEQASSIGNMENT. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RESOLVE-LEDGERNAME | Existing ledgername | Conditional | When the affected entity/reference is requested | Verify | Fusion setup; fresh target evidence | resolve_ledgername | Referenced setup must exist and be eligible | Resolve exact keys and missing evidence; never create prerequisite master data automatically | Source-defined resolved reference |
| RESOLVE-LEGALENTITYIDENTIFIER | Existing legalentityidentifier | Conditional | When the affected entity/reference is requested | Verify | Fusion setup; fresh target evidence | resolve_legalentityidentifier | Referenced setup must exist and be eligible | Resolve exact keys and missing evidence; never create prerequisite master data automatically | Source-defined resolved reference |
| RESOLVE-HEADERNAME | Existing headername | Conditional | When the affected entity/reference is requested | Verify | Fusion setup; fresh target evidence | resolve_headername | Referenced setup must exist and be eligible | Resolve exact keys and missing evidence; never create prerequisite master data automatically | Source-defined resolved reference |
| RESOLVE-JESOURCEKEY | Existing jesourcekey | Conditional | When the affected entity/reference is requested | Verify | Fusion setup; fresh target evidence | resolve_jesourcekey | Referenced setup must exist and be eligible | Resolve exact keys and missing evidence; never create prerequisite master data automatically | Source-defined resolved reference |
| RESOLVE-JECATEGORYKEY | Existing jecategorykey | Conditional | When the affected entity/reference is requested | Verify | Fusion setup; fresh target evidence | resolve_jecategorykey | Referenced setup must exist and be eligible | Resolve exact keys and missing evidence; never create prerequisite master data automatically | Source-defined resolved reference |
| RESOLVE-LINKHEADERNAME | Existing linkheadername | Conditional | When the affected entity/reference is requested | Verify | Fusion setup; fresh target evidence | resolve_linkheadername | Referenced setup must exist and be eligible | Resolve exact keys and missing evidence; never create prerequisite master data automatically | Source-defined resolved reference |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Fresh evidence uniquely establishes the applicable reference | Only a separately established read-only route; no automatic create |
| Blocked | Missing or ambiguous reference or unresolved contract | No; resolve the exact missing evidence |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SEQ.DEPENDENCIES | step | 30 | resolve_dependency | success->SEQ.DEFAULTS;failure->SEQ.RETURN_ISSUES | SEQ.REFERENCES | stop | create or update |

