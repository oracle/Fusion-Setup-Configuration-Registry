# Manage Banks Defaulting Rules

## Defaulting Boundary

Do not synthesize business values. Create requires explicit Bank Name and a resolved Country. Update copies one complete matched source row and preserves every value the user did not request to change.

## Rules

| Field or Group | Create | Update | Evidence Boundary |
|---|---|---|---|
| BankName | Required explicit value | Preserve unless explicitly renamed | PL/SQL mandatory check, ADF, public service metadata |
| HomeCountry | Required resolved two-character code; never infer from locale | Preserve; immutable | Country LOV and insert-only metadata |
| BankNumber, BankNameAlt, Description, TaxpayerId, TaxRegistrationNumber | Optional; no fabricated values | Preserve unless explicitly changed | ADF and data model field contracts |
| StartDate, EndDate | Use qualified template serialization | Preserve; immutable | Package and ADF metadata |
| BankAdminEmail | Excluded | Excluded | Scope decision |
| Audit and package-control columns | Use qualified template serialization; never accept as business input | Preserve source serialization; reject requested edits | Package and data model metadata |

## Task Nodes

Defaulting is enforced inside `BANK.VALIDATE_INPUT` and `BANK.ENFORCE_SCOPE`; this resource adds no write or cross-task node.
