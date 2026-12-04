# Dependency readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Group | Resolve exact group identity and fresh baseline |
| 2 | Field | Bind to exact owning group |
| 3 | Values and translations | Bind field values to field and translations to group/language |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CMG.TYPE | Lookup type | Conditional | Input/output type supplied | Verify | Fusion standard lookup types | resolve_lookup_type | Configured code domain | Resolve exact type or choose blank free-text mode | InputValueSet or OutputValueSet |
| CMG.CODE | Lookup code | Conditional | Corresponding parent type supplied | Verify | Fusion lookup values | resolve_lookup_code | Context-specific mapping | Resolve exact code within its parent type | InputValue or OutputValue |
| CMG.LANG | Installed language | Conditional | Translation supplied | Verify | Fusion installed languages | resolve_installed_language | Language key validity | Use LanguageCode rather than language tag | Language and SourceLang |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMG.DEPENDENCIES | step | 30 | resolve_dependency | pass->CMG.DEFAULTS;fail->CMG.ISSUES | CMG.REFERENCES | stop | Selected task create or update |
