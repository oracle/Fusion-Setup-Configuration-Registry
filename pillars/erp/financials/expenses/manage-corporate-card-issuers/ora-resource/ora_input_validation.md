# Corporate card issuer input validation

## Validation Rules

| Validation Rule | Applies When | Accepted Values or Fields | If Missing or Invalid | Source |
|---|---|---|---|---|
| Task and lifecycle | Every request | Exact task code; create only | Reject unsupported update/end-date/delete without relabeling | SRC-CS-IMPORT |
| Required business inputs | New issuer | PartyName, PartyNumber, PartySiteNumber, Country, Status; explicit site identity and address | Return all missing inputs together; no invented user values | SRC-CS-IMPORT; SRC-CS-LOCATIONEO |
| Status | Create | A, I, M; proposed Active=A must be disclosed | Reject other values or blank | SRC-CS-EO; SRC-CS-ORGDEO |
| Country | Create | Two-character territory code; normalize explicit USA to US only with reviewed business intent | Reject malformed code; tenant geography remains reference validation | SRC-CS-LOCATIONEO |
| Package integrity | Build/validate | Matching exact-task template/current environment/release, six CSVs, metadata, ordered headers and widths | Run runtime validate; reject shape/provenance failures | Matching exports and adapter |
| Scope | Create issuer | Only the 18 source-consumed fields; payment/company-account intent remains separately visible | Reject unowned fields and preserve pending scope | SRC-CS-IMPORT |
| Issuer aliases | Create package | Identical requested rows in both issuer aliases; remaining four CSVs header-only | Reject populated/empty pairs and conflicting mirrors | SRC-FSM-PACKAGE; SRC-CS-SEED |
| Credentials | Every package | Non-target download CSV header only in delta | Never copy or print download credentials | Delta package contract |

Use scripts/prepare_issuer_inputs.py for explicit JSON/CSV/XLSX mapping, then `python3 scripts/check_issuer_inputs.py <design.json> --dry-run`. The adapter invokes the same mandatory checks. Correct static errors before preview; they cannot be waived as missing reference evidence. Validation rejects unsafe text, known precision overflows, conflicting party values and site reuse across parties. See [the evidence contract](../references/issuer-evidence-contract.md) for exact behavior and source boundaries.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCI.INPUT | step | 1 | validate_input | success->CCI.REFERENCE;failure->CCI.BLOCKED | none | stop | Every issuer create request |
