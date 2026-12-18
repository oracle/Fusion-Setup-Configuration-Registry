# Time Rules Design Enforcement

Source: User-provided requirement to search for and reuse a functionally compatible Time Rule Template before proposing or creating a Time Rule, and to require explicit approval when a new template is needed.

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#csv-export-import-and-validation-workflow | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ora_design_enforcement.md#design-rules | Existing task-specific field and operation rules; identify the applicable original row |
| ora_input_validation.md#required-groups | Existing required groups for the selected operation and field |
| ora_input_validation.md#field-validation | Existing field validation for the selected operation and field |
| ora_dependency_readiness.md#dependency-rules | Existing dependency rules for the selected operation and field |
| ora_error_handling.md#refusal-rules | Existing refusal rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Existing Time Rule search and choice | Search using supplied details, explain candidate fit, differences and unknowns, and let the user choose reuse or creation even when an exact match exists |
| 2 | Derivable proposal | When exactly one close same-family Time Rule is found, use it internally to propose complete business values. Default the proposal to **Create new**; invite the user to change any value or explicitly request an update. Do not expose the source rule unless the user asks for provenance or a material value is ambiguous. |
| 3 | Prerequisite template search | For every user-chosen create or explicitly requested update proposal, verify the supporting Time Rule Template from a current target-environment baseline before package preparation. Reuse a current verified template baseline when it already supports the selected source rule; otherwise export and evaluate the templates. |
| 4 | Compatibility decision | Compare functional configuration rather than TemplateName; reuse only one fully compatible verified template |
| 5 | Candidate recommendation | When fully compatible, multiple, or partial template candidates exist, display the source-backed candidates, functional match, and material differences before requesting a selection |
| 6 | Joint proposal | When no fully compatible template exists, display the complete proposed Time Rule Template and Time Rule together |
| 7 | Complete Summary | Generate the business-only Complete Summary from verified structured values after validation, lookup resolution, and defaulting, before the provider-owned approval process |
| 8 | Approval boundary | Obtain explicit approval bound to the displayed proposal before handing off either object for import |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Search results are available for a new-rule request | Error | find_time_rule_candidates | Candidates or the limited no-candidate result have not been explained, or the user has not chosen reuse or creation | Present reasons, differences and unknowns, and record the user choice. An exact or similar existing rule does not prevent user-chosen creation | Yes, by presenting results and recording the choice |
| A new Time Rule is being proposed or created | Error | find_compatible_time_rule_template | The current target-environment template export has not been searched | Refresh the Time Rule Templates setup-task export and evaluate compatibility | Yes, by completing the lookup |
| Exactly one derivable same-family Time Rule candidate exists | Error | find_behaviorally_equivalent_time_rule | A complete business-value proposal has not been shown, or an update is implied without an explicit user request | Use the candidate internally to propose values and defaults, state that the default operation is Create new, and invite value changes. Reveal source-rule provenance only on request or to resolve a material ambiguity. Never modify an existing rule unless the user explicitly requests Update existing. | Yes, by presenting the proposal or receiving an explicit update request |
| A template candidate has the requested name but its functional configuration differs | Error | find_compatible_time_rule_template | Any applicable formula, condition, input, output, summation, reporting, Time Category, result or payroll time-type, parameter, or effective-context characteristic is missing, conflicting, or unverified | Disclose the differences and obtain user direction; do not silently reuse the candidate | No automatic fix |
| Exactly one fully compatible verified template exists | Error | find_compatible_time_rule_template | The selected template and match explanation have not been displayed | Display TemplateName and the matched functional characteristics before using it in the Time Rule proposal | Yes |
| Multiple fully compatible or partial-only template candidates exist | Error | find_compatible_time_rule_template | The candidate recommendation, functional match evidence, and material differences have not been displayed before requesting a selection | Display every candidate with its match category, supported characteristics, differences, and confirmation needed; then request user direction | Yes, by completing the candidate disclosure |
| No fully compatible verified template exists | Error | find_compatible_time_rule_template | Either proposed object is incomplete, the relationship is unclear, or approval has not been explicitly given for the exact displayed proposal | Display all required template and rule details, explain their relationship, and request explicit approval | Yes, by revising and redisplaying the proposal |
| The proposal or target environment changes after approval | Error |  | The approval fingerprint no longer matches the intended imports | Invalidate approval, display the revised proposal, and ask again | Yes |
| A validated Time Rule Template proposal or validated Time Rule archive is ready for approval | Error |  | A business-only Complete Summary has not been generated from verified structured values, resolved display values, and defaults actually applied | Generate the Complete Summary and Defaults Applied sections before transitioning to the provider-owned approval process | Yes, by regenerating the summary from the verified result set |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_time_rule_candidates | Before new-rule preparation | Candidates or no-candidate result, match reasons, differences, unknowns and baseline evidence | ora_reference_lookups.md |
| find_behaviorally_equivalent_time_rule | Exactly one derivable same-family candidate exists | Internal candidate identity and structural match; user-facing proposed values, defaults, and operation | ora_reference_lookups.md |
| find_compatible_time_rule_template | A user-chosen create or explicitly requested update proposal needs template verification | Match category, TemplateName, matched characteristics, differences, and verification status | ora_reference_lookups.md |

## Proposal Disclosure Contract

| Proposed Object | What Must Be Shown |
|---|---|
| Time Rule Template | TemplateName, Description, Classification or Rule Type, TemplateType, ProcessType, FormulaName and FormulaId, RuleExecType, RunSummationLevel, RunTbbLevel, effective dates, inputs and parameter requirements, outputs and usages, Time Category handling, and result or payroll time-type behavior |
| Time Rule | RuleName, RuleType, selected or proposed TemplateName, condition and threshold, calculation behavior, Time Category, inputs, outputs, execution behavior, summation and reporting levels, effective context, and intended operation |
| Proposed values from a close configuration | Proposed business values and applied defaults, with **Create new** as the default operation. Invite the user to change values or explicitly request an update. Show source-rule provenance only on request or when needed to resolve a material ambiguity. |
| Relationship and approval | Explain how the Time Rule uses the template; show the target Fusion environment and proposal fingerprint; state that neither object will be created or imported until explicit approval is received |

## Reuse or Create Choice

Source: User requirement to use the same search and reuse approach as Time Rule Sets.

| Situation | Outcome | Required Behavior |
|---|---|---|
| One or more candidates | awaiting_choice | Show candidate names and relevant settings, explain match reasons, material differences and unknowns; ask whether to reuse a selected rule or create a new one, including when exactly one exact match exists |
| No candidates from supplied details | awaiting_choice | Explain the limited search result and ask whether to create; missing creation attributes do not block this choice |
| User chooses a specific existing rule | reuse | Verify suitability through TIMERULE.VERIFY_REUSE without modifying the rule |
| User chooses creation, including when an exact or similar rule exists | create_new | Record the choice, retain supplied values, collect only missing creation details and continue the existing template and field checks. Resolve a conflicting new name before package preparation |
| No clear choice or reuse without a specific selection | awaiting_choice | Ask only for the choice or selected candidate; do not prepare an import |
| Explicit update or same approved continuation | not_applicable | Preserve the existing supported workflow and approved intent; do not ask for a new reuse/create choice |

TIMERULE.CHOOSE_REUSE_OR_CREATE owns suggestion and choice. Preserve the
recorded choice and evidence for the same unchanged requirement and environment;
refresh them on material changes. A choice to create is not import approval.
For example: Existing rule [name] matches your requirement because [reasons].
Would you like to reuse this rule or create a new one?
Read-only reuse returns the verified saved definition and effective dates;
it does not create, update, upload or initiate an import. A close candidate
cannot be reused unless its saved behavior is verified to meet the requirement.
Creation continues through the existing immutable Data Loader approval workflow.

## Input and Output Suggestions

| Applies When | What Happens |
|---|---|
| A confirmed template field contract is ready | Suggest supported input and output values from the policy and verified metadata. Attach a business reason and evidence to each suggestion. Apply the existing value-resolution precedence only within the selected template's supported fields and values |
| A verified default or predecessor value is available | Propose it only when it satisfies the policy and current template contract; mark actual defaults as defaults. Do not silently add behavior, choose an ambiguous value, or copy an output from another template |
| Multiple compatible categories, messages, value-set values, severities or calculated time attributes fit the policy | Present compatible candidates and functional differences; ask the implementor to confirm the intended value. Store the chosen identity, reason and confirmation with template identity, metadata fingerprint and policy fingerprint. Do not proceed while the decision is pending |
| No supported value satisfies the policy or candidate evidence is missing | Block preparation and identify the exact field and missing evidence or unsupported behavior |
| A template, policy or relevant evidence changes | Apply the template lifecycle restrictions in ora_input_validation.md. Template reselection is allowed only before the first successful save and invalidates all field bindings. After saving, retain the saved association and reject replacement. Invalidate affected suggestions and decisions and return to the field-contract step for the permitted template on a fresh run |
| Suggestions are ready for validation | Distinguish inherited settings from editable fields. Include supported message severities or calculated time attributes only where defined by the selected output. Suggested values are not import authorization; final configuration confirmation remains in the existing Data Loader approval workflow |

## Complete Summary Contract

Generate the Complete Summary only after validation, lookup resolution, and defaulting have produced verified structured values. Always generate it before the provider-owned approval process. Include every user-provided business value and every default actually applied. For a Time Rule proposal, also show every suggested input and output value with its business reason, supported outputs without editable properties, inherited settings in a separate section, and every intentionally blank optional parameter as Intentionally blank with its reason. Omit other blank, null, unused, and metadata-only values. Show child records when they have values or intentionally blank optional parameters and use business labels only. Keep implementation-only values internally for validation and provider execution. Do not add warnings, diagnostics, or technical notes. Require confirmation of this complete configuration through the existing immutable Data Loader approval preview before creation; do not add a second import approval gate. Preserve the existing Time Rule Template proposal summary behavior.

Use this exact user-facing structure:

## Complete Summary

| Business Setting | Selected Value |
|---|---|
| <business label> | <verified business display value> |

## Defaults Applied

| Business Setting | Default Applied |
|---|---|
| <business label> | <verified default display value> |

For a Time Rule proposal, add these business-only sections:

### Inputs and Outputs

| Business Field | Proposed Value | Reason |
|---|---|---|
| <input or output business label> | <verified value or Intentionally blank> | <policy mapping, verified default, or reason for leaving optional value blank> |

### Inherited Settings

| Business Setting | Inherited Value |
|---|---|
| <inherited business label> | <verified template setting> |

## Display Value Rules

| Value Kind | Display Value |
|---|---|
| Resolved selection | Verified business display name |
| Verified business meaning | Business-friendly meaning |
| Selected setting | Selected, Not selected, Enabled, Disabled, Yes, or No as applicable |
| Lifecycle state | Business-friendly state such as Draft or Submitted |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TIMERULE.CHECK_TEMPLATE_REUSE | decision | 8 | design_enforcement | compliant->TIMERULE.LOAD_FIELD_CONTRACT;noncompliant->TIMERULE.TEMPLATE_SELECTION_REQUIRED | TIMERULE.FIND_TEMPLATE | stop | Exactly one fully compatible template candidate was found and the implementor confirms it |
| TIMERULE.PRESENT_DERIVABLE_RULE | step | 6 | design_enforcement | proposed_create_new->TIMERULE.FIND_TEMPLATE;update_existing_requested->TIMERULE.FIND_TEMPLATE | TIMERULE.FIND_MATCH | stop | Exactly one derivable same-family Time Rule candidate was found |
| TIMERULE.PREPARE_TEMPLATE_PROPOSAL | decision | 9 | design_enforcement | proposal_complete->TIMERULE.TEMPLATE_COMPLETE_SUMMARY;proposal_incomplete->TIMERULE.TEMPLATE_PROPOSAL_ERROR | TIMERULE.FIND_TEMPLATE | stop | No fully compatible template was found |
| TIMERULE.TEMPLATE_COMPLETE_SUMMARY | step | 10 | design_enforcement | summary_ready->TIMERULE.TEMPLATE_APPROVAL_GATE;summary_incomplete->TIMERULE.TEMPLATE_PROPOSAL_ERROR | TIMERULE.PREPARE_TEMPLATE_PROPOSAL | stop | A complete joint Time Rule Template and Time Rule proposal is ready for the provider-owned approval process |
| TIMERULE.RULE_COMPLETE_SUMMARY | step | 33 | design_enforcement | summary_ready->TIMERULE.CREATION_HANDOFF_READY;summary_incomplete->TIMERULE.DEPENDENCY_ERROR | TIMERULE.CREATE_DEPENDENCY | stop | A verified template and validated immutable Time Rule archive are ready for the provider-owned approval process |
| TIMERULE.PRESENT_TEMPLATE_CANDIDATES | decision | 12 | design_enforcement | candidates_disclosed->TIMERULE.TEMPLATE_SELECTION_REQUIRED;evidence_incomplete->TIMERULE.TEMPLATE_CANDIDATE_DISCLOSURE_REQUIRED | TIMERULE.FIND_TEMPLATE | stop | Multiple fully compatible or partial-only template candidates were found |
| TIMERULE.SUGGEST_FIELD_VALUES | decision | 29 | design_enforcement | ready->TIMERULE.VALIDATE_TEMPLATE_VALUES;ambiguous->TIMERULE.RESOLVE_FIELD_CHOICES;unsupported->TIMERULE.FIELD_VALIDATION_ERROR;metadata_missing->TIMERULE.FIELD_METADATA_ERROR;stale->TIMERULE.FIELD_RESOLUTION_STALE | TIMERULE.LOAD_FIELD_CONTRACT | stop | Selected-template fields and outputs support the policy; propose values with reasons and available default evidence; blank requiredness or default metadata alone is not a blocker |
| TIMERULE.RESOLVE_FIELD_CHOICES | decision | 30 | design_enforcement | confirmed->TIMERULE.VALIDATE_TEMPLATE_VALUES;pending->TIMERULE.FIELD_SELECTION_REQUIRED;invalid->TIMERULE.FIELD_VALIDATION_ERROR;stale->TIMERULE.FIELD_RESOLUTION_STALE | TIMERULE.SUGGEST_FIELD_VALUES | stop | Multiple compatible values remain; present differences, obtain confirmation and record the fingerprint-bound decision |
| TIMERULE.CHOOSE_REUSE_OR_CREATE | decision | 2 | design_enforcement | reuse->TIMERULE.VERIFY_REUSE;create_new->TIMERULE.VALIDATE_REQUIREMENTS;awaiting_choice->TIMERULE.CHOICE_REQUIRED;not_applicable->TIMERULE.VALIDATE_REQUIREMENTS | TIMERULE.SEARCH_CANDIDATES | stop | Search results are available, or an unchanged choice, explicit update, delete or approved continuation is recorded |
