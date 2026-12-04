# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Task identity | PJC_DEF_EXPENDITURE_ITEM_DATE_FOR_SUPPLIER_CST_PROFILE_OPT | Omitted fixed identity | No; reject supplied conflicts, blanks and nulls | |
| Profile/application | PJC_DEFAULT_EI_DATE / 10036 | Omitted identity; verify exact delivered parent | No | resolve_pjc_supplier_date_context |
| Level/key | SITE / SITE | Scope omitted; creation sends LevelValue=SITE explicitly | No | |
| Execution phase | preview | execution_options.mode omitted | No; never infer execute from requested business action or design approval | |
| Explicit choice mapping | POTRNSDT=Source document expenditure item date; INVGLDT=Transaction accounting date; INVSYSDT=Transaction creation date; INVTRNSDT=Transaction date | Explicit exact code or uniquely matching target meaning | No | resolve_pjc_supplier_date_context |
| Shipped default | POTRNSDT | Explicit shipped-default request; confirm target eligibility | No; never reset existing state merely because this is seeded | resolve_pjc_supplier_date_context |
| Set omits date_source, one row exists | Preserve raw current value and return no-op | Existing row, including null/blank/unknown value | No; disclose diagnostics and make no change | resolve_pjc_supplier_date_context |
| Missing-row Set or Create omits date_source | No value default; request one explicit choice | No row can be preserved, or explicit Create | No; this is a required FSCR mutation choice rather than a native mandatory field | |
| Desired equals existing | Verified no-op | One row and exact code match | No | resolve_pjc_supplier_date_context |
| Parent, levels and unrequested fields | Preserve current state | Every mutation | No; server manages audit fields | |

Row absence is not a null value. The native Site key defaults to SITE; a newly
entered Profile Value is nullable in service metadata, so do not claim the UI
automatically fills POTRNSDT on New. POTRNSDT is the delivered seeded setting.
No literal date is defaulted or calculated here; consumer date derivation is
separate.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCEID.APPLY_DEFAULTS | step | 4 | apply_default | applied->PJCEID.CLASSIFY_REQUEST;not_applicable->PJCEID.CLASSIFY_REQUEST;blocked->PJCEID.ERROR | PJCEID.DEPENDENCIES | stop | Apply fixed identity, exact supplied-choice mapping and explicit default intent; preserve existing omitted state, never invent a missing-row value |
