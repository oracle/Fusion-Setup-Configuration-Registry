# Calculation Value Definitions Input Validation

## General CVD-RBO33 Range Item and Range Item Override End Date input contract

Accept ordinary CVD-RBO33 Range Item and Range Item Override requests through
the same registered BO route. Collect the parent and `RangeItems` target by
business values and one explicit inclusive end date; never request IDs. Resolve
one fresh exact target and inject
its current ValueDefnId, RangeDefId, physical start/end, LDG, and complete
timeline internally. Require a terminal `4712-12-31` slice, no future slice,
complete pagination, a boundary on or after the target start and before end of
time, and a parent range containing the complete target through the boundary.
Treat a Calculation Type that differs from the parent as preserved target state,
not as a different route or eligibility gate.

Bind the inputs to the fingerprint of the current finder-visible REST BO
registration and validate them with `../scripts/range_item_end_date_control.py`.
Proof names, IDs, dates, parent
type, unit, range bounds, calculation results, sibling counts, and unrelated
child topology are evidence, never eligibility allowlists. This contract does
not require a proof-selection flag, disposable fixture, fixed environment, or
particular parent/child structure.

## General Override Usage End Date

CVD-RBO32 is released through the registered REST BO and `core.data-loader`.
Use the standard `end_date_override_usage` profile in
`../scripts/registered_child_contract.py`; no proof-selection flag is required.
Accept user-selected business records and an explicit inclusive end date. The
resolver supplies all IDs, physical keys, the ancestor routing receipt, and
current registration evidence. Derive `SysEffectiveDate` from that end date and
include the resolved `ValueDefnId` after `RestAction` in the usage DAT.

Names, IDs, dates, LDGs, parent Calculation Types/units, Override Types, cards,
components, ValueSetCode values (including null), prior-history length, sibling
counts, and unrelated-child counts are not proof-fixture allowlists. The target
must still be unambiguous and eligible under the lifecycle checks below.

The separate controlled Override Usage Create comparison continues to use
`../scripts/override_usage_submission_control.py` when explicitly selected with
`controlled_submission_route_proof=true`. It is not a prerequisite to End Date.

## General CVD-RBO34 Override Usage Delete

Accept `delete_override_usage` for any freshly resolved exact Override Usage
whose complete logical history contains at least one physical slice. Collect the
parent, Allowed Override, and usage by business labels plus the selected current
slice; never request IDs, physical route keys, `SysEffectiveDate`, or REST
controls. Resolve all seven current item-key fields, the current owner/parent
route, complete expanded-parent and exact-ID history, pagination, and
preservation fingerprints internally.

Do not require an open-ended or terminal slice, no-future-slice state, a fixed
history length, empty siblings, or proof-specific values/topology. Validate the
current registered hierarchy and one exact payload-free `DELETE|OverrideUsages`
row with `RangeMode=ZAP` through `../scripts/registered_child_contract.py`.
Disclose permanent removal of all date-effective records before approval.

## Scope

This resource validates Calculation Value Definition reads, the current native
HDL plans, and the exact CVD-RBO18 Allowed Override Create, CVD-RBO21 Override
Usage Create, CVD-RBO22 Allowed Override Correct, CVD-RBO28 Allowed Override
Update, CVD-RBO24 Allowed Override
End Date, CVD-RBO25 Allowed Override Delete, CVD-RBO26 Override Usage
  Correct, CVD-RBO27 Override Usage Update, CVD-RBO32 Override Usage End Date,
  CVD-RBO34 Override Usage Delete,
  CVD-RBO33 Range Item and Range Item Override End Date,
CVD-RBO23 Value Definition Group Create, CVD-RBO29 Value Definition Group
Delete, CVD-RBO30 Value Definition Group Name Edit, and CVD-RBO31 Parent End
Date registered-BO plans. It does not execute
Fusion writes. Catalog-supported setup-task CSV export and import remain under
the task workflow declared in `SKILL.md`, including its shared export and
`core.data-loader` routing; a CSV request exits this native-HDL task-hook
contract and must not be converted to DAT.

End Date and Delete are distinct lifecycle effects. Each is available only
through its separately released operation profile and exact validation,
archive, approval, and reconciliation contract.

## Input Route Classification

Validate the requested operation before collecting mutation-specific fields.
Within this task-hook contract, only search, read, the released native HDL
profiles, CVD-RBO18, CVD-RBO21, CVD-RBO22, CVD-RBO28, CVD-RBO24, CVD-RBO25,
CVD-RBO26, CVD-RBO27, CVD-RBO31, CVD-RBO32, CVD-RBO33, CVD-RBO34, CVD-RBO23, CVD-RBO29, and CVD-RBO30 continue to detailed input collection. Route an explicit
setup-task CSV request back to the catalog-supported workflow in `SKILL.md`.
Another unavailable child write has no mutation input contract: return
`CVD_HDL_ROUTE_FROZEN` when a concrete but unproved route exists, or
`UNSUPPORTED` when no task-authorized write route exists, before lookup,
candidate authoring, approval, or dispatch.

## Large Choice Validation

For an omitted required business choice with more than 20 eligible values,
remain in `collecting`, ask for a business-name or business-code search term,
and present at most 20 sorted case-insensitive contains matches per page. Use a
server-side filter only when the selected resolver documents it; otherwise
complete pagination and filter locally. Never require an exact value that was
not shown, and never treat a single filtered match as a user selection.

## Input Kind and Continuation Contract

Classify every unresolved requirement before prompting. Use the corresponding
user-facing label verbatim:

| Input kind | Prompt label | Behavior |
|---|---|---|
| fusion_lov | Select from Fusion | Run the declared scoped lookup, present eligible business labels, and require an explicit selection. Apply Large Choice Validation when needed. |
| fixed_choice | Select one | Present the complete closed set of task-supported business choices. Do not run a Fusion LOV. |
| free_form | Enter a free-form value | Ask for user-authored text, a number, or a date and state its format or validation rule. Do not imply that Fusion supplies a list. |
| defaulted | No prompt unless an override is supported | Apply only a declared default and show it in the immutable preview. |
| derived_or_route_owned | No prompt | Resolve internally and never request an ID, link, semantic code, or service-controlled value from the user. |

For every supported mutation, follow the input-kind catalog and continuation
rules in this file, then resolve dependencies in
`ora_dependency_readiness.md`. All Fusion surrogate IDs are machine-only:
never request or display them in prompts, choices, approval previews, business
receipts, or conversational summaries.

Use this prompt catalog for supported operations:

| Business requirement | Input kind | Prompt detail |
|---|---|---|
| Operation, when it cannot be inferred | fixed_choice | Show only supported operation labels. |
| Legislative Data Group | fusion_lov | Show LDG names; retain its ID and legislation internally. |
| Existing Calculation Value Definition | fusion_lov | Search in the selected LDG and effective context and show business names. |
| Value Definition Group | fusion_lov | Show groups scoped to the selected LDG. |
| Calculation Type | fusion_lov | Show every current scoped CalculationTypeVO choice. CVD-HDL04 and CVD-HDL10 accept any exact selected row, including a customer-defined label, when the applicable parent payload and Range Item result shapes resolve from current metadata. CVD-HDL05/CVD-HDL09A/CVD-HDL09B/CVD-HDL09D/CVD-HDL12/CVD-HDL13 inherit and revalidate the exact current parent value. CVD-HDL11 likewise inherits and validates the existing parent's exact value. |
| Unit of Measure | fusion_lov | After Calculation Type is selected, first resolve the preliminary parent field state. Show eligible PAY_UNITS values only when that result makes UOM applicable. CVD-HDL04 and CVD-HDL10 accept any exact applicable value, including non-Money units, when both payload shapes resolve. Existing-parent Range Item profiles validate the parent's exact applicable unit instead of imposing a Money-only gate. |
| Retrieval Date, Currency, Periodicity, Database Item, Rate Definition, referenced Calculation Value Definition, Value Type, selected Enterable Value, Calculation Card, Calculation Component, and Value Set | fusion_lov | Run the field's declared resolver in its active scope. For CVD-RBO21, collect Value Set only when the user supplies it or current registration metadata marks ValueSetCode mandatory; it remains conditional on the current registered field contract. |
| Value Definition Group Action | fixed_choice | Select an existing group for parent Create, Create a new group through CVD-RBO23, edit only the Name of one exact group through CVD-RBO30, or permanently Delete one exact unreferenced group through CVD-RBO29. A new group must finish exact reconciliation before it can be selected in a separately approved parent Create. Name Edit preserves Base Name, LDG, identity, and references. Delete has no End Date equivalent and requires explicit permanence disclosure. |
| Name and Base Name | free_form | Nonblank text, at most 120 characters. |
| Effective As-of Date, Effective Start Date, Effective End Date, and mutation boundary | free_form | ISO date in YYYY-MM-DD format; the verified parent create is open-ended, so a supplied parent Effective End Date blocks that route. |
| From Value, To Value, and calculation result values | free_form | State the data type required by the selected parent Calculation Type. |
| Enterable Calculation Value Display Value | free_form | Nonblank display prompt. |
| Value Identifier | fusion_lov or free_form | Select exactly the source declared for the chosen Calculation Type, then label the prompt with that resolved input kind. |
| Calculation Type Override | No prompt | An independent calculation-type override on a regular RangeItem child is blocked while its mapping is unreliable. CVD-HDL11 does not prompt for another type; it derives the existing parent's exact live type. |
| Fusion IDs, semantic codes, legislation code, service-controlled dates, and returned links | derived_or_route_owned | Resolve from the current operation and never expose as a requested value. |

After each user answer:

1. Validate a fixed or free-form value, or resolve the selected LOV row.
2. If invalid or unresolved, explain the business rule and ask the same
   requirement again with its input-kind label.
3. If accepted, persist it only in the current operation, invalidate affected
   dependents, recompute the dependency order, and immediately run any lookup
   needed for the next requirement.
4. End the response with the next direct, actionable question. A compact batch
   is allowed only for independent requirements, and a partial batch answer
   advances immediately to the next unresolved requirement.

Do not end a `collecting` turn with only progress, a list of completed fields,
or "ask me for the next step." Stop this continuation only when the request is
ready for confirmation, completed read-only, blocked, cancelled, explicitly
paused, or awaiting mutation approval.

### CVD-MULTI-DAT-CONTINUATION

When current routing determines that one user prompt requires more than one
independent `.dat` load, record an ordered prompt-level load plan before the
first preview. Keep all supplied business values in the active prompt context,
but give each load a distinct operation ID, archive, preview, approval, receipt,
and reconciliation. This rule does not split a request that has a valid released
combined profile.

After each reconciled load, the next user-facing question is mandatory when the
plan still contains a pending load: report the completed/total count, name every
remaining load by business effect, state that the original prompt is not yet
complete, and ask whether to proceed with the next named load. Validate this
state with `../scripts/load_sequence_contract.py`. A yes/proceed response
continues collection or preparation only; it is not approval to upload or
initiate the next archive.

## QA-Facing Conversation Contract

Treat one user request and its follow-up answers as one active operation. Before
asking anything, extract every supplied business value, classify its input kind,
and retain each valid value in operation-local state. Do not ask again for an
LDG, date, name, parent, range, calculation type, unit, card, component,
currency, or other business value already supplied and still valid in the
current dependency scope. Values from another operation, example, archive, or
environment are not reusable input.

Apply these forward-progress rules:

1. Classify the requested operation first. If it is unsupported or outside a
   released profile, explain the exact restriction and any supported alternative
   before collecting mutation-specific details. Do not conduct a questionnaire
   for a route that cannot reach preparation.
2. Resolve supplied Fusion choices through the current scoped live LOV. A
   packaged semantic map may guide payload shape but must never restrict a
   tenant-valid business value.
3. After accepting or resolving all values already supplied, compute the ordered
   unresolved dependency list and ask only its first meaningful business
   question. Ask a compact batch only when every field in it is independent.
4. Never request an internal ID, source key, opaque item key, response link,
   semantic implementation code, registration ID, or loader control. Derive and
   retain those values only in machine state.
5. When a read-only lookup or preflight completes and no user-owned choice is
   missing, continue automatically through the remaining read-only checks and
   deterministic preparation. Do not wait for "continue." Stop only at a real
   missing choice, ambiguity, blocker, separate approval gate, explicit pause,
   cancellation, or completed read-only request.
6. When preparation succeeds, present the complete business summary, record and
   loader-row counts, operation effect, warnings or restrictions, and immutable
   archive fingerprint required by `ora_design_enforcement.md`. End with the
   immediate approval action; never report merely that preparation is next.

If an earlier selection changes, preserve only still-valid user-supplied values,
invalidate every affected dependent value and prior preview/approval, rerun the
required live lookups, and ask the next unresolved business question. Never
silently substitute a previous or first-listed value.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | search, read, create_parent, create_parent_with_range_item, create_range_item, create_range_item_override, correct_range_item_override, update_range_item_override, end_date_range_item_override, create_allowed_override, create_override_usage, create_value_definition_group, edit_value_definition_group, delete_value_definition_group, create_value_usage, correct_value_usage, update_value_usage, end_date_value_usage, delete_value_usage, create_related_element, correct_related_element, update_related_element, end_date_related_element, delete_related_element, correct_parent, update_parent, end_date_parent, delete_parent, correct_range_item, update_range_item, end_date_range_item, delete_range_item, correct_allowed_override, update_allowed_override, end_date_allowed_override, delete_allowed_override, correct_override_usage, update_override_usage, end_date_override_usage, or delete_override_usage | Stop and request one recognized operation; only search/read, the exact released native HDL profiles, CVD-RBO18, CVD-RBO21, CVD-RBO22, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27, CVD-RBO28, CVD-RBO31, CVD-RBO32, CVD-RBO33, CVD-RBO34, CVD-RBO23, CVD-RBO29, and CVD-RBO30 may execute normally | Classify the route before collecting mutation fields. Normalize both end_date_range_item and end_date_range_item_override to the same CVD-RBO33 RangeItems contract. Every ValueUsages or RelatedElements write returns UNSUPPORTED. Other unproved mutation profiles return CVD_HDL_ROUTE_FROZEN. | Always | |
| Create command isolation | A newly allocated operationId, collecting state, and business-value provenance belonging only to the current Create command | Reject inherited operation state before any lookup, archive, preview, or mutation | Initialize empty operation-local state and ingest only values supplied, selected, resolved, or freshly defaulted for this operation | create_parent, create_parent_with_range_item, create_range_item, create_range_item_override, create_allowed_override, create_override_usage, or create_value_definition_group | |
| Target context | environment alias, effectiveAsOfDate, LegislativeDataGroupId, Legislative Data Group name, and LegislationCode | Stop before target reads or planning a mutation | Resolve one exact legislative data group and derive its legislation code for workflow/display and REST lookup context | Always | find_legislative_data_group |
| Native HDL legislative key | Exact LegislativeDataGroupName from the selected current-operation LDG; LegislativeDataGroupId and LegislationCode absent from the DAT | Stop before archive generation | Retain IDs and legislation only in technical state and author the exact selected LDG name | create_parent or create_parent_with_range_item | find_legislative_data_group |
| Range Item Override native business keys | Exact LegislativeDataGroupName, ValueDefinitionName, and exact current CalculationTypeName derived from the fresh eligible-parent receipt; every target surrogate ID is absent from the DAT | Stop before archive generation | Retain target IDs only as read evidence and author the exact current business labels in the CVD-HDL11 Create, CVD-HDL12 Update, or CVD-HDL13 Correct row | create_range_item_override, update_range_item_override, or correct_range_item_override | find_parent_definition |
| Native HDL value group key | Exact ValueGroupName from the selected current-operation group; ValueGroupId absent from the DAT | Stop before archive generation | Retain the ID only as lookup evidence and author the exact selected group name | create_parent or create_parent_with_range_item | find_value_definition_group |
| Native HDL calculation type key | Exact CalculationTypeName from the selected current-operation type; CalcTypeId and CalculationTypeId absent from the DAT | Stop before archive generation | Retain the ID and semantic code only as validation evidence and author the exact selected type name | create_parent or create_parent_with_range_item | find_calculation_type |
| Parent identity | ValueDefnId plus the fresh effective-as-of item self link, or an exact parent name plus LDG and as-of date | Stop before parent or child access | Resolve exactly one effective parent and retain its returned links | Read, child create, or any parent/child lifecycle mutation | find_parent_definition |
| Range Item Override preservation baseline | One exact parent whose Calculation Type and applicable Unit of Measure resolve exactly in the current tenant, whose effective range is compatible with the requested open-ended row, and whose complete expanded read fingerprints every existing Range Item and unrelated child family | Stop before preview or archive generation | Resolve the parent by business labels, retain its live type/unit and complete preservation fingerprints internally, resolve the required result-slot shape, and require zero matching lower bounds plus zero overlaps when the bounds are comparable. Existing children do not block Create; central environment policy separately determines whether dispatch is authorized. | CVD-HDL11 create_range_item_override | find_parent_definition |
| Range Item Override Update target | One exact, authoritatively classified, terminal open-ended Range Item Override target selected from a complete expanded parent/timeline read; no future target slice; exact current parent/type/unit/bounds identity for pre-change addressing; a resolved current writable-field shape; and complete sibling and unrelated-child fingerprints | Stop before CVD-HDL12 preview or archive generation | Select the current target by parent, LDG, as-of date, From value, and physical start date; use To and current result values only to refine ambiguity. Retain the pre-change target identity and dates internally for addressing, plus sibling and other-child fingerprints; never request an ID. Siblings and other child families are preservation evidence, not isolation gates. | CVD-HDL12 update_range_item_override | resolve_range_item_override_update_shape |
| Range Item Override Update change | One explicit later ISO effective boundary and a nonempty canonical business-field delta resolved from the current `RangeItemOverride.dat` template, parent calculation semantics, typed-input or declared resolver rules, dependency compatibility, and exact read-back mappings. Any requested bound or result field is eligible when current metadata proves it writable; parent, LDG, Calculation Type, omitted fields, siblings, and unrelated children remain unchanged. | Stay in collecting for a missing boundary or requested value; reject a non-later or occupied boundary, empty delta, unresolved field shape, incompatible dependency, future target slice, reversed bounds, or a type-comparable overlap before approval | Collect only the boundary and unresolved requested business values, serialize the boundary as native `YYYY/MM/DD`, and author the exact live-template-supported changed and supporting fields in current template order. Do not restrict the delta to the field combination used by the proof. | CVD-HDL12 update_range_item_override | resolve_range_item_override_update_shape |
| Range Item Override Correct target | One exact physical Range Item Override slice selected from a complete expanded-parent read by parent, LDG, pre-change From value, and physical start date; To and current result values refine ambiguity; the selected dates, parent, LDG, Calculation Type, siblings, and unrelated-child fingerprints are retained | Stop before CVD-HDL13 preview or archive generation | Select the existing row by business values, keep the stable pre-change address and dates in machine state, and never request or author an ID. Existing siblings, unrelated children, and additional historical slices are preservation evidence rather than isolation gates. | CVD-HDL13 correct_range_item_override | resolve_range_item_override_correction_shape |
| Range Item Override Correct change | One nonempty canonical current-versus-requested delta across any current-template-writable bound or result field, with valid typed-input or declared resolver semantics, dependency compatibility, post-change bound ordering/overlap safety, and one exact expanded-read mapping per authored field | Stay in collecting for an unresolved desired business value; reject an empty delta as NO_OP, invalid bounds/overlap as INPUT_VALIDATION or CONFLICT, and an unresolved field contract as PAYLOAD_SHAPE_UNRESOLVED | Collect only unresolved requested business values. Derive `changedRangeItemFields` and `authoredRangeItemFields`, retain the selected physical dates and stable identity, and author exactly one in-place root MERGE with `SET PURGE_FUTURE_CHANGES N`. Do not restrict the correction to the proof's type, unit, bounds, result slot, sibling count, or field combination. | CVD-HDL13 correct_range_item_override | resolve_range_item_override_correction_shape |
| Parent create identity | Name, BaseName, EffectiveStartDate, Legislative Data Group label, and current-operation user selections for one existing value definition group, one calculation type, and Unit of Measure when applicable | Stay in collecting; do not author an archive or preview | Resolve complete in-scope choice sets and apply Large Choice Validation before asking the user to select every omitted semantic value | create_parent or create_parent_with_range_item | find_calculation_type |
| CVD-HDL04 parent payload shape | One exact current tenant Calculation Type and a preliminaryParentFieldState that classifies whether UOM applies; when applicable, one exact current tenant Unit of Measure; then a complete parentPayloadShape that classifies required/optional/forbidden fields and proves template membership, resolver lineage, and readable reconciliation for every conditional field | Return PAYLOAD_SHAPE_UNRESOLVED before archive generation without declaring an exact LOV value invalid | Resolve the preliminary field state through resolve_parent_payload_shape; collect and resolve UOM only when applicable; then finalize the shape, collect missing required business values, and author only its proved field set | create_parent | resolve_parent_payload_shape |
| Runtime-verified combined parent and child shape | One complete `parentPayloadShape` plus one complete `rangeItemResultShape`, both derived from the exact current Calculation Type, applicable Unit of Measure, live `ValueDefinition.dat` template, declared resolvers or typed-input rules, dependency compatibility, and exact parent/child read-back mappings. The combined create authors no EffectiveEndDate. | Return PAYLOAD_SHAPE_UNRESOLVED or CONTRACT_INCOMPLETE before archive generation without declaring an exact live value invalid | Resolve the parent and Range Item field sets independently, collect only required unresolved business values, then author the one parent plus one same-start child row in current template order | create_parent_with_range_item | resolve_range_item_result_shape |
| Existing value definition group | Current-operation user selection plus the exact group Name in the selected LDG | Stay in collecting before parent create | Present the scoped group choices or searchable bounded pages and require selection; do not reuse a prior operation's group | create_parent or create_parent_with_range_item | find_value_definition_group |
| Value Definition Group Name Edit target | Current-operation selection of one exact current Name plus Base Name in the selected LDG, a distinct requested Name, complete target and proposed-name pagination, exactly one current target, zero proposed-name collisions, its machine-resolved ValueGroupId, and a complete reference fingerprint | Stay in collecting for a missing requested Name or no match, present bounded choices for ambiguity, return NO_OP for an unchanged Name, or return CONFLICT for a collision | Resolve the exact group and proposed Name immediately before authoring; retain Base Name, LDG, ValueGroupId, and every reference as preservation evidence. Never request the ID, require zero references, or infer a target from a partial page. | edit_value_definition_group | resolve_value_definition_group_edit_target |
| Value Definition Group Delete target | Current-operation selection of one exact Name plus Base Name in the selected LDG, complete target pagination, exactly one current match, its machine-resolved ValueGroupId, complete reference pagination, and zero Calculation Value Definitions referencing that ID | Stay in collecting for no match, present bounded choices for ambiguity, or return DELETE_INELIGIBLE when referenced | Re-run the exact group and reference lookups immediately before archive authoring; never request the ID from the user or infer absence from a partial page | delete_value_definition_group | resolve_value_definition_group_delete_target |
| Unit of measure | Current-operation user selection plus exact UnitOfMeasure code and meaning when the selected calculation type makes UOM applicable | Stay in collecting before parent create | Present the PAY_UNITS choices or searchable bounded pages and require selection; do not default or reuse a prior operation's unit | create_parent or create_parent_with_range_item when UnitOfMeasure is applicable | find_unit_of_measure_code |
| Calculation value bounds | LowValue and HighValue for Create, or either bound when explicitly changed by Correct/Update | Stop before child preview | Ask only for unresolved requested bounds and validate the resulting interval against the selected parent calculation type and complete sibling collection. Use the pre-change bounds only to select an existing target; do not mistake them for immutable fields when current metadata marks a bound writable. | create_range_item, create_range_item_override, create_parent_with_range_item, correct_range_item, update_range_item, correct_range_item_override, or update_range_item_override | |
| Calculation value result | The calculation-type-specific result inputs represented by RangeValueA, RangeValueB, and RangeValueC and any future live-template-exposed result attribute, with each authored HDL field backed by a declared resolver or typed-input rule and exact REST read-back mapping | Stop before child preview or lifecycle preview | Derive the result shape internally; never ask the user to choose a payload shape, HDL field, resolver, or mapping. Ask only for each unresolved business result named by the resolved shape, then author only its live-template-supported HDL field. Map `Value1`, `Value2`, and `Value3` to `RangeValueA`, `RangeValueB`, and `RangeValueC`; require unique authored attributes and one unique expanded-read mapping for every authored result field. | create_range_item, create_range_item_override, create_parent_with_range_item, correct_range_item, update_range_item, correct_range_item_override, or update_range_item_override | resolve_range_item_result_shape |
| Enterable calculation value | One exact OverrideType selection and a nonblank Prompt | Stay in collecting before CVD-RBO18 preview | Resolve one eligible override type for the selected parent's Calculation Type and collect the display prompt; derive dates and IDs internally | create_allowed_override | find_override_type |
| Allowed Override correction target | One exact physical slice of an existing Allowed Override selected by parent, LDG, as-of date, current business values, and retained slice dates; complete pagination; a current self link; and complete fingerprints for every other timeline slice and nested Override Usage | Stop before CVD-RBO22 preview | Resolve the current row from the complete expanded parent, retain its current item key and physical dates internally, fingerprint its history and nested usages for unchanged reconciliation, and never request an ID or date key from the user. Existing history or nested usages do not block Correct. | correct_allowed_override | find_allowed_override |
| Allowed Override correction change | One nonempty canonical desired-state delta whose fields are present, writable, non-hidden, non-excluded, dependency-compatible, and read-back mapped in the current AllowedOverrides registration/template | Stay in collecting for an unresolved requested business value; reject an empty delta as NO_OP, an unresolved field contract as PAYLOAD_SHAPE_UNRESOLVED, and an effective-key collision as CONFLICT | Collect only user-facing desired values. Resolve `allowedOverrideCorrectionShape` from current metadata and live LOVs, retain the pre-change item key for routing, and author the validated delta in current template order. Prompt is one supported field, not an eligibility allowlist. | correct_allowed_override | resolve_allowed_override_correction_shape |
| Allowed Override End Date target | One exact existing open-ended Allowed Override selected by parent, LDG, as-of date, current Prompt, Override Type, and physical slice; complete timeline, nested-usage fingerprints, pagination, and a current self link are present | Stop before CVD-RBO24 preview | Resolve the current row by business labels, retain its IDs, dates, prior history, and nested-usage state internally, and never request an ID or route key. Existing history and nested usages are preservation scope, not eligibility gates. | end_date_allowed_override | find_allowed_override |
| Allowed Override End Date boundary | One explicit inclusive end date on or after the retained physical start and before 4712-12-31 | Stay in collecting for a missing boundary; reject an out-of-range date as INPUT_VALIDATION | Collect the inclusive business date and explain that the row remains active through that date and is absent the following day | end_date_allowed_override | |
| Allowed Override Delete target | One exact existing Allowed Override physical row selected by parent, LDG, as-of date, current Prompt, Override Type, and retained physical range; complete timeline, nested-usage topology, pagination, and a current self link are present | Stop before CVD-RBO25 preview | Resolve the row by business labels, retain its history and nested-usage counts for disclosure and readback, and require explicit destructive approval only after the immutable preview. Never request IDs or substitute End Date. Existing history and nested usages do not block preparation; Fusion's resulting deletion scope is reported for QA. | delete_allowed_override | find_allowed_override |
| Usage rule parent | One exact Allowed Override selected by Prompt and Override Type, plus its fresh physical range and nested OverrideUsages collection | Stay in collecting before CVD-RBO21 preview | Resolve exactly one Allowed Override from the active parent; inject its ID internally into the DAT and never request it from the user | create_override_usage | find_allowed_override |
| Usage rule hierarchy | One exact Calculation Card and one exact Calculation Component belonging to that card; current LDG identity is route-owned; when a Value Set is requested or current metadata marks it mandatory, one exact eligible TABLE value set and a complete current ValueSetCode field contract | Stay in collecting before CVD-RBO21 preview | Resolve the LDG and card first, then its component. Do not default a Value Set. When applicable, validate current template membership, writable/non-hidden/non-excluded attribute metadata, mandatory status, field order, and read-back mapping, then resolve the exact business value through find_table_value_set. Inject component, LDG, and ValueSetCode internally; never request an ID. | create_override_usage | find_calculation_card |
| Override Usage correction target | One exact existing usage selected by parent, Allowed Override, LDG, as-of date, Calculation Card, current Calculation Component, and physical slice; complete expanded-parent pagination plus one exact usage-detail read return all seven current item-key fields | Stop before CVD-RBO26 preview | Resolve the existing usage by business labels, retain its usage ID, usage dates, current component ID and component dates, card ID, Allowed Override ID, and LDG ID internally, and never request or display those keys | correct_override_usage | find_override_usage_receipt |
| Override Usage correction change | One nonempty canonical desired-state delta whose fields are present, writable, non-hidden, non-excluded, dependency-compatible, and read-back mapped in the current OverrideUsages registration/template | Stay in collecting for an unresolved requested business value; reject an empty delta as NO_OP, an unresolved field contract as PAYLOAD_SHAPE_UNRESOLVED, and an effective-key or dependency collision as CONFLICT | Collect only user-facing desired values and resolve `overrideUsageMutationShape`. Retain the seven pre-change item-key values for routing. When Calculation Component changes, validate its card dependency and duplicate semantics; do not apply that component-specific check to unrelated writable fields. | correct_override_usage | resolve_override_usage_mutation_shape |
| Override Usage update target | One exact terminal open-ended slice of an existing usage selected by parent, Allowed Override, LDG, as-of date, Calculation Card, current Calculation Component, and physical start; complete expanded-parent and exact-usage reads return all seven current item-key fields and prove a complete timeline with no future slice | Stop before CVD-RBO27 preview | Resolve the usage by business labels, retain its seven current item-key values and every earlier-slice fingerprint internally, and never request or display those keys. Earlier history does not block Update. | update_override_usage | find_override_usage_receipt |
| Override Usage update change | One explicit later ISO effective boundary and one nonempty canonical desired-state delta whose fields are present, writable, non-hidden, non-excluded, dependency-compatible, and read-back mapped in the current OverrideUsages registration/template | Stay in collecting for a missing boundary or requested value; reject a non-later or occupied boundary, future slice, empty delta, unresolved field contract, or effective-key/dependency collision before approval | Collect the boundary and only unresolved user-facing desired values, then resolve `overrideUsageMutationShape`. Retain the seven pre-change item-key values for routing and history. Apply component/card or value-set validation only when that corresponding field changes. | update_override_usage | resolve_override_usage_mutation_shape |
| Override Usage End Date target | One exact terminal open-ended usage selected by parent, Allowed Override, LDG, as-of date, Calculation Card, current Calculation Component, and physical start; complete expanded-parent and exact-usage reads return all seven current item-key fields and prove complete pagination, a complete timeline, and no future slice | Stop before CVD-RBO32 preview | Resolve the usage by business labels, retain all seven current item-key values, owning Allowed Override, ancestors, prior timeline, siblings, and unrelated-collection fingerprints internally, and never request or display IDs or opaque keys. Existing prior history is preservation scope, not a fixture gate. | end_date_override_usage | find_override_usage_receipt |
| Override Usage End Date boundary | One explicit inclusive ISO end date on or after the retained usage start and before `4712-12-31` | Stay in collecting for a missing boundary; reject an out-of-range date as INPUT_VALIDATION | Collect only the business date and explain that the selected usage remains active through that date and is absent the following day. Never default or reuse the proof date. | end_date_override_usage | resolve_override_usage_end_date |
| Override Usage Delete target | One exact current Override Usage selected by parent, Allowed Override, LDG, as-of date, Calculation Card, current Calculation Component, and physical slice; complete expanded-parent and exact-ID reads return all seven current item-key fields, complete pagination, a complete logical timeline with at least one physical slice, and preservation fingerprints | Stop before CVD-RBO34 preview | Resolve the target by business labels, retain the current seven-field item key and all physical history internally, and disclose that every date-effective record for the selected usage will be permanently removed. Earlier/future slices, siblings, and unrelated collections are reconciliation scope, not eligibility blockers. Never request or display IDs or opaque keys. | delete_override_usage | resolve_override_usage_delete |
| Range Item or Range Item Override End Date target | One exact terminal open-ended `RangeItems` row selected by parent Name, LDG, as-of context, From value, and physical start; To value, Calculation Type, and current results may refine ambiguity. Complete expanded-parent and timeline reads prove complete pagination, no future slice, and retain parent, target Calculation Type/result state, sibling, Allowed Override/Usage, and unrelated-collection fingerprints. | Stop before CVD-RBO33 preview | Resolve the target by business values, retain RangeDefId, ValueDefnId, physical dates, and registration keys internally, and never request or display IDs or opaque keys. A target Calculation Type different from the parent uses the same route. Existing parent semantics, history, siblings, and other child collections are preservation scope, not fixture gates. | end_date_range_item or end_date_range_item_override | find_range_item |
| Range Item or Range Item Override End Date boundary | One explicit inclusive ISO end date on or after the retained target start and before `4712-12-31`, contained by the parent range | Stay in collecting for a missing boundary; reject an out-of-range date as INPUT_VALIDATION | Collect only the business date and explain that the selected target remains active through that date and is absent the following day. Never default or reuse a proof date. | end_date_range_item or end_date_range_item_override | resolve_range_item_end_date |
| Child mutation target | One exact active Range Item selected by parent name, LDG, as-of date, From value, and item start date; retain its internal ID and complete physical range only as read evidence | Stop before child preview | Resolve from the current expanded parent and never request an ID from the user | Supported Range Item Correct, Update, or Delete | find_range_item |
| Date-effective mutation | operation profile, boundary date or complete delete range, selected business identity, and fresh target fingerprint | Stop before preview | Re-read the exact slice and bind it to the operation-specific native HDL identity. Parent Correct or Parent Update uses a freshly resolved machine-only ValueDefnId when Name is among the changed fields; that addressing detail never becomes a user input. | Supported Parent or Range Item Correct, Update, or Delete | find_parent_definition |
| Range Item Correct desired state | One exact selected physical child slice and a nonempty canonical current-versus-requested delta across any current-template-writable bound or result field; parent, LDG, Calculation Type, physical dates, omitted fields, siblings, and unrelated children remain unchanged | Stay in collecting until the desired business state is complete; return NO_OP when canonical current and requested values are equal, regardless of a caller-supplied changed-field list; reject reversed bounds or a type-comparable overlap | Resolve `rangeItemResultShape`, current-template writability, current business-value resolver or typed-input semantics, dependency compatibility, bound ordering/overlap, and `rangeItemReadbackMappings`; derive `changedRangeItemFields` internally and author stable pre-change addressing plus that delta and any proved supporting fields | CVD-HDL09A correct_range_item | resolve_range_item_result_shape |
| Range Item Update desired state | One exact terminal open-ended child slice, one explicit later unoccupied boundary, no future target slice, and a nonempty canonical current-versus-requested delta across any current-template-writable bound or result field; parent, LDG, Calculation Type, existing dates, omitted fields, siblings, and unrelated children remain unchanged | Stay in collecting until boundary and desired business state are complete; reject a non-later/occupied boundary, canonically empty delta, unresolved field shape, reversed bounds, or a type-comparable overlap before archive generation | Resolve `rangeItemResultShape`, current-template writability, current resolver or typed-input semantics, dependency compatibility, bound ordering/overlap, and `rangeItemReadbackMappings`; derive `changedRangeItemFields` internally and author one future slice with the stable pre-change address plus that delta and any proved supporting fields | CVD-HDL09B update_range_item | resolve_range_item_result_shape |
| Parent Correct target and desired state | One exact selected parent slice plus at least one user-supplied desired business-field value; Effective Start Date selects the slice and is not itself corrected | Stay in collecting until the target and desired state are unambiguous; stop before archive generation if the resolved delta is empty | Read the complete current slice and children, compare current and desired state, and build `correctionPayloadShape`, `changedParentFields`, and `changedParentReadbackMappings`. Each changed field must be writable in the current live `ValueDefinition.dat` template, resolved through its current REST/LOV contract, and readable for reconciliation. | CVD-HDL07A or CVD-HDL07D correct_parent | resolve_parent_correction_shape |
| Parent Correct identity and preservation | Base Name, LDG, physical start/end dates, omitted parent fields, existing children, and unrelated slices are retained; child presence or multiple slices alone never makes Correct ineligible | Reject an attempted immutable-identity or effective-boundary change; otherwise preserve the complete fresh fingerprint | Author only the stable operation identity plus the nonempty validated changed-field set. When Name changes, run a complete scoped collision scan and use a fresh operation-local ValueDefnId internally; Name may change together with other supported fields. | CVD-HDL07A or CVD-HDL07D correct_parent | resolve_parent_correction_shape |
| Parent Update target and desired state | One exact terminal open-ended target, one explicit later unoccupied effective boundary, and at least one user-supplied desired business-field value that differs from the current value; Base Name, LDG, existing slice starts, pre-existing historical boundaries, and every other immutable key remain unchanged. Name is an eligible changed business field when the live template marks it writable, a fresh operation-local ValueDefnId addresses the selected parent, and a complete scoped lookup proves the proposed Name has no collision. Fusion may close the selected terminal slice on the day before the new boundary. | Stay in collecting until the target, boundary, and desired state are unambiguous; reject an occupied or non-later boundary, an empty delta, an unresolved or colliding proposed Name, or any other immutable-identity change before archive generation | Read the complete current parent, child, and timeline state and build `updatePayloadShape`, `changedParentFields`, `authoredParentFields`, and `changedParentReadbackMappings`. Every changed field, including Name, must be writable in the current live `ValueDefinition.dat` template, resolved through its current REST/LOV contract or explicit typed-input validation, readable for exact reconciliation, and compatible with retained dependencies and children. Retain the old Name as pre-change selection evidence and resolve ValueDefnId internally only when Name changes. | CVD-HDL07B update_parent | resolve_parent_update_shape |
| Parent End Date target | One exact current open-ended parent slice selected by business Name, LDG, and effective context, with complete pagination, physical timeline, expanded-child topology, target fingerprint, child-topology fingerprint, and one current registered-root receipt | Stop before CVD-RBO31 preview | Resolve every target-specific value fresh through `find_parent_definition` and `resolve_registered_cvd_business_object`; retain the machine-only ID and physical dates only for registered-root routing. Existing history and children are preservation scope, not fixture gates. | CVD-RBO31 end_date_parent | resolve_parent_end_date |
| Parent End Date boundary | One explicit inclusive ISO end date on or after the retained physical start and before `4712-12-31` | Stay in collecting for a missing boundary; reject an out-of-range date as INPUT_VALIDATION | Collect only the business date and explain that the parent remains active through that date and is absent the following day. Never default or reuse the proof date. | CVD-RBO31 end_date_parent | resolve_parent_end_date |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Any target operation is requested | Valid only when one exact LDG, legislation code, and effective-as-of date define the scope | Resolve the scope before any dependent lookup | find_legislative_data_group |
| A parent create is requested | Valid only when the current operation records explicit user selections for the value definition group, calculation type, and applicable unit of measure, and the selected values resolve in the same LDG and effective context | If any choice was omitted, complete its read-only LOV, apply Large Choice Validation, and remain in collecting; otherwise resolve the selected values and apply parent defaults | find_calculation_type |
| A combined parent and Range Item create is requested | Eligible for CVD-HDL10 when one new parent's complete metadata-driven payload shape and every requested same-start Range Item's complete result shape resolve from the exact current calculation type, applicable unit, live template, field resolvers or typed-input contracts, dependency rules, and read-back mappings | Resolve all parent labels, collect bounds and only the result values required by each `rangeItemResultShape`, derive child starts from the parent, require zero exact parent matches and zero duplicate or type-comparable overlapping ranges across both the requested batch and current scope, and author one parent plus all validated child rows in one native HDL archive. The one-child proof fixture is not a count limit. | resolve_range_item_result_shape |
| A standalone CVD-HDL04 parent Calculation Type resolves exactly and, after preliminary field-state resolution, every applicable Unit of Measure resolves exactly | The business selections are valid regardless of delivered/customer-defined label or Money/non-Money unit | First determine UOM applicability, collect UOM only when applicable, then finalize parentPayloadShape; collect its required conditional values and stop as PAYLOAD_SHAPE_UNRESOLVED only if the complete field/read-back contract cannot be proved | resolve_parent_payload_shape |
| A Range Item create is requested | Eligible for CVD-HDL05 when one exact parent, current native child template, calculation semantics, applicable unit, result fields, declared resolvers or typed-input rules, dependency compatibility, and exact read-back mappings establish a complete `rangeItemResultShape` | Resolve the exact parent and complete sibling fingerprint, collect Effective Start Date, bounds, and only the required result values, then require no duplicate lower bound and no type-comparable overlap before authoring one native child row. Existing siblings or unrelated child families are retained state, not blanket blockers; CVD-HDL11 remains a separate root route. | resolve_range_item_result_shape |
| A Range Item Override create is requested | Eligible for CVD-HDL11 against one exact parent whose exact Calculation Type, applicable Unit of Measure, required result-slot shape, compatible effective range, and complete existing-child preservation fingerprints are established from current tenant evidence | Collect explicit Effective Start Date, From, To, and every result required by the resolved shape; require zero existing Range Items with the proposed lower bound and no type-comparable overlap; author one independent-root RangeItemOverride row using only current-template-supported fields. Existing Range Items and unrelated child families are retained state, not isolation gates; central environment policy governs dispatch. | find_parent_definition |
| A Range Item Override Update is requested | Eligible for CVD-HDL12 when one exact terminal open-ended target, no future slice, one explicit later unoccupied boundary, a nonempty canonical current-versus-requested delta across current-template-writable bound or result fields, and complete sibling/unrelated-child fingerprints resolve from current evidence | Resolve the parent and target by business labels, retain the pre-change business key for addressing, read the complete timeline immediately before, on, and after the boundary, validate post-change bound ordering and type-comparable overlap, then author one independent-root `RangeItemOverride` MERGE with `SET PURGE_FUTURE_CHANGES N` and only the live-template-supported changed/supporting fields. Never request or author an ID, and never require an isolated parent or the proof fixture's field combination. | resolve_range_item_override_update_shape |
| A Range Item Override Correct is requested | Eligible for CVD-HDL13 when one exact selected physical slice, a nonempty canonical current-versus-requested delta across current-template-writable bound or result fields, and complete target/sibling/unrelated-child fingerprints resolve from current evidence | Resolve the target by business labels and its stable pre-change address, retain its physical dates, validate every changed/supporting field and any post-change bounds against current metadata and complete siblings, then author one independent-root `RangeItemOverride` MERGE with `SET PURGE_FUTURE_CHANGES N`. The correction is in place: it creates no later effective slice. | resolve_range_item_override_correction_shape |
| A calculation value is requested | Valid only when the supplied result fields match `rangeItemResultShape`: each field is writable in the applicable live template, has a declared current resolver or typed-input contract, is dependency-compatible, and has an exact read-back mapping | Collect every required unresolved result field, reject unsupported extras instead of silently dropping them, and preserve omitted current result fields for lifecycle operations | resolve_range_item_result_shape |
| An explicit calculation type override is requested for a RangeItem | Invalid because the short-code-to-ID mapping can resolve an unusable value | Record the historical inheritance observation and stop; do not author a child row | |
| An Allowed Override create is requested | Eligible only for CVD-RBO18 against one exact active parent, one exact eligible Override Type, one nonblank Prompt, zero active `AllowedOverrideFUK1`-equivalent collisions across parent, physical dates, Override Type, legislation scope, and LDG, and a current discoverable registered hierarchy. Prompt is display data and does not make a Create key unique. | Resolve all business choices, hydrate every active child with its parent/legislative context, block on any entity-key collision, derive the parent range and IDs internally, then author one AllowedOverrides POST row with ISO dates and effectiveOf. Never ask for an ID. | find_override_type |
| An Override Usage create is requested | Eligible only for CVD-RBO21 against one exact active parent and Allowed Override, one exact card/component pair, zero exact component duplicates beneath that Allowed Override, and the complete current three-level registered hierarchy. The base row omits ValueSetCode. A supplied or currently mandatory Value Set is eligible only when current registration/template/attribute metadata proves ValueSetCode writable and non-excluded and the live TABLE-value-set lookup resolves exactly once. | Resolve every business choice and hierarchy ID internally. Author one OverrideUsages POST row with ISO dates and effectiveOf, adding the exact returned ValueSetCode in current template order only for the proved optional-field shape. Never ask for an ID or ValueSetId. | find_allowed_override |
| An Override Usage Correct is requested | Eligible for CVD-RBO26 against one exact existing physical usage when `overrideUsageMutationShape` proves a nonempty canonical delta across current-template-writable business fields, exact read-back mappings, compatible dependencies, complete expanded-parent and exact-usage reads, and the current ancestor-as-of OverrideUsages PatchUrl with seven physical item keys | Retain all seven pre-change item-key values from fresh reads for addressing and author one OverrideUsages PATCH correction row in current template order. Apply same-card and duplicate-component checks only when `DirCardComponentDefId` changes; apply the appropriate live resolver and dependency checks to every other changed field. Never ask for an ID or substitute Update. | resolve_override_usage_mutation_shape |
| An Allowed Override Correct is requested | Eligible for CVD-RBO22 against one exact selected physical row when `allowedOverrideCorrectionShape` proves a nonempty canonical delta across current-template-writable business fields, exact read-back mappings, collision/dependency compatibility, complete pagination, complete timeline and nested-usage preservation fingerprints, a current self link, and the current registered AllowedOverrides PatchUrl | Retain the pre-change item key and selected physical dates internally; author one AllowedOverrides PATCH correction row in current template order. Prompt is the proven example, not the only eligible field. Never ask for an ID. Existing history and nested Override Usages must remain unchanged but do not block Correct. | resolve_allowed_override_correction_shape |
| An Allowed Override Update is requested | Eligible for CVD-RBO28 against one exact terminal open-ended physical row with no future slice, one explicit later unoccupied boundary, complete timeline and nested-usage evidence, and an `allowedOverrideUpdateShape` containing a nonempty metadata-validated business-field delta | Retain the pre-change item key and physical range, author one AllowedOverrides PATCH row with `RangeMode=UPDATE` at the explicit boundary, and reconcile the requested state before and on the boundary. Fusion may expose the change only from the boundary or across the logical history; record `allowedOverrideUpdateScope` instead of treating either observed scope as a skill-side failure. | resolve_allowed_override_update_shape |
| An Allowed Override End Date is requested | Eligible for CVD-RBO24 against one exact open-ended physical row with complete timeline, nested-usage preservation evidence, pagination, a current self link, current PatchUrl registration, and one explicit valid inclusive boundary | Retain the target, physical range, prior history, and nested usages internally; author one AllowedOverrides PATCH row with END_DATE effectiveOf. Do not author Prompt or Override Type and never substitute Delete. | find_allowed_override |
| An Allowed Override Delete is requested | Eligible for CVD-RBO25 against one exact selected physical row with complete timeline, nested-usage topology, pagination, a current self link, and current item PatchUrl registration; multiple history slices or nested Override Usages are disclosed but are not task-local eligibility gates | Retain the exact selected target and physical range internally; author one payload-free AllowedOverrides DELETE row with DELETE_CHANGES effectiveOf. Require a permanence and possible broader-scope warning plus exact target-bound approval. After Fusion completes, report the observed history and nested-usage effect for QA instead of declaring either scope correct or incorrect. | find_allowed_override |
| A Value Set is requested for Override Usage Create | Conditionally eligible. Current published OverrideUsages registration and live template must expose ValueSetCode in known order; complete child-attribute and payload-exclusion metadata must prove it writable, non-hidden, and non-excluded; find_table_value_set must return one exact TABLE row; and readback must expose ValueSetCode. | Author the exact returned Code, never ValueSetId. If current metadata explicitly omits, excludes, hides, or marks the field non-writable, report Value Set as UNSUPPORTED before approval and offer the base Create without silently removing the request. If metadata is unavailable, incomplete, or contradictory, return PAYLOAD_SHAPE_UNRESOLVED or REGISTERED_BO_CONTRACT_DRIFT. Zero, many, or non-TABLE LOV results remain NOT_FOUND, AMBIGUOUS, or INPUT_VALIDATION. | find_table_value_set |
| Parent Correct is requested | Resolve one exact physical slice and normalize all supplied desired business fields into a current-versus-requested delta. Accept any single-field or multi-field combination whose fields are writable in the live `ValueDefinition.dat` template, whose business values resolve through current REST/LOV evidence, and whose fields have authoritative read-back mappings. Child rows and additional timeline slices are retained, not used as blanket blockers. | Build `correctionPayloadShape`, author only the nonempty validated delta plus stable identity, preserve immutable identity/dates/children/unrelated slices, validate one immutable archive, and require target-bound approval and pre-dispatch revalidation. If Name changes, use the CVD-HDL07D machine-key variant with a fresh internal ValueDefnId and collision scan; never request or display the ID. | resolve_parent_correction_shape |
| Parent Update is requested | Eligible for CVD-HDL07B after one explicit CVD-HDL07S target selection and authoritative environment classification prove an exact terminal open-ended slice, a complete timeline with no conflicting future slice, a later unoccupied boundary, and a nonempty metadata-resolved desired-state delta. Existing children and historical slices are fingerprinted and preserved; they do not block Update unless current dependency evidence proves a requested field incompatible with them. A requested Name change additionally requires a fresh operation-local ValueDefnId and zero proposed-Name collisions; it is not route-frozen. | Build and validate one metadata-driven future-slice archive, then require target-bound immutable approval and pre-dispatch revalidation. Central environment authorization governs whether the classified target may be mutated; nonproduction is not a business-shape eligibility gate. | resolve_parent_update_shape |
| Parent Delete is requested | Eligible only for CVD-HDL07C after authoritative environment classification, one explicit CVD-HDL07S target selection proves zero children, and complete timeline evidence proves exactly one physical slice. Production or nonproduction classification is not a task-local business-shape gate. | Build and validate the complete-range one-row Delete archive, then defer environment authorization to central execution policy and require its destructive-action approval plus target-bound pre-dispatch revalidation | find_parent_definition |
| Parent End Date is requested | Eligible for CVD-RBO31 when one exact current open-ended parent, complete pagination/timeline/expanded-child topology, an explicit inclusive boundary within the selected slice, and the current root user-key/PatchUrl/template/exclusion contract are all proved. The runtime proof establishes this general route, not its fixture values; UI evidence is not execution authority. | Resolve the target, registration, physical dates, ID, and fingerprints fresh; validate the exact one-row root PATCH archive with `../scripts/registered_child_contract.py`; then require an immutable preview, fresh target-bound approval, one submission through `core.data-loader`, terminal one-loaded/zero-failed detail, and independent reads before, on, and after the boundary. | resolve_parent_end_date |
| Override Usage End Date is requested | Eligible for CVD-RBO32 when one exact terminal open-ended usage, complete hierarchy/pagination/timeline, no future slice, all seven current item-key values, an explicit inclusive boundary within the selected slice, and the current three-level hierarchy/PatchUrl/template contract are proved. The UI observation establishes only the downstream mechanism; the governed loader contract establishes execution. Proof values are never reusable. | Resolve the target, registration, hierarchy, physical dates, item-key values, and fingerprints fresh; validate the exact one-row routing-only PATCH archive with `../scripts/registered_child_contract.py`; then require an immutable preview, fresh target-bound approval, one submission through `core.data-loader`, terminal one-loaded/zero-failed detail, and independent reads before, on, and after the boundary. | resolve_override_usage_end_date |
| Override Usage Delete is requested | Eligible for CVD-RBO34 when one exact current usage, complete hierarchy/pagination/logical timeline with at least one physical slice, all seven current item-key values, and the current three-level hierarchy/PatchUrl/template/payload-exclusion contract are proved. Open-ended/terminal state, no-future state, history length, siblings, and unrelated topology are not fixture gates. | Resolve target, registration, owner/parent route, physical keys, complete history, and preservation fingerprints fresh; validate one payload-free `DELETE|OverrideUsages` row with `RangeMode=ZAP`; disclose permanent full-history removal; then require immutable preview, fresh target-bound approval, one submission through `core.data-loader`, terminal one-loaded/zero-failed detail, and independent nested plus exact-ID absence reads. | resolve_override_usage_delete |
| Range Item or Range Item Override End Date is requested | Eligible for CVD-RBO33 when one exact terminal open-ended `RangeItems` target, complete parent and child pagination/timeline, no future slice, an explicit inclusive boundary within the selected child and parent ranges, and the current root/RangeItems user-key, PatchUrl, template-field, and payload-exclusion contract are proved. The target may retain the parent Calculation Type or use an override; the controlled proof establishes the general registered-BO request shape, not reusable fixture values, Calculation Types, or topology. | Resolve the target, current registration, physical dates, routing keys, and preservation fingerprints fresh; validate the exact one-row routing-only RangeItems PATCH archive with `../scripts/range_item_end_date_control.py`; then require an immutable preview, fresh target-bound approval, one submission through `core.data-loader`, terminal one-loaded/zero-failed detail, and independent reads before, on, and after the boundary. | resolve_range_item_end_date |
| Range Item Correct is requested | Eligible for CVD-HDL09A after CVD-HDL09S selects one exact physical slice and current metadata resolves a nonempty desired-state delta across writable bound or result fields while parent, LDG, Calculation Type, and physical dates remain unchanged | Retain the pre-change target address, validate post-change bounds and type-comparable overlap, build one in-place child MERGE, preserve sibling and unrelated-child fingerprints, then require target-bound immutable approval and pre-dispatch revalidation | resolve_range_item_result_shape |
| Range Item Update is requested | Eligible for CVD-HDL09B after CVD-HDL09S selects one exact terminal open-ended slice, proves no future slice, validates one later unoccupied boundary, and resolves a nonempty desired-state delta across writable bound or result fields while parent, LDG, and Calculation Type remain unchanged | Retain the pre-change target address, validate post-change bounds and type-comparable overlap, build one future-slice child MERGE, preserve sibling and unrelated-child fingerprints, then require target-bound immutable approval and pre-dispatch revalidation | resolve_range_item_result_shape |
| Range Item Delete is requested | Eligible for CVD-HDL09D after CVD-HDL09S selects one exact physical target by its stable pre-delete business key and dates, with complete physical-range, timeline, live-schema, and business-key evidence; additional physical slices are disclosed but are not a task-local eligibility gate | Build and validate the one-row target-bound child Delete archive, capture complete pre-delete timeline, sibling, and unrelated-child fingerprints, then require a permanence and possible broader-scope warning, immutable approval, and pre-dispatch revalidation. After Fusion completes, report which target slices remain or disappear for QA while continuing to observe the parent, other logical Range Items, and unrelated child families. | find_range_item |
| Any native child lifecycle mutation outside CVD-HDL09A Range Item Correct, CVD-HDL09B Range Item Update, CVD-HDL09D Range Item Delete, CVD-HDL12 Range Item Override Update, CVD-HDL13 Range Item Override Correct, or CVD-RBO33 Range Item/Range Item Override End Date; Parent Delete outside CVD-HDL07C; Parent End Date outside CVD-RBO31; a Parent Correct or Parent Update that changes Base Name, LDG, or another immutable identity field; or a Parent Update outside CVD-HDL07B is requested | Ineligible for execution because no released operation contract covers it | Return CVD_HDL_ROUTE_FROZEN; do not author an archive, request approval, or write. Do not freeze released CVD-RBO33 End Date merely because the selected record has a Calculation Type override or because its business values, date, environment, or child topology differ from the proof fixture. Name is an eligible metadata-driven Parent Correct or Parent Update field when its operation-specific addressing, collision, template, typed-input, dependency, and read-back checks pass. A writable field that lacks current resolver, typed-input, or exact read-back evidence is PAYLOAD_SHAPE_UNRESOLVED or CONTRACT_INCOMPLETE, not route-frozen. Do not freeze Parent Correct, Parent Update, Parent End Date, Range Item Override Correct, or Range Item Override End Date merely because a delivered or customer-defined value, selected record, date, topology, or field combination differs from prior proof fixtures. | |
| A CVD-RBO26/CVD-RBO27/CVD-RBO28/CVD-RBO32/CVD-RBO34 request changes lifecycle effect or addressing strategy outside its released contract; a ValueSetCode change lacks current writable-field and lookup evidence; or another unproved lifecycle effect is requested | CVD-RBO22/CVD-RBO28 and CVD-RBO26/CVD-RBO27 release metadata-driven field combinations inside their Correct/Update effects; CVD-RBO24 and CVD-RBO32 permit exact open-ended End Date targets with preserved history/hierarchy; CVD-RBO25 accepts an exact selected Delete row and reports Fusion's observed scope; CVD-RBO34 permanently removes one exact Override Usage logical history with ZAP. | Return CVD_HDL_ROUTE_FROZEN only for an unproved lifecycle/addressing effect. Use PAYLOAD_SHAPE_UNRESOLVED, INPUT_VALIDATION, or a dependency/collision blocker for a requested field that current metadata cannot safely author; do not substitute another lifecycle action. | |
| Value Definition Group Create is requested | Eligible only for CVD-RBO23 after one exact LDG selection, nonblank Name and Base Name, zero exact or partial scoped collisions from complete pagination, and a current finder-visible flat, non-date-effective `payrollValueDefinitionGroups` registered root | Resolve the LDG ID internally, use find_value_definition_group for the scoped collision scan, author one separate root MERGE routed as POST, and validate with `../scripts/value_definition_group_contract.py`. Never request an ID, author dates/effectiveOf, insert the row into `ValueDefinition.dat`, call product REST for a write, or bundle a parent Create. | resolve_registered_value_definition_group_business_object |
| Value Definition Group Name Edit is requested | Eligible only for CVD-RBO30 after one exact current Name+BaseName+LDG target, a distinct safe requested Name, complete current/proposed-name pagination, zero proposed-name collisions, a complete reference fingerprint, and a current finder-visible flat, non-date-effective root whose Name field is writable and whose Edit fields are exactly ValueGroupId, Name, and RestAction | Preserve Base Name, LDG, ValueGroupId, and references; resolve the ID internally; author one separate root MERGE routed as PATCH; and validate with `../scripts/value_definition_group_contract.py`. Never request an ID, author BaseName/LDG/dates/effectiveOf, require zero references, or generalize this proof to other group fields or effective-dated actions. | resolve_value_definition_group_edit_target |
| Value Definition Group Delete is requested | Eligible only for CVD-RBO29 after one exact current group selection, complete target and reference pagination, zero referencing Calculation Value Definitions, and a current finder-visible flat, non-date-effective root whose operations include DELETE and whose Delete keys are exactly ValueGroupId and RestAction | Disclose that every record for the selected non-date-effective group is permanently removed, resolve ValueGroupId internally, author one separate root DELETE with RestAction DELETE, and validate with `../scripts/value_definition_group_contract.py`. Never author dates/effectiveOf, mutable business fields, a parent row, or a product REST write. | resolve_value_definition_group_delete_target |
| ValueUsages writes are requested | Product service metadata declares writes, but the task UI has no write interaction and the current native/registered Data Loader contract has no authorized ValueUsages section or runtime proof | Return UNSUPPORTED before collecting child fields. Offer read-only inspection of the expanded parent; never substitute another child operation. | |
| RelatedElements writes are requested | RelatedElements is a query-only projection, the task UI is GET-only with Add/Delete disabled, and no native or registered Data Loader write route exists | Return UNSUPPORTED before collecting child fields. Offer read-only inspection of the expanded parent; never infer a mutation from a returned row or link. | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and BaseName are nonblank, no longer than 120 characters, and contain no DAT delimiter or line-break character | Return every missing, overlength, or unsafe field and stop | create_parent, create_parent_with_range_item, create_value_definition_group, edit_value_definition_group, or delete_value_definition_group | |
| Every business value, resolved ID, lookup result, derived default, child draft, payload, archive, fingerprint, approval, and receipt belongs to the current Create operation | Reject prior-run provenance and return to fresh collecting state; do not convert a Create command into an implicit resume | create_parent, create_parent_with_range_item, create_range_item, create_range_item_override, create_allowed_override, create_override_usage, or create_value_definition_group | |
| User-entered and REST-read effective dates normalize to YYYY-MM-DD in business state; native HDL Date attributes serialize as YYYY/MM/DD, while registered ADF REST-backed body dates and RangeStartDate retain YYYY-MM-DD | Reject malformed input or a route/wire-format mismatch. Use `../scripts/date_contract.py` before archive authoring. | Any date-aware operation | |
| EffectiveEndDate is supplied for parent create | Return CVD_HDL_ROUTE_FROZEN; the released CVD-HDL04 create contract is open-ended for every resolved payload shape | create_parent | |
| Internally resolved IDs are positive decimal values no longer than the registered field length; users are never asked to enter them | Reject names, booleans, nondecimal values, zero, negatives, and overlength values | Any operation using an internal ID | |
| Value Definition Group, Calculation Type, and applicable Unit of Measure each have current-operation user-selection provenance | Stay in collecting and present the unresolved field's complete small choice set or searchable bounded pages; a previous run, archive, project artifact, recorded evidence, example, or unselected lookup result is not user input | create_parent or create_parent_with_range_item | find_value_definition_group |
| A native HDL parent DAT row has exact LegislativeDataGroupName, ValueGroupName, and CalculationTypeName from current-operation selections and omits their surrogate IDs and LegislationCode | Reject missing, stale, mismatched, ID-based, or mixed-scope fields before archive generation | create_parent or create_parent_with_range_item | find_legislative_data_group |
| The CVD-HDL04 parent DAT contains exactly one MERGE row with the six fixed business fields and only the conditional fields in authoredParentFields, without RestAction, effectiveOf, surrogate IDs, Language, or SourceLang | Reject unknown/forbidden fields, a missing required field, another row, REST controls, IDs, language fields, or malformed dates | create_parent | resolve_parent_payload_shape |
| The selected or inherited calculation type is one exact current CalculationTypeVO row | Accept a delivered or customer-defined value and use a returned semantic code or exact known-name mapping only as shape guidance. CVD-HDL04 resolves `parentPayloadShape`; CVD-HDL10 resolves both parent and child shapes; existing-parent Range Item profiles resolve `rangeItemResultShape`. An unknown semantic shape is PAYLOAD_SHAPE_UNRESOLVED, not a catalog mismatch or a Flat Amount fallback. | create_parent, create_parent_with_range_item, create_range_item, correct_range_item, update_range_item, delete_range_item, correct_range_item_override, or update_range_item_override | find_calculation_type |
| The CVD-HDL11 parent's CalculationTypeId and exact CalculationTypeName resolve to one current CalculationTypeVO row | Accept every exact delivered or customer-defined tenant value; absence from the packaged semantic map is not invalid. Continue only after the required result-slot shape is established from the returned semantic code, current metadata, and complete current Range Item evidence. | create_range_item_override | find_calculation_type |
| The CVD-HDL11 parent has no applicable UnitOfMeasure, or its exact UnitOfMeasure resolves to one current PAY_UNITS row | Accept every exact tenant value, including a non-Money unit; do not author Uom in RangeItemOverride.dat | create_range_item_override | find_unit_of_measure_code |
| The CVD-HDL12 target and requested bound/result delta resolve through current metadata | Retain the exact pre-change target address, current CalculationTypeName, applicable unit, parent/LDG identity, omitted fields, siblings, and unrelated children. Author only live-template-supported changed/supporting fields; validate post-change bound ordering/overlap and map each field through `rangeItemReadbackMappings`, including `Value1`/`Value2`/`Value3` to `RangeValueA`/`RangeValueB`/`RangeValueC`. A missing resolver, invalid typed input, dependency conflict, or unreadable field blocks as PAYLOAD_SHAPE_UNRESOLVED or CONTRACT_INCOMPLETE without invalidating the tenant value. | update_range_item_override | resolve_range_item_override_update_shape |
| The CVD-HDL13 target and requested bound/result delta resolve through current metadata | Retain the exact pre-change target address and physical dates, current CalculationTypeName, applicable unit, parent/LDG identity, omitted fields, siblings, and unrelated children. Author only live-template-supported changed/supporting fields; validate post-change bound ordering/overlap and map each field through `rangeItemReadbackMappings`, including `Value1`/`Value2`/`Value3` to `RangeValueA`/`RangeValueB`/`RangeValueC`. A missing resolver, invalid typed input, dependency conflict, or unreadable field blocks as PAYLOAD_SHAPE_UNRESOLVED or CONTRACT_INCOMPLETE without invalidating the tenant value. | correct_range_item_override | resolve_range_item_override_correction_shape |
| The executable CVD-HDL04 parent has one exact tenant-valid Calculation Type, an exact tenant-valid UOM only when preliminaryParentFieldState makes it applicable, and a complete parentPayloadShape, authoredParentFields, and parentReadbackMappings receipt | Return PAYLOAD_SHAPE_UNRESOLVED when the preliminary decision, finalized shape, or mapping is incomplete; do not reject the live LOV value or guess a DAT row | create_parent | resolve_parent_payload_shape |
| CurrencyCode is absent because the resolved shape forbids it, blank where optional, or resolves exactly through the currency LOV when authored | Reject an unresolved authored code; do not invent one when no default exists | CVD-HDL04 or CVD-HDL10 when parentPayloadShape allows/requires CurrencyCode | find_currency |
| Every requested Parent Correct field has a current template attribute, mutability decision, business-value resolver when applicable, and read-back mapping | Reject only an unknown/read-only field, unresolved or ambiguous value, immutable-identity/effective-boundary edit, missing read-back mapping, empty delta, or declared field-specific dependency conflict. Never reject a delivered or customer-defined value merely because it is absent from a packaged list. | CVD-HDL07A or CVD-HDL07D correct_parent | resolve_parent_correction_shape |
| Name is among the resolved Parent Correct delta | Require a fresh target ValueDefnId retained machine-only, unchanged Base Name/LDG/range, complete scoped pagination, and zero other exact proposed-Name matches. Other independently validated changed fields may share the same correction. | CVD-HDL07D correct_parent | find_parent_definition |
| Name is among the resolved Parent Update delta | Require a distinct nonblank requested Name, a fresh target ValueDefnId retained machine-only, unchanged Base Name/LDG/date keys, complete scoped pagination, and zero other exact proposed-Name matches. Other independently validated changed fields may share the same effective-dated update. | CVD-HDL07B update_parent | find_parent_definition |
| Parent Update reconciliation receives selected, boundary-read, or complete before/after parent timeline rows | Validate both EffectiveStartDate and EffectiveEndDate on every row with normalize_business_date before comparison; malformed or missing values return DATE_FORMAT_INVALID. Require start less than or equal to end; a reversed range returns CONTRACT_INCOMPLETE. Matching malformed text is not history proof. Valid same-day ranges and leap dates remain eligible. | CVD-HDL07B update_parent reconciliation | |
| DateMode, Periodicity, Database Item, or ValueIdentifier is applicable to CVD-HDL04 | Require the field to be allowed/required by parentPayloadShape, resolve it through its declared input/lookup contract, verify current template membership and read-back mapping, and author DatabaseItemName rather than DatabaseItemId | create_parent | resolve_parent_payload_shape |
| A Range Item create reaches archive authoring before the exact CVD-HDL05 parent, complete `rangeItemResultShape`, a current complete paginated exact-parent-slice collection receipt supporting duplicate/type-comparable-overlap checks, sibling fingerprint, live template, immutable archive, and Task Hook gates pass | Reject it and return to controlled preflight without declaring an exact live calculation type, unit, or customer-defined result value invalid | create_range_item | resolve_range_item_result_shape |
| A Range Item Override create reaches archive authoring before the exact CVD-HDL11 parent, compatible effective range, live type/unit and result-slot resolution, complete existing-child preservation fingerprints, duplicate/overlap checks, central environment authorization, live template, immutable archive, and Task Hook gates pass | Reject it and return to controlled preflight | create_range_item_override | find_parent_definition |
| A Range Item Override Update reaches archive authoring before the exact CVD-HDL12 target/timeline, complete `rangeItemOverrideUpdatePayloadShape`, exact current `RangeItemOverride.dat` root discriminator and schema fingerprint, complete exact-parent-slice collection receipt, later unoccupied boundary, nonempty canonical current-versus-requested result delta, unique field/read-back mappings, sibling/unrelated-child fingerprints, immutable archive, and Task Hook gates pass | Reject it as invalid, unresolved, incomplete, or stale as applicable; do not infer result fields or identity from a proof fixture or a `ValueDefinition.dat` RangeItem child shape | update_range_item_override | resolve_range_item_override_update_shape |
| A Range Item Override Correct reaches archive authoring before the exact CVD-HDL13 physical target, complete `rangeItemOverrideCorrectionShape`, exact current `RangeItemOverride.dat` root discriminator and schema fingerprint, complete exact-parent-slice collection receipt, nonempty canonical current-versus-requested result delta, unique field/read-back mappings, post-change bound validation, sibling/unrelated-child fingerprints, immutable archive, and Task Hook gates pass | Reject it as invalid, unresolved, incomplete, or stale as applicable; do not infer result fields, require the proof fixture's values, or substitute Update | correct_range_item_override | resolve_range_item_override_correction_shape |
| An Allowed Override Create, Override Usage Create, Allowed Override Correct, Allowed Override Update, Allowed Override End Date, Allowed Override Delete, Override Usage Correct, Override Usage Update, Override Usage End Date, Range Item End Date, or Range Item Override End Date reaches archive authoring without the exact current CVD-RBO18/CVD-RBO21/CVD-RBO22/CVD-RBO28/CVD-RBO24/CVD-RBO25/CVD-RBO26/CVD-RBO27/CVD-RBO32/CVD-RBO33 registration, business selection, operation-specific collision/timeline/boundary/child/key checks, ISO dates, one-row DAT shape, immutable ZIP hash, and Task Hook validation; or CVD-RBO21 authors a requested ValueSetCode without its complete current field contract, exact TABLE LOV receipt, and read-back mapping | Reject it as REGISTERED_BO_DISCOVERY_UNAVAILABLE, REGISTERED_BO_CONTRACT_DRIFT, PAYLOAD_SHAPE_UNRESOLVED, UNSUPPORTED, INPUT_VALIDATION, CONFLICT, DELETE_INELIGIBLE, or STALE_PLAN as applicable; do not bypass core.data-loader and never silently omit a requested Value Set | create_allowed_override, create_override_usage, correct_allowed_override, update_allowed_override, end_date_allowed_override, delete_allowed_override, correct_override_usage, update_override_usage, end_date_override_usage, end_date_range_item, or end_date_range_item_override | resolve_registered_cvd_business_object |
| A Value Definition Group Create reaches archive authoring without the exact current CVD-RBO23 registration, exact selected LDG, complete scoped collision scan, safe Name/BaseName, one-row POST DAT, immutable ZIP hash, and Task Hook validation | Reject it as REGISTERED_BO_DISCOVERY_UNAVAILABLE, REGISTERED_BO_CONTRACT_DRIFT, INPUT_VALIDATION, CONFLICT, or STALE_PLAN as applicable. An exact existing group is ALREADY_EXISTS and is offered for separate parent consumption without another write. | create_value_definition_group | resolve_registered_value_definition_group_business_object |
| A Value Definition Group Name Edit reaches archive authoring without the exact current CVD-RBO30 registration/Edit fields, one exact target, a distinct collision-free requested Name, complete target/proposed-name/reference reads, a one-row PATCH DAT, immutable ZIP hash, and Task Hook validation | Reject it as REGISTERED_BO_DISCOVERY_UNAVAILABLE, REGISTERED_BO_CONTRACT_DRIFT, NOT_FOUND, AMBIGUOUS, NO_OP, CONFLICT, CONTRACT_INCOMPLETE, or STALE_PLAN as applicable. Existing references are preservation evidence, not an eligibility blocker. | edit_value_definition_group | resolve_value_definition_group_edit_target |
| A Value Definition Group Delete reaches archive authoring without the exact current CVD-RBO29 registration and Delete keys, exact selected target, complete target/reference scans, zero references, permanence disclosure, one-row DELETE DAT, immutable ZIP hash, destructive approval, and Task Hook validation | Reject it as REGISTERED_BO_DISCOVERY_UNAVAILABLE, REGISTERED_BO_CONTRACT_DRIFT, NOT_FOUND, AMBIGUOUS, DELETE_INELIGIBLE, APPROVAL_BLOCKER, or STALE_PLAN as applicable. Never substitute End Date or infer that a referenced group is disposable. | delete_value_definition_group | resolve_value_definition_group_delete_target |
| A Value Usage or Related Element write reaches archive authoring | Reject it as UNSUPPORTED; these requests must have stopped before mutation intake | Every ValueUsages or RelatedElements write | |
| A Range Item Override operation outside CVD-HDL11 Create, exact CVD-HDL12 Update, exact CVD-HDL13 Correct, or exact CVD-RBO33 End Date reaches archive authoring | Reject it as CVD_HDL_ROUTE_FROZEN | Every unsupported Range Item Override lifecycle operation | |
| A child lifecycle mutation outside CVD-HDL09A, CVD-HDL09B, CVD-HDL09D, CVD-HDL12, or CVD-HDL13 reaches archive authoring | Reject it as CVD_HDL_ROUTE_FROZEN | Every unsupported child lifecycle mutation | |
| A Parent Correct reaches DAT authoring without one exact selected slice, a nonempty metadata-validated delta, complete `correctionPayloadShape` and read-back mappings, current target/child/timeline fingerprint, live template and Task Hook evidence, or Name-collision evidence when applicable | Reject it as INPUT_VALIDATION, CATALOG_MISMATCH, CONTRACT_INCOMPLETE, CONFLICT, or STALE_PLAN as applicable; historical REST headers and verbs are not DAT controls | correct_parent | resolve_parent_correction_shape |
| A Parent Update reaches DAT authoring without one exact terminal target, an authoritative environment classification, a later unoccupied boundary, complete timeline and child fingerprints, a nonempty metadata-validated delta, complete `updatePayloadShape` and read-back mappings, dependency compatibility, current live schema, or Task Hook evidence | Reject it according to the underlying INPUT_VALIDATION, CONFLICT, PAYLOAD_SHAPE_UNRESOLVED, CONTRACT_INCOMPLETE, or STALE_PLAN condition; historical REST headers and verbs are not DAT controls | update_parent | resolve_parent_update_shape |
| An End Date outside exact CVD-RBO24, CVD-RBO31, CVD-RBO32, or CVD-RBO33; Parent Delete outside CVD-HDL07C; Allowed Override Delete outside exact CVD-RBO25; Allowed Override Update outside exact CVD-RBO28; Override Usage Correct outside exact CVD-RBO26; Override Usage Update outside exact CVD-RBO27; Override Usage Delete outside exact CVD-RBO34; or child lifecycle mutation outside CVD-HDL09A/CVD-HDL09B/CVD-HDL09D/CVD-HDL12/CVD-HDL13/CVD-RBO22/CVD-RBO28/CVD-RBO24/CVD-RBO25/CVD-RBO26/CVD-RBO27/CVD-RBO32/CVD-RBO33/CVD-RBO34 reaches DAT authoring | Reject it as CVD_HDL_ROUTE_FROZEN; historical REST headers and verbs are not DAT controls | Every unsupported lifecycle mutation | |
| Range Item Correct reaches DAT authoring outside CVD-HDL09A or without a fresh CVD-HDL09S target, complete metadata-resolved nonempty result delta, exact read-back mappings, sibling/unrelated-child fingerprints, live schema validation, immutable archive hash, and Task Hook result | Reject it as unresolved, incomplete, or stale; do not infer fields from historical REST evidence or a prior Flat Amount proof | correct_range_item | resolve_range_item_result_shape |
| Range Item Update reaches DAT authoring outside CVD-HDL09B or without a fresh CVD-HDL09S terminal open-ended target, no future slice, a later unoccupied boundary, complete metadata-resolved nonempty result delta, exact read-back mappings, sibling/unrelated-child fingerprints, live schema validation, immutable archive hash, and Task Hook result | Reject it as unresolved, incomplete, invalid, or stale; do not infer fields from historical REST evidence or a prior Flat Amount proof | update_range_item | resolve_range_item_result_shape |
| Range Item Override Update reaches DAT authoring outside exact CVD-HDL12 or without a fresh exact pre-change target, complete timeline, no future slice, unchanged parent/LDG/Calculation Type, later unoccupied boundary, metadata-resolved nonempty bound/result delta, post-change bound/overlap validation, exact read-back mappings, preservation fingerprints, live `RangeItemOverride` schema, immutable archive hash, and Task Hook result | Reject it as unresolved, incomplete, invalid, or stale; do not constrain eligibility to Flat Amount, Money, Value1, unchanged bounds, or an isolated fixture | update_range_item_override | resolve_range_item_override_update_shape |
| LowValue and HighValue are both present and LowValue is not greater than HighValue when their data type is comparable | Reject an incomplete or reversed interval | create_range_item, create_range_item_override, or create_parent_with_range_item | |
| Prompt is nonblank | Stop before preview | create_allowed_override | |
| ValueSetCode is supplied for CVD-RBO21 | Require a complete current registration/template/attribute receipt proving it present, writable, non-hidden, non-excluded, correctly ordered, and read-back mapped, plus one exact live TABLE value-set match. Author the exact Code only. Explicitly unsupported metadata returns UNSUPPORTED; incomplete or contradictory evidence returns PAYLOAD_SHAPE_UNRESOLVED or REGISTERED_BO_CONTRACT_DRIFT; zero/many/non-TABLE matches return NOT_FOUND, AMBIGUOUS, or INPUT_VALIDATION. Never silently omit it or author ValueSetId. | create_override_usage | find_table_value_set |
| A historical REST Effective-Of header or product-resource mutation target appears in an execution plan | Reject direct dispatch. CVD-RBO31, CVD-RBO32, and CVD-RBO33 derive END_DATE `effectiveOf` only from the fresh inclusive business boundary after current registration validation; the product-resource or UI URL, item key, proof date, and proof ID are never reused. | Every mutation | |
| Parent Delete target has any child row in RangeItems, AllowedOverrides, nested OverrideUsages, ValueUsages, or RelatedElements, or lacks complete proof of exactly one physical slice | Block rather than infer cascade or multi-slice behavior | delete_parent | find_parent_definition |
| An Allowed Override Delete target has incomplete timeline/pagination, no current self link, or changed target evidence | Block CVD-RBO25 as CONTRACT_INCOMPLETE or STALE_PLAN. Nested Override Usages and multiple physical slices must be counted and disclosed, but they do not block the exact target-bound Delete. Do not plan prerequisite deletes or substitute Correct or End Date. | delete_allowed_override | find_allowed_override |
| A child mutation body exceeds its resolved shape: stable pre-change Range addressing plus `changedRangeItemFields` and any supporting fields proved required by the post-change shape; stable registered-child item-key columns plus the fields in `allowedOverrideCorrectionShape`, `allowedOverrideUpdateShape`, or `overrideUsageMutationShape`; or any business field for a frozen lifecycle profile | Reject hidden, excluded, non-writable, route-owned, date, display-only, silently added, unrelated, resolver-invalid, dependency-incompatible, or unreadable changed fields. Retain identity and physical dates only as routing columns unless current operation metadata explicitly proves a business field writable and the route keeps a separate stable pre-change address. | Child Correct or Update | |
| A future native HDL lifecycle row contains only fields proven by its live template and controlled runtime evidence | Keep the operation frozen until that exact action contract is productized; controlled evidence alone is not a release route | End Date, broader Delete, child lifecycle, or out-of-profile Correct/Update | |
| Parent Base Name change is requested | Reject it. Parent Correct and Parent Update retain Base Name, LDG, and existing physical date keys. Parent Correct retains its selected physical dates; Parent Update uses only the explicit new boundary. A Name change is not treated as a Base Name change: route it through the applicable metadata-driven Parent Correct or Parent Update contract with fresh ValueDefnId addressing and a complete zero-collision scan. | correct_parent or update_parent | find_parent_definition |
| Opaque item keys and child keys come from current response links | Use them only for GET reads and reconciliation; reject their use as a product REST mutation target | Parent or child read/lifecycle classification | extract_active_resource_links |
| A mutation target and payload fingerprint differ from the approved preview | Invalidate approval and stop | Any mutation handoff | |
| End Date verification does not read immediately before, on, and after the boundary | Keep the operation unverified | Any End Date reconciliation | find_parent_definition |
| Delete verification does not prove zero exact matches across the former range | Keep the operation outcome unknown and never replay automatically | Any Delete reconciliation | find_parent_definition |
| Any mutation returns 2xx but authoritative read-back does not match the approved values and effective timeline | Record a verification mismatch, block the operation, and do not replay it automatically | Any mutation reconciliation | |

## CVD-HDL07A and CVD-HDL07D Parent Correct Contract

Parent Correct is one business operation. CVD-HDL07A is used when Name remains
unchanged; CVD-HDL07D is only the machine-key addressing variant when Name is
among the changed fields. The archive is valid only when all checks pass:

- CVD-HDL07S resolves one explicitly selected physical slice for the same
  operation and a complete current parent, child, and timeline fingerprint;
- the configured environment has an authoritative production/nonproduction
  classification. A missing classification is a readiness blocker; neither a
  checkout path nor missing configuration may be interpreted as production;
- current and desired state produce a nonempty `changedParentFields` set;
- `correctionPayloadShape` proves every changed field belongs to the current
  live `ValueDefinition.dat` template, is correctable for this route, has a
  current business-value resolver when applicable, and has one exact
  `changedParentReadbackMappings` entry;
- no packaged value, calculation-type/unit fixture, or field combination is an
  allowlist. Exact delivered and customer-defined values are accepted whenever
  the current REST/LOV and template evidence validates them;
- Base Name, LDG, physical start/end dates, omitted parent fields, existing
  children, and unrelated effective slices remain unchanged. Children or
  multiple slices alone never make Correct ineligible; only a declared
  field-specific dependency conflict can block that requested field;
- `ValueDefinition.dat` contains `SET PURGE_FUTURE_CHANGES N` and exactly one
  parent `MERGE` row with stable identity plus the validated changed fields;
- when Name changes, complete scoped pagination proves zero other exact
  proposed-Name match and a fresh operation-local `ValueDefnId` is retained
  machine-only. Name may change together with any other independently validated
  field, and the user is never asked for the ID;
- the immutable preview binds the archive SHA-256, target fingerprint,
  correction-shape fingerprint, and applicable collision receipt; a fresh
  pre-dispatch read and rehash still match; and
- reconciliation proves one loaded and zero failed row, every requested field
  equals its resolved desired value, and all retained identity, dates, omitted
  fields, children, and unrelated slices match the preflight fingerprint.

Any mismatch invalidates approval. Base Name change remains frozen, and an
uncertain write is never replayed.

## CVD-HDL07C Parent Delete Allowlist

The released Parent Delete archive is valid only when all checks pass:

- CVD-HDL07S resolves one explicitly selected target for the same operation;
- the environment has an authoritative production/nonproduction classification;
  central execution policy determines whether that classified target may be
  mutated, and this task does not treat either classification as a business-
  shape eligibility result;
- a fresh exact expanded GET proves zero Range Items, Allowed Overrides, nested
  Override Usages, Value Usages, and Related Elements;
- operation-local creation evidence or a separately source-backed complete
  timeline read proves exactly one physical slice;
- `ValueDefinition.dat` contains exactly one `DELETE|ValueDefinition` row using
  the complete physical start/end range, LDG label, and Value Definition Name;
- the immutable preview binds the archive SHA-256, selected-target fingerprint,
  and timeline evidence, and fresh pre-dispatch evidence still matches; and
- reconciliation proves one loaded and zero failed Delete rows, then zero exact
  Name-and-LDG matches at the former start, following day, and a later date.

Any mismatch invalidates approval. Never replay an uncertain deletion. Parents
with children or multiple physical slices remain frozen.

## CVD-RBO31 Parent End Date Contract

The released general operation may advance to immutable preview only when all
checks pass:

- one exact parent is resolved by business labels and a fresh machine-only
  `ValueDefnId`; its selected physical slice is open-ended at `4712-12-31`;
- the inclusive ISO end date is on or after the retained start and before the
  current end;
- pagination, the complete parent timeline, expanded child topology, target
  fingerprint, and child-topology fingerprint are complete. Existing history
  and children are preservation scope, not isolation gates;
- the current finder-visible ADF REST registration proves root user-key order
  `EffectiveStartDate,ValueDefnId`, root
  `PatchUrl=/payrollCalculationValueDefinitions/<EffectiveStartDate>,<ValueDefnId>`,
  all five routing template fields, and payload exclusion of `ValueDefnId`,
  `EffectiveStartDate`, and `EffectiveEndDate`;
- the DAT is exactly one root `MERGE` in
  `payrollCalculationValueDefinitions.dat`, with fields
  `ValueDefnId|EffectiveStartDate|EffectiveEndDate|effectiveOf|RestAction`,
  retained physical dates, `effectiveOf=RangeMode=END_DATE;RangeEndDate=<inclusive
  end date>`, and `RestAction=PATCH`;
- no child section, mutable business field, COMMENT, UI URL, opaque UI item key,
  or direct Product REST target is present; and
- the validator reports `scope=offline_only` and `executable=true`.

Execution uses `core.data-loader`: immutable archive and target fingerprints,
fresh target-bound approval, one submission, terminal one-loaded/zero-failed
detail, and independent reads immediately before, on, and after the boundary.
Those reads must prove the same physical parent through the inclusive date,
absence the following day, the new end date, no new slice, and unchanged prior
history, parent configuration, child topology through the boundary, and
surrounding parents. A prior proof record, date, environment, ID, registration
artifact, archive, approval, receipt, or UI test cannot satisfy any
current-operation gate.

## CVD-HDL07B Parent Update Contract

The released Parent Update archive is valid only when all checks pass:

- CVD-HDL07S resolves one explicitly selected target for the same operation;
- the environment has an authoritative production/nonproduction classification;
  central target authorization governs execution, and classification is not a
  calculation-type, unit, child-count, or business-value eligibility gate;
- a fresh complete timeline proves that the selected slice is the terminal
  open-ended slice, has no conflicting future slice, and the explicit new
  effective start date is later than its physical start and unoccupied;
- current and desired state produce a nonempty `changedParentFields` set;
- `updatePayloadShape` proves every changed field belongs to and is writable in
  the current live `ValueDefinition.dat` template, has a current business-value
  resolver or explicit typed-input validation, and has one exact
  `changedParentReadbackMappings` entry;
- no packaged value, calculation-type/unit fixture, childless requirement, or
  field combination is an allowlist. Exact delivered and customer-defined
  values are accepted whenever current REST/LOV, template, dependency, and
  read-back evidence validates them;
- Base Name, LDG, every existing slice start, every pre-existing historical
  boundary, and every other immutable key remain unchanged. Name may be part of
  `changedParentFields` when the live template marks `ValueDefinitionName`
  writable, a complete scoped lookup proves zero collision for the proposed
  Name, and a fresh operation-local `ValueDefnId` binds the target. Fusion may
  close only the selected terminal slice on the day before the new boundary.
  Existing children and historical slices are fingerprinted and preserved,
  with requested Name propagation evaluated separately as described below;
  only a declared field-specific dependency conflict can block the requested
  field;
- `ValueDefinition.dat` contains `SET PURGE_FUTURE_CHANGES N` and exactly one
  `MERGE|ValueDefinition` row using the explicit new boundary, the nonempty
  validated changed-field set, and only the additional supporting fields that
  `updatePayloadShape` proves required for the new slice. Without a Name
  change, retain the existing business-key Name. With a Name change, use the
  freshly resolved operation-local `ValueDefnId` for addressing and author the
  requested `ValueDefinitionName`. In both addressing modes, include the exact
  retained `LegislativeDataGroupName` from the selected parent as native HDL
  reference-resolution context, including when `ValueGroupName` changes.
  A surrogate parent key does not replace that context. Missing LDG or missing
  live-template support blocks preparation; never author an LDG change.
  Omit every other surrogate ID,
  EffectiveEndDate, REST field, and language field;
- the immutable preview binds the archive SHA-256, selected-target fingerprint,
  update-shape fingerprint, child/timeline fingerprints, and new effective
  boundary, and fresh pre-dispatch evidence still matches. When Name changes,
  include the historical-scope disclosure owned by ora_design_enforcement.md
  in that same preview; the existing execution approval covers it;
  and
- reconciliation uses the same operation-local `ValueDefnId` plus exact
  expanded parent reads immediately before, on, and after the new boundary,
  proving every mapped requested value, the expected split ranges, unchanged
  Base Name, LDG, omitted parent fields, children, and unrelated historical
  slices. When Name changes, record whether Fusion exposes the requested Name
  only from the boundary or across the logical history as `nameApplicationScope`;
  either fully verified scope remains eligible and is reported to QA. Logical-history
  propagation carries a warning that the rename was not confined to the requested
  boundary. Missing or inconsistent reads never qualify as a verified scope.

Any mismatch invalidates approval. Never replay an uncertain Data Loader
request. Do not substitute Parent Correct for Parent Update; they remain
distinct lifecycle effects with separate plans.

## CVD-HDL04 ValueDefinition Create Allowlist

The standalone parent archive is valid only when all checks pass:

- one existing Value Definition Group, one Calculation Type, and every
  applicable Unit of Measure are explicit current-operation selections and
  exact current tenant LOV matches;
- every exact CalculationTypeVO row is eligible, including a customer-defined
  label, and every exact applicable PAY_UNITS row is eligible, including a
  non-Money unit; packaged semantic guidance is not an allowlist;
- the exact Calculation Type, Name, LDG, and effective-date duplicate preflight
  returns zero exact parent matches before archive authoring;
- the normalized ISO Effective Start Date is serialized in the native HDL row
  as `YYYY/MM/DD`;
- `resolve_parent_payload_shape` first establishes the semantic type and
  preliminary field state, determines whether UOM applies, resolves an exact
  UOM selection only when applicable, and then finalizes required/optional/
  forbidden fields, resolver lineage, current template fingerprint,
  `authoredParentFields`, and `parentReadbackMappings`;
- the fixed fields are exactly `BaseName`, `EffectiveStartDate`,
  `ValueGroupName`, `CalculationTypeName`, `LegislativeDataGroupName`, and
  `ValueDefinitionName`;
- only the resolved subset of `CurrencyCode`, `Uom`, `DateMode`, `Periodicity`,
  `DatabaseItemName`, and `ValueIdentifier` is added; never author
  `DatabaseItemId` or another surrogate ID;
- a required conditional value is explicit or produced by its declared default
  and exact resolver, and no forbidden/inapplicable value is silently removed;
- the ZIP contains only `ValueDefinition.dat`, `SET PURGE_FUTURE_CHANGES Y`,
  one `METADATA|ValueDefinition` row, and one `MERGE|ValueDefinition` row, with
  fields in current live-template order and no end date, REST control, language
  field, child row, or extra member; and
- reconciliation uses one complete exact expanded parent GET and matches every
  fixed and conditional field through the operation-bound read-back map.

Known create semantics provide shape guidance, not business-value restrictions:
`F`, `FM`, `T`, and `RD` may expose Currency and Periodicity; `FM` requires a
database item; `D`, `N`, and `X` may expose Value Identifier; Retrieval Date and
applicable UOM follow their live field state. A customer-defined label can use a
known shape when its exact current row supplies that semantic code. If any
shape fact is missing, return `PAYLOAD_SHAPE_UNRESOLVED` before DAT authoring.

QA coverage is by distinct parent payload/resolver shapes, plus at least one
customer-defined label and one non-Money unit. It does not require a Cartesian
test of every Calculation Type and Unit combination because exact live LOV
validation and the payload-shape receipt are the runtime gates.

## CVD-HDL05 Range Item Create Contract

The controlled native child archive is valid only when all checks pass:

- one exact existing parent resolves by business name, LDG, and as-of date, and
  its exact current Calculation Type and applicable Unit of Measure revalidate
  through current scoped LOVs;
- `resolve_range_item_result_shape` proves the required, optional, and forbidden
  result fields from current calculation semantics, the live
  `ValueDefinition.dat` RangeItem section, declared resolvers or typed-input
  contracts, dependency compatibility, and exact expanded-read mappings;
- the child Effective Start Date is normalized as ISO business data, serialized
  in the native HDL row as `YYYY/MM/DD`, and falls within the parent effective
  range;
- From and To satisfy the resolved bound type, and From does not exceed To when
  that type is comparable;
- no existing Range Item has the same lower bound and no interval overlaps when
  the resolved bound type is comparable;
- the root metadata fields are exactly `LegislativeDataGroupName` and
  `ValueDefinitionName`;
- the child fields are stable business identity plus the exact
  live-template-supported result fields in current template order; every
  authored result has a declared resolver or typed-input receipt and one exact
  REST read-back mapping; and
- the archive contains no parent `MERGE`, surrogate ID, end date, REST control,
  or language field.

Existing Range Item siblings and unrelated child families remain fingerprinted
state; they are not zero-child eligibility gates. `Value1`, `Value2`, and
`Value3`, when used, reconcile to `RangeValueA`, `RangeValueB`, and
`RangeValueC`; any future live-template-exposed result field requires its own
predeclared expanded-read mapping. A delivered or customer-defined calculation
type, applicable unit, or result value is eligible when the complete runtime
shape resolves; an unresolved shape blocks before preview without making that
business value invalid.

## CVD-HDL11 Range Item Override Create Allowlist

The released independent-root Create archive is valid only when all checks
pass:

- one exact existing parent resolves by business name, LDG, and as-of date;
- the parent's effective range is compatible with the requested open-ended row;
  its CalculationTypeId and exact CalculationTypeName resolve to one current
  CalculationTypeVO row, and its UnitOfMeasure, when applicable, resolves to one
  current PAY_UNITS row; environment classification and authorization are
  enforced by central policy rather than this business-shape gate;
- every exact current tenant type and applicable unit is accepted, including a
  customer-defined type label or a non-Money unit; a packaged-map omission is
  not an invalid value;
- one complete expanded parent GET fingerprints every existing Range Item,
  Allowed Override, nested Override Usage, Value Usage, and Related Element for
  preservation; none of those existing rows is an isolation prerequisite;
- the requested Effective Start Date is normalized as ISO business data,
  serialized in the native HDL row as `YYYY/MM/DD`, falls within the parent
  effective range, and is supplied explicitly with From, To, and every result
  input required by the resolved result-slot shape;
- no existing Range Item has the same lower bound; bound ordering and overlap
  checks run only when the resolved bound data type is comparable;
- the ZIP contains only `RangeItemOverride.dat`, `SET PURGE_FUTURE_CHANGES Y`,
  one `METADATA|RangeItemOverride` row, and one `MERGE|RangeItemOverride` row;
- the fixed business fields are `EffectiveStartDate`, `LowValue`, `HighValue`,
  `CalculationTypeName`, `LegislativeDataGroupName`, and
  `ValueDefinitionName`; add the exact live-template-supported subset of
  `Value1`, `Value2`, and `Value3`, plus the exact set of additional business
  result fields only when current metadata proves they are required and a
  declared resolver, the live template, and an exact expanded-read
  reconciliation mapping validate every field and value; a shape needing an
  extra field without all of that evidence remains unresolved;
- fields follow the current live `RangeItemOverride.dat` template order; the
  archive contains no target surrogate ID, end date, REST or language field,
  `COMMENT` directive, parent row, or additional member; result-reference IDs
  may appear only inside the applicable `Value1`/`Value2`/`Value3` slot when
  its type-specific resolver and the live template require them, and are never
  exposed as user-entered IDs; and
- reconciliation proves terminal one-loaded/zero-failed detail, Range Item
  count `N -> N+1`, and one exact new open-ended candidate in the complete
  expanded parent response while preserving the parent, every pre-existing
  Range Item, and every unrelated child-family fingerprint; every additional
  authored result field must match its predeclared readable response attribute.

Every authored result slot must reconcile type-aware: `Value1` to
`RangeValueA`, `Value2` to `RangeValueB`, and `Value3` to `RangeValueC`. This
profile releases Create only. The separate CVD-HDL12 and CVD-HDL13 profiles
below release metadata-resolved bound/result Update and in-place Correct while
retaining immutable parent, LDG, and Calculation Type. CVD-RBO33 separately
releases End Date through the registered RangeItems route. Delete and parent-,
LDG-, type-, or addressing-changing Update remain frozen.

## CVD-HDL12 Range Item Override Update Contract

The released effective-dated Update archive is valid only when all checks pass:

- one exact parent resolves by business name, LDG, and as-of date with
  authoritative environment classification; central workflow authorization,
  rather than a calculation-value shape, governs mutation eligibility;
- exactly one terminal open-ended target resolves by From value and physical
  start date, with To and current result values used only as ambiguity refiners,
  and complete reads prove no future target slice;
- the exact current Calculation Type, applicable Unit of Measure, target bounds,
  current result values, sibling rows, and unrelated child collections are
  captured in fresh fingerprints; sibling or other-child presence is not an
  isolation gate;
- `resolve_range_item_override_update_shape` proves a nonempty desired-state
  delta across current-template-writable bound or result fields from the current
  `RangeItemOverride.dat` template, declared resolvers or
  typed-input contracts, dependency compatibility, and exact expanded-read
  mappings;
- the user supplies one explicit ISO boundary later than the target start and
  unoccupied by another target slice; Calculation Type, parent, LDG, omitted
  fields, and every sibling remain unchanged. When From or To changes, retain
  the pre-change target address and validate post-change ordering plus
  type-comparable overlap against the complete sibling set;
- the ZIP contains only `RangeItemOverride.dat`, `SET PURGE_FUTURE_CHANGES N`,
  one `METADATA|RangeItemOverride` row, and one `MERGE|RangeItemOverride` row;
- fields are stable pre-change addressing plus exact `authoredRangeItemFields` in
  current template order; these consist only of the canonical nonempty
  `changedRangeItemFields` delta and live-contract-required supporting fields; the boundary is
  serialized as `YYYY/MM/DD`, and no end date, surrogate ID, REST/language
  field, `COMMENT`, parent row, silently added result field, or extra member is
  present; and
- reconciliation proves one loaded and zero failed row and uses complete
  expanded-parent reads immediately before, on, and after the boundary. The old
  target must retain every mapped prior result through the day before the
  boundary; one new open-ended target slice must begin on the boundary with
  every changed bound/result equal through `rangeItemReadbackMappings`;
  Calculation Type must be retained; the parent, sibling fingerprint, child
  counts, and unrelated collections must be unchanged.

CVD-HDL12 accepts any delivered or customer-defined calculation type, applicable
unit, and result shape whose current metadata and read-back mappings resolve. It
does not restrict eligible writable fields to the proof fixture. It does not
release a parent-, LDG-, Calculation-Type-, or addressing-changing edit,
Correct, End Date, Delete, or a target with an existing future slice.

## CVD-HDL13 Range Item Override Correct Contract

The released in-place Correct archive is valid only when all checks pass:

- one exact parent and one exact physical Range Item Override slice resolve by
  business name, LDG, as-of date, pre-change From value, and physical start
  date; To and current result values may refine ambiguity, but no surrogate ID
  is requested or authored;
- the selected physical start and end dates, Calculation Type, parent, LDG,
  omitted fields, sibling rows, unrelated child collections, and any other
  history are captured in fresh complete fingerprints and retained;
- `resolve_range_item_override_correction_shape` derives a nonempty canonical
  current-versus-requested delta across any current-template-writable bound or
  result field, plus only supporting fields required by the current
  `RangeItemOverride.dat` contract. Every authored field has valid typed-input
  or declared resolver semantics, dependency compatibility, and one exact
  expanded-read mapping;
- a requested bound change is evaluated using the stable pre-change address,
  then validated for post-change ordering and type-comparable overlap against
  the complete sibling collection. Bound changes are eligible; the proof's
  particular bounds are not an allowlist;
- the ZIP contains only `RangeItemOverride.dat`, `SET PURGE_FUTURE_CHANGES N`,
  one `METADATA|RangeItemOverride` row, and one `MERGE|RangeItemOverride` row;
- the row retains the selected physical Effective Start Date, serialized as
  `YYYY/MM/DD`, along with the exact business keys and
  `authoredRangeItemFields` in current template order. It contains no end date,
  surrogate ID, REST/language field, `COMMENT`, parent row, guessed result
  field, or extra member; and
- reconciliation proves one loaded and zero failed row and complete expanded
  reads at the selected start and a later in-range date prove the same single
  physical slice, unchanged dates and identity, exact mapped requested values,
  no newly created future slice, and unchanged parent/sibling/unrelated-child
  fingerprints.

CVD-HDL13 accepts every delivered or customer-defined calculation type,
applicable unit, bound, and result shape whose current template, dependency,
typed-value or resolver, and read-back contracts resolve. It is not limited to
Flat Amount, Money, Value1, unchanged bounds, one sibling, no unrelated
children, or the field combination used in the controlled proof. End Date,
Delete, and identity- or addressing-changing mutations remain frozen.

## CVD-RBO18 Allowed Override Create Contract

The released registered-child archive is valid only when all checks pass:

- one exact parent resolves by business name, LDG, and as-of date, its complete
  expanded read proves an open-ended active slice, and authoritative environment
  classification plus central workflow policy authorize the requested mutation;
- the user selects one exact current Override Type by business label, including
  a customer-defined row returned by the scoped live LOV, and enters one
  nonblank Prompt; no active child has the same `AllowedOverrideFUK1`-equivalent
  key across parent, physical dates, Override Type, legislation scope, and LDG;
  Prompt is not part of that collision key;
- `resolve_registered_cvd_business_object` finds one current registered root
  by discriminator without a supplied or packaged ID and validates the exact
  root and AllowedOverrides hierarchy contract;
- the ZIP contains only `payrollCalculationValueDefinitions.dat`, with root
  metadata, AllowedOverrides metadata, and one `MERGE|AllowedOverrides` row;
- fields are exactly `EffectiveStartDate`, `EffectiveEndDate`, `ValueDefnId`,
  `OverrideType`, `Prompt`, `LegislativeDataGroupId`, `effectiveOf`, and
  `RestAction`, in that order;
- both body dates and `RangeStartDate` use ISO `YYYY-MM-DD`; `RestAction` is
  `POST`; the row contains no COMMENT, language field, Value Set, or additional
  payload value; and
- reconciliation requires one loaded/zero failed row and one complete expanded
  parent GET showing exactly one requested Allowed Override with the submitted
  physical range, Override Type, and Prompt.

The parent and LDG IDs are resolved fresh and remain machine-only. CVD-RBO18
proves Create only.

## CVD-RBO22 Allowed Override Correct Contract

The released in-place correction is valid only when all checks pass:

- one exact existing Allowed Override resolves by parent, LDG, as-of date,
  current Prompt, and Override Type from a complete expanded-parent read;
- one exact selected physical row has a current self link, and complete
  timeline and nested-usage fingerprints are retained for preservation;
- `resolve_allowed_override_correction_shape` derives a nonempty canonical
  current-versus-requested delta across current-template-writable business
  fields, proves every requested value through its live resolver or typed-input
  contract, validates dependency/collision rules, and maps every changed field
  to authoritative read-back. A Prompt correction is one valid shape, not an
  allowlist;
- the current finder-visible registration still has root discriminator
  `payrollCalculationValueDefinitions`, template
  `payrollCalculationValueDefinitions.dat`, object type `ADF_REST`, the exact
  AllowedOverrides routing fields plus the ordered fields in
  `allowedOverrideCorrectionShape`, parent key order
  `EffectiveStartDate,ValueDefnId`, and PatchUrl
  `/payrollCalculationValueDefinitions/<EffectiveStartDate>,<ValueDefnId>/child/AllowedOverrides/<AllowOverridesId>,<EffectiveStartDate>`;
- the ZIP contains one `payrollCalculationValueDefinitions.dat` member with
  exact metadata field order
  `ValueDefnId|EffectiveStartDate|EffectiveEndDate|effectiveOf|RestAction` for
  the root and stable item-key/routing fields plus the ordered changed and
  contract-required supporting fields for AllowedOverrides;
- the DAT contains one `MERGE|AllowedOverrides` row, retains the exact pre-change
  target address, parent ID, and physical dates, authors only the changed and
  contract-required supporting fields in live template order, uses
  `effectiveOf=RangeMode=CORRECTION;RangeStartDate=<retained EffectiveStartDate>`,
  and uses `RestAction=PATCH`;
- the DAT contains no unrequested, hidden, excluded, non-writable, route-owned,
  date, language, unrelated, resolver-invalid, dependency-incompatible, or
  unreadable business field;
- the immutable archive hash receives separate execution approval and is
  submitted once through `core.data-loader`; and
- terminal loader detail proves one loaded and zero failed row, followed by a
  complete expanded-parent GET proving the same physical row and dates, the
  exact requested value for every mapped changed field, the corresponding old
  values absent where exclusivity applies, and every retained timeline slice,
  nested Override Usage,
  parent, sibling, and unrelated child unchanged.

CVD-RBO22 proves the in-place Correct lifecycle and item-addressing contract on
one exact selected physical row. Its Prompt-only proof is evidence for that
contract, not a customer-value or field-combination gate. Existing history and
nested Override Usages are preserved rather than used as eligibility blockers.
CVD-RBO28 supplies the separate effective-dated Allowed Override Update route.
Override Usage has CVD-RBO21 Create, CVD-RBO26 metadata-driven Correct, and
CVD-RBO27 metadata-driven Update plus CVD-RBO32 exact End Date; Delete remains
frozen.

## CVD-RBO28 Allowed Override Update Contract

The released effective-dated Update is valid only when all checks pass:

- one exact terminal open-ended Allowed Override resolves by parent, LDG,
  as-of date, current business state, and physical slice from complete reads;
- no future target slice exists and the user supplies one later unoccupied ISO
  effective boundary;
- `resolve_allowed_override_update_shape` derives a nonempty canonical delta
  across current-template-writable business fields, with complete live value,
  dependency, collision, and read-back evidence. Prompt is one eligible field,
  not an allowlist;
- the current finder-visible registration and AllowedOverrides PatchUrl match
  the CVD-RBO22 registration contract;
- the DAT contains one `MERGE|AllowedOverrides` row retaining the current item
  key and physical range, authoring only the resolved changed/supporting fields,
  using `effectiveOf=RangeMode=UPDATE;RangeStartDate=<explicit boundary>` and
  `RestAction=PATCH`;
- the immutable archive and target fingerprint receive separate approval and
  are submitted once through `core.data-loader`; and
- terminal loader detail proves one loaded and zero failed row, then complete
  reads before and on the boundary prove the requested state at the boundary,
  unchanged omitted fields, parent, siblings, nested usages, and unrelated
  collections.

Fusion owns whether the requested field is exposed from the boundary only or
across the logical history. Reconciliation records `allowedOverrideUpdateScope`
as `boundary_only` or `logical_history`; neither scope is a task-local failure.
The skill reports the observation clearly so QA can validate product behavior.

## CVD-RBO24 Allowed Override End Date Contract

The released End Date profile is valid only when all checks pass:

- one exact open-ended Allowed Override resolves by parent, LDG, as-of date,
  current Prompt, Override Type, and physical slice from complete pagination;
- complete timeline evidence and a current self link prove the selected slice;
  prior history and nested Override Usages are fingerprinted for preservation
  rather than used as eligibility blockers;
- the user supplies one inclusive ISO end date on or after the retained start
  and before the current `4712-12-31` end;
- the current finder-visible registration and AllowedOverrides PatchUrl match
  the CVD-RBO22 registration contract;
- the ZIP contains only `payrollCalculationValueDefinitions.dat`, with the root
  metadata and AllowedOverrides metadata fields
  `AllowOverridesId|EffectiveStartDate|EffectiveEndDate|ValueDefnId|effectiveOf|RestAction`;
- the DAT contains one `MERGE|AllowedOverrides` row retaining the exact target,
  parent, and current physical range, with
  `effectiveOf=RangeMode=END_DATE;RangeEndDate=<inclusive end date>` and
  `RestAction=PATCH`; it contains no Prompt, OverrideType, LDG, COMMENT,
  language, or unrelated business field;
- the immutable archive hash and target fingerprint receive separate execution
  approval and are submitted once through `core.data-loader`; and
- reconciliation reads immediately before, on, and after the inclusive boundary,
  proving the same row remains through the boundary with the requested end date,
  is absent the following day, and leaves the parent, siblings, usages, and
  unrelated children unchanged.

## CVD-RBO25 Allowed Override Delete Contract

The released destructive profile is valid only when all checks pass:

- one exact Allowed Override resolves by parent, LDG, as-of date, current
  Prompt, and Override Type from complete pagination;
- complete timeline evidence records every physical slice, a current self link,
  and the complete nested Override Usage topology;
- the current finder-visible registration and AllowedOverrides item PatchUrl
  match the released registration contract;
- the ZIP contains only `payrollCalculationValueDefinitions.dat`, with the root
  metadata and AllowedOverrides metadata fields
  `AllowOverridesId|EffectiveStartDate|EffectiveEndDate|ValueDefnId|effectiveOf|RestAction`;
- the DAT contains one payload-free `DELETE|AllowedOverrides` row retaining the
  exact target, parent, and physical range, with
  `effectiveOf=RangeMode=DELETE_CHANGES;RangeStartDate=<retained start>` and
  `RestAction=DELETE`;
- the preview explicitly states that Delete is permanent, this is not End Date,
  Fusion may apply the submitted DELETE_CHANGES row to the selected slice,
  logical history, or nested usages, and separate exact target-bound approval is
  required; and
- reconciliation proves one loaded and zero failed row, reads the former start
  and later timeline samples, preserves the parent and unrelated collections,
  and reports `allowedOverrideDeleteScope` plus the observed nested-usage result
  for QA. Neither multiple slices nor nested usages are task-local eligibility
  or success gates; never plan prerequisite child deletion.

## CVD-RBO21 Override Usage Create Shapes

The released third-level registered-child archive is valid only when all checks
pass:

- one exact nonproduction parent and one exact Allowed Override resolve by
  business labels and as-of date; the Allowed Override is open-ended and its
  physical range is retained from the fresh expanded read;
- the user selects one exact Calculation Card and one exact Calculation
  Component returned by the scoped live LOVs; customer-defined rows are eligible;
- no existing Override Usage beneath that Allowed Override has the same
  component and LDG;
- `resolve_registered_cvd_business_object` validates the complete root ->
  AllowedOverrides -> OverrideUsages hierarchy, including root key order,
  Allowed Override key order, the third-level `ValueDefnId` foreign-key
  resolution, populated Post and Patch URLs, the current OverrideUsages
  template field order, child attribute metadata, payload exclusions, mandatory
  fields, and a schema fingerprint;
- Value Set is optional unless current registration metadata marks
  `ValueSetCode` mandatory. Do not default it. When the user supplies it, or
  metadata makes it mandatory, `find_table_value_set` returns exactly one TABLE
  row and the current registration proves `ValueSetCode` present, writable,
  non-hidden, non-excluded, and read-back mapped. Author the exact returned Code,
  never `ValueSetId`;
- the ZIP contains only `payrollCalculationValueDefinitions.dat`, with root,
  AllowedOverrides, and OverrideUsages metadata plus one
  `MERGE|OverrideUsages` row;
- the base fields are `EffectiveStartDate`, `EffectiveEndDate`,
  `AllowOverridesId`, `DirCardComponentDefId`, `LegislativeDataGroupId`,
  `effectiveOf`, and `RestAction`. When the conditional field is proved and
  requested or mandatory, add `ValueSetCode` at its current live-template
  position. No other field is permitted;
- dates use ISO `YYYY-MM-DD`, `effectiveOf` is
  `RangeStartDate={EffectiveStartDate}`, and `RestAction` is `POST`; the row
  contains no COMMENT, language field, `ValueSetId`, or additional value; and
- reconciliation requires one loaded/zero failed row and one complete expanded
  parent GET showing the unchanged parent and Allowed Override plus exactly one
  requested nested usage with the submitted component, LDG, physical range,
  and exact `ValueSetCode` equality when one was authored or explicit
  `ValueSetCode` absence when the optional field was omitted.

If current metadata explicitly omits, excludes, hides, or marks `ValueSetCode`
non-writable, the field is UNSUPPORTED for that published registration; explain
that before approval and offer the base Create as a separate user choice. If
field membership, writability, exclusion state, mandatory state, template
order, or read-back mapping is incomplete or contradictory, return
PAYLOAD_SHAPE_UNRESOLVED or REGISTERED_BO_CONTRACT_DRIFT. A supplied Value Set
must never disappear from the preview or DAT.

Every runtime ID is resolved fresh and remains machine-only. CVD-RBO21 proves
Create only; CVD-RBO26 separately proves the metadata-driven Correct profile,
CVD-RBO27 the metadata-driven later-slice Update profile, CVD-RBO32 the exact
routing-only End Date profile, and CVD-RBO34 the exact-history ZAP Delete profile.

## CVD-RBO26 Override Usage Correct Contract

CVD-RBO26 and CVD-RBO27 use the ordinary ancestor-as-of BO route.
Require current parent/owner/LDG evidence at the retained usage start and the
explicit parent ID on the selected usage. Both ancestor ranges must contain
that date; equal starts, empty siblings, or a special fixture are not required.
Validate registration with `--profile` and `--resolved`: the mutation shape
must match the current schema fingerprint and complete ordered template.
Require SysEffectiveDate template/exclusion support, ValueDefnId FOREIGN_KEY
mapping and omission from payload, and the seven-key ancestor-as-of PatchUrl.
Reject either routing field in changed or supporting business fields.
The DAT appends SysEffectiveDate (retained usage start) and ValueDefnId after
the controls; these fields do not change the requested lifecycle semantics.
Correct may select a finite existing slice; Update retains its terminal
open-ended/no-future/later-boundary rules.

Before preparation, require both expanded-parent and exact-ID usage reads to
be complete. For Correct and Update reconciliation, loader counts, submission
count, and before/after or before/on-boundary target counts must be actual
integers; reject booleans, decimal numbers and numeric text as incomplete evidence.

The released in-place correction is valid only when all checks pass:

- one exact existing Override Usage resolves by parent, Allowed Override, LDG,
  as-of date, Calculation Card, current Calculation Component, and retained
  physical slice from a complete expanded-parent read;
- one exact-ID `payrollOverrideUsageRules` detail read confirms the same usage,
  component, card, LDG, value set, and dates;
- `resolve_override_usage_mutation_shape` derives a nonempty canonical
  current-versus-requested delta across current-template-writable business
  fields, proves every requested value through its live resolver or typed-input
  contract, validates dependency and duplicate rules, and maps every changed
  field to authoritative read-back. When `DirCardComponentDefId` changes, the
  replacement component must come from the applicable current card context and
  must not duplicate another usage under the same Allowed Override and LDG;
- the current finder-visible registration matches the complete three-level
  contract and its OverrideUsages PatchUrl ends with the seven current item-key
  fields in this exact order: `DirOverrideUsageId`, `EffectiveStartDate`,
  `EffectiveEndDate`, `DCCDDirCardComponentDefId`,
  `DCCDEffectiveStartDate`, `DCCDEffectiveEndDate`, and
  `DCDDirCardDefinitionId`;
- the ZIP contains one `payrollCalculationValueDefinitions.dat` member with
  root and AllowedOverrides hierarchy metadata plus OverrideUsages metadata in
  this exact order: `DirOverrideUsageId`, `EffectiveStartDate`,
  `EffectiveEndDate`, `DCCDDirCardComponentDefId`,
  `DCCDEffectiveStartDate`, `DCCDEffectiveEndDate`,
  `DCDDirCardDefinitionId`, `AllowOverridesId`, followed by the ordered fields
  in `overrideUsageMutationShape`, `effectiveOf`, `RestAction`, then
  routing-only `SysEffectiveDate` and `ValueDefnId`;
- the DAT contains one `MERGE|OverrideUsages` row. The seven key fields retain
  the current row values, changed/supporting fields follow current template
  order, dates remain ISO `YYYY-MM-DD`, `effectiveOf` is
  `RangeMode=CORRECTION;RangeStartDate=<retained usage start>`, and
  `RestAction` is `PATCH`;
- the DAT contains no unrequested, hidden, excluded, non-writable, route-owned,
  date, language, unrelated, resolver-invalid, dependency-incompatible, or
  unreadable business field;
- the immutable archive hash and target fingerprint receive separate execution
  approval and are submitted once through `core.data-loader`; and
- terminal detail proves one loaded and zero failed row, followed by complete
  expanded-parent and exact-usage reads proving the same physical usage and
  dates, every requested changed field present with its expected value, and
  unchanged omitted fields, parent, Allowed Override, siblings, and
  unrelated collections.

`DCCDDirCardComponentDefId` is current item-key identity; it must always retain
the pre-change component even when `DirCardComponentDefId` is changed as
business data. CVD-RBO26 releases metadata-driven business-field correction in
place; it does not release item-key/date/addressing changes. CVD-RBO32 separately
releases exact terminal open-ended usage End Date, and CVD-RBO34 releases
payload-free logical-history Delete without broadening Correct.

## CVD-RBO27 Override Usage Update Contract

The released later-slice Update is valid only when all checks pass:

- one exact terminal open-ended Override Usage slice resolves by parent,
  Allowed Override, LDG, as-of date, Calculation Card, current Calculation
  Component, and physical start; complete timeline evidence proves no existing
  future slice and fingerprints every earlier slice for preservation;
- one exact-ID `payrollOverrideUsageRules` detail read confirms the same usage,
  component, card, LDG, value set, and dates;
- the user supplies an ISO update boundary strictly after the retained usage
  start, and `resolve_override_usage_mutation_shape` derives a nonempty
  metadata-proven business-field delta. Component changes apply the same live
  card-context and duplicate checks as CVD-RBO26;
- the current finder-visible registration matches the complete three-level
  contract and the exact seven-field OverrideUsages PatchUrl required by
  CVD-RBO26;
- the ZIP contains one `payrollCalculationValueDefinitions.dat` member with the
  same ordered root, AllowedOverrides, and OverrideUsages metadata as CVD-RBO26;
- the DAT contains one `MERGE|OverrideUsages` row. All seven current item-key
  fields retain their current values, changed/supporting fields follow current
  template order, dates use ISO `YYYY-MM-DD`, `effectiveOf` is
  `RangeMode=UPDATE;RangeStartDate=<explicit later boundary>`, and `RestAction`
  is `PATCH`;
- the DAT contains no changed item-key/date/addressing value or any unrequested,
  hidden, excluded, non-writable, route-owned, language, unrelated,
  resolver-invalid, dependency-incompatible, or unreadable business field;
- the immutable archive hash and target fingerprint receive separate execution
  approval and are submitted once through `core.data-loader`; and
- terminal detail proves one loaded and zero failed row. Complete expanded-parent
  and exact-usage reads immediately before and on the boundary prove that every
  earlier slice is unchanged, the old business state owns the selected terminal
  slice through the day before the boundary, the requested business state owns
  one new open-ended slice from the boundary, usage identity and
  applicable-date count are preserved, and omitted fields, parent, Allowed
  Override, siblings,
  and unrelated collections are unchanged.

This profile accepts any current-template-writable business-field combination
that resolves through current LOV/typed-input, dependency, and read-back
evidence from an explicit later boundary on the exact terminal slice. It
preserves earlier history; it does not edit a prior slice, cross an existing
future slice, or act as Correct, End Date, Delete, or an item-key/addressing
change. CVD-RBO32 separately supports exact terminal open-ended usage End Date.
CVD-RBO34 separately supports exact-history payload-free usage Delete.

## CVD-RBO32 Override Usage End Date Contract

The released general End Date operation may advance to immutable preview only
when all checks pass:

- one exact terminal open-ended Override Usage resolves by parent, Allowed
  Override, LDG, as-of date, Calculation Card, current Calculation Component,
  and physical start; complete pagination and timeline evidence prove no future
  usage slice and fingerprint all earlier slices;
- one exact-ID `payrollOverrideUsageRules` detail read confirms the same usage,
  owning Allowed Override, current component, card, LDG, value set, and dates;
- the user supplies an inclusive ISO end date on or after the retained usage
  start and before `4712-12-31`;
- the current finder-visible registration proves the complete three-level
  hierarchy, authoritative seven-field OverrideUsages item-key order, exact
  OverrideUsages PatchUrl, and routing-field/payload-exclusion behavior;
- the ZIP contains one `payrollCalculationValueDefinitions.dat` member with
  ordered root, AllowedOverrides, and OverrideUsages metadata;
- the DAT contains one `MERGE|OverrideUsages` row retaining all seven current
  item-key fields and the owning Allowed Override ID, adding `SysEffectiveDate`
  before `effectiveOf` and explicit `ValueDefnId` after `RestAction`, using
  `effectiveOf=RangeMode=END_DATE;RangeEndDate=<inclusive end date>` and
  `RestAction=PATCH`, with no business payload field or extra row;
- a current `parent_route_receipt` binds the selected parent, Allowed Override,
  and LDG at the inclusive boundary; both ancestor ranges contain that boundary
  without requiring matching starts, a fixed history length, or child counts;
- the task-local validator reports `scope=offline_only` and
  `executable=true`; and
- the immutable archive hash, target fingerprint, hierarchy fingerprint, and
  boundary receive separate execution approval and are submitted once through
  `core.data-loader`.

Terminal detail must prove one loaded and zero failed row. Complete independent
expanded-parent and exact-usage reads immediately before, on, and after the
inclusive boundary must prove the selected physical usage on that date, the
date-aware prior-day count defined in `Override Usage End Date readback` in
ora_reference_lookups.md, absence the following day, exact EffectiveEndDate
equality, no new slice, and unchanged
earlier history, ancestors, siblings, omitted state, and unrelated collections.
The UI HAR establishes only the downstream PATCH, END_DATE header, and empty
body mechanism. It does not authorize direct Product REST or supply reusable
targets. Every execution value, registration receipt, archive, approval, and
readback is resolved fresh.

## CVD-RBO34 Override Usage Delete Contract

The released general Delete operation may advance to immutable preview only
when all checks pass:

- one exact current Override Usage resolves by parent, Allowed Override, LDG,
  as-of date, Calculation Card, current Calculation Component, and physical
  slice; complete expanded-parent and exact-ID reads prove complete pagination,
  a complete logical timeline, and at least one physical slice;
- all seven current item-key fields, the owning Allowed Override, current parent
  identity, and an operation-derived ancestor date are retained internally;
- the current finder-visible registration proves the complete three-level
  hierarchy, authoritative seven-field item-key order, exact OverrideUsages
  PatchUrl, routing fields, FOREIGN_KEY mapping, and payload exclusions;
- the ZIP contains one `payrollCalculationValueDefinitions.dat` member with
  ordered root, AllowedOverrides, and OverrideUsages metadata;
- the DAT contains exactly one `DELETE|OverrideUsages` row, exact
  `effectiveOf=RangeMode=ZAP`, `RestAction=DELETE`, the current seven-field item
  key, owner, derived `SysEffectiveDate`, and explicit `ValueDefnId`, with no
  business payload field or extra row;
- the immutable archive hash, target/history fingerprint, registration
  fingerprint, permanence disclosure, and full-history reconciliation plan
  receive fresh target-bound approval and are submitted once through
  `core.data-loader`.

Do not require an open-ended or terminal slice, no future slice, a particular
history length beyond one, empty siblings, or proof-specific values or topology.
Terminal loader detail must prove one loaded and zero failed row. Complete
independent expanded-parent and exact-ID reads must prove zero matching nested
rows and zero physical history for the deleted usage, while the parent, owning
Allowed Override, sibling usages, and unrelated collections remain unchanged.
Any incomplete or inconsistent result is `OUTCOME_UNKNOWN`; never replay it
automatically. A UI HAR proves only the downstream ZAP DELETE mechanism.

## CVD-RBO33 Range Item and Range Item Override End Date Contract

The released general Range Item and Range Item Override End Date operation may
advance to immutable preview only when all checks pass:

- one exact terminal open-ended `RangeItems` row resolves by parent Name, LDG,
  effective context, From value, and physical start; To value and current result
  fields may refine ambiguity, while complete pagination and timeline evidence
  prove no future slice and fingerprint the parent, target, siblings, and all
  unrelated child collections;
- the target's Calculation Type and result state are preserved whether the
  Calculation Type matches or overrides the parent; neither case changes the
  registered route or adds a payload field;
- the user supplies an inclusive ISO end date on or after the retained Range
  Item start, before `4712-12-31`, and within the owning parent range;
- the current finder-visible registration proves the exact root and RangeItems
  user-key orders, RangeItems PATCH operation, boundary-aware PatchUrl, routing
  fields, live template fields, and payload exclusions;
- the ZIP contains one `payrollCalculationValueDefinitions.dat` member with
  ordered root and RangeItems metadata and exactly one `MERGE|RangeItems` row;
- that row retains the current RangeDefId, ValueDefnId, and physical dates,
  adds the boundary routing fields in current template order, uses
  `effectiveOf=RangeMode=END_DATE;RangeEndDate=<inclusive end date>` and
  `RestAction=PATCH`, and contains no business payload field or extra row;
- `range_item_end_date_control.py validate-dat` reports
  `scope=offline_only` and `executable=true`; and
- the immutable archive hash, exact target and preservation fingerprints,
  current registration fingerprint, and inclusive boundary receive fresh
  target-bound approval and are submitted once through `core.data-loader`.

Terminal detail must prove one loaded and zero failed row. Complete independent
expanded-parent and Range Item timeline reads immediately before, on, and after
the inclusive boundary must prove the selected physical item on that date,
absence the following day, exact EffectiveEndDate equality, no replacement
slice, and unchanged parent, earlier history, siblings, Allowed Overrides and
Override Usages, ValueUsages, RelatedElements, target Calculation Type/result
state, and omitted business state. The
successful controlled proof establishes only this general routing and
reconciliation contract. It does not supply reusable IDs, business values,
dates, Calculation Types, environment identity, parent or child topology,
registration receipts, archives, approvals, or readback evidence.

## CVD-HDL10 Combined Create Contract

The combined archive is valid only when all checks pass:

- one exact current Calculation Type and applicable Unit of Measure resolve to
  a complete `parentPayloadShape` and `rangeItemResultShape`; every authored
  parent or child field is current-template writable, resolver- or
  typed-input-backed, dependency-compatible, and exactly readable;
- a complete Name, LDG, and effective-date duplicate check returns zero;
- one or more Range Items are requested and every start equals the parent start;
- every From and To pair satisfies its resolved bound type and is ordered when
  comparable; every required result input for each resolved shape is present;
  no lower bound is duplicated and no type-comparable ranges overlap within the
  requested batch;
- the live template validates both `ValueDefinition` and `RangeItem` fields;
- one immutable `ValueDefinition.dat` contains exactly one parent `MERGE` and
  one child `MERGE` for each requested Range Item, with no unrelated children,
  IDs, end dates, language fields, or REST controls; and
- reconciliation proves exactly one parent and the exact requested Range Item
  count in one complete expanded parent GET, with every authored parent and
  child field
  matching its predeclared read-back mapping and no unintended child created.

## Range Item Calculation Result Shape Guidance

This matrix records known result-slot shapes for CVD-HDL05, CVD-HDL09A,
CVD-HDL09B, CVD-HDL10, CVD-HDL11, CVD-HDL12, and CVD-HDL13. It is guidance, not
a Calculation Type allowlist: an exact current tenant value remains eligible
when its semantic code maps to one of these shapes, including when its display
label is customer-defined. A genuinely new semantic code requires current live
metadata and complete current Range Item evidence to establish its exact result
slots; no particular existing-row count or isolated parent is required. Until
then the shape remains unresolved without declaring the LOV value
invalid. Each executing profile must still prove its own current template,
resolver or typed-input, dependency, target/timeline, and read-back contract;
this matrix does not define the separate CVD-HDL04 parent payload shape.

QA coverage is organized by distinct result-slot and resolver shape, plus a
customer-defined label and a non-Money unit. It does not require a Cartesian
test of every Calculation Type and Unit of Measure combination because exact
current tenant LOV validation is the business-value gate.

| Parent Semantic Code | Required Range Item Result Inputs | HDL to REST Reconciliation |
|---|---|---|
| F, FM, T, X, D, N, or G | One type-appropriate result | Value1 to RangeValueA |
| S1 | Two numeric parameters | Value1/Value2 to RangeValueA/RangeValueB |
| S2 | Three numeric parameters | Value1/Value2/Value3 to RangeValueA/RangeValueB/RangeValueC |
| RD | One rate-definition reference resolved by find_rate_definition | Value1 to RangeValueA |
| RDB or FP | One rate plus one referenced Calculation Value Definition resolved by find_calculation_value_definition | Value1/Value2 to RangeValueA/RangeValueB |
| GC | One referenced Calculation Value Definition resolved by find_calculation_value_definition | Value1 to RangeValueA |
| Other exact current tenant LOV value | Use its known semantic-code shape; for a new code, establish the exact field set from current metadata and complete current Range Item evidence without imposing a child-count gate | Reconcile each authored Value1/Value2/Value3 slot to its corresponding RangeValueA/RangeValueB/RangeValueC and each additional field through a predeclared expanded-read mapping; an unresolved shape stays collecting or blocked, but the LOV value is not invalid |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CVD.VALIDATE_INPUT | decision | 3 | validate_input | valid->CVD.RESOLVE_DEPENDENCIES;invalid->CVD.HANDLE_ERROR | CVD.CHECK_RELEASE | stop | Always |
