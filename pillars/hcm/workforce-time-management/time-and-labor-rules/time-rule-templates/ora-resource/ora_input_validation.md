# Time Rule Templates Input Validation

Source: User-provided template-first Time Rule authoring requirements, the required FSM CSV import route through core.data-loader, and the supplied Time Rule Templates ASM_SETUP_CSV_METADATA.xml, ORA_HWM_RULE_TMPLT, ORA_HWM_RULE_TMPLT_INPUT, ORA_HWM_RULE_TMPLT_USAGE, and translation CSV template reports.

## Immutable Update Fields

Source: User-provided Time Rule Template update restriction. These are saved
identity/association fields, not editable update settings. Resolve the exact
saved target before comparing any proposed changes; missing or omitted target
evidence is a blocker, not permission to create a replacement.

| Business Field | Saved Evidence | Update Rule |
|---|---|---|
| Name | Existing TemplateName in the verified current parent graph | Cannot rename or clear the saved name |
| Fast Formula | Existing FormulaId/FormulaName association and verified formula identity/scope | Cannot replace or clear the formula; a matching display name does not permit a different FormulaId or scope |
| Template Type | Existing TemplateType | Cannot change or clear the saved template type |
| Formula Type | FormulaTypeId and resolved type code/name from the owning Fast Formulas resolver for the saved formula | Cannot change or clear the saved formula type; do not confuse Formula Type with template Classification or invent a FormulaType CSV column |

For updates, omitted protected fields mean preserve the saved values. Explicitly
supplied identical values are no-ops; explicitly blank values or different
resolved identities are prohibited changes. Compare the proposed change set
and final package against the saved baseline before preview or submission.
Reject such changes with a field-level explanation before package generation;
do not ignore them, silently select another formula/template, rename through
an alternate key, or turn the update into a create. A different name, formula
or type requires a separately requested new-template creation workflow, not an
automatic fallback. Editable updates retain these four saved values unchanged.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Normalized template capability request | After discovery choice/fallback: create name and selected discovered or supplied formula identity; for update exact saved target; confirmed environment/effective context | Collect only missing creation/update identity after the search-first stage | Resolve the Fast Formula dependency and field contract first; complete formula-dependent settings before compatibility matching | Always | resolve_template_fast_formula |
| Template update identity | Exact existing TemplateName, current exported parent and child configuration, proposed changed fields, and unchanged fields to preserve | Stop before update proposal or package preparation | Resolve exactly one current exported template and calculate the explicit before-and-after change set | An existing Time Rule Template update is requested | find_compatible_time_rule_template |
| User-confirmed template create | Candidate disclosure, explicit confirmation to create despite one or more exact functional matches, requested new TemplateName, and normalized requested values | Do not prepare a package | Disclose compatible matches and require confirmation after disclosure; an initial creation request or supplied name is not confirmation. Preserve that recorded choice for unchanged intent/evidence; do not select or copy a source record | A requested create has one or more exact functional matches | find_compatible_time_rule_template |
| Template proposal | TemplateName, Description, Classification, TemplateType, ProcessType, FormulaName, FormulaId, RuleExecType, RunSummationLevel, RunTbbLevel, EffectiveStartDate, EffectiveEndDate, ordered inputs and parameters, ordered outputs and usages, Time Category handling, and result or payroll time-type behavior | Do not request approval and do not prepare an import | Complete the proposal from authorized source data and clearly mark unresolved fields | No fully compatible template exists | |
| Approval-bound proposal identity | Target Fusion environment, normalized template proposal, intended create operation, dependent Time Rule proposal when supplied, and proposal fingerprint | Treat approval as missing | Display the complete proposal and obtain explicit approval for the exact fingerprint | A new template is required | |
| Business-only approval summary | Every verified user-provided business value and every default actually applied, using business labels and populated child sections only | Do not link the package or request approval | Generate Complete Summary and Defaults Applied after package validation; omit blank, null, unused, metadata-only, and technical package values | Every live create or update | |
| Summary input/output reconciliation | Rule Templates Input and Rule Templates Output match every configured row in the exact validated package, including order, parameter types, Required, applicable value sets, source, groups, time attributes and applicable output settings | Stop before package linking or approval when a configured row is omitted, duplicated, extra or mismatched, or an applicable required value set is unresolved | Regenerate the business tables from verified structured values; use Not applicable only for inapplicable controls and None configured only when the configuration has no such rows | Every create or update approval summary | |
| FSM CSV import identity | TaskCode=ORA_HWM_MANAGE_RULE_TEMPLATES, TaskName=Time Rule Templates, operation=create or update, immutable CSV ZIP path, archive SHA-256, and core.data-loader task-validation envelope | Do not create an approval preview or submit an import | Prepare the setup-data CSV package for the exact task, validate it through core.data-loader, and bind the preview to the immutable archive | Every live create or update | |
| CSV package encoding and first headers | Every Time Rule Templates CSV file is UTF-8 without a byte-order mark; the exact first header is TemplateName for ORA_HWM_RULE_TMPLT.csv and ORA_HWM_RULE_TMPLT.TemplateName for ORA_HWM_RULE_TMPLT_INPUT.csv, ORA_HWM_RULE_TMPLT_USAGE.csv, ORA_HWM_RULE_TMPLT_TRANSLATION.csv, ORA_HWM_RULE_TMPLT_INPUT_TRANSLATION.csv, and ORA_HWM_RULE_TMPLT_USAGE_TRANSLATION.csv | Reject the entire package before import | Rewrite every CSV as UTF-8 without BOM, then re-read the first three bytes and parse the exact first header of every included file | Before any Time Rule Templates CSV import is previewed or submitted | |
| Fresh schema and field states | A fresh export supplies exact object headers and metadata. Create rows come from normalized intent; update rows retain unchanged fields from one verified current template graph and an explicit change set. Explicit blank strings, `0`, and `#null` retain their literal value | Stop preparation | Reprepare against the fresh export contract and validate the archive; do not clone a source record for a create | When creating or updating a Time Rule Template from an exported baseline | read_template_schema_contract |
| FSM package structure | The ZIP contains ASM_SETUP_CSV_METADATA.xml unchanged from the fresh export, a nonempty ORA_HWM_RULE_TMPLT.csv, and only requested child CSV objects declared by that export; every included CSV has its exact exported headers and equal-width rows | Reject the package before preview or approval | Reprepare the minimal package with the current headers and metadata; reject extra files, duplicate or blank parent TemplateName values, and orphan child rows | Every create or update package | read_template_schema_contract |
| ORA_HWM_RULE_TMPLT CSV row | TemplateName, ViewInstanceName, GroupingKey, ProcessType, RunSummationLevel, RunTbbLevel, TemplateType, FormulaName, FormulaId, EffectiveStartDate, EffectiveEndDate | Reject the row | Supply all fields marked required by the attached parent template report | When preparing an ORA_HWM_RULE_TMPLT row | |
| ORA_HWM_RULE_TMPLT_INPUT CSV row | ORA_HWM_RULE_TMPLT.TemplateName, InputName, ViewInstanceName, GroupingKey, DisplaySequence, ValueSetCode, ValueSetId1 | Reject the row | Supply all fields marked required by the attached input template report | When preparing an ORA_HWM_RULE_TMPLT_INPUT row | |
| ORA_HWM_RULE_TMPLT_USAGE CSV row | ORA_HWM_RULE_TMPLT.TemplateName, OutputName, UserDefinedOutName, ViewInstanceName, GroupingKey, DisplaySequence, ValueSetCode, ValueSetId1, TmAtrbFldSetId | Reject the row | Supply all fields marked required by the attached usage template report | When preparing an ORA_HWM_RULE_TMPLT_USAGE row | |
| Translation CSV relationship | The exact parent TemplateName header plus the child InputName or OutputName header where applicable, and the translation attributes documented in ASM_SETUP_CSV_METADATA.xml | Reject an orphan or ambiguous translation row | Resolve the row to exactly one parent, input, or usage row using its alternate-key path | When an applicable translation CSV contains data rows | |

## Export Usability with Isolated Omissions

Source: User-approved requirement to continue discovery when Fusion omits an existing template because of an invalid formula reference, provided export diagnostics establish a trustworthy usable remainder. This exception concerns discovery evidence only; it does not change batch import failure handling, formula validation or package approval.

| Check | Accepted Evidence | If Not Established |
|---|---|---|
| Export identity and integrity | Current target environment, accepted export identity and terminal result, readable CRC-valid ZIP, supported object headers and unchanged metadata | Export failure; stop discovery |
| Isolated omissions | Export diagnostics or available ProcessLog identify omitted templates and their reasons, and establish that the omissions are isolated rather than an unexplained truncation or object-level failure | Export coverage uncertain; stop discovery rather than infer a usable remainder |
| Usable template graphs | All parent, ordered input, usage and applicable translation objects for each retained template are present, joinable and internally consistent; diagnostics and graph checks establish completeness for those retained records | Do not use incomplete graphs; stop discovery when usable-record completeness or omission boundaries cannot be established |
| Explicit or selected omitted target | A requested update/reuse target is included in the verified usable records, or independently resolved through an existing declared owning workflow | Block that target; do not substitute another template or infer that it does not exist |

A terminal export with diagnosed isolated omissions and a verified usable remainder is usable_with_omissions, not an unusable partial export. Continue SEARCH_CANDIDATES and compatibility matching using only the verified usable graphs. Keep exact formula identity/type/content/compilation checks unchanged. A missing formula reference on an omitted template does not block inspection of unrelated verified candidates; do not require correction of that omitted reference as a prerequisite for this limited discovery.

Record export coverage as complete or limited_with_omissions in template_discovery_result, with omitted template names, reasons, diagnostic/evidence references, verified usable records and coverage boundaries. Disclose those omissions and reasons before presenting candidate recommendations or a no-match result. Say no suitable candidate was found among the usable exported records; never claim the environment contains no suitable template or formula. Direct-formula fallback remains available after that limited no-match result, using its existing verification gates. Missing diagnostic detail, unknown coverage, corrupted packages and failed exports are still failures, not no-match results.

This does not remove any required input/output/translation from a template being created or imported. Approval, native package validation and post-import verification retain their existing requirements.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Export integrity or completeness of the usable records cannot be established under Export Usability with Isolated Omissions | Lookup failure | Stop discovery; diagnosed isolated omissions alone do not block a verified usable remainder | find_compatible_time_rule_template |
| One or more fully compatible verified templates are found | Candidate disclosure required | Display every matching template and ask whether the user still wants a new template | find_compatible_time_rule_template |
| The user declines a new template after exact-match disclosure | Reuse ready | Reuse the selected exact match | find_compatible_time_rule_template |
| The user confirms a new template after exact-match disclosure | Create proposal required | Build the normalized requested configuration against the fresh schema; do not copy a source row | find_compatible_time_rule_template |
| Exactly one requested update target is found | Update proposal required | Display the current configuration and complete proposed change set, then prepare the FSM CSV package through core.data-loader | find_compatible_time_rule_template |
| More than one fully compatible or any partial-only candidate is found | User selection required | Display every candidate and material difference; do not select or create automatically | find_compatible_time_rule_template |
| No fully compatible template is found | Proposal required | Display the complete proposed template and any explicitly supplied parent relationship, then wait for explicit approval | find_compatible_time_rule_template |
| A child input, usage, or translation row does not resolve to exactly one parent path | Invalid | Stop and correct the alternate key or grouping key | |
| Any CSV starts with hexadecimal bytes EF BB BF or its parsed first header differs from the file-specific expected header | Invalid package encoding | Stop before import; create a new BOM-free package and repeat full package validation | |
| Effective-date or formula compatibility cannot be established from authorized source data | Blocked | Stop preparation until the missing compatibility evidence is supplied | |
| A live create or update is requested without a validated immutable FSM CSV ZIP and core.data-loader preview | Import blocked | Route the package through core.data-loader validation and preview before requesting import approval | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| TemplateName is not used as the sole compatibility match | Compare the normalized parent, ordered inputs, ordered usages, formula, condition support, execution, summation, reporting, Time Category, result or payroll time-type, parameter, and context characteristics | During lookup | find_compatible_time_rule_template |
| Fully compatible semantics | Every applicable requested characteristic is supported without an undisclosed functional gap | During lookup | find_compatible_time_rule_template |
| Exact-match create authorization | Require explicit confirmation after every exact match is disclosed | Before package preparation | find_compatible_time_rule_template |
| Partial compatibility semantics | Any missing, conflicting, or unverified applicable characteristic prevents automatic reuse | During lookup | find_compatible_time_rule_template |
| DisplaySequence values are positive integers and unique within the parent input or usage scope | Reject invalid or duplicate ordering | For ordered child rows | |
| EffectiveStartDate and EffectiveEndDate use a source-supported date format | Reject invalid date values | For parent rows | |
| UTF-8 BOM exclusion | Read the first three bytes of every included CSV and reject EF BB BF; a visual header check alone does not pass | Every CSV package | |
| File-specific first-header identity | Parse the first header after the byte check and require the exact documented header for that file | Every CSV package | |
| CSV row width | Parse every included Time Rule Templates CSV with the same CSV parser used for package validation; require each data row to contain exactly the number of fields in that file's header, including trailing empty fields | Before any package is previewed, approved, or submitted | |
| Parent and child package linkage | Require each included child row's parent TemplateName to resolve to exactly one included parent; require nonblank ViewInstanceName and GroupingKey on parent and child rows | Before any package is previewed, approved, or submitted | |
| Schema-driven field preservation | Use the fresh export's exact headers and preserve every supplied literal value, including trailing blanks, `0`, and `#null`; do not add, remove, reorder, or infer fields | When generating a Time Rule Template package | read_template_schema_contract |
| Proposal completeness | The displayed proposal includes every required template detail and explains how the dependent Time Rule will use it | Before requesting approval | |
| Business-only summary completeness | Complete Summary contains every verified user-provided business value and Defaults Applied contains every default actually applied; both omit blank, null, unused, metadata-only, and technical package values | After package validation and before package linking or approval | |
| Approval freshness | Approval is valid only for the exact proposal fingerprint and target Fusion environment; any material change requires a new display and approval | Before import handoff | |
| Import-route enforcement | Treat Time Rule Template creation and updates as FSM setup-data CSV imports through core.data-loader; the absence of a direct REST create or update endpoint is not a validation failure | Every live create or update | |
| Created-template verification | A refreshed authoritative export must reproduce the approved parent, ordered inputs, and ordered usages before the template is released for Time Rule use | After an approved import | find_compatible_time_rule_template |

## Discovery Input Boundary

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Search facts | Accept meaningful business behavior or an explicit formula constraint without requiring a template name, formula ID or full creation fields. Missing settings are unknown, not mismatches | New requests before create validation | find_template_formula_candidates |
| Formula suitability | Verify candidate source logic and current dependencies; separate formula fit from whether the saved template can be reused unchanged | Discovered formulas | verify_template_formula_candidates |
| Saved-template reuse | Require a specific selected template and complete saved behavioral fit, including unresolved suitability questions | Read-only reuse choice | verify_discovered_template_reuse |
| Creation boundary | Require the new name and selected verified formula before package preparation; retain explicit user creation intent even if an existing template matches | New template preparation | |
| Failure versus no match | Export and source-read failures stop discovery; diagnosed isolated omissions may continue only under Export Usability with Isolated Omissions. Limit any no-match result to verified usable exported records | Every discovery attempt | |

## Formula-Driven Configuration Validation

Source: Approved authoring plan and current formula/provider contracts described in ora_reference_lookups.md. Evaluate local normalized intent, formula_field_contract and template_configuration_resolution against the authoritative Fusion evidence already obtained by the declared resolvers; this evaluation adds no external route.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Verified formula dependency | Require one eligible, effective, compiled-valid formula and applicable called dependencies before using its contract | Every create or update | resolve_template_fast_formula |
| Complete field contract | Separate rule parameters, runtime inputs, returned outputs and header settings; reject conflicting or unsupported identities | Before field suggestions | inspect_template_formula_contract |
| Parameter semantics | Match parameter types and value sources to the formula data type and business meaning; number-like values do not establish category-ID or hours compatibility | Every exposed parameter | |
| Required flags | A template Required flag must have its own evidence or disclosed implementation-choice reason. Do not infer Required=Yes from a parameter name, accessor fallback, or mandatory CSV column | Every parameter | |
| Value-set applicability | Resolve selected ValueSetCode through hcm.workforce-time-management.time-and-labor-common.manage-value-sets using the named resolver; validate returned value type and business meaning. A selectable accounting value set is not proof of time-rule compatibility. For Time category, Fixed number/text/date or Message types, mark the value-set control not applicable unless current authoritative evidence says otherwise | When choosing parameter or user-defined output value sources | query_common_application_value_sets |
| Formula output identity and control state | Require each formula-sourced output to match an actual RETURN output. Formula-calculated measure/date values are supplied by the engine; do not require editable Value Type or Value Set controls on those rows | Formula-sourced outputs | |
| Additional outputs | Keep user-defined time attributes separate from formula outputs, disclose their purpose and output-group relationship, validate their allowed value type/source, and obtain configuration confirmation through the existing approval preview | Any added payroll or other time-attribute output | |
| Output groups | Bind the formula measure/start/stop outputs and any chosen user-defined attributes to compatible result groups; do not copy another formula output name or assume all formulas have under/over groups | Calculation outputs | |
| Header and trigger applicability | Validate execution, summation, reporting, message and empty-card options against their supported template/formula context. Save is an optional template/rule trigger, not a formula parameter; do not invent it from source code or apply it universally | Template header settings | |
| Field resolution | Require supported values, evidence, provenance, reason and control applicability for every relevant setting. Intentional optional blanks and not-applicable controls have reasons; they are not unresolved required inputs | Before compatibility matching and package generation | |
| Unchanged updates | Retain Name, Fast Formula, Template Type and Formula Type under Immutable Update Fields. Only supported editable fields may change through an explicit requested before/after set; do not reapply create suggestions to an update | Updates | |
| Stale resolution | Invalidate affected suggestions and choices on environment, formula identity/source/effective context, request or schema changes; return to formula resolution on a fresh run, never reuse stale approval | Resumed or changed requests | |

The post-discovery creation-validation check requires the requested create name (or exact update target), a supplied formula identity or meaningful behavior to resolve one, and target environment/effective context. Full formula-dependent settings are resolved by the subsequent contract stages; do not ask the user to supply formula IDs, RETURN names or all configuration fields before inspecting the dependency. Discovery itself accepts meaningful behavior or an explicit formula constraint without the new template name.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TIMETMPLT.VALIDATE_REQUIREMENTS | decision | 6 | validate_input | valid->TIMETMPLT.RESOLVE_FORMULA;invalid->TIMETMPLT.INPUT_ERROR | none | stop | After confirmed discovery creation or direct-formula fallback, explicit update, or unchanged approved continuation |
| TIMETMPLT.VALIDATE_FORMULA_VALUES | decision | 11 | validate_input | valid->TIMETMPLT.FIND_MATCH;invalid->TIMETMPLT.FIELD_VALIDATION_ERROR;stale->TIMETMPLT.FIELD_RESOLUTION_STALE | TIMETMPLT.SUGGEST_FIELD_VALUES | stop | Validate formula-driven configuration and any applicable confirmed choice before matching or package generation |
