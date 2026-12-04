# Burden Schedule Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ReadyToCompileFlag | Y | New version and value omitted | No; preserve valid N and disclose that requested version is held from build | |
| EndDateActive | Blank/open-ended | New header/version and optional end omitted | No | |
| Description | Blank | New header and description omitted | No; retain the native column even when blank | |
| Parent keys | Exact supplied new schedule/version names | Building native child rows | No; conflicting supplied parent keys block | |

ReadyToCompileFlag Y is the new-version model default; encode it explicitly for the native package rather than relying on omitted CSV behavior. Blank optional end/description values are disclosed create normalization. The source's internal new-version CompiledFlag N is not a CSV input and must never be inserted as an extra native column. No default is inferred for schedule type, structure, start date, version name, hierarchy, organization or multiplier. Supply version structure/date/hierarchy explicitly; do not infer UI inheritance as native importer behavior.

Before generating a native version row, apply `scripts/input_checks.py`'s
`normalize_readiness` to the original version input. Record its defaulted flag
and disclose a defaulted Y; preserve explicitly supplied Y or N. An explicit
blank, null or other value blocks. A captured CSV alone cannot prove whether a
value was omitted, so retain the original-input distinction in the evaluation.
The resulting row must still pass the captured-record input checks and all
other task gates; this helper neither invokes the loader nor releases held scope.

Setting a multiplier value marks that multiplier ready for compilation. If its version was already compiled, the model changes the version's compiled state from Y to P. This is an existing-row side effect, not a default for new input and not permission to update an existing multiplier. ReadyToCompileFlag N holds the requested version; it does not isolate the import from compilation of other eligible versions.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBSC.DEFAULTS | step | 50 | apply_default | applied->PJFBSC.DESIGN;issues->PJFBSC.ERROR | PJFBSC.DEPENDENCIES | stop | Apply disclosed omitted-value defaults only to the new bounded hierarchy |
