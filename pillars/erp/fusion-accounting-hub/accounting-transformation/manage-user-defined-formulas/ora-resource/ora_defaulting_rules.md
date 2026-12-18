# Formula Defaults and Derived Fields

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Event class | Sole eligible class only; otherwise require selection | Event class omitted | No | resolve_formula_context |
| Formula code | When omitted on create, derive a meaningful code from the resolved formula purpose or Name, normalize derived tokens to uppercase A-Z, digits and underscore, and keep 1-30 characters matching [A-Z0-9_]{1,30}. A leading digit or underscore is valid and needs no letter prefix. Preserve supplied codes without silent normalization; recheck application-wide collisions after every candidate change. | After context/source/expression resolution; check the proposed code during existing-formula review and recheck changes | No | resolve_formula_contract |
| Formula name | Required nonblank Name of at most 80 characters. Derive an omitted name from the supplied code or clear calculation purpose as a readable display name; no first-character or uppercase-code pattern applies. Preserve supplied lowercase letters, spaces, digits and other metadata-supported characters. Shorten only derived candidates meaningfully and recheck application-wide matches; ask if no meaningful valid identity can be formed. | New formula omits Name; omitted update Name preserves existing value | No | resolve_formula_contract |
| Status | Optional input. For a new formula with a nonblank expression, include Active in the payload whether or not Status was supplied; disclose any change from a different supplied status during preparation, before core's final approval preview. For updates, omit absent Status and preserve stored status. For a blank new formula, omit absent or Active Status and retain an explicitly supplied non-Active status. Never submit Active for an effective blank expression; disclose any supplied Active exclusion before normal core preview without a separate Status confirmation or an Inactive substitution. Report the actual returned status | Create/update; distinguish omitted update expression from an explicit clear and resolve a preserved Active/blank conflict | New nonblank formula uses Active; blank expression excludes Active; disclose changes | resolve_formula_contract |
| Source-reference origin | S when SourceOriginCode is explicitly null in an accountingSourcesLOV/findFormulaSources entry; preserve non-null values and distinguish an absent attribute | Source lookup and reference construction only; not stored FormulaOriginCode or formula ownership | Only null-to-S for this finder | resolve_formula_sources |
| Identifiers, origin, version and audit fields | Application-generated; do not fabricate derived/read-only values | Create/update | No | resolve_formula_contract |
| Mutable fields | Preserve omitted update fields and explicit Inactive intent | Update/status change | No | resolve_formula_contract |
| Update identity and datatype | Preserve existing application, origin, code, event class and datatype; only supported mutable fields may change | Update | No | find_accounting_formula |
| Rate units and rounding | No inferred rate convention and no extra rounding; use requested or explicitly defined behavior | Rate or rounding expression | No | resolve_formula_expression_inputs |
| Date literals | Preserve user-supplied literal text | Date literals | No | resolve_formula_expression_inputs |
| Function choice | Choose a function from the verified signature contract when needed; preserve its exact signature and expression meaning | Function use | No | resolve_formula_expression_inputs |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FORM.DEFAULT | step | 3 | apply_default | resolved->FORM.DUPLICATE;unresolved->FORM.BLOCKED | FORM.LOOKUP | stop | Apply defined defaults: normalize findFormulaSources null SourceOriginCode to S, include Active for a new nonblank formula, omit absent update Status and exclude Active for a blank expression before capture |
