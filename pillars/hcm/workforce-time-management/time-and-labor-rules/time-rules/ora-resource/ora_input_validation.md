# Time Rules Input Validation

Source: User-confirmed creation and first-successful-save template restrictions; user-provided Time Rules authoring requirements, including the current general guidance that template input IDs are non-mandatory when a Time Rule input resolves uniquely by template and input name; the supplied Time Rules template reports; the supplied Time Rule Templates ASM_SETUP_CSV_METADATA.xml and CSV template reports; developer-provided failed-import evidence for BOM-prefixed headers and short CSV input rows; and developer-provided FSM row-cloning requirements.

## Search and Reuse Inputs

Search accepts meaningful supplied requirement details without a full creation
form. Ask one focused question if none are sufficient to search. Missing
attributes remain unknown. Reuse asks only unresolved suitability questions.
After Create new, retain supplied values and collect only missing required
creation details; require a distinct user-provided new name before preparation.
Name is mandatory for creation, update and delete. A missing, null, empty or
whitespace-only name fails validation. Never generate, infer, default or copy
a name from the requirement or a candidate. Ask for the name and retain the
other supplied values. A name already explicitly provided for the unchanged
request remains valid on resume. This presence check uses the supplied request;
it does not establish the identity or suitability of an existing Fusion rule.
Search and read-only reuse retain their existing candidate-selection workflow.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Normalized rule identity | Explicit user-provided RuleName; RuleType resolved from the request and verified evidence for create or update | Missing, null, empty or whitespace-only name: invalid; stop the mutation workflow | Ask the user to provide the new rule name for creation or the existing target rule name for update or delete. Never infer, generate, default or copy the name. Resolve RuleType separately for create or update | Creation, update or delete; search and read-only reuse are exempt from this creation-name requirement | |
| Normalized rule behavior | TemplateName, Classification, RunSummationLevel, RuleExecType, BaseFormulaName, ProcessType, RunTbbLevel, RuleSubType, FastFormulaExecType, threshold and units, formula, execution behavior, summation level | Stop behavioral matching only when an applicable characteristic is unknown and no verified same-family predecessor can supply it | Capture every characteristic that affects the requested behavior, or inherit omitted compatible characteristics from exactly one verified same-family predecessor | When applicable to the requested rule | |
| Rule context | LegislationCode, BusinessGroupName, LegislativeDataGroupId, BusinessGroupId | Stop context-sensitive matching when required context is unknown | Obtain the applicable legislative or data-group context from an authorized source | When the rule is context sensitive | |
| Rule inputs | InputName, TemplateName, DisplaySequence, InputName1, optional RuleTmpltInputId1, TcatId1, ValueSetCode, ValueSetId1 and applicable input values | Stop exact matching when required input behavior is incomplete; a blank template input ID is non-blocking only when the named input is unique in the current verified template | Normalize each input by its stable template identity, order, value type, value, category, and value-set semantics | When the rule has inputs | |
| Rule outputs | OutputName, DisplaySequence, OutputSource, TbbGroupNumber and applicable output values | Stop exact matching when required output behavior is incomplete | Normalize each output by name, order, source, group, type, value, category, and attribute semantics | When the rule has outputs | |
| Conditional rule definition | CndlRuleName, RuleType and ordered conditional members | Stop exact matching when conditional behavior is incomplete | Normalize the conditional parent and each member, including ProcessingOrder, RuleName, and Time Category | When the requested rule is conditional | |
| Time Rule Template compatibility request | Requested condition, calculation behavior, RuleType, formula and formula type, required inputs and parameters, required outputs, RunSummationLevel, RunTbbLevel, Time Category handling, result or payroll time-type behavior, and effective context | Stop before the Time Rule is proposed or created | Capture every applicable behavior characteristic and identify any characteristic not represented by the available template export | User chose creation or explicitly requested an update, even when an exact existing rule exists | find_compatible_time_rule_template |
| Missing-template proposal | Proposed TemplateName, Description, Classification, TemplateType, ProcessType, FormulaName and FormulaId, RuleExecType, RunSummationLevel, RunTbbLevel, template effective dates, all inputs and parameters, all outputs and usages, Time Category handling, result or payroll time-type behavior, and the complete proposed Time Rule that will reference the template | Do not request approval and do not create or import either object | Complete the proposal from authorized source data and clearly mark any unresolved field | No fully compatible Time Rule Template is found | |
| Approval-bound proposal identity | Target Fusion environment, normalized Time Rule Template proposal, normalized Time Rule proposal, intended operations, and proposal fingerprint | Treat approval as missing | Display the complete proposal and obtain explicit approval for that exact fingerprint | A new Time Rule Template is required before the Time Rule | |
| Derivable proposal operation | Complete proposed business values, applied defaults, and intended operation | Stop package preparation only when a requested update lacks explicit authorization | Use the close candidate internally to propose values; default to Create new and invite value changes. Retain provenance internally. Record Update existing only when the user explicitly selects that operation. | Exactly one derivable same-family candidate exists | find_behaviorally_equivalent_time_rule |
| CSV package encoding and first headers | Every Time Rules CSV file is UTF-8 without a byte-order mark; the first header is RuleName for ORA_HWM_RULE.csv, ORA_HWM_RULE.RuleName for ORA_HWM_RULE_INPUT.csv and ORA_HWM_RULE_OUTPUT.csv, CndlRuleName for ORA_HWM_RULE_CNDL.csv, and ORA_HWM_RULE_CNDL.CndlRuleName for ORA_HWM_RULE_CNDL_MBR.csv | Reject the entire package before import | Rewrite every CSV as UTF-8 without BOM, then re-read the first three bytes and parse the first header of every file | Before any Time Rules CSV import is previewed or submitted | |
| Complete resolved configuration | A resolved value and provenance for every applicable parent, input, output, conditional-parent, and conditional-member field | Stop preparation | Resolve each field in precedence order: explicit user requirement; request-derived value; verified template value; common compatible-rule value; documented default; focused user decision. Do not generate a package while any required field is unspecified | Before creating or updating a Time Rule | find_behaviorally_equivalent_time_rule |
| ORA_HWM_RULE CSV row | RuleName, ViewInstanceName, GroupingKey, RuleType | Reject the row | Supply all fields marked required by the attached template report | When preparing an ORA_HWM_RULE row | |
| ORA_HWM_RULE_INPUT CSV row | ORA_HWM_RULE.RuleName, InputName, TemplateName, ViewInstanceName, GroupingKey, DisplaySequence, InputName1, optional RuleTmpltInputId1, TcatId1, ValueSetCode, ValueSetId1 | Reject the row when a required value is missing or the named template input is ambiguous | Supply all fields marked required by the attached template report; preserve the RuleTmpltInputId1 column and leave its value blank when no verified ID is available | When preparing an ORA_HWM_RULE_INPUT row | |
| ORA_HWM_RULE_OUTPUT CSV row | ORA_HWM_RULE.RuleName, OutputName, ViewInstanceName, GroupingKey, DisplaySequence, OutputSource, TbbGroupNumber | Reject the row | Supply all fields marked required by the attached template report | When preparing an ORA_HWM_RULE_OUTPUT row | |
| ORA_HWM_RULE_CNDL CSV row | CndlRuleName, ViewInstanceName, GroupingKey, RuleType | Reject the row | Supply all fields marked required by the attached template report | When preparing an ORA_HWM_RULE_CNDL row | |
| ORA_HWM_RULE_CNDL_MBR CSV row | ORA_HWM_RULE_CNDL.CndlRuleName, ProcessingOrder, ViewInstanceName, GroupingKey, RuleName, RuleId1, TcatId1 | Reject the row | Supply all fields marked required by the attached template report | When preparing an ORA_HWM_RULE_CNDL_MBR row | |
| Time Rules setup-task identity | TaskCode=ORA_HWM_MANAGE_RULES and TaskName=Time Rules | Stop before export, import, or execution routing | Resolve the selected nested task SKILL.md and require its exact task code; do not choose a task from a name-only catalog match | Every Time Rules operation | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A child input, output, or conditional-member row does not resolve to exactly one parent row | Invalid | Stop and correct the parent identity or grouping key | |
| RuleTmpltInputId1 is blank in a proposed Time Rule input row, while TemplateName and InputName1 resolve to exactly one input in the current verified template export | Valid optional ID | Keep the RuleTmpltInputId1 CSV column and its blank cell. Continue requiredness, type, value, parent-child, and package validation; never copy an ID from another template or infer one | |
| RuleTmpltInputId1 is blank and TemplateName plus InputName1 do not resolve to exactly one current template input | Invalid identity | Stop and correct the name or duplicate template input before package generation | |
| Any CSV starts with hexadecimal bytes EF BB BF or its parsed first header differs from the file-specific expected header | Invalid package encoding | Stop before import; create a new BOM-free package and repeat full package validation | |
| The current Time Rules export cannot be read completely | Lookup failure | Stop without preparing or creating a Time Rule | find_behaviorally_equivalent_time_rule |
| A creation, update or delete request omits the name or supplies a null, empty or whitespace-only name | Invalid input | Ask for the explicit rule name; preserve other supplied values. Plain-language condition and outcome do not replace the name. Do not proceed to mutation preparation | |
| One behaviorally exact Time Rule is found after creation was chosen | Exact match evidence | Preserve Create new, use verified evidence for field resolution, verify the supporting template and require a distinct confirmed new name before preparation | find_behaviorally_equivalent_time_rule |
| Exactly one verified same-family predecessor is found and its differences are limited to the requested name or explicitly supplied requirement values | Derivable family match | Propose complete business values and defaults, default to Create new, invite value changes, verify the supporting template, then prepare and validate the immutable archive. An update still requires an explicit user request. | find_behaviorally_equivalent_time_rule |
| More than one exact match is found after creation was chosen | Field resolution required | After creation is chosen, retain that choice and use candidates as field-level evidence; do not select reuse automatically | find_behaviorally_equivalent_time_rule |
| One or more compatible-only matches that are not an exact same-family predecessor are found | Field resolution required | Use the candidates as evidence; disclose only unresolved meaningful business input or output values and obtain a focused decision when needed | find_behaviorally_equivalent_time_rule |
| No suitable Time Rule match is found and the current Time Rule Templates export cannot be read completely | Template lookup failure | Stop without proposing or creating either object | find_compatible_time_rule_template |
| Exactly one fully compatible Time Rule Template is found | Template reuse ready | Display the selected template and the characteristic-by-characteristic match evidence, then reuse it in the Time Rule proposal | find_compatible_time_rule_template |
| More than one fully compatible template or any partial-only candidate is found | Template selection required | Display every candidate and material difference; do not select or create automatically | find_compatible_time_rule_template |
| No fully compatible Time Rule Template is found | Joint proposal required | Display the complete proposed Time Rule Template and Time Rule, then wait for explicit approval before either task is handed off for import | find_compatible_time_rule_template |
| Selected Time Rule Template effective-date compatibility cannot be established from authorized source data | Blocked | Stop preparation until the template's compatible dates are verified | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Template association during creation | Allow selecting or changing the Time Rule Template until the first successful save. Rebuild the selected-template field contract and invalidate all prior field bindings, suggestions, decisions and prepared archives when the selection changes | Creating a new Time Rule before its first successful save | |
| Template association after first save | Require the proposed association to match the saved rule's verified template identity. Reject replacement, clearing or rebinding even when another template is compatible. An update request or approval does not unlock the association | Updating a Time Rule after its first successful save | find_behaviorally_equivalent_time_rule |
| Template Details are read-only | Inherit template Details from the verified template contract; reject edits to formula, parameter definitions, input or output structure, execution, summation and other inherited template settings through a Time Rule. This restriction does not prevent initial template selection | During creation and after the first successful save | |
| Editable parameter values | Allow changes only to Input and Output Parameter Values within template Details, using the selected template during creation and the saved association after saving. Preserve existing requiredness, type, bounds, allowed-value, reference, ambiguity and freshness validation. Do not treat a parameter identity or definition as a value | During creation and after the first successful save | |
| Saved-state evidence | Use the current authoritative saved rule and its template identity established by the existing lookup. A local draft, prepared archive, approval or accepted asynchronous submission is not a successful save. If saved state or template identity is missing, ambiguous or uncertain, stop preparation rather than treating an existing rule as new or permitting a template change | Before preparing an update; the first successful create must be verified by the existing final-completion export | find_behaviorally_equivalent_time_rule |
| RuleName is not used as the sole behavioral match | Compare the normalized parent, inputs, outputs, conditions, categories, formula, execution behavior, and context | During lookup | find_behaviorally_equivalent_time_rule |
| Explicit name lifecycle | Require a user-provided name for creation, update and delete. Do not derive it from intent or copy a candidate name automatically. Retain an explicitly supplied name on unchanged resume; rerun identity and approval checks when the target changes | From mutation intake through preparation; name-free search remains available | |
| Exact-match semantics | Every populated and applicable normalized characteristic must agree | During lookup | find_behaviorally_equivalent_time_rule |
| Compatible-match semantics | Treat a verified same-family predecessor whose differences are limited to the requested name or explicitly supplied requirement values as derivable. Use it internally to propose values and defaults, default to Create new, and retain source provenance unless requested or needed to resolve a material ambiguity; treat every other non-exact behaviorally similar candidate as compatible-only evidence for field-level resolution, not as a whole-rule selection | During lookup | find_behaviorally_equivalent_time_rule |
| TemplateName is not used as the sole compatibility match | Compare RuleType and formula, calculation condition, required inputs and outputs, summation and reporting levels, Time Category support, result or payroll time-type behavior, parameters, and effective context | During prerequisite template lookup | find_compatible_time_rule_template |
| Fully compatible template semantics | Every requested behavior characteristic must be supported without an undisclosed functional gap; compare ordered template inputs and usages as part of the parent | During prerequisite template lookup | find_compatible_time_rule_template |
| Partial template semantics | A candidate with any missing, conflicting, or unverified applicable characteristic is not automatically reusable | During prerequisite template lookup | find_compatible_time_rule_template |
| Proposal completeness | The displayed proposal contains the complete template details and explains how the proposed Time Rule uses the template | Before requesting approval | |
| Approval freshness | Approval is valid only for the exact displayed proposal fingerprint and target Fusion environment; any material change requires a new display and approval | Before either import handoff | |
| ProcessingOrder and DisplaySequence values are positive integers and unique in their applicable parent scope | Reject invalid or duplicate ordering | For ordered child rows | |
| Template effective-date values use a source-supported date format and number values are numeric | Reject values that cannot be represented by the attached CSV contract | When a Time Rule Template is proposed | |
| UTF-8 BOM exclusion | Read the first three bytes of every CSV and reject EF BB BF; a visual header check alone does not pass because text readers may hide the BOM | Every Time Rules CSV package | |
| File-specific first-header identity | Parse the first header after the byte check and require the exact documented header for that file | Every Time Rules CSV package | |
| CSV row width | Parse every Time Rules CSV with the same CSV parser used for package validation; require each data row to contain exactly the number of fields in that file's header, including trailing empty fields | Before any Time Rules package is previewed, approved, or submitted | |
| Field states and preservation | Treat unspecified, literal values including `0`, intentionally blank values, and intentionally null values using the supported FSM null representation as distinct states. Never use truthiness; do not drop, normalize, or substitute any state, including trailing blank fields | When resolving or serializing a Time Rule | find_behaviorally_equivalent_time_rule |
| Generated-row completeness | Generate every required parent and child row from the complete resolved configuration; preserve metadata-defined ordering, parent-child references, headers, exact column counts, and trailing blank fields | Before any Time Rules package is previewed, approved, or submitted | |
| A newly created rule is verified by a refreshed authoritative export before reuse | Block any unverified reference | After approved conditional creation | find_behaviorally_equivalent_time_rule |
| A catalog result has the same task name but a task code other than ORA_HWM_MANAGE_RULES | Invalid task routing | Stop and correct the task code from the selected Time and Labor task skill before any export, import, or execution | |

## Template Field Validation

Apply these rules to the selected-template contract and proposed resolution
record before generating any parent or child rows. These rules constrain the
existing field-resolution precedence; predecessor evidence never overrides
template capabilities or an explicit policy requirement.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supported editable fields | Require every input identity, output identity and output property to belong to the confirmed template contract. Reject unknown fields and inherited settings submitted as editable parameters; never invent parameters, outputs or severity options | Every proposed field | |
| Available metadata | Validate field identity, value type and supported value source against the selected template and available evidence. Record requiredness and default evidence when available. Missing requiredness or default metadata alone does not block confirmed supported values; do not assign undocumented defaults | Before preparation | |
| Required values | Reject unspecified, blank or null values for required fields. Accept literal numeric zero when the contract allows it; do not use truthiness. Keep optional fields intentionally blank when not needed by the policy and blank is supported | Every input and configurable output property | |
| Type and selection | Validate numeric, text, date or time representation, supported bounds and units, and exact allowed-value membership. For references, require current evidence of object existence and validity in the applicable context; display labels alone do not establish identity | Every populated field | |
| Output behavior | Validate only template-defined output properties. Accept a suggested message severity only when its allowed value and documented behavior satisfy the policy. Accept a calculated time attribute or value only when supported by the selected output and underlying formula evidence | Every output suggestion | |
| Ambiguity decisions | Require confirmation for every ambiguous input or output value, including optional fields proposed for population. Record chosen identity, candidate differences, reason, evidence and confirmation against template identity, metadata fingerprint and policy fingerprint | Before preparation | |
| Resolution freshness | On a template, metadata, policy or relevant candidate-evidence change, invalidate affected suggestions and decisions, rederive fields, and rerun validation. A template change invalidates all field bindings and is permitted only before the first successful save; reject association changes on a saved rule. Never reuse a stale confirmation or archive | Every resume and package preparation | |
| Resolution completeness | Record each field as suggested, confirmed, intentionally blank, unresolved or blocked, with its reason and provenance. Required fields must be resolved and valid; ambiguous values must be confirmed. Include all supported outputs even when they have no editable properties | Before preparation | |

## Template Lifecycle Scenarios

| Scenario | Expected Outcome | Required Behavior |
|---|---|---|
| Template selection changes before the first successful save | stale | Allow reselection, invalidate all prior template field bindings and prepared archives, then rederive and revalidate |
| Template association is changed or cleared after the first successful save | invalid | Reject the change even if the replacement is fully compatible or the update is approved |
| Template Details or parameter definitions are modified during creation or after saving | invalid | Reject protected edits; retain editable Input and Output Parameter Values |
| Supported Input or Output Parameter Values change after saving | valid | Preserve the saved association and Details; apply all existing parameter validation before preparation |
| An update has missing or uncertain saved-state evidence | blocked | Stop preparation; do not assume the rule is an unsaved draft |

## Synthetic Validation Scenarios

These are authoring acceptance scenarios, not assumed Fusion field definitions.
Template A exposes category and numeric-limit inputs and a validation output
with documented severity choices. Template B exposes an earning-code input and
a calculated-time output. Both contracts and candidate evidence are synthetic.

| Scenario | Expected Outcome | Required Behavior |
|---|---|---|
| Template A policy specifies numeric limit 10 and one valid category | valid | Suggest 10 and the verified category with reasons; include only A fields |
| Template B policy identifies one valid earning code and calculated time attribute | valid | Suggest B inputs and output attribute; never carry A fields forward |
| Requiredness or default metadata is blank, but supported business values are confirmed | valid | Retain confirmed values and record unavailable metadata; do not block solely on blank metadata |
| Field identity or evidence of supported output behavior is missing | metadata_missing | Stop before package generation; identify the missing field identity or behavior evidence |
| A required numeric limit is unspecified or intentionally blank | invalid | Stop before package generation |
| A numeric limit is literal 0 and the contract permits zero | valid | Preserve 0 in proposal, summary and serialization |
| An unused optional override permits blank | valid | Preserve and display Intentionally blank |
| Two categories or two messages satisfy the policy | ambiguous | Show both candidates and functional differences; obtain and record confirmation |
| A severity is not in the selected output's allowed values | invalid | Reject unsupported severity; do not invent an option |
| An input, output or output property is absent from the selected template | invalid | Reject cross-template or invented fields |
| A required reference is missing or invalid, or a value has the wrong type | invalid | Block preparation until valid evidence and value are supplied |
| Policy or template metadata changes after an ambiguity decision | stale | Invalidate affected decisions and rederive and revalidate against the permitted template association before preparation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TIMERULE.VALIDATE_REQUIREMENTS | decision | 4 | validate_input | valid->TIMERULE.FIND_MATCH;delete_named->TIMERULE.DELETE_ROUTE_REQUIRED;invalid->TIMERULE.INPUT_ERROR | TIMERULE.CHOOSE_REUSE_OR_CREATE | stop | User chose creation, or an explicit update, delete or approved continuation requires inputs; reject a missing or blank user-provided name before any mutation preparation. A named delete returns delete_named and never enters creation matching |
| TIMERULE.VALIDATE_TEMPLATE_VALUES | decision | 31 | validate_input | valid->TIMERULE.CREATE_DEPENDENCY;invalid->TIMERULE.FIELD_VALIDATION_ERROR;metadata_missing->TIMERULE.FIELD_METADATA_ERROR;ambiguous->TIMERULE.FIELD_SELECTION_REQUIRED;stale->TIMERULE.FIELD_RESOLUTION_STALE | TIMERULE.LOAD_FIELD_CONTRACT,TIMERULE.SUGGEST_FIELD_VALUES | stop | Before generating any package rows for a user-chosen create or explicitly requested update |
