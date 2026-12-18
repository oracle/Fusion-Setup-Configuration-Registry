# Manage Bank Branches Defaulting Rules

## Defaulting Boundary

Do not synthesize business values. Create uses explicit branch inputs plus one resolved parent bank. Update copies one complete matched source row and changes only requested supported fields.

## Rules

| Field or Group | Create | Update | Evidence Boundary |
|---|---|---|---|
| BankHomeCountry, BankName | Required resolved parent selectors | Preserve; immutable | FSM package, ADF import path, and branch service evidence |
| BankNumber | Optional parent disambiguator; never invent | Preserve; immutable | Package and UI evidence |
| BankBranchName | Required explicit value | Preserve unless explicitly renamed after original-selector match | Package, ADF, UI, and PL/SQL evidence |
| BranchNumber | Blank when omitted | Preserve unless explicitly changed after original-selector match | Package, ADF, UI, and PL/SQL evidence |
| StartDate | Use supplied value; when omitted Fusion uses current database time | Preserve; updates unsupported | BankBranchEOImpl and CE_BANK_PUB evidence |
| EndDate | Use supplied value; when null Fusion uses 31-Dec-4712 | Preserve unless explicitly changed; null uses 31-Dec-4712 | CE_BANK_PUB and CE_BANK_BRANCHES_V evidence |
| Other optional supported fields | Leave blank when omitted | Preserve unless explicitly changed | Attributes Workbook field contracts |
| Audit fields | Leave to Fusion | Preserve; reject requested edits | Data model evidence |
| Internal service controls | Retain template serialization; never expose | Retain source serialization; never expose | ADF service evidence |
| `BANK_BRANCH.csv` | Write the same create values in this member's column order | Preserve member and header with no requested row | Entity-operation ownership contract |

## Task Nodes

Defaulting is enforced inside `BRANCH.VALIDATE_INPUT` and `BRANCH.ENFORCE_SCOPE`; this resource adds no write or cross-task node.
