# Standalone sales pool exclusion rules — input validation

## Request and Identity Rules

| Condition | Result | Applies When | Resolver |
| --- | --- | --- | --- |
| The template or current-data manifest identifies a different task | Reject the package. Match ObjectShortName to ORA_VRM_MANAGE_STANDALONE_SALES_POOL_EXCLUSION_RULES. Compare the source environment and release with the intended use. | All requests | |
| A package member, column, or row width differs from the same-task template | Report the offending member or row. Compare parsed CSV records including quoted fields and trailing blanks. | Package inspection | |
| The request names an exclusion rule without a unique query group and query | Ask for the group and rule in their original context. A context definition alone cannot identify the rule. | Existing-rule requests | |
| Criteria, intended change, or the requested target remain ambiguous | Return the missing business information and hold the entire batch. | Proposed rule changes | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSPE.INPUT | decision | 10 | validate_input | valid->SSPE.CONTEXT;invalid->RETURN_ISSUES | none | stop | Verify exact-task package and requested operation |
| SSPE.CONTEXT | decision | 20 | validate_input | resolved->SSPE.READY;missing->RETURN_ISSUES | SSPE.INPUT | stop | Compare the scoped package references |

## Workbook guidance

Resolve the field by BO and Field ID in [field-contracts.json](../references/field-contracts.json). Follow its required and updateability declarations, LOV role, return/display mapping, parent binds and linked rule IDs. Distinguish the 218 model occurrences from the eight CSV members and their columns. An editable model field alone supplies no CSV write permission.

Apply [rule-contracts.json](../references/rule-contracts.json) only at the declared validator stage with its guard satisfied. Evaluate typed nulls, empty values, exact strings, inversion and whole-value regex matching under their documented conditions. Validation at storage, transaction and downstream calculation stages requires separate evidence. Inspect native value-set/type guards and entity metadata in **Native Validator Semantics**.
