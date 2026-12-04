# AutoCash Rule Set Defaults

Defaults below reproduce a new UI form observed on 2026-11-19. The supplied
environment export corroborates code spellings; frequency in existing setup
does not establish a universal default. Record every applied default in preview.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Status | A | Active omitted for an ordinary new rule set | No | |
| IncludeDisputeItems | Y | Include items in dispute omitted | No | |
| IncludeFinanceCharges | Y | Include late charges omitted | No | |
| ApplyPartialPayments | Y | Apply partial receipts omitted | No | |
| IncludeToleranceFlag | N | Tolerance option omitted | No | |
| Description | Empty | Description omitted | No | |
| AttributeCategory and Attribute1..15 | Empty independently on each header and child | User requests no DFF values | No | |
| RuleSequence | User list position, 1 through list length | Ordered rules supplied without explicit sequence numbers | No | |
| Child parent name | Exact user-authored parent HierarchyName | Child belongs to one validated candidate parent | No | verify_autocash_candidate_links |
| Child SetCode | Canonical parent's resolved SetCode | Parent set resolved | No | resolve_autocash_reference_set |

Name, Set, Discount, Remaining Remittance Amount and the intended rule list have
no business default. A blank required dropdown is not None or Unapplied. An
explicit No stays No. An explicit tolerance Yes does not authorize changing
Discount to None; that conflict is owned by design enforcement. The test harness
used inactive records for isolation; that is not the end-user Active default.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACASH.APPLY_DEFAULTS | step | 10 | apply_default | applied->ACASH.VALIDATE_INPUT;missing->ACASH.HANDLE_ERROR;failure->ACASH.HANDLE_ERROR | none | stop | Apply only documented omitted-field defaults; leave unresolved business selections for intake and set-dependent fields for reference resolution |
