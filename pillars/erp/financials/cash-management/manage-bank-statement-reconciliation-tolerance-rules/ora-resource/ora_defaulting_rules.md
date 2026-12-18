# Tolerance Rule Defaults

<!-- fscr-supported-operations: create, update -->

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Evidence |
|---|---|---|---|---|---|
| CE_RECONCILIATION_TOLERANCE.ActiveFlag | Y | New create only; omitted business flag | No | | SRC-CE-EO |
| CE_RECONCILIATION_TOLERANCE.AmountEnabledFlag | N | New create only; omitted business flag | No | | SRC-CE-EO |
| CE_RECONCILIATION_TOLERANCE.PercentEnabledFlag | N | New create only; omitted business flag | No | | SRC-CE-EO |
| CE_RECONCILIATION_TOLERANCE.DateEnabledFlag | N | New create only; omitted business flag | No | | SRC-CE-EO |

Show defaults in the complete normalized design. These EO defaults alone produce an invalid all-N dimension design: the business must select and populate an enabled dimension. Preserve omitted update fields. Never default a numeric side, description, business name, history value, bank, account, scope or prerequisite. UI clearing handlers are not FSM defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CETOL.DEFAULTS | decision | 40 | apply_default | valid->CETOL.DESIGN;blocked->RETURN_ISSUES | CETOL.DEPENDENCIES | stop | Apply only the four source-confirmed create defaults, never update defaults |
