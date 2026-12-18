# Manage Account Rules Defaulting Rules

## Source Precedence

| Sequence | Source | Use |
|---|---|---|
| 1 | Live registered accountingSetupAccountRules metadata and generated template | Resolve hierarchy, attributes, lengths, keys, operation support, and accepted loader shape |
| 2 | Exact existing accountingSetupAccountRules parent and registered child REST state | Preserve unchanged values, obtain server identifiers, compare desired state, and verify mutations |
| 3 | Supported read-only target REST and LOV resources | Resolve application, referenced rules, mapping sets, sources, COA, value sets, account combinations, and other context-specific technical values |
| 4 | Deterministic defaults explicitly defined by this skill | Fill only omitted fields under the stated create or update condition; disclose every generated value in preview |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| RestAction | POST | Requested operation is create | No |  |
| RestAction | PATCH | Requested operation is update | No |  |
| RestAction | DELETE | Requested operation is delete | No |  |
| ApplicationId | Exact eligible ID returned for ApplicationName | Parent POST and flow context has no ApplicationId | No | resolve_subledger_application |
| Name | Humanized supplied code, or a descriptive name using same-application Account Rule patterns and the requested rule context; automatically disambiguate generated names | Parent POST omits Name; finish before final required-field validation and artifact generation | No | resolve_account_rule_create_naming |
| SegmentRuleCode | Normalized supplied Name, or a context-based code following the same-application Account Rule pattern; add or increment a suffix until unused | Parent POST omits SegmentRuleCode; finish before final required-field validation and artifact generation | No | resolve_account_rule_create_naming |
| Description | Blank or omitted | Parent POST omits Description | No |  |
| FlexfieldAssignModeCode | Proposed A (Account Combination) | Parent POST omits Rule Type and no supported flow explicitly selects S or V; require explicit confirmation before preview or mutation | Yes |  |
| EnabledFlag | Y | Parent POST and user omits enabled state; apply before required-field validation and show as a generated default in the protected core preflight/preview artifacts | No |  |
| EnabledFlag | Preserve its semantic Boolean state from REST GET and omit it from the mutation when the live template permits; if the loader requires it, translate true to Y or false to N | Parent PATCH omits enabled state | No | find_account_rule_by_key |
| SegmentRuleTypeCode | C | Parent POST under this Account Rules creation route | No |  |
| SegmentRuleTypeCode | Preserve the verified existing C | Parent PATCH under this Account Rules update route; omit only when the live template permits omission of the immutable identity field | No | find_account_rule_by_key |
| SegmentRuleId | Blank | Parent POST only | No |  |
| SegmentRuleId | Blank when the child is paired with a new parent through the registered matching ApplicationId + SegmentRuleCode alternative key; otherwise the exact server-assigned value returned by the verified existing-parent lookup | Child POST | No | find_account_rule_by_key |
| SegmentRuleDetailId | Blank | Child POST | No |  |
| SegmentRuleSequence | 1 | The first and only new child omits sequence | Yes |  |
| AccountingCOAId | Null or omitted | FlexfieldAssignModeCode is A and no accounting COA was selected | No |  |
| AccountingCOAId | Exact selected StructureInstanceNumber | FlexfieldAssignModeCode is A and an accounting COA was selected | No | resolve_chart_of_accounts |
| TransactionCOAId | Null or omitted | Parent POST, including when AccountingCOAId is populated | No |  |
| TransactionCOAId | Exact value from the existing parent REST GET, emitted only when the live template requires it | Parent PATCH | No | find_account_rule_by_key |
| FlexfieldSegmentCode and FlexValueSetId | Null or omitted | FlexfieldAssignModeCode is A and no accounting COA was selected | No |  |
| FlexfieldSegmentCode and FlexValueSetId | Exact Account Rule header-context values | FlexfieldAssignModeCode is A, an accounting COA was selected, and live Data Loader metadata, an existing Account Rule REST GET, or supported read-only REST metadata supplies these fields | No | resolve_chart_of_accounts |
| FlexfieldSegmentCode | `SEGMENT{n}` derived from the selected field's positive integer FND_ACFF_SegSeqNo | FlexfieldAssignModeCode is S with an exact COA and segment label; preserve an existing value only for an unchanged assignment during an unrelated PATCH | No | resolve_segment_structure_instance |
| FlexValueSetId | Exact resolved value-set ID | FlexfieldAssignModeCode is V | No | resolve_value_set |
| ValueSourceTypeCode | Y | ValueTypeCode is S and the exact resolved ValueSourceApplicationId is 602 | No | resolve_accounting_value_source |
| ValueSourceTypeCode | S | ValueTypeCode is S and the exact resolved ValueSourceApplicationId is not 602 | No | resolve_accounting_value_source |
| ValueSourceOriginCode | Preserve only from the exact existing detail REST GET on PATCH; otherwise omit or null | ValueTypeCode is S | No | resolve_accounting_value_source |
| Condition source segment | `All` | A Conditions operand resolves to a flexfield-backed source and the caller omits the segment or supplies it as blank | No | resolve_condition_source |
| ValueSourceApplicationId | Returned accountingFormulas ApplicationId | New/changed Formula in mode S/V after resolve_formula proves equality with the containing rule application | No; reject conflicting input | resolve_formula |
| ValueSourceCode | Returned accountingFormulas FormulaCode | New/changed Formula after unique definition resolution; never FormulaId | No; reject conflicting input | resolve_formula |
| ValueSourceTypeCode | F, the deterministic Formula discriminator | New/changed ValueTypeCode F detail in mode S/V after unique accountingFormulas resolution; not a returned accountingFormulas field | No; reject conflicting input | resolve_formula |
| ValueSourceOriginCode | Returned accountingFormulas FormulaOriginCode C | New/changed Formula in mode S/V after the definition proves custom origin C; never fill C to repair absent or different origin | No; reject conflicting input | resolve_formula |
| ValueConstant | Null or omitted | ValueTypeCode is C and FlexfieldAssignModeCode is A | No | resolve_account_rule_constant |
| ValueCodeCombinationId | Null or omitted | ValueTypeCode is C and FlexfieldAssignModeCode is S or V | No | resolve_account_rule_constant |
| Optional mutable parent attributes | Null | AccountingCOAId, FlexfieldSegmentCode, or FlexValueSetId does not apply to the selected rule context | Yes |  |
| Non-applicable child value fields | Omitted; explicit null is accepted when retained by the source payload | The field does not belong to the selected ValueTypeCode field group | No |  |
| InputSourceApplicationId, InputSourceTypeCode, and InputSourceCode | Omit from POST, PATCH, and DELETE artifacts when possible; otherwise leave the loader cells blank. Never preserve, default, populate, or submit a nonblank value | ValueTypeCode is M | Yes |  |
| SourceRefTableName and SourceRef001 through SourceRef010 | Omitted | Always unless an approved reconciliation design explicitly supplies them | No |  |

Do not default ValueTypeCode, source codes, source origin, mapping-set codes, constants, referenced-rule identities, `FlexValueSetId`, or the child parent key. Do not change a Source DatatypeCode to imitate value-set storage datatype. Assignment acceptance does not default Conditions datatype; only positive same-source backing evidence permits the documented effective-character override. The condition-source `All` default applies only after the selected source is proven flexfield-backed and only when its condition segment is omitted or blank. Record that decision as `defaulted-All` in the operand receipt and require the receipt's base and final token to contain `."All"`; source lookup success alone does not prove the default reached the proposed expression. Preserve and exactly resolve a nonblank explicit condition segment; never replace an invalid or unresolved explicit segment with `All`. Do not apply this default to an ordinary condition source, an Account Rule header segment, or a Rule Detail Source segment. For a COA-backed Segment Rule, derive `FlexfieldSegmentCode` only as `SEGMENT{n}` from the resolved field's positive integer `FND_ACFF_SegSeqNo`; semantic qualifiers such as `GL_BALANCING` identify the field but are never emitted as the parent code. A generated Name or SegmentRuleCode needs no separate confirmation; resolve it through the create naming defaults and disclose it in the protected core preflight/preview artifacts. For a same-artifact create, copy the final validated parent ApplicationId and SegmentRuleCode exactly into each child only after live Data Loader metadata verifies that alternative user key. Never infer TransactionCOAId from AccountingCOAId or caller input: omit or null it on POST and preserve it unchanged from the existing parent REST GET on PATCH. Never invent SegmentRuleId, copy it from another environment, use SourceRef fields to replace it, or carry a non-null field from a different ValueTypeCode field group. For a Mapping Set detail, `ValueMappingSetCode` is the only applicable derivation field; do not copy or preserve InputSource fields from metadata or existing detail state.

Do not use defaults to implement an assignment-context PATCH. Omission of `FlexfieldAssignModeCode` on PATCH means preserve the current mode. Before changing it, run the exact registered-child existence query with limit 1. One returned child blocks immediately; an empty result permits the later checks only when the response authoritatively proves completion. If children exist, delete them through a separate approved operation and repeat the existence check before a later Rule Type PATCH. For other context-field changes that retain the current mode, derive the proposed final parent state explicitly, retrieve every existing detail, and re-resolve all retained and changed details before clearing or replacing any COA, segment, value-set, `ValueConstant`, or `ValueCodeCombinationId` field.

Only omitted `Name` and `SegmentRuleCode` participate in create naming. `Description` is not a naming output: preserve it exactly when supplied; when omitted, keep it blank or omitted and never synthesize it from purpose, conditions, mapping sets, or derivation details.

## Create Naming Examples

These synthetic cases apply the naming resolver; live uniqueness checks still precede preview.

`Description` remains blank or omitted when it was not supplied, including when both `Name` and `SegmentRuleCode` are generated.

| Input or Existing State | Expected Create Behavior |
|---|---|
| Name and code omitted; relevant application rules show a clear prefix and numeric sequence | Derive a descriptive name and next code candidate from that convention, then prove both generated values unused |
| Name supplied, code omitted; normalized code and its _2 variant already exist | Preserve Name; check _3 and continue incrementing if occupied, without asking for a code |
| Code supplied, Name omitted | Preserve the exact supplied code and its normal duplicate gate; humanize a Name and disambiguate only the generated Name |
| Both omitted; no rules or mixed naming conventions | Use application and requested rule context as a descriptive fallback, then perform the same uniqueness checks |
| Generated base is 30 characters and occupied | Shorten only the generated stem to reserve suffix space, then verify the resulting code is unused and still within 30 characters |
| Two unnamed creates in one batch produce the same base | Reserve the first candidate and assign the next unused candidate to the second, copying each final code to its own children |
| An occupied generated candidate has identical detail values | Continue to a new unused code for the requested create; do not treat that candidate as Already Present |
| A uniqueness lookup fails or has incomplete pagination | Report the lookup failure; do not claim a generated code is available |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AR.APPLY_DEFAULTS | step | 40 | apply_default | applied->AR.ENFORCE_DESIGN;blocked->AR.HANDLE_ERROR | AR.CHECK_DEPENDENCIES | stop | After dependencies are ready and before design enforcement |
