# Intercompany Transaction Type Default Derivation

No business flag is silently defaulted. Source XML and CSV headers are
authoritative for package structure; they do not prove target mandatory fields,
blank semantics or application-generated field handling.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Main Boolean import representation | Explicit Yes maps to Y, No maps to N for EnabledFlag, ManualApproveFlag and AllowInvoicingFlag | Values explicitly supplied; same-task export contains both encodings | No | resolve_intercompany_processing_decisions |
| Existing-record omissions | Preserve authoritative existing business values; apply only explicitly requested changes | Update, enable/disable or translated-field maintenance | No | resolve_existing_intercompany_transaction_type |
| Generated identity and concurrency | No user-supplied create ID, audit value or version; retain supported service-managed handling | Create; existing-reference handling follows the same-task template on update | No arbitrary user override | resolve_intercompany_fsm_import_contract |
| Package members and column order | Preserve original exported metadata and all CSV headers, including parent-qualified translation key | Every import | No | resolve_intercompany_fsm_import_contract |
| Unrequested business objects | Keep each CSV header and remove unrelated data rows | Isolating requested setup definitions in an existing native package | No | resolve_intercompany_fsm_import_contract |
| Description and translations | No invented description, language or translation text | Input is absent | No | |
| DFFTransferFlag and MasterIntercoTrxFlag | No inferred blank-to-No or unobserved N encoding | New/changed value requested | No; require supported same-task contract evidence | resolve_intercompany_fsm_import_contract |
| Generated/audit fields | No copied creator, timestamp, login or surrogate ID values for new definitions | Preparing new rows; require target-template confirmation of blank handling | No | resolve_intercompany_fsm_import_contract |
| Conversion type | No inferred default; apply only the verified representation from the owning resolver and selected same-task template | Conversion type supplied; omission preserves the template's create handling | No silent substitution | resolve_intercompany_conversion_type |
| Flow and additional flags | Use explicit standard/multitier choice and only verified physical encoding; do not copy Organizations' Enabled=Y default or infer blank master flag means No | New definition or explicit flow/flag change | No silent change | resolve_intercompany_processing_decisions |
| Supplied DFF and translation values | Retain validated values without inventing context, segment, language or SourceLang defaults | Supplied optional fields; omitted update values remain existing values | No | resolve_intercompany_fsm_import_contract |

## Pre-Import Derivation

| Priority | Source | Derive | Stop Condition |
|---|---|---|---|
| 1 | Validated same-task export and captured CSV/XML | Exact members, columns, mappings, accepted codes and service-managed field behavior | Missing, wrong-task or incompatible template; never reuse an Organizations package |
| 2 | Complete current target definition and declared read-only resolvers | Existing identity, retained update values, conversion reference and field differences | Missing, stale or contradictory evidence |
| 3 | Authorized supplied deployed DFF/language metadata | Applicable optional-field constraints | Supplied fields lack required metadata; no invented adapter |
| 4 | Oracle functional and data-model references | Business meaning, storage bounds and documented restrictions | A database/UI default is not proof of an FSM import default |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICT_DEFAULTS | step | 40 | apply_default | success->ICT_DESIGN;failure->ICT_ISSUES | ICT_DEPENDENCIES | stop | Apply only evidenced representation conversions and package preservation rules |

## Sources

- Same-task export observations documented in ora_reference_lookups.md.
- [Oracle 26D CSV editing](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html).
