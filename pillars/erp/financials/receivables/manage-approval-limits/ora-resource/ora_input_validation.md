# Approval Limit Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Recipient | Exact User Name; display name is supplementary | MISSING | Ask for username; resolve active target identity | Each row | resolve_approval_limit_user |
| Transaction activity | Document Type label or verified code | MISSING | Ask Adjustment, Credit Memo Refund or Receipt write off | Each row | |
| Currency | Exact currency code or uniquely resolved full name | MISSING | Ask once; do not assume ledger currency | Each row | resolve_approval_limit_currency |
| Authority range | Minimum Approval Amount and Maximum Approval Amount | MISSING | Obtain both explicit signed decimal amounts, including zero | Each row | |
| Execution context | Selected project, environment, qualified operator and task | MISSING | Resume routed project intake | CREATE | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Labels and codes | Adjustment maps ADJ; Credit Memo Refund maps CMREF; Receipt write off or Receipt Write-off maps WRTOFF; unsupported CM is not silently mapped to CMREF | Each row | |
| Amount shape | Accept finite base-10 decimal values; reject blank, NaN, infinity, formulas, currency symbols or ambiguous localized numbers until clarified; preserve exact decimal arithmetic | Each bound | |
| Amount mapping | Minimum Approval Amount maps AmountFrom; Maximum Approval Amount maps AmountTo; do not map by CSV column position | Every package | |
| User and currency shape | Username must be nonblank; currency code at most 15 characters; document code at most 10; preserve username punctuation | Each row | |
| Technical flags | ReasonCode is NA and PrimaryFlag is N for supported creation; reject a request for other meanings as unsupported scope | CREATE | |
| DFF shape | Attribute1..15 and Context each at most 150 characters; AttributeCategory at most 30; only deployed context/segments may be supplied | DFF requested | |
| Batch shape | One row per requested identity; report original row numbers; no silent skipping, cross-products, guessed inherited values or replay of full export data | Multiple rows | |
| Output ownership | Run Book prepares normalized design and candidate; validation returns row findings and receipts, never a direct REST mutation | All requests | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Username or currency supplied | Lookup | Resolve target reference before package construction | resolve_approval_limit_user |
| Candidate supplied | Verify | Validate current target package contract | verify_approval_limit_package |

Range ordering, self-maintenance and duplicates are business gates owned by
design enforcement. A spreadsheet cell displaying zero is a supplied value,
not an omitted bound. Never use binary floating-point to compare monetary input.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APL.VALIDATE_INPUT | step | 20 | validate_input | valid->APL.RESOLVE_REFERENCES;missing->APL.HANDLE_ERROR;invalid->APL.HANDLE_ERROR | APL.APPLY_DEFAULTS | stop | Validate required groups, field shapes and per-row mapping |
