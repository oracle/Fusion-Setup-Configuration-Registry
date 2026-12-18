# Attribute Defaulting Rules Input Validation

Source: supplied ADM_fscr task guidance, rest-contract.md and condition-preflight.md. The supplied helpers are evidence, not installed runtime dependencies.

Validate intent before discovery. During preparation, select the contract by the artifact's exact registered business object; never apply flat rule fields to mapping-set sections. Rule context and RuleType remain business intent for dependency planning, not mapping-set columns. Validate typed conditions only for rule artifacts after source/value resolution.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent and target | Operation, environment and supported API version | Block dependent work | Distinguish browse, exact identity and mutation | All | |
| Create context | Application/target labels or exact EntityClass,Entity,EntityType,LevelCode,TargetAttribute | Ask for missing business intent, not discovery outputs | Resolve one eligible tuple | Create | resolve_target |
| Existing identity | AttributeRuleId or complete context,target,Priority | Block identity-dependent work | Resolve one rule; natural key is diagnostic, not a proven loader key | attributeDerivationRules update/delete/exact read | resolve_rule |
| Mapping identity | Exact set and applicable flavor/value identity from lookup and generated key metadata | Block identity-dependent work | Resolve existing hierarchy; verify loader keys separately before preparing additions | attributeDerivationMappingSets existing-set change | resolve_mapping_set |
| Branch | Copy: source table and attribute. Constant: valid target value or ID. Mapping: compatible ADM mapping set. | Ask for the missing branch input | Apply the context-specific type policy and validate one branch. | Create/update | resolve_rule_type_status |
| Condition intent | Every predicate, operand, connector, grouping or explicit clear | Report ambiguity without dropping predicates | Resolve sources/types/values; omitted update Condition preserves state | Changed Condition | resolve_source |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Artifact contract | Select attributeDerivationRules or attributeDerivationMappingSets from the captured artifact and registered metadata. Reject an unknown object or mixed object contract; validate each section against its own schema | Artifact | verify_attribute_derivation_contract |
| Flat fields | Use the flat AttributeRuleId/context/Priority/RuleType/value/StatusCode/Condition contract. Omit generated ID on create; SourceAttributeCode is derived. Reject mapping-set children and unsupported fields, including ApplicationId, AmbContextCode or Description | attributeDerivationRules artifact | verify_attribute_derivation_contract |
| Mapping-set fields | Validate parent, FunAdmMappingSetInput, FunAdmMappingSetFlavor and FunAdmMappingSetValues sections against generated Data Loader metadata and deployed describe. ApplicationId, Description and child sections are accepted only where that object/section contract permits; never flatten them into a rule row | attributeDerivationMappingSets artifact | verify_attribute_derivation_contract |
| Mapping-set create columns | Include supported required fields and loader controls for each section; omit read-only fields and generated IDs on new rows unless the loader contract explicitly requires them. Preserve required parent-child references | attributeDerivationMappingSets create artifact | verify_attribute_derivation_contract |
| Mapping source type | SourceTypeCode must be exactly S after applying the task default; reject any explicitly supplied different value | Mapping input artifact | |
| Mapping-value additions | Require verified existing parent/flavor keys, child-row identity and append encoding from generated loader metadata. Preserve existing sections/values; unproven append behavior blocks preparation | attributeDerivationMappingSets missing-value additions | verify_attribute_derivation_contract |
| RuleType | Copy=ORA_COPY; Constant=ORA_CONSTANT; Mapping Set=ORA_MAPPING_SET. Select one branch under entity-class policy; reads/deletes need no value branch unless their scope requires it | Branch selection | resolve_rule_type_status |
| Priority | Positive integer within live bounds and signed Java integer range; apply default policy only when omitted. Reject occupied/invalid explicit values | Create/priority update | resolve_priority |
| StatusCode | Validate A=active or I=inactive; apply create default or preserve omitted update value | Create/update | resolve_rule_type_status |
| Copy fields | SourceTableName and SourceAttribute must be one eligible compatible physical pair | Copy | resolve_source |
| Constant inputs | Distinguish display, code and persisted ID; preserve leading zeroes. If both value fields are supplied, resolve them to one member | Constant | resolve_constant |
| Create columns | Include needed supported fields and loader controls. Physically omit unused optional/read-only columns and unused TargetValue; blank is not omission | attributeDerivationRules create artifact | verify_attribute_derivation_contract |
| Update omissions/clear | Omitted fields preserve state. Blank/null Condition clears all conditions only with explicit intent, a before-image and proven encoding. Do not infer other blank/null semantics | attributeDerivationRules update artifact | resolve_rule |
| Condition checks | Validate the full changed expression, including operands, types, connectors and grouping. Keep the scoped unconditional marker exemption. | Changed expression | |
| Artifact meaning | Compare prepared archive rows, fields, section relationships and defaults with intent under the selected object's contract; prevent finder-escape leakage | Artifact | |
| Rule condition meaning | Compare the captured scalar/AST with the complete intended expression; keep real quotes and use singular Condition | attributeDerivationRules condition artifact | |
| Mapping values | Require one value per proven input position, output in the receiving representation and valid field lengths; preserve leading zeroes | Mapping-set artifact | |
| Mapping dates | After applying the declared new-row defaults, require YYYY-MM-DD calendar dates and start not exceeding end. Preserve explicit dates and omitted update dates; check prepared archive text, not Excel display alone | Mapping-value dates | |
| Unconditional encoding | Distinguish omitted, empty, null and exact No conditions found. from expression input. Classify the exact compatibility marker under the defaults/design rules; do not parse it as a predicate or apply it to omitted update fields | Condition artifact | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Selected artifact contract not yet retrieved | Verify | Discover the selected object and applicable section contracts; registration alone does not prove artifact shape or append encoding | verify_attribute_derivation_contract |
| Changed expression Condition | Verify | Exclude only a proven unconditional compatibility marker; otherwise resolve operands, pass typed preflight, then validate the entire expression | validate_condition |
| Read-only browse | Satisfied when scoped read succeeds | Return rows/continuation; skip mutation-only prerequisites | resolve_rule |

## Typed Condition Preflight

Evaluate these rules against the complete AST and resolved source map. The supplied condition_preflight.py is optional source evidence. Return all issues with paths; any failure produces ready=false and Condition=null. These checks do not prove live identity, membership or API acceptance.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Sources | Require unique exact names and datatypes in the selected context. Reject empty names, double quotes and CR/LF | Every source | |
| Shape | Group fields are exactly connector,conditions; require And/Or and at least two children. Predicate fields are source,operator,value,value_source; reject unknown/missing fields | Entire AST | |
| Arity | Is null/Is not null have no RHS; other comparisons need exactly one literal or value_source. RHS sources must resolve with matching datatypes | Every predicate | |
| Operators/types | Allow = and != for compatible C/N; ordered <,>,<=,>= only for N. Other datatypes permit null tests only until a comparison recipe is proven. Reject SQL/functions, LIKE,IN,BETWEEN,NOT and regex | Every predicate | |
| Numeric literals | Accept optional sign and decimal digits within -9223372036854775808 through 9223372036854775807. Reject booleans, decimals, display labels and other non-string/non-integer literals; CHECK_SMM against N is Type mismatch even if a defective create accepts it | Numeric comparisons | |
| Literal safety | Require canonical nonempty text/integer without outer whitespace. Reject apostrophes, quotes, ampersands, carets, parentheses, newlines and recognized operator/null-test prefixes; do not invent escaping or normalization | Literals | |
| Grouping | Preserve connector order. No redundant outer group; permit one immediate subgroup layer, parenthesized. Block deeper or ambiguous mixed grouping | Groups | |
| Rendering | Double-quote exact source names; leave constants unquoted, including spaces; emit connectors as single-quoted 'And' or 'Or', never double-quoted "And" or "Or". Connector apostrophes are syntax, not literal content. Send no partial expression when checks fail | Complete valid AST | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ADR.VALIDATE_INPUT | decision | 10 | validate_input | valid->ADR.RESOLVE_REFERENCES;invalid->ADR.HANDLE_ERROR | none | stop | Validate intent before discovery; preserve all requested fields. During preparation select the exact artifact object and apply only its rule or mapping-set section contract |
| ADR.SELECT_VALUE_BRANCH | decision | 25 | evaluate_result | copy->ADR.RESOLVE_COPY;constant->ADR.RESOLVE_CONSTANT;mapping_set->ADR.RESOLVE_MAPPING_SET;not_required->ADR.VALIDATE_ENTERPRISE_VALUES;blocked->ADR.HANDLE_ERROR | ADR.RESOLVE_REFERENCES | stop | Apply entity-class policy to requested/retained/preferred type; not_required only for scoped reads/deletes |
| ADR.CONDITION_PREFLIGHT | decision | 50 | validate_input | ready->ADR.VALIDATE_CONDITION;blocked->ADR.HANDLE_ERROR | ADR.VALIDATE_BOUND_VALUES | stop | Check changed nonempty Condition; preserve verified omitted/clear/unconditional intent |
