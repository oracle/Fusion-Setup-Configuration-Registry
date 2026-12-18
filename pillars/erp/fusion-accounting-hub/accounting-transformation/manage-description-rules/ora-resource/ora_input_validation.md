# Manage Description Rules Input Validation

Use the Description Rules REST model for rules, priorities, and details. Conditions is one priority string, not a child collection. The attached REST preparation review supplies source-level behavior; confirm deployment before execution.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent and target | Environment, operation, rule/priority/detail scope | Block | Request the missing target or operation | Always |  |
| Search scope | Application, exact key, or bounded criteria | Block ambiguous result claims | Resolve named application and complete pagination | Browse or get | resolve_application |
| Rule identity | Verified DescriptionRuleId or exact application/context/type/code | Block | Read the exact parent and retain its returned ID | Update or delete any level | find_description_rule |
| New rule | ApplicationId plus an explicit Name, an explicit code, or clear business intent; expected DescriptionRuleTypeCode C | Block when neither explicit identity nor meaningful intent is available | Resolve application, derive only missing Name/code before final field validation and source finder calls, then verify C on readback | Create rule | resolve_description_rule_create_naming |
| New priority | Verified parent and positive integral UserSequence | Block | Use returned parent and unique sibling sequence | Create priority | find_description_rule |
| New detail | Verified priority, unique positive sibling UserSequence, and literal or exact source tuple | Block | Resolve the detail value before preview. | Create detail | resolve_description_value_type |
| Changed condition | Exact priority and full intended Conditions expression or explicit clear | Block ambiguous edit | Resolve known operands and supported syntax | Replace or clear Conditions | resolve_condition_sources_operators |
| Runtime route | Current REST metadata; Data Loader registration if selected | Block execution | Confirm target operation, fields, keys, children and privileges | Before submission | resolve_task_contract |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| DescriptionRuleCode | Require final exact [A-Z0-9_ ]{1,30}; preserve an explicit code, including internal spaces; generated code and suffix together must fit 30 | Create | resolve_description_rule_create_naming |
| Name and Description | Require final Name up to 80; Description is optional up to 240; preserve supplied Description and check Name uniqueness in application/DEFAULT/C | Create or change | find_description_rule |
| Missing create identity | Derive only omitted Name/code from clear business intent or the explicit counterpart; finish uniqueness checks before source finder binds | Create with omitted Name or code | resolve_description_rule_create_naming |
| ApplicationId and code | Both are insert-only; reject a PATCH that changes either | Update |  |
| EnabledFlag | REST uses boolean true/false; do not send Y/N text in a REST body; assignment checks can block disable | Create or change | resolve_assignment_impact |
| UserSequence | Require a positive integer and unique sequence within the exact parent; do not infer a REST sequence default | Create or change priority/detail |  |
| Literal detail | ValueTypeCode L needs Literal up to 240; preserve spaces and separators. L is the supported literal code; a secure generic lookup returning no codes does not change this mapping | New or changed literal | resolve_description_value_type |
| Source detail | ValueTypeCode S needs one exact tuple from findDescriptionRuleSources: SourceApplicationId, SourceTypeCode, SourceCode, and returned SourceOriginCode; formula is SourceTypeCode F, not ValueTypeCode F. L and S are the only supported ValueTypeCode values | New or changed source or formula | resolve_source_formula |
| Formula level | Disclose that header/line assignment compatibility is backend-enforced when REST does not expose formula level; block a known incompatible formula | Formula detail | resolve_source_formula |
| Flex segment | Use the selected source's FlexfieldApplicationId to resolve one compatible key flexfield, then map one exact segment label/code to SegmentLabelCode and store it as FlexfieldSegmentCode | New or changed segment detail | resolve_description_segment |
| Conditions update | Omitted PATCH preserves; nonempty string replaces the whole condition set; explicit null or trim-empty string clears every condition on that priority | Priority update | resolve_condition_sources_operators |
| Conditions syntax | Use double-quoted source names, optional quoted flex segment, =, !=, >, >=, <, <=, Is null, Is not null, grouping, and quoted connectors. Saved target expressions use 'And' and 'Or'; accept only tokenizer-supported quoted case variants and serialize the observed form. Ordinary literal values remain unquoted. Reject LIKE/IN/BETWEEN and arbitrary SQL | New or changed nonempty Conditions | resolve_condition_sources_operators |
| Condition operands and constants | Resolve both sides of source-to-source comparisons. Classify each source, formula or flex operand through the Description Rules condition finder; check compatible effective C/N/D types. Preserve nonblank character text, require signed whole-number syntax for proven N, and use only caller-supplied target-recognized or same-target saved date text for D. Never invent decimal or universal ISO acceptance | New or changed nonempty Conditions | resolve_condition_sources_operators |
| Condition encoding and size | Preserve double quotes, connector single quotes, parentheses and JSON text. Verify combined angle brackets or encoded comparisons retain their meaning after target text stripping; enforce the 200 parsed-row limit, including grouping rows, rather than counting predicates alone | New or changed nonempty Conditions | resolve_condition_sources_operators |
| Server-owned fields | Omit each new row's own surrogate ID, AmbContextCode, DescriptionRuleTypeCode, TransactionCoaId, DisplayDescriptionFlag, audit/version fields and inherited child owner keys from authored REST bodies. A Data Loader child-only row may carry a verified existing parent DescriptionRuleId or DescriptionPrioId when the registered template supports it | Any write |  |
| Complete rule policy | For a complete new rule, require the root, every requested priority, and each priority's details in one Data Loader source and one load request. Confirm registered intra-file parent mapping before preview. If server-owned root key cells are blank, require evidence that the loader can link children using server defaults or generated IDs; do not infer this from source-schema validation. Permit a parent-only or child-only load only when explicitly requested | Rule create | resolve_task_contract |
| Delete scope | Require exact level and ID; disclose child cascade and assignment impact before submission | Delete | resolve_assignment_impact |

Illustrative expression only: `"Resolved Amount Source" > 100 'And' "Resolved Type Source" = STANDARD`. Resolve both display names on the target; the example is not a reusable source identity or a claim of target parser acceptance.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DR.VALIDATE_INPUT | step | 10 | validate_input | passed->DR.LOOKUP_REFERENCES;blocked->DR.HANDLE_ERROR | none | stop | Every selected REST task operation |
