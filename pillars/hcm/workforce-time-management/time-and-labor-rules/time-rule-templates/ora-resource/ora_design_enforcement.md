# Time Rule Templates Design Enforcement

Source: User-provided requirement to reuse an existing functionally compatible Time Rule Template, treat creates and updates as FSM setup-data CSV imports through core.data-loader, and display and explicitly approve an immutable Data Loader preview before import.

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#csv-export-import-and-validation-workflow | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ora_design_enforcement.md#design-rules | Existing task-specific field and operation rules; identify the applicable original row |
| ora_input_validation.md#immutable-update-fields | Existing immutable update fields for the selected operation and field |
| ora_input_validation.md#required-groups | Existing required groups for the selected operation and field |
| ora_input_validation.md#field-validation | Existing field validation for the selected operation and field |
| ora_dependency_readiness.md#dependency-rules | Existing dependency rules for the selected operation and field |
| ora_error_handling.md#refusal-rules | Existing refusal rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Export-first discovery | Search current exported template graphs with supplied facts, extract candidate formulas and verify their suitability; preserve explicit formula constraints |
| 2 | Discovery choice or direct fallback | Disclose verified options and reuse/create intent; use the supplied formula directly only after no suitable discovery result, or preserve an explicit update/approved continuation |
| 3 | Fast Formula dependency and configuration | Verify selected or fallback formula, inspect its contract and resolve supported settings before final compatibility matching |
| 4 | Current-environment search | Compare the resolved configuration with the current verified discovery baseline; refresh only when it is stale or does not cover the scope before proposing or creating a template |
| 5 | Functional comparison | Compare the parent, inputs, usages, formula, and behavior; never match by TemplateName alone |
| 6 | Exact-match decision | Disclose fit and differences, recommend reuse where appropriate, and ask reuse or create new; preserve the recorded choice only when confirmed after disclosure |
| 7 | Create or proposal disclosure | For a confirmed create, display the normalized requested configuration. If no match exists, display the complete template proposal and any explicitly supplied parent relationship |
| 8 | FSM CSV route | Prepare the minimal Time Rule Templates CSV ZIP and validate it through core.data-loader; do not require or invent a direct REST create or update endpoint |
| 9 | Complete Summary | Generate the business-only Complete Summary and Defaults Applied details from verified values and defaults actually applied |
| 10 | Validated package link | Display a clickable link to the exact validated FSM ZIP outside the business summary |
| 11 | Approval boundary | Obtain explicit approval bound to the exact displayed proposal, target environment, linked archive SHA-256, and core.data-loader preview before import handoff |



## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Any new Time Rule Template is proposed or created | Error | find_compatible_time_rule_template | The current target-environment export has not been searched | Refresh the setup-task export and evaluate compatibility | Yes, by completing the lookup |
| A candidate name matches but functional configuration differs | Error | find_compatible_time_rule_template | Any applicable formula, condition, input, output, summation, reporting, Time Category, result or payroll time-type, parameter, or effective-context characteristic is missing, conflicting, or unverified | Disclose every difference and obtain user direction; do not silently reuse it | No automatic fix |
| One or more fully compatible verified templates exist | Error | find_compatible_time_rule_template | Every match and the choice to reuse or create have not been displayed | Display every template and its functional match, then ask whether the user still wants a new template | Yes |
| The user confirms a create from exact matches | Error | find_compatible_time_rule_template | The normalized requested configuration is incomplete | Build every supported row from normalized intent against the fresh schema; do not select or copy a source record | Yes |
| No fully compatible verified template exists | Error | find_compatible_time_rule_template | The proposal is incomplete, any explicitly supplied parent relationship is unclear, or exact approval is absent | Complete and display the proposal, then request explicit approval | Yes |
| A saved Time Rule Template is updated | Error | resolve_template_fast_formula | Name, Fast Formula, Template Type or Formula Type is changed or cleared, or saved evidence is unresolved | Enforce Immutable Update Fields in ora_input_validation.md before proposing editable changes; explain the restriction and require a separate new-template request for a different identity or type | No automatic fix |
| A Time Rule Template create or update is prepared | Error |  | The execution route bypasses core.data-loader, the FSM CSV ZIP is not immutable and validated, or the Data Loader preview does not identify TaskCode ORA_HWM_MANAGE_RULE_TEMPLATES | Route the exact CSV package through core.data-loader validation and preview before approval | Yes |
| No direct REST create or update endpoint is documented | Error |  | The workflow treats the missing REST endpoint as a blocker even though FSM CSV import is supported | Continue through the supported core.data-loader FSM CSV route; do not invent a direct REST write | Yes |
| The proposal or target environment changes after approval | Error |  | The approval fingerprint differs from the intended import | Invalidate approval, redisplay the revised proposal, and ask again | Yes |
| A Time Rule Templates archive is ready for approval | Error |  | A clickable link does not identify the exact validated FSM ZIP | Show the link outside the business proposal before asking for approval | Yes, by rebuilding, validating, and linking the exact ZIP |
| A validated Time Rule Templates archive is ready for approval | Error |  | The business-only Complete Summary and Defaults Applied details are absent, incomplete, or expose technical package data | Generate the summary from verified business values and defaults actually applied before linking the package or requesting approval | Yes, by regenerating the summary from the validated configuration |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_template_fast_formula | Before any saved-template update proceeds to configuration or preview | Exact saved template graph, unchanged Name/Fast Formula/Template Type and saved formula Formula Type; immutable_change evidence for prohibited differences | ora_reference_lookups.md |
| find_compatible_time_rule_template | Before any proposal or creation | Match category, TemplateName, matched characteristics, differences, and verification status | ora_reference_lookups.md |
| query_common_application_lookups | Before proposing a lookup-dependent Time Rule Template configuration | Current lookup state, product-recommended comparison evidence, and provider gap | ora_reference_lookups.md |
| query_common_application_value_sets | Before proposing a value-set-dependent Time Rule Template configuration | Current value-set state, product-recommended comparison evidence, and provider gap | ora_reference_lookups.md |

## Common Applications Provider Best Practices

| Provider Dependency | Business Scenario | When to Use It | Recommended Configuration | Rationale | Prerequisites | Invocation Order | Validation | Exceptions | Source |
|---|---|---|---|---|---|---|---|---|---|
| Application Lookup Foundation Skill | A Time Rule Template depends on lookup-controlled behavior | Before proposing a create or update that uses a lookup | Route through `hcm.workforce-time-management.time-and-labor-common.manage-common-lookups` with each exact applicable `lookupType` from authorized evidence | Common Applications owns lookup resolution and CRUD; this skill must not duplicate it | Complete normalized request and exact runtime lookup type; scope labels are not identifiers | 1 | Show provider current state beside the product-recommended state and retain provider evidence | If an applicable lookup type is missing, unsupported, or ambiguous, return an unresolved provider gap and do not propose the dependent change | User-provided implementation contract |
| Application Value Set Foundation Skill | A Time Rule Template depends on value-set-controlled behavior | Before proposing a create or update that uses a value set | Route through `hcm.workforce-time-management.time-and-labor-common.manage-value-sets` with each exact applicable `ValueSetCode` from authorized evidence | Common Applications owns value-set resolution and CRUD; this skill must not duplicate it | Complete normalized request and exact runtime value-set code; scope labels are not identifiers | 2 | Show provider current state beside the product-recommended state and retain provider evidence | If an applicable value-set code is missing, unsupported, or ambiguous, return an unresolved provider gap and do not propose the dependent change | User-provided implementation contract |

## Provider Enforcement Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A Time Rule Template proposal depends on a Common Applications lookup or value set | Error | applicable provider resolver | The applicable provider was not invoked, its current state was not compared with the product-recommended state, or evidence is absent | Invoke each applicable read-only pillar route and show the comparison before proposing the dependent configuration | Yes, by completing the read-only provider checks |
| A provider route needs an exact identifier | Error | applicable provider resolver | An applicable `lookupType` or `ValueSetCode` is missing, unsupported, or ambiguous | Resolve the exact identifier from authorized product or current-environment evidence; otherwise return the provider gap without inventing one | No automatic fix |
| A requested implementation outcome requires a dependent configuration change | Error | query_common_application_lookups; query_common_application_value_sets | The outcome is not required or the exact proposed change has not been explicitly confirmed by the user | Preserve provider ownership and request confirmation before handing the change to the owning execution workflow | No automatic fix |

## Proposal Disclosure Contract

| Proposed Object | What Must Be Shown |
|---|---|
| Time Rule Template | TemplateName, Description, Classification or Rule Type, TemplateType, ProcessType, FormulaName and FormulaId, RuleExecType, RunSummationLevel, RunTbbLevel, effective dates, ordered inputs and parameter requirements, ordered outputs and usages, Time Category handling, and result or payroll time-type behavior |
| Dependent Time Rule | RuleName, RuleType, condition and calculation behavior, Time Category, inputs, outputs, execution behavior, summation and reporting levels, effective context, and how it references the proposed template |
| Approval | Target Fusion environment, intended create or update operation, proposal fingerprint, immutable CSV archive path and SHA-256, core.data-loader validation result and preview, and an explicit statement that neither the template nor the rule will be imported before approval |

## Complete Summary Contract

After package validation and before the package link or approval, always show
these business-only sections, followed by Formula Configuration Disclosure:

## Complete Summary

| Business Setting | Selected Value |
|---|---|

### Rule Templates Input

| Parameter | Display Name | Parameter Type | Required | Value Set |
|---|---|---|---|---|

### Rule Templates Output

| Output | Display Name | Source | Output Group | Time Attribute | Value Type | Value Set |
|---|---|---|---|---|---|---|

## Defaults Applied

| Business Setting | Default Applied |
|---|---|

The `Complete Summary` includes every verified user-provided business value.
The `Defaults Applied` section includes every default actually applied while
normalizing the request or building the validated package. Use business labels
and friendly values such as `Selected`, `Not selected`, `Enabled`, `Disabled`,
`Yes`, `No`, `Draft`, or `Submitted`, as applicable. Show populated child
sections only when they have values. Omit blank, null, unused, and
metadata-only values. Do not add warnings, diagnostics, technical notes, CSV
column names, internal identifiers, archive paths, hashes, or package details.


Generate both tables from the verified structured configuration used to build
the exact validated package, not from formula text alone or a previous proposal.
Show every configured input and output in display order, including formula and
user-defined output rows. Include the parameter/output business names and
resolved display values; never show database IDs. If there are no configured
inputs or outputs, retain the relevant heading and state None configured
instead of inventing a row.

For Rule Templates Input, show parameter type and Required as configured,
with the resolved value-set display name only when applicable. For Rule
Templates Output, distinguish Formula from User-defined source and show the
configured result group, time attribute and applicable value source. Include
Message Severity for message outputs; omit output columns that are irrelevant
to the template type. Use Not applicable for a control that does not apply,
not for a missing or unresolved required value set. Omit unrelated blank cells
and columns; an applicable unresolved required setting blocks approval.

Reconcile row identities, counts, ordering and displayed settings against the
validated parent/input/usage/translation configuration. Any omitted, duplicate,
extra or mismatched configured row makes the summary incomplete; regenerate
and revalidate affected artifacts before approval. Neither table substitutes
for the framework preview. Actual Time Rule values, such as a 40-hour threshold,
are not template parameter settings and must not be invented in these tables.

## Package-Link Approval Gate

After the Complete Summary and before approval, show a clickable link to the
exact immutable FSM ZIP outside the business summary. The linked file must be
the one passed to Data Loader. If any field, relationship, or ZIP member
changes, rebuild, validate, regenerate the summary, and link a new ZIP before
seeking approval.

## Discovery Recommendation and Choice

| Situation | Outcome | Required Behavior |
|---|---|---|
| One or more verified suitable formula candidates | awaiting_choice | Explain each formula and associated template, requirement fit, material differences, unknowns and whether the saved template itself is reusable or only the formula is suitable |
| An initial creation request or supplied template name when compatible existing templates exist | awaiting_choice | Disclose compatible templates with their fit and differences, recommend reuse where appropriate, and ask whether to reuse or create new. The initial request or name does not replace confirmation after disclosure; do not force reuse |
| User chooses reuse of a specific existing template | reuse | Verify the saved template's complete suitability through VERIFY_DISCOVERED_TEMPLATE; no package, mutation or copied create row |
| User confirms creation after compatible-template disclosure using a verified candidate formula | create_new | Record the post-disclosure choice with the disclosed candidates and current requirement/environment fingerprints. Retain selected formula and source evidence, obtain the new name before package preparation, then use the existing formula/configuration gates. Never clone a template row |
| Multiple suitable formulas or material business unknowns remain | awaiting_choice | Show differences and ask a focused selection or requirement question; never select the first formula or treat unknowns as a match |
| Successful discovery finds no candidates or no suitable formula | direct-formula fallback | Explain the limited result and verify the explicit supplied formula. If none is supplied, request one or offer the owning formula workflow |
| Explicit formula constraint | preserve constraint | Show only matching formula identities unless the user changes the requirement. Different formulas are not silent substitutes |
| Current unchanged selection confirmed after disclosure is already recorded | preserve selection | Continue the recorded post-disclosure choice and verified evidence without repeating reuse/create or formula choices. An initial create request or supplied name alone is not a recorded decision; refresh only stale evidence before new preparation |

The existing FIND_MATCH stage still compares the final resolved configuration with the baseline. A recorded confirmation made after complete candidate disclosure satisfies the same unchanged reuse/create choice; do not prompt again. An initial creation request or supplied name does not satisfy this gate. Newly discovered exact or partial matches and material differences still require disclosure. Read-only reuse requires verified saved-template behavior; reusing a formula for a new template is a create path, not reuse of the saved template.

## Formula-Driven Input and Output Resolution

Source: Approved authoring plan, the existing Time Rules field-resolution pattern and the named local request/blueprint plus authoritative formula/provider evidence in ora_reference_lookups.md. Evaluate these gates locally after the declared lookups. This task owns template design; Fast Formulas owns formula changes and the framework owns approval and execution.

| Applies When | What Happens |
|---|---|
| A formula field contract is ready | Suggest only supported settings using explicit user requirements first, supported request-derived values, preserved update values for unchanged fields, formula constraints, documented Fusion defaults and then disclosed implementation choices. Formula fallback values explain behavior; do not promote them to business defaults automatically |
| A proposed setting is an implementation choice | Show the value and reason as a proposed choice, including Required flags, Save, friendly names, output grouping and any additional payroll outputs. A single justified choice may be confirmed with the existing complete-configuration approval; do not add a separate routine approval question |
| Multiple materially different supported choices remain | Present compatible choices and their business differences and obtain a focused decision before generating rows; do not silently choose one because the UI permits it |
| A control is disabled, hidden or not applicable | Explain the dependency using verified metadata: Value Set applies only to a Value set source; formula-calculated outputs do not request manually entered result values. Disabled controls are not missing required data |
| An additional user-defined output is proposed | Distinguish it from exact returned formula outputs and explain its time attribute, result group and business purpose. Add only when requested or justified in the complete proposal; never make two payroll outputs universal |
| A default is unavailable | Record unavailable default metadata internally, suggest a supported choice with a reason when possible, or ask only for a material unresolved business decision; never label an arbitrary choice as a Fusion default |
| A standalone template is requested | Complete the template task without asking for or creating a Time Rule. Record a parent only when an existing documented workflow actually establishes the dependency |

## Formula Configuration Disclosure

Alongside Complete Summary and Defaults Applied, retain Formula Configuration Disclosure for reasons, provenance and control applicability. Refer to the Rule Templates Input and Rule Templates Output rows instead of duplicating their complete setting lists; cover header choices here when needed. Use business labels; keep technical identity, source fingerprints and diagnostics in the internal resolution record.

| Business Field | Proposed Setting | Basis | Reason or Control Behavior |
|---|---|---|---|
| Example hours threshold | Fixed number | Formula-derived | Formula consumes numeric hours; Value Set is not applicable |
| Example required threshold | Yes | Implementation choice | Require rule authors to supply the threshold; this is not inferred from the parameter name |
| Example Save trigger | Not selected | Implementation choice | Select only if calculation during Save is intended |

Examples illustrate provenance and are not defaults for other formulas. Basis is User-specified, Formula-derived, Documented Fusion default, Implementation choice or Preserved update value. Identify actual defaults only in Defaults Applied. The final existing Data Loader approval confirms the complete resolved configuration; a configuration discussion or formula-recovery choice is not import approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TIMETMPLT.CHOOSE_DISCOVERY | decision | 3 | design_enforcement | reuse->TIMETMPLT.VERIFY_DISCOVERED_TEMPLATE;create_new->TIMETMPLT.VALIDATE_REQUIREMENTS;awaiting_choice->TIMETMPLT.DISCOVERY_CHOICE_REQUIRED | TIMETMPLT.VERIFY_CANDIDATE_FORMULAS | stop | When compatible templates exist, disclose fit and differences, recommend reuse where appropriate, and require a reuse/create decision confirmed after disclosure; retain that recorded choice without asking again |
| TIMETMPLT.FORMULA_FALLBACK | decision | 5 | design_enforcement | supplied->TIMETMPLT.VALIDATE_REQUIREMENTS;missing->TIMETMPLT.FORMULA_SELECTION_REQUIRED;recovery_requested->TIMETMPLT.FORMULA_HANDOFF_REQUIRED | TIMETMPLT.SEARCH_CANDIDATES | stop | Successful no-candidate or verified no-suitable result; preserve and directly verify the supplied formula, otherwise ask for a formula or offer its owning workflow |
| TIMETMPLT.SUGGEST_FIELD_VALUES | decision | 9 | design_enforcement | ready->TIMETMPLT.VALIDATE_FORMULA_VALUES;ambiguous->TIMETMPLT.RESOLVE_FIELD_CHOICES;unsupported->TIMETMPLT.FIELD_VALIDATION_ERROR;stale->TIMETMPLT.FIELD_RESOLUTION_STALE | TIMETMPLT.LOAD_FORMULA_CONTRACT | stop | Formula contract is ready; resolve supported settings with provenance, reasons and UI applicability |
| TIMETMPLT.RESOLVE_FIELD_CHOICES | decision | 10 | design_enforcement | confirmed->TIMETMPLT.VALIDATE_FORMULA_VALUES;pending->TIMETMPLT.FIELD_SELECTION_REQUIRED;invalid->TIMETMPLT.FIELD_VALIDATION_ERROR;stale->TIMETMPLT.FIELD_RESOLUTION_STALE | TIMETMPLT.SUGGEST_FIELD_VALUES | stop | Materially different supported options remain; record focused fingerprint-bound decisions |
| TIMETMPLT.PROPOSAL_GATE | decision | 13 | design_enforcement | proposal_complete->TIMETMPLT.CREATE_DEPENDENCY;proposal_incomplete->TIMETMPLT.PROPOSAL_ERROR | TIMETMPLT.FIND_MATCH | stop | A user-confirmed exact-match create, no fully compatible template, or an existing template update is requested |
| TIMETMPLT.COMPLETE_SUMMARY | step | 15 | design_enforcement | summary_ready->TIMETMPLT.PRESENT_VALIDATED_PACKAGE;summary_incomplete->TIMETMPLT.DEPENDENCY_ERROR | TIMETMPLT.CREATE_DEPENDENCY | stop | The validated configuration must be shown in a business-only Complete Summary including reconciled Rule Templates Input and Rule Templates Output tables, and Defaults Applied, before package linking or approval |
| TIMETMPLT.PRESENT_VALIDATED_PACKAGE | step | 16 | design_enforcement | package_linked->TIMETMPLT.APPROVAL_GATE;package_missing->TIMETMPLT.DEPENDENCY_ERROR | TIMETMPLT.COMPLETE_SUMMARY | stop | The exact validated FSM ZIP must be linked outside the business summary before approval |
