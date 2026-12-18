# Formula Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Initial input validation | Validate supplied request shape and minimal lookup context; defer lookup-resolvable/defaultable missing fields |
| 2 | Lookups and duplicate review | Resolve creation context, result datatype and calculation, sources and expression, then name/code/status; review all application matches and confirm distinct creation for unresolved matches before submission preparation |
| 3 | Formula policy | Check the defined ownership, datatype, function-signature, source, cycle and field rules |
| 4 | Execution readiness | Reconcile the prepared archive rows with the registered operation/fields and optional Status/blank-expression handling before core approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Existing formula mutation | Error | find_accounting_formula | Formula is seeded, ownership ambiguous or identity/class inconsistent | Modify customer-owned formulas only: canonical FormulaOriginCode C is customer/user-defined; S is Oracle-predefined and protected from update/deletion. Null, absent or other origin codes are unknown and block mutation. Resolve from the stored definition through find_accounting_formula; never infer ownership from SourceOriginCode defaults or the containing application. Eligible seeded formulas may be referenced | No |
| Reference identity | Error | resolve_formula_sources | Source selection is absent or ambiguous, or qualifiers differ from the resolved selection after the defined null-origin default | Resolve the eligible source in context and quote its name. For accountingSourcesLOV/findFormulaSources entries, treat explicitly null SourceOriginCode as S; preserve other qualifiers and non-null origins. If the attribute is absent, retain the uniquely resolved quoted-name fallback. Do not apply this default to stored FormulaOriginCode or ownership, or replace references with transaction values | Yes |
| Reference suitability | Error | resolve_formula_sources | Source is absent from the formula-eligible finder results or has an incompatible datatype | Validate selection and datatype against complete findFormulaSources results for the application/event class | No |
| Source reference construction | Error | resolve_formula_sources | Source name is unquoted or the captured reference disagrees with the resolved selection | Reconcile every prepared source reference with the unique eligible lookup result. Include application/type/origin qualifiers after applying null-to-S for findFormulaSources SourceOriginCode; an absent origin attribute retains the quoted-name fallback and is not a separate proof gate | Yes |
| Expression/functions | Error | resolve_formula_expression_inputs | Unsupported Formula syntax or wrong exact function name/argument count/order/datatype | Apply the syntax and verified signature tables below. Arguments may be compatible literals, resolved sources or nested expressions. Never introduce SQL, PL/SQL, CASE or familiar foreign-language functions | Yes |
| Result datatype | Error | resolve_formula_contract | Incompatible Number/Character/Date branches or an attempted update datatype change | Validate declared result type and compatible branches; preserve update datatype and creation-only fields. Boolean functions may appear only in conditions | Yes |
| Nesting | Error | find_formula_dependencies | Self-reference, cycle, ineligible nested selection, incompatible datatype or failed declared definition read | Resolve nested formulas in context, preserve their identities/datatypes and inspect referenced definitions for cycles. Fusion enforces other nesting restrictions during approved processing | No |
| Blank expression and Status | Error | resolve_formula_contract | Captured payload still contains Active with an effective blank expression, or an explicit clear would preserve an invalid existing Active state | Status is optional input. Require Active in the payload for a new nonblank formula whether supplied or omitted; disclose any change from a different supplied status during preparation, before core's final approval preview. Omit absent update Status. For a blank new formula, omit absent or Active Status and retain explicitly supplied non-Active status; disclose exclusion of supplied Active before preview. Do not silently substitute Inactive or add a mandatory Status question/separate confirmation for that exclusion. Follow core Data Loader's current preflight and approval contract, including its authorized exceptions. An omitted update expression preserves stored content; resolve a clear-expression/Active-state conflict rather than sending a known invalid request | Yes |
| Mutable field update | Error | resolve_formula_contract | Requested field immutable/read-only or unsupported by loader | Update only supported mutable fields such as name, description, expression and status. In reviewed REST metadata application, code, class and datatype are creation-only; origin and derived fields are read-only | No |
| Immutable-field change | Error | find_accounting_formula | Ordinary update changes a creation-only field | Treat as a separate replacement proposal with explicit approval; never silently delete/recreate or substitute identity | No |
| Deletion | Error | find_accounting_formula | Formula is not customer-owned, identity is unresolved or Fusion rejects deletion | Delete the resolved customer-owned formula through the approved Data Loader workflow. Enforce Fusion deletion restrictions during execution. Never remove dependent assignments/rules to force deletion | No |
| Rate units | Error | resolve_formula_expression_inputs | Fractional rate and whole-percent convention conflated or unclear | 0.12 needs no division by 100; 12 representing 12 percent needs division by 100. Confirm an unclear convention before saving; never apply rounding unless requested or defined | Yes |
| Dates | Error | resolve_formula_expression_inputs | A resolved Date source is converted to text contrary to the requested result | Preserve Date sources as Date expressions and preserve supplied date literals. Report parser rejection from approved Fusion processing | Yes |
| Meaning preservation | Error | resolve_formula_expression_inputs | Rewrite changes source, constant, operator, conditional, null behavior, datatype, rounding or evaluation meaning | Preserve supplied literal text and requested meaning; use parentheses for intended calculation order and do not add rounding or null-handling assumptions | No |
| Loader key mapping | Error | resolve_formula_contract | FormulaString registered as surrogate/local key, or generated FormulaId not aligned to REST PrimaryKey | Verify live key classifications before preview. FormulaString is expression content, not identity metadata; correct registration through its owning workflow before loading | No |
| Transport handling | Error | resolve_formula_contract | Logical expression was altered while constructing the loader source | Construct logical FormulaString first and use core loader serialization for registered fields; preserve literal source quotes and avoid manually adding encoding layers | Yes |

## Formula Syntax

| Element | Required Form | Validation |
|---|---|---|
| Source reference | "Source Name" with returned qualifiers | Resolve ApplicationShortName from each reference's SourceApplicationId using resolve_source_application_qualifier; include (ApplicationShortName,SourceTypeCode,OriginCode) when complete; findFormulaSources SourceOriginCode null becomes S. An absent origin attribute retains the uniquely resolved quoted-name fallback |
| Nested formula | "Nested Formula Name" with returned qualifiers | Resolve its eligible selection and canonical formula identity/datatype; include returned qualifiers when complete |
| Loan source example | "Original Balance"(LOAN,S,S) | User-confirmed Loan example, not universal default codes; resolve the actual reference application, source type and origin for each source |
| Character literal | 'COMMERCIAL' | Preserve supplied literal text; core loader handles source-file escaping and Fusion validates expression parsing |
| Numeric literal | 0.10 | No quotes; verify rate units and integer requirements separately |
| Conditional | IF condition THEN expression ELSE expression | Each branch must return a compatible selected result datatype; Boolean functions belong within the condition |
| Calculation order | Parenthesized subexpressions | Make the requested order explicit without changing null/rounding/evaluation semantics |

## Qualified FormulaString Example

The user-confirmed Loan expression qualifies both numeric sources. Use this
structure when the corresponding qualifiers are returned for the selected source;
never copy LOAN or S as universal defaults.

```text
Round(
  ("Original Balance"(LOAN,S,S) * "Interest Rate"(LOAN,S,S)) / 12,
  2
)
```

Resolve source selection in context before constructing FormulaString. Use
returned qualifiers, normalizing explicitly null SourceOriginCode from
findFormulaSources to S. Preserve non-null origins. If the origin attribute is
absent for a uniquely resolved eligible source, retain the quoted-name fallback.

## Verified Function Signatures

The user-supplied verified signatures below are the function design contract.
Match the exact name, argument count, argument order and datatypes. Integer arguments must be
integral; never silently truncate a Number. Result types must be compatible with
the selected formula datatype. Do not assume null or rounding behavior beyond the
requested and deployed definitions.

| Function | Ordered Arguments | Result | Usage |
|---|---|---|---|
| Round | Number, Integer | Number | Round only to the requested or explicitly defined precision |
| RoundUp | Number | Number | Preserve the exact one-argument signature |
| RoundDown | Number | Number | Preserve the exact one-argument signature |
| Power | Number, Number | Number | Preserve base then exponent order |
| YearNum | Date | Number | Date expression input |
| MonthNum | Date | Number | Date expression input |
| DayNum | Date | Number | Date expression input |
| FirstDayOfYear | Date | Date | Date expression result |
| LastDayOfYear | Date | Date | Date expression result |
| FirstDayOfMonth | Date | Date | Date expression result |
| LastDayOfMonth | Date | Date | Date expression result |
| AddMonth | Date, Integer | Date | Preserve date then integral month argument |
| Concatenate | Character, Character | Character | Exactly two compatible character arguments |
| Substring | Character, Integer, Integer | Character | Preserve character, start and length argument order |
| ToInteger | Character | Number | Require the exact Character input signature |
| ToText | Number | Character | Require the exact Number input signature |
| IsPositiveInteger | Character | Boolean | Use within a condition; complete formula must still return N, C or D |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_accounting_formula | Existing formula ownership and identity | Canonical formula identity and customer/seeded ownership | ora_reference_lookups.md |
| resolve_formula_sources | Reference selection and suitability | Eligible reference tuples and Formula-specific restrictions | ora_reference_lookups.md |
| resolve_formula_expression_inputs | Expression validation | Resolved inputs and supported Formula signatures | ora_reference_lookups.md |
| resolve_formula_contract | Datatype, status and field policy | Current operation, field, datatype/status and derived-field contract | ora_reference_lookups.md |
| find_formula_dependencies | Nested formula references | Eligible nested identities, referenced definitions, compatible datatypes and cycle checks | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FORM.DESIGN | decision | 5 | design_enforcement | compliant->FORM.GATE;blocked->FORM.BLOCKED | FORM.DUPLICATE | stop | Check customer ownership, eligible sources, datatype compatibility, verified function signatures, self-reference/cycles, immutable fields, registered keys and optional Status/blank-expression handling |
