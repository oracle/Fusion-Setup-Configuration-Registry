# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ProfileOptionName | PJC_ALLOC_METH_BASIS_ZERO | Fixed task scope | No; reject conflict | |
| ApplicationId | 10036 | Fixed task scope; verify live identity | No; reject conflict | |
| LevelName and LevelValue | SITE and SITE | UI-required level/key supplied by the task | No; reject conflict | |
| Operation | view | No change intent and no choice supplied | No; never downgrade an explicit incomplete change | |
| Desired allocation method for set/update | No default | Explicit choice required | No | |
| ProfileOptionValue on explicit create | JSON null | Create explicitly requested and desired choice omitted/blank; disclose blank state in preview | No; preserve an explicitly supplied valid code | |
| ProfileOptionValue for clear | JSON null | Explicit clear intent on an existing Site row | No; do not infer from missing input | |

ERROR is the seeded product default and runtime fallback for an absent/null
effective value. It is not the stored value of a blank row, an assumed current
value, or a request-body default for set/update. The generic Site value field
has no non-null creation default. Preserve existing SPREAD_EVENLY unless an
explicit request changes it.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZB.DEFAULT_SCOPE | step | 2 | apply_default | applied->PJCZB.READ_PROFILE;invalid->PJCZB.ERROR | PJCZB.VALIDATE | stop | Fill fixed scope and documented intent-sensitive defaults only |
