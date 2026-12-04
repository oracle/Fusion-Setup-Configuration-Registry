# SIC Dependency Readiness

Evidence: ../references/source-notes.md and ../references/field-contracts.json. Scope: code maintenance within the existing EXM_SIC_CODE type. Reference reads use core.fusion-api.rest-api-client; writes use the active Run Book and core.data-loader.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing SIC lookup type and reference set | Verify exact target identities; do not create dependencies |
| 2 | Current code/preservation evidence | Resolve create versus existing update and complete preserved values |
| 3 | Execution context | Active Run Book and normal Data Loader validation and approval own import |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SIC.CONTEXT | Type/view/set | Yes | Create or update | Verify | Fresh declared GET evidence | resolve_sic_reference_context | Reference identity is environment-specific | Supply an unambiguous existing reference set | ViewApplicationId, SetCode |
| SIC.PRESERVE | Existing code and translations | Conditional | Update | Verify | Fresh exact-task export plus complete reference snapshot |  | Preserve unspecified fields and language/context; seeded rows may be omitted by export | Require complete baseline for target. Stop update if translation parent identity or source-language preservation is unresolved | Existing target values; retain unrequested rows |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIC.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->SIC.DEFAULTS;missing->SIC.ERROR | SIC.REFERENCES | stop | Create/update context and preservation checks |
