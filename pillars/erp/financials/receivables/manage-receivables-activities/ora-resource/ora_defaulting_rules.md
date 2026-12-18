# Receivables Activity Defaulting Rules

Task AR_MANAGE_RECEIVABLES_ACTIVITIES. Source-level behavior is distinct from release and live qualification. Source IDs refer to the external reviewed evidence register; no tenant values or credentials are packaged. Executable create/update scope remains intended; unresolved canonical contracts block planning and do not downgrade the product operation.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AR_RECEIVABLES_ACTIVITY.Status | A | Create with Status omitted; source EO DefaultValue; validate explicit supplied status separately | No |  |

## Default Boundaries

| Situation | Behavior | Source IDs |
|---|---|---|
| Type/TaxCodeSource setter defaults | Preserve literal root-AM-name guard. Within the guarded branch, non-ACTIVITY TaxCodeSource clears both tax codes; INVOICE additionally sets recoverable Y. In setType, BANK_ERROR null is overwritten to NONE by the separate MISCCASH if/else. Do not assume these defaults execute through service import | SRC-CS-RA-EOIMPL |
| GL account source canonicalization | DISTRIBUTION clears CCID; other values clear distribution-set ID. Include induced clears in design and readback; design owner enforces the policy | SRC-CS-RA-EOIMPL |
| Preference canonicalization | This is not a default. The owning validate_activity_prepayment_preference contract in ora_reference_lookups.md handles the source-proven match-or-clear behavior and remaining configured-value/import-context gaps | SRC-CS-RA-EOIMPL; SRC-CS-RA-AR-LOOKUP-PVO |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RA.DEFAULT_STATUS | step | 2 | apply_default | evaluated->RA.RESOLVE_REFERENCES;blocked->RA.RETURN_ISSUES | RA.VALIDATE_INPUT | stop | Apply Status A only for a create with Status omitted; otherwise preserve the supplied value or omission. Never invent another default. |
