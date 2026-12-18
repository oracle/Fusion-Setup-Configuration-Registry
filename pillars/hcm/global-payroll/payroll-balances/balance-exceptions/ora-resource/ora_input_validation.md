# Balance Exceptions input validation

Use this guidance only for Balance Exceptions (PAY_MANAGE_BALANCE_EXCEPTIONS).
It validates task-level FSM work and the read-only lookup routes explicitly
selected in ora_reference_lookups.md. Creation stays with FSM/Data Loader.

Select `check_only` or `create` from user intent. For `check_only`, require only
the exact exception name and LDG context, then use
`check_balance_exception_exists`; skip create-only definition, variance, balance,
and FSM artifact requirements below. The Redwood existence GET is explicitly
selected in `ora_reference_lookups.md` and needs no HAR or runtime context.
For `create`, apply the mandatory business-input gate and name-length gate below before package creation or
creation-only live lookups, then validate the remaining business fields locally
and check for a
duplicate before new-exception LOV resolution or artifact preparation.

## Mandatory Business-Input Gate

Before declaring a create request complete, account for every applicable
required business field below. Retain its provenance in task validation context:
user-provided in this request or its follow-up conversation, explicitly confirmed
by the user, unambiguously expressed in natural language, resolved from a supplied
selection, or a documented conditional default. Do not persist credentials or
copy raw conversation text into project evidence.

- Require the exception name, LDG, exactly one source balance selection,
  Comparison Type, Variance Type, Operator, Severity Level, and the applicable
  conditional values. A source balance name requires its Dimension; a supplied
  DefinedBalanceId already identifies a dimension, subject to compatibility
  verification. A balance-group selection does not require a separate Dimension.
- Ask for all missing business choices in one concise message, retaining values
  already supplied. Do not ask users for internal IDs when display names suffice.
  If the selected comparison or variance introduces further conditional inputs,
  ask for those after the selection is known.
- Natural-language input may supply values unambiguously: `Gross Pay exceeds
  1000 USD` specifies Gross Pay, Amount, greater than, and value 1000. It does
  not specify Comparison Type, Dimension, or Severity. With name and LDG already
  provided, ask: `Please provide Comparison Type, Dimension for Gross Pay, and
  Severity Level.` Do not declare that request complete or choose Current run
  and Severity 1 on the user's behalf.
- Templates and existing records establish schema and reference validity only.
  Never copy their business settings into an incomplete request. A unique LOV
  option does not establish user intent. Do not inherit choices from an unrelated
  request. Explicitly selected source IDs may be resolved into their associated
  names and dimensions without asking the user to repeat the same selection.
- Comparison Type, Dimension, Variance Type, Operator, Severity Level, and
  conditional formula/target choices have no implicit business defaults here.
  Only use the documented conditional defaults in `ora_defaulting_rules.md`
  after the prerequisite user selection is established. Do not overwrite
  explicit values or substitute a default for missing user intent.
- Missing or unsupported-provenance choices make `BE.VALIDATE_INPUT` return
  `invalid` and route to `BE.RETURN_ISSUES`. Stop before creation-only reference
  resolution, package preparation, load approval, upload, or submission. A later
  generic upload approval does not retroactively validate invented choices.
- For supplied native FSM sources, validate captured values and conditional
  completeness through Task Hook; a user-supplied populated file is explicit
  input. For assistant-generated sources, retain the mapping to the user's
  selections or allowed defaults. Do not reread a live session's source files.
- Keep `check_only` requests limited to exact name and LDG; creation-only
  missing fields must not block an existence query.

Validation scenarios: name/LDG only; the natural-language example above; each
missing business field separately; amount/percent without Variance Value;
formula without formula selection; target-balance variance without target
balance/dimension; comparison requiring an entered Comparison Value; complete
requests; prior explicit follow-up choices; unrelated previous request values;
and input completed from a template rather than user choices. Zero is a valid
numeric value when otherwise allowed and must not be treated as missing.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Legislative data group context | LegislativeDataGroupId or LegislativeDataGroupName | Stop with a field-specific missing LDG error | Supply an LDG ID, or provide a name for exact target-pod resolution | Always | resolve_ldg_by_exact_name |
| Balance to evaluate | Exactly one of BalanceGroupId, DefinedBalanceId, exact BalanceName plus DimensionName, or exact BalanceGroupName | Stop with a field-specific balance-selection error | Select one source; named sources require read-only target-pod resolution before FSM preparation | Always |  |
| Core exception definition | BalExceptionName, ComparisonType, VarianceType, VarianceOperator, SeverityLevel | Stop with the missing field names | Supply values valid for the selected LDG and comparison context | Always |  |
| Amount or percent variance | VarianceValue | Stop with a variance-value error | Supply a numeric value | VarianceType is A or P |  |
| Formula variance | FormulaId or exact FormulaName | Stop with a formula error | Resolve the Balance Exception formula before artifact preparation | VarianceType is F | resolve_formula_id |
| Target-balance variance | TargetBalanceTypeId and TargetDefinedBalanceId, or exact target balance and dimension names | Stop with a target-balance error | Verify the configured-only target LOVs in the active workflow before resolving names | VarianceType is B |  |
| FSM movement artifact | Source or target task-level template ZIP, intended operation, immutable ZIP hash | Stop before preview or import | Generate and inspect the task-level template export, then prepare and hash the import artifact | Export or import is requested | verify_balance_exception_fsm_template |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Both BalanceGroupId and DefinedBalanceId are supplied | Invalid | Reject the request; retain only the intended source selection |  |
| Neither ID is supplied, but exact BalanceName and DimensionName are supplied | Lookup | Resolve the balance type, then its defined balance ID in the selected LDG and comparison context | resolve_defined_balance_id |
| Neither ID is supplied, but exact BalanceGroupName is supplied | Lookup | Resolve the group ID in the selected LDG and comparison context | resolve_balance_group_id |
| Neither ID nor a complete named source selection is supplied | Invalid | Request exactly one balance-selection alternative |  |
| A defined balance is supplied | Verify | Confirm its dimension is available for the selected balance type and comparison type | resolve_defined_balance_id |
| A balance variance is supplied | Verify | Confirm the comparison choice and target references through the configured-only target LOVs after live contract verification | resolve_target_defined_balance_id |
| A comparison type label is supplied | Lookup | Resolve it from the drawer-specific options, not the broad initial lookup | resolve_comparison_type_code |
| A variance type label or code is supplied | Lookup | Resolve it after comparison type and optional group selection | resolve_variance_type_code |
| A variance operator label or code is supplied | Lookup | Resolve it for the selected comparison type | resolve_variance_operator_code |
| A severity label or code is supplied | Lookup | Resolve it from the severity lookup | resolve_severity_level_code |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Balance Exception Name is nonblank | Reject missing, non-text, empty, or whitespace-only values | Create or import |  |
| Balance Exception Name is at most 80 characters | Reject values longer than 80 characters before package creation; report the actual length and maximum and request a corrected name | Create or import |  |
| Comparison Value is present | Require it for MAN; use fixed comparison values only after target-pod evidence confirms them | Comparison type requires a value |  |
| Formula return contract | Reject a formula that has input variables or lacks REFERENCE_VALUE and REFERENCE_INFO | Formula variance |  |
| Identifier preservation | Retain BalExceptionId and every selected LOV ID or code with its display value; use Unresolved (ID/Code: value) when display resolution is unavailable | Reading or displaying a record |  |

## Name-Length Gate

Bug 40098395 supplies an 85-character name that passed skill validation. Enforce
the 80-character application limit as a blocking skill rule even when the FSM
template contains only headers or import status reports success.

- Validate the exact supplied name, including spaces; do not trim, truncate,
  normalize, or rename it to make it pass. Count Unicode code points, not UTF-8
  bytes (Python `len(name)` or JavaScript `Array.from(name).length`). This is the
  skill counting convention; it does not assert backend byte or UTF-16 semantics.
- Apply the gate to `BalExceptionName` and any populated `BaseBalExceptionName`
  used to create the exception. For native FSM inputs, validate the captured
  parent and translation name values through Task Hook before approval; identify
  the member, row, and field for each invalid value. Do not reread session sources.
- An overlength name makes `BE.VALIDATE_INPUT` return `invalid` and route to
  `BE.RETURN_ISSUES`. Do not report validation passed, prepare a new import
  package, request load approval, upload, or submit until the user corrects it.
- Use actionable guidance: `Balance Exception Name contains 85 characters. The
  maximum is 80. Please provide a name of 80 characters or fewer.` Substitute
  the measured length. Never silently shorten the name.
- For `check_only`, preserve the exact search text and existing lookup contract;
  do not apply a creation-length rejection to an existence query.

Validation examples: 79 and 80 ASCII characters pass the length gate; 81 and
the bug's 85-character name fail; blank names fail. Include a Unicode name to
verify the stated counting convention. Passing length alone does not establish
that the remaining business fields or import contract are valid.

## FSM Import Scope Gate

Lookup context and import scope have different requirements. Reference GETs
use the verified LDG and its legislation together. That lookup legislation is
not an instruction to populate the FSM row's LegislationCode.

For an assistant-prepared LDG-scoped create, retain the selected
LegislativeDataGroupName and/or LegislativeDataGroupId and leave LegislationCode
blank in PAY_EXCEPTION_REPORT.csv. Keep the legislation in lookup evidence and
finder bindings only; do not serialize a lookup-result dictionary directly into
the import row. Preserve the template column, with an empty cell.

For supplied native sources, reject conflicting values rather than silently
clearing either user's field. Report the member, data-row number, conflicting
field names, and correction. Source changes require a fresh Data Loader session
and approval.

BE.VALIDATE_INPUT owns this check. During Task Hook evaluation, inspect every
PAY_EXCEPTION_REPORT.csv parent row from the session's captured nativeSources;
do not reopen source files. A value is populated when it is non-null and its
text is nonempty after whitespace trimming. An LDG is populated when either
LegislativeDataGroupName or LegislativeDataGroupId is populated. Name and ID
together represent one LDG scope and are not a conflict with each other.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| LegislationCode and either LDG field are populated in the same parent row | Invalid; identify the member and data row, return BE.RETURN_ISSUES, and report ora_input_validation.md as blocked with an error issue; no approval preview, upload, or initiation | Create/import parent rows, including native FSM ZIPs |  |
| Selected LDG with a blank LegislationCode cell | Pass this scope-exclusivity check; continue remaining field, reference, and package validation | LDG-scoped create/import parent rows |  |
| LegislationCode without either LDG field | Scope exclusivity alone passes; the current LDG-specific creation workflow still requires its verified LDG prerequisite and must not infer a legislation-wide creation route | Create/import parent rows |  |
| Both values exist only in lookup context | Retain both for declared GET finders; do not flag lookup evidence as an invalid import row | Reference resolution |  |

One invalid row blocks the whole pending load; do not drop that row or infer an
automatic correction. An absent LDG, invalid identifier, blank exception name,
or other missing required field remains subject to its existing gate. A blank
template or successfully resolved references do not prove import-row validity.

Evidence: the target FSM BalanceExceptionMigration service on revision
11.13.27.01.0 rejected a parent row containing both scope types with
PAY_HPCM_LEGCODE_LDG_MAND: "Enter a legislation code or a legislative data group,
but not both." This is observed task-specific server validation, not a claim
that every Fusion setup object has the same constraint. This gate addresses the
observed scope conflict; passing it does not establish a successful import.

### FSM Import Scope Evaluation Scenarios

These synthetic cases exercise the assisted Task Hook rule above. They are
review fixtures, not an executable validator or permission to call Fusion.
Evaluate the captured parent CSV rows, not a lookup result or a reopened source
file. Unless stated otherwise, all other inputs and prerequisites are valid.
The cases are included here so they are available with the shipped resource.

| Scenario | Captured input/evidence | Expected outcome |
|---|---|---|
| LDG name and legislation | Name Example LDG, blank ID, LegislationCode US | BE.VALIDATE_INPUT returns invalid and routes to BE.RETURN_ISSUES; input resource blocked with error; no approval preview |
| LDG ID and legislation | Blank name, ID 12345, LegislationCode US | Same block; checking only the name is insufficient |
| LDG name, ID and legislation | Name Example LDG, ID 12345, LegislationCode US | Same block; identify all conflicting fields in the row |
| Valid name scope | Name Example LDG, blank ID and LegislationCode | Pass exclusivity; existing exact LDG resolution still required |
| Valid ID scope | ID 12345, blank name and LegislationCode | Pass exclusivity; existing ID verification still required |
| Valid name and ID | Name Example LDG, ID 12345, blank LegislationCode | Pass exclusivity; name/ID consistency still required |
| Whitespace-only legislation | Valid LDG, LegislationCode containing spaces | Treat legislation as blank for this check; preserve normal source validation |
| Padded populated legislation | Valid LDG, LegislationCode US surrounded by spaces | Block; surrounding whitespace does not hide the conflict |
| Lookup context has both | Lookup evidence has LDG 12345 and legislation US; captured CSV has LDG 12345 and blank LegislationCode | Pass exclusivity; keep both finder parameters and keep CSV legislation blank |
| Supplied conflicting native source | User-supplied ZIP parent row contains LDG and legislation | Block with member, data-row number and field names; do not silently change the supplied source |
| Mixed batch | First parent row valid, second has LDG and legislation | Block entire preview; report data row 2; do not omit the invalid row |
| No scope | Blank LDG name, LDG ID and legislation | Existing missing-LDG gate blocks; do not mistake absence of a conflict for valid input |
| Legislation only | LegislationCode US, blank LDG name and ID | Exclusivity passes, but current LDG-specific workflow remains blocked on missing verified LDG |
| Invalid nonblank ID | ID 0 and LegislationCode US | Scope conflict blocks; identifier validity also fails independently |
| Check-only | Verified lookup context has LDG and legislation, no create/import row | Import gate not applicable; preserve the declared read-only workflow |
| Correction after preview | Previously conflicting row changed to LDG-only | Cancel stale session; validate captured corrected source and obtain fresh approval; do not reuse prior approval |

For each blocked case, require an ora_input_validation.md rule result with
status blocked, an error issue naming the row/fields, and no approval preview.
For valid scope cases, continue all existing input, lookup, design and approval
gates; scope validity alone is not a passing import or proof of creation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BE.VALIDATE_INPUT | step | 10 | validate_input | valid->BE.CHECK_DEPENDENCIES;invalid->BE.RETURN_ISSUES | none | stop | A Balance Exceptions request or captured create/import source is evaluated; include the FSM Import Scope Gate for every parent row |
