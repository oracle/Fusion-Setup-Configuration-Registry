# Defaulting Rules

Task: IEX_MANAGE_AGING_METHODS / Manage Aging Methods. Business outcome: group receivables into agreed aging periods. Keep header, ordered lines and their translations associated. Run Book owns orchestration and Data Loader owns candidate assembly, preview, approval and writes.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Business inputs | No FSCR business default established; request material missing inputs | create or update | No silent replacement |  |
| Existing omitted values | Preserve fresh baseline business values and unrelated records; verify fresh read-back | update | Only explicit reviewed changes |  |
| Application-created child rows | Do not rely on empty-child application behavior: obtain complete explicitly agreed lines and qualified create contracts before composing a new header. Header EO auto-creation of CURRENT/PAST rows does not qualify an FSM business default | empty header children | No invented rows |  |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX.DEFAULTS | decision | 40 | apply_default | pass->IEX.DESIGN;invalid->IEX.RETURN_ISSUES | none | stop | create or update |
