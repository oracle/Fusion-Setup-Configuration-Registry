# Formula Input Validation

## Scope and Evidence

For creation, resolve application, event class, result datatype and calculation;
resolve sources and construct the expression; resolve name/code/status; then review
existing formulas before creation-submission preparation. Confirm distinct creation
when a match remains unresolved. For updates resolve the canonical target and
preserve omitted fields. Resolve event class before source selection. Required fields follow current
operation metadata; ask only for unresolved required values.
Validate only the concrete checks defined below and in the named resolvers.
Read-only retrieval does not enter a mutation approval or loader workflow.

The user's supplied verified signatures establish the function signature contract.
Preserve supplied literal text and validate resolved source datatypes and function
signatures. Fusion validates parser acceptance during approved processing.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation/context | Requested operation and application; event class for source selection | Clarify only unresolved operation/application or a business choice needed for a dependent lookup; defer derivable fields | Resolve create context and calculation before source/expression preparation; derive update context from the canonical target; check existing formulas after proposal resolution | All operations | resolve_formula_context |
| Business inputs | Formula name/code, result Number (N), Character (C) or Date (D), expression and optional description/Status | Use current operation metadata to identify required values; ask only for unresolved values and preserve omitted update fields | Status is optional; omitted expression on update preserves its stored value, while an explicit clear is blank | Create/update | resolve_formula_contract |
| New formula identity | Required FormulaCode matching [A-Z0-9_]{1,30} and nonblank Name of at most 80 characters after derivation; optional Status | Derive omitted code/name from the supplied identity counterpart or clear calculation purpose under ora_defaulting_rules.md; ask only if no meaningful valid identity can be formed. Never ask for Status as mandatory input. | Recheck application-wide matches when a proposed code/name/expression changes; do not create over a colliding identity | Create | resolve_formula_contract |
| Existing formula identity | Application, formula origin and formula code; REST FormulaId and verified event class | Stop incomplete or ambiguous selection | Never identify a formula by display name or code alone | Existing formula operations | find_accounting_formula |

## Validation Checks

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Datatype/status input | Map Number=N, Character=C, Date=D; require compatible branch results and preserve update datatype. For a new nonblank formula, include Active whether Status was supplied or omitted; disclose any change from a different supplied status during preparation, before core's final approval preview. Omit absent Status on updates. For a blank new formula, omit absent or Active Status and retain an explicitly supplied non-Active status. Never submit Active for a blank expression; disclose exclusion of supplied Active before normal core preview without a separate Status confirmation. Resolve any preserved existing Active/clear-expression conflict | Supplied or compared | resolve_formula_contract |
| FormulaCode format | Require [A-Z0-9_]{1,30}: first character may be uppercase letter, digit or underscore; remaining characters use the same set. Reject lowercase, spaces, empty values or more than 30 characters. Apply equally to supplied and derived codes; do not impose SourceCode's letter-first rule. | New formula identity; supplied code selection/validation | resolve_formula_contract |
| Formula name format | Require a nonblank Name of at most 80 characters on create after derivation and when changing it. No model first-character restriction or uppercase-code pattern applies; lowercase letters, spaces and digits are valid. Preserve supplied names and other characters supported by current metadata; do not invent a code-style name whitelist. Omitted updates preserve existing Name. | Create or name update | resolve_formula_contract |
| Technical shape | Verify fields, lengths, mutable-field support and loader mapping; use current accountingFormulas describe and registered loader attributes; reject any field not declared by both contracts | Mutation preparation | resolve_formula_contract |
| Source reference construction | Resolve the eligible source in context, quote its name and include returned qualifiers when complete. For accountingSourcesLOV/findFormulaSources entries, normalize explicitly null SourceOriginCode to S and preserve non-null values. If the attribute is absent, retain the quoted-name fallback for a uniquely resolved selection. This does not default stored FormulaOriginCode or formula ownership | FormulaString construction and captured-row validation | resolve_formula_sources |
| Operation classification | Resolve create/update/retrieve before source lookup. An update requires application, formula origin and code; name alone cannot select it | All requests | find_accounting_formula |
| Creation-only fields | Preserve application, formula code, event class and datatype on update; do not supply generated origin, ID or audit fields as business inputs | Update | resolve_formula_contract |
| Rate convention | Distinguish fractional rates from whole percentages. 0.12 needs no division by 100; 12 representing 12 percent needs division by 100. Ask when unclear before saving; do not introduce rounding | Rate calculations | resolve_formula_expression_inputs |
| Function and nested-reference checks | Validate verified function signatures, eligible nested definitions, datatype compatibility and absence of self-reference/cycles through the declared routes | Functions or nesting | resolve_formula_expression_inputs |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FORM.INPUT | step | 1 | validate_input | valid->FORM.LOOKUP;invalid->FORM.BLOCKED | none | stop | Validate supplied request shape and operation; resolve minimal lookup context and defer missing lookup-resolvable/defaultable fields |
