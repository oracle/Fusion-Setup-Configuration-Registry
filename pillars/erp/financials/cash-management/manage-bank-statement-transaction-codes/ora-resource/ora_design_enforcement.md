# Bank Statement Transaction Code Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_TRANSACTION_CODE::TrxCode, CE_BANK_TRANSACTION_CODE::TrxType, CE_BANK_TRANSACTION_CODE::Domain, CE_BANK_TRANSACTION_CODE::Family, CE_BANK_TRANSACTION_CODE::SubFamily, CE_BANK_TRANSACTION_CODE::SeededFlag, CE_BANK_TRANSACTION_CODE::Description -->
<!-- fscr-update-fields: CE_BANK_TRANSACTION_CODE::TrxType, CE_BANK_TRANSACTION_CODE::Domain, CE_BANK_TRANSACTION_CODE::Family, CE_BANK_TRANSACTION_CODE::SubFamily, CE_BANK_TRANSACTION_CODE::SeededFlag, CE_BANK_TRANSACTION_CODE::Description -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and evidence | Exact task/release/environment, fresh baseline, exact TrxCode absence or unique target |
| 2 | Business inputs | Required, default and conditional-reference checks must be complete for every row |
| 3 | Delta and preservation | Evaluate new/changed ISO tuple uniqueness; preserve unrelated rows and unrequested business values |
| 4 | Candidate | Independently validate immutable package, requirements and source bindings before Data Loader handoff |
| 5 | Governance | Active Run Book and Data Loader own preview, approval, submission, monitoring and verification |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New or changed Domain | Block | resolve_iso_domain | Supplied nonblank value has no match in its pinned seed list | Ask for a listed code or an evidence-backed snapshot update; never guess | User decision |
| New or changed Family | Block | resolve_iso_family | Supplied nonblank value has no match in its pinned seed list | Ask for a listed code or an evidence-backed snapshot update; never guess | User decision |
| New or changed SubFamily | Block | resolve_iso_subfamily | Supplied nonblank value has no match in its pinned seed list | Ask for a listed code or an evidence-backed snapshot update; never guess | User decision |
| A complete ISO tuple is newly introduced or changed | Block | | Final requested tuple collides with another identity | Ask for corrected business values; do not invent replacements | User decision |
| Existing ISO tuple is unchanged | Preserve | | An unrequested field is normalized or an unrelated historical duplicate is rejected | Preserve raw baseline values and limit checks to the requested delta | Restore baseline |
| Candidate contains unrequested rows or changes | Block | | Unrelated row, field, audit input, renamed key or unsupported operation is included | Rebuild only from the reviewed design and exact source | Rebuild |
| Bulk/mixed request | Block | | Any row has unresolved material input or invalid/conflicting operation | Resolve the entire request before candidate generation | User correction |
| Import outcome is failed or unknown | Block | | A candidate is being reused or partial persistence is unexamined | Preserve evidence, obtain a fresh export, repair and build a new candidate | No automatic replay |

The alternate tuple key/validator is source-backed (SRC-PRIMARY-EO, SRC-PRIMARY-EO-IMPL). A fresh export remains authoritative for actual persisted values. Do not assume a canonical equivalence between legacy labels and codes for unrequested tuples. Fusion remains authoritative for environment-dependent and unevidenced application validations. No unsupported accounting, date, format, maximum volume or bank-specific rule is added.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_iso_domain | New or changed Domain | Pinned seed Domain code or unambiguous seed meaning | ora_reference_lookups.md |
| resolve_iso_family | New or changed Family | Pinned seed Family code or unambiguous seed meaning | ora_reference_lookups.md |
| resolve_iso_subfamily | New or changed SubFamily | Pinned seed SubFamily code or unambiguous seed meaning | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BTCC.ENFORCE_DESIGN | decision | 50 | design_enforcement | ready->BTCC.CHECK_HANDOFF;blocked->RETURN_ISSUES | BTCC.APPLY_DEFAULTS | stop | Enforce request-scoped design and preservation before a candidate handoff |
