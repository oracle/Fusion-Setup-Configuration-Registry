# Dependency readiness


Resolve a brand by its exact immutable code in the fresh baseline, or by an approved create in the same design. Do not infer or rename a code.

For creation and text changes, obtain the installed Oracle language codes and the current session language through the supported environment workflow. Do not infer them from ISO labels or the languages present in one export. Missing context blocks only the affected operation.

A translation-only package must include its brand parent and any sibling rows required for preservation. Derive parent-qualified code, validity period and name from the parent values emitted in that package. Preserve all unchanged parent values and each sibling translation's text and SourceLang. See ../references/translation-parent-context.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCB_DEPENDENCY | step | 20 | resolve_dependency | success->CCB_DEFAULT | CCB_INPUT | stop | true |
