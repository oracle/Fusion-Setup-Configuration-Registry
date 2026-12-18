# Calculation Value Definitions Defaulting Rules

## General CVD-RBO33 Range Item and Range Item Override End Date routing defaults

Do not default the target or inclusive boundary. After fresh exact resolution,
derive `SysEffectiveDate` from the explicit inclusive end date, retain the
target's physical EffectiveStartDate/EffectiveEndDate, and inject ValueDefnId
and RangeDefId internally. Derive
`RangeMode=END_DATE;RangeEndDate={inclusive end date}` and `RestAction=PATCH`.
Author no business payload field. CVD-RBO33 is available for ordinary Range
Item and Range Item Override requests after fresh target and registration
validation. Whether the selected `RangeItems` row retains the parent Calculation
Type or contains a Calculation Type override does not change the registered
route. No proof-selection flag, disposable fixture, fixed environment, fixed
Calculation Type, or fixed parent/child topology is required.

## Override Usage Correct and Update routing defaults

For CVD-RBO26/CVD-RBO27, derive `SysEffectiveDate` from the retained usage
EffectiveStartDate for both operations, and resolve `ValueDefnId` from the
selected usage's current parent. Append these routing-only fields after
effectiveOf and RestAction. Do not default them from today's date, the Update
boundary, or an ancestor's physical start. Keep all seven current item keys.
Neither field may be supplied as a changed or supporting business value.
Only explicitly requested current-metadata-validated deltas enter the payload.

## Override Usage End Date routing defaults

For CVD-RBO32, derive `SysEffectiveDate` from the user's explicit inclusive end
date; do not ask for a second technical date. Resolve `ValueDefnId` from the
current selected parent and owning Allowed Override. Preserve every physical
usage/component key and date. Place `SysEffectiveDate` before `effectiveOf` and
`ValueDefnId` after `RestAction` in the usage row. No proof flags are defaulted or
required; no fixture value may supply a missing business choice.

The separate explicitly selected Create comparison still inserts its parent
routing field before `effectiveOf` and uses the controlled helper.

## CVD-RBO34 Override Usage Delete routing defaults

Do not default the target or ask for any route key. After fresh exact selection,
retain the current seven-field item key, owning Allowed Override, and explicit
parent identity. Derive `SysEffectiveDate` only from the current operation's
validated ancestor-as-of receipt, `effectiveOf` as exactly `RangeMode=ZAP`, and
`RestAction` as `DELETE`. These are route-owned controls, not user choices or
business payload. Do not derive them from a proof fixture, today's date, an End
Date boundary, or a packaged ID. Author no business payload field.

## General Defaulting Contract

Defaults are applied only after validation, dependency resolution, and
reference lookup. Every applied default must be shown in the immutable mutation
preview. A user-supplied valid value always wins unless the row below explicitly
says otherwise.

The current mutation authority comprises the released native HDL profiles plus
two exact registered ADF REST Data Loader child-Create profiles, CVD-RBO18
Allowed Override Create and CVD-RBO21 Override Usage Create, plus CVD-RBO22
Allowed Override Correct, CVD-RBO24 Allowed Override End Date, and CVD-RBO25
Allowed Override Delete, plus CVD-RBO26 Override Usage Correct, CVD-RBO27
Override Usage Update, CVD-RBO28 Allowed Override Update, CVD-RBO32
Override Usage End Date, and CVD-RBO33 Range Item and Range Item Override End
Date, plus CVD-RBO34 Override Usage Delete. Product REST
writes remain prohibited. The separate
CVD-RBO23 Value Definition Group Create, CVD-RBO29 Value Definition Group
Delete, and CVD-RBO30 Value Definition Group Name Edit profiles are also released
as registered flat-root POST, DELETE, and PATCH operations. CVD-RBO31 releases
Parent End Date as one registered-root PATCH operation through
`core.data-loader`. CVD-HDL04 omits the parent
end date and both language fields, accepts every exact current tenant
Calculation Type and applicable Unit of Measure, and applies conditional-field
defaults only after its `parentPayloadShape` resolves. CVD-HDL10 resolves that
same metadata-driven parent shape plus the child `rangeItemResultShape`,
defaults Base Name from Name when omitted, and derives its one Range Item start
date from the parent start date. CVD-HDL05 omits the child end date but does not
default its Effective Start Date, bounds, or calculation-result values.
CVD-HDL11 also
omits the end date and does not default its Effective Start Date, From, To, or
calculation-result values. It derives the exact calculation-type label, LDG
name, parent name, and applicable unit from the fresh eligible-parent receipt,
then validates those business values against the current tenant lookups without
restricting them to Flat Amount or Money. CVD-HDL12 does not default the target,
later boundary, or requested calculation-result values. CVD-HDL13 likewise
defaults neither the target nor any corrected bound/result value and retains the
selected physical dates. Both retain the selected target's calculation type,
parent, and LDG and fingerprint every sibling and unrelated child collection
from fresh expanded-parent reads. The ordinary
Range Item Correct and Update profiles likewise default no requested result
value, while Range Item Delete derives only the selected target's physical
identity from fresh reads. Parent Correct is one metadata-driven business contract.
CVD-HDL07A is the unchanged-Name adapter: it resolves one exact selected slice,
compares the user's requested business state with that fresh current state, and
authors only the nonempty changed-field delta supported by the current live
`ValueDefinition.dat` template and complete REST/LOV and read-back mappings.
CVD-HDL07D is only the machine-key variant used when Name is among those changed
fields; it additionally derives proposed-Name collision state and a fresh
operation-local ValueDefnId, and it may carry the other validated changed fields
in the same correction. Both adapters preserve Base Name, LDG, physical dates,
omitted fields, children, and unrelated slices. Child presence and timeline
length alone never make Parent Correct ineligible. CVD-HDL07B applies the same
  current-metadata principle to an explicit later effective boundary and a nonempty
  runtime-resolved changed-field delta. It defaults no changed value and retains Base
  Name, LDG, existing slice starts, pre-existing historical boundaries, children, and
  historical slices. Name may participate in the delta when a fresh operation-local
  ValueDefnId and a complete zero-collision scan resolve it. Only Fusion's expected
  closure of the selected terminal slice on the day before the explicit boundary may
  change an end date. CVD-HDL07C derives the complete
physical range from its eligible target and accepts no changed business value.
None of these lifecycle profiles defaults a changed business value.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| effectiveAsOfDate | Current target-session date in YYYY-MM-DD | The user did not provide an as-of date for search, read, or create | No | |
| EffectiveStartDate | effectiveAsOfDate | create_parent or create_parent_with_range_item and the user omitted the parent start date | No; retain ISO in business state and serialize it as YYYY/MM/DD only when authoring native HDL | |
| Range Item EffectiveStartDate | Parent EffectiveStartDate | CVD-HDL10 combined parent and Range Item create | Yes, because this exact profile requires the child and parent to start together | |
| EffectiveEndDate | Do not author; expect the service's open-ended result and display it as blank | CVD-HDL04 parent create, CVD-HDL10 combined parent and Range Item create, CVD-HDL05 Range Item create, CVD-HDL11 Range Item Override Create, CVD-HDL12 Range Item Override Update, CVD-HDL13 Range Item Override Correct, or CVD-HDL07B Parent Update | Yes, because these executable shapes begin open-ended or retain the selected open-ended physical range, and Update lets Fusion split at the explicit boundary | |
| Parent Correct physical dates | Exact Effective Start Date and Effective End Date of the freshly selected slice | CVD-HDL07A unchanged-Name Parent Correct or CVD-HDL07D Name-changing Parent Correct | Yes, because these dates select and preserve the existing physical slice rather than express requested changes; author only the date attributes required by the current live correction template | find_parent_definition |
| environmentClassification | Do not default or infer it from a checkout path, directory name, missing configuration, prompt wording, or prior run | Any Parent Correct or Parent Update preflight | Yes; resolve it from authoritative configured-environment or active Run Book evidence. If unavailable, remain blocked at readiness rather than labeling the target production. Central workflow policy, not a task-local value rule, governs authorization after classification. | |
| EffectiveEndDate for Parent Delete | Exact physical end date from the approved CVD-HDL07S target | CVD-HDL07C Parent Delete | Yes, because it is target identity rather than a user-authored boundary | |
| Allowed Override EffectiveStartDate and EffectiveEndDate for Create | Exact physical range from the freshly selected parent | create_allowed_override | Yes, because these are hierarchy identity and effective-range values, not user-authored defaults | find_parent_definition |
| Allowed Override EffectiveStartDate and EffectiveEndDate for lifecycle work | Exact physical range from the freshly selected Allowed Override row | correct_allowed_override, end_date_allowed_override, or delete_allowed_override | Yes, because these are hierarchy identity and effective-range values, not user-authored defaults | find_allowed_override |
| Override Usage EffectiveStartDate and EffectiveEndDate for Create | Exact physical range from the freshly selected Allowed Override | create_override_usage | Yes, because these are hierarchy identity and effective-range values, not user-authored defaults | find_allowed_override |
| Override Usage EffectiveStartDate and EffectiveEndDate for lifecycle work | Exact physical range from the freshly selected Override Usage | correct_override_usage, update_override_usage, end_date_override_usage, or delete_override_usage | Yes, because these are hierarchy identity and effective-range values, not user-authored defaults | find_override_usage_receipt |
| Override Usage seven-field current item key | Exact current usage ID, usage start/end, current component ID and component start/end, and card ID from the fresh expanded-parent and exact-usage read | correct_override_usage, update_override_usage, end_date_override_usage, or delete_override_usage | Yes, because these fields identify the existing row; they are never requested from the user | find_override_usage_receipt |
| effectiveOf | `RangeStartDate={resolved EffectiveStartDate}` for CVD-RBO18/CVD-RBO21; `RangeMode=CORRECTION;RangeStartDate={retained EffectiveStartDate}` for CVD-RBO22/CVD-RBO26; `RangeMode=UPDATE;RangeStartDate={explicit later boundary}` for CVD-RBO27/CVD-RBO28; `RangeMode=END_DATE;RangeEndDate={explicit inclusive end date}` for CVD-RBO24/CVD-RBO31/CVD-RBO32/CVD-RBO33; `RangeMode=DELETE_CHANGES;RangeStartDate={retained EffectiveStartDate}` for CVD-RBO25; exactly `RangeMode=ZAP` for CVD-RBO34 | CVD-RBO18, CVD-RBO21, CVD-RBO22, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27, CVD-RBO28, CVD-RBO31, CVD-RBO32, CVD-RBO33, or CVD-RBO34 | Yes, because it is a route-owned registered-BO instruction | |
| RestAction | POST for CVD-RBO18/CVD-RBO21/CVD-RBO23; PATCH for CVD-RBO22/CVD-RBO24/CVD-RBO26/CVD-RBO27/CVD-RBO28/CVD-RBO30/CVD-RBO31/CVD-RBO32/CVD-RBO33; DELETE for CVD-RBO25/CVD-RBO29/CVD-RBO34 | CVD-RBO18, CVD-RBO21, CVD-RBO22, CVD-RBO23, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27, CVD-RBO28, CVD-RBO29, CVD-RBO30, CVD-RBO31, CVD-RBO32, CVD-RBO33, or CVD-RBO34 | Yes, because the released profile fixes the service action | |
| groupMode | existing | create_parent and no group branch was chosen | No | |
| BaseName | Trimmed Name, limited by the validated 120-character maximum | create_parent or create_parent_with_range_item and BaseName is blank | No | |
| LegislationCode | The code returned for the selected Legislative Data Group, retained only as workflow/display and REST GET context | Any LDG-scoped operation | Yes, because it is derived from the selected LDG and omitted from native HDL rows | find_legislative_data_group |
| Country | LegislationCode for display and lookup context | Any LDG-scoped operation | Yes, because it is derived display context | find_legislative_data_group |
| CurrencyCode | First exact CurrencyCode returned by DefaultCurrencyVO for LegislationCode | The resolved CVD-HDL04 or CVD-HDL10 parentPayloadShape makes CurrencyCode applicable and CurrencyCode is blank | No | find_default_currency |
| Predefined | Do not author; display the service-returned value | Parent create | Yes, because it is service controlled | |
| REST-Framework-Version | 9 | A governed runbook prepares a request | Yes for this task contract | |
| Accept-Encoding | identity | A governed REST request is prepared | Yes for this task contract | |

## No-Default Fields

The agent must not invent values for CalculationTypeId, ValueGroupId,
UnitOfMeasure, CurrencyCode, DateMode, Periodicity, DatabaseItemId,
DatabaseItemName, ValueIdentifier,
OverrideType, Prompt, card, component, value set, range bounds, or calculation
result fields. These values must be supplied by the user or resolved through an
explicit lookup documented in `ora_reference_lookups.md`.

For Parent Correct, do not default a requested changed field and do not turn an
omitted field into a change. Resolve the selected slice's current state, compare
it with the explicit requested state, and preserve every omitted business field.

For `create_parent` or `create_parent_with_range_item`, lookup alone is not enough for Value Definition Group,
Calculation Type, or applicable Unit of Measure. Each must have an explicit
current-operation user selection. Values from a prior run, archive, project
artifact, recorded evidence, example, or a silently accepted single-candidate lookup are
not defaults and must not be reused.

## Default Application Rules

| Situation | What Happens |
|---|---|
| A new Create command begins | Allocate fresh operation state and recompute every applicable default. Never carry a default, resolved ID, selected value, payload, archive, fingerprint, approval, or receipt forward from another run. |
| A default depends on a failed or ambiguous lookup | Do not apply it; classify the operation as blocked. |
| A new parent omits Value Definition Group, Calculation Type, or applicable Unit of Measure | Do not default or inherit it. Run the complete read-only choice lookup, present the options, and remain in collecting until the user selects one. |
| A CVD-HDL04 parent Calculation Type or applicable Unit of Measure resolves exactly in the current tenant | Accept the selected value, including a customer-defined Calculation Type label or non-Money unit. Apply defaults only after parentPayloadShape identifies the required, optional, and forbidden fields, their resolver lineage, and their read-back mappings. A packaged-map omission is not an invalid value. |
| A CVD-HDL04 parentPayloadShape cannot be established from the exact live LOV row, current create semantics, live ValueDefinition.dat metadata/template, declared resolvers, and readable reconciliation mappings | Apply no shape-dependent default. Return PAYLOAD_SHAPE_UNRESOLVED and remain in collecting/preflight without authoring or guessing a DAT row. |
| A CVD-HDL10 parent type/unit resolves exactly in the current tenant | Accept the delivered or customer-defined business value. Resolve `parentPayloadShape` and `rangeItemResultShape` from current create semantics, both live template sections, declared resolvers or typed-input contracts, dependency compatibility, and exact read-back mappings. Apply no shape-dependent default while either shape is unresolved, and never substitute Flat Amount, Money, or Value1. |
| A default changes after the target, LDG, calculation type, applicable Unit of Measure, or effective date changes | Invalidate the old value unless the user explicitly supplied it and it remains valid in the new context. A Calculation Type or UOM change also invalidates `parentPayloadShape`, `rangeItemResultShape`, `rangeItemOverrideUpdatePayloadShape`, `authoredRangeItemFields`, `changedRangeItemFields`, `rangeItemReadbackMappings`, every shape-dependent default, and the downstream DAT/archive fingerprint and approval. |
| The default currency is unavailable | If the finalized CVD-HDL04 or CVD-HDL10 parentPayloadShape requires CurrencyCode, remain in collecting until the user supplies an exact valid Currency; if it marks CurrencyCode optional, leave it blank and disclose that no default was found. |
| Open-ended parent state is represented | Render the end date as blank in the business preview and omit EffectiveEndDate from native parent Create/Correct/Update DAT rows. CVD-RBO31 retains `4712-12-31` only as the registered-root routing date for the selected current slice. Reconciliation may observe 4712-12-31 from Fusion before End Date. |
| A CVD-HDL05 Range Item create is requested | Require an explicit child Effective Start Date, bounds, and every calculation-result value required by the parent's resolved `rangeItemResultShape`. Omit EffectiveEndDate, link by the parent business key, and author only current-template-supported fields that have valid typed-input or resolver semantics and exact expanded-read mappings. Do not add any REST or language field or invent a result slot. |
| A CVD-HDL11 Range Item Override Create is requested | Require an explicit Effective Start Date, From, To, and every result value required by the parent's resolved calculation-type shape. Derive the exact Calculation Type name, Legislative Data Group name, Value Definition name, and applicable unit from the fresh eligible-parent receipt; validate the type and unit against current tenant lookups, but do not require a particular delivered or customer-defined value. Omit EffectiveEndDate and author exactly one independent-root row using only the live-template-supported result fields, with no REST, language, or COMMENT field. |
| A CVD-HDL12 Range Item Override Update is requested | Do not default the target, boundary, bounds, or requested result values. Require one exact target selected by its pre-change parent/LDG/bounds/start-date address, one explicit later ISO boundary, and a nonempty canonical current-versus-requested bound/result delta proved by `rangeItemOverrideUpdatePayloadShape`. Derive `changedRangeItemFields` from that comparison and `authoredRangeItemFields` as the changed fields plus only supporting fields that the exact live `RangeItemOverride.dat` contract proves required. Retain CalculationTypeName, LegislativeDataGroupName, ValueDefinitionName, omitted field state, and sibling/unrelated-child fingerprints from fresh complete expanded-parent reads. If bounds change, validate post-change ordering and type-comparable overlap. Omit EffectiveEndDate and author exactly one independent-root row with `SET PURGE_FUTURE_CHANGES N`; serialize the boundary as `YYYY/MM/DD`. Never change type/parent/LDG or invent a value or slot. |
| A CVD-HDL13 Range Item Override Correct is requested | Do not default the target, bounds, or requested result values. Require one exact physical target selected by its pre-change parent/LDG/bounds/start-date address and a nonempty canonical current-versus-requested bound/result delta proved by `rangeItemOverrideCorrectionShape`. Derive `changedRangeItemFields` from that comparison and `authoredRangeItemFields` as the delta plus only supporting fields that the exact live `RangeItemOverride.dat` contract proves required. Retain the selected physical dates, CalculationTypeName, LegislativeDataGroupName, ValueDefinitionName, omitted field state, history, and sibling/unrelated-child fingerprints from fresh complete expanded-parent reads. If bounds change, validate post-change ordering and type-comparable overlap. Omit EffectiveEndDate and author exactly one in-place independent-root row with `SET PURGE_FUTURE_CHANGES N`; serialize the retained start date as `YYYY/MM/DD`. Never change type/parent/LDG, invent a value or slot, or impose the proof fixture's values or child counts. |
| A CVD-HDL10 combined parent and Range Item create is requested | Require an explicit parent Effective Start Date and, for every requested child, explicit range bounds plus every parent/child business value required by the resolved `parentPayloadShape` and `rangeItemResultShape`. Default Base Name only when omitted, derive each child start from the parent start, reject duplicate lower bounds and type-comparable overlap within the batch, author exactly one parent and every validated requested child, and omit all end dates. Never substitute Flat Amount, Money, Value1, or the proof fixture's one-child count for an unresolved shape. |
| A CVD-HDL09A Range Item Correct is requested | Do not default the target, bounds, or a corrected result value. Resolve one exact physical child slice by its pre-change address, retain parent, LDG, Calculation Type, and physical dates, compare the explicit requested bound/result state canonically with the current mapped state, and derive a nonempty `changedRangeItemFields` delta. Derive `authoredRangeItemFields` as that delta plus only supporting fields proved required by the exact live child contract; require current template support, valid resolver or typed-input semantics, dependency compatibility, post-change bound/overlap validation, and exact read-back mappings for every authored field. |
| A CVD-HDL09B Range Item Update is requested | Do not default the target, later boundary, bounds, or requested result values. Resolve one exact terminal open-ended child by its pre-change address, require a complete timeline with no future slice and one explicit later unoccupied boundary, and derive a nonempty canonical `changedRangeItemFields` bound/result delta through the current `rangeItemResultShape`. Derive `authoredRangeItemFields` as that delta plus only supporting fields proved required by the exact live child contract. Validate post-change ordering and overlap; retain parent, LDG, Calculation Type, omitted fields, siblings, unrelated child collections, and historical slices. |
| A CVD-HDL09D Range Item Delete is requested | Do not default the target or physical dates. Require explicit selection of one exact physical Range Item row, derive its complete business-key/date identity from fresh expanded-parent reads, and fingerprint the complete logical timeline, parent, other Range Items, and unrelated child collections. Do not require the target to be Flat Amount, Value1-backed, the sole Range Item, childless at the parent level, or single-slice. Disclose that Fusion controls whether the submitted exact Delete affects the selected slice or broader logical history, then report the observed scope for QA. |
| Parent Correct is requested and Name is unchanged (CVD-HDL07A) | Do not default the target or any desired business value. Resolve one exact slice by Name, LDG, and Effective Start Date; compare its complete readable current state with the explicit requested state; and require a nonempty delta. Build `correctionPayloadShape`, `changedParentFields`, and `changedParentReadbackMappings`; for every changed field, require current live `ValueDefinition.dat` membership, the applicable current REST/LOV resolution, and a declared read-back mapping. Author only that delta while retaining Base Name, LDG, physical dates, omitted fields, children, and unrelated slices. Do not restrict the request to Currency, a calculation type/unit combination, a child count, or a timeline length. |
| Parent Correct includes a Name change (CVD-HDL07D) | Apply the same metadata-driven correction rules and permit other validated changed fields in the same delta. Additionally require a distinct nonblank Name, complete proposed-Name collision evidence, and a freshly resolved operation-local ValueDefnId for DAT identity. Never ask for, display, hardcode, reuse, or default the ID. Preserve Base Name unless a separately supported identity contract explicitly says otherwise. |
| A CVD-HDL07B Parent Update is requested | Do not default the target, new effective start date, or any desired business value. Resolve one exact terminal open-ended slice, require a complete timeline with no future slice, collect an explicit later unoccupied ISO boundary, and compare the complete readable current state with the user's requested state. Build `updatePayloadShape`, `changedParentFields`, and `changedParentReadbackMappings`; for every changed field require current live `ValueDefinition.dat` membership and writability, an exact live resolver result or declared valid typed-input contract, an exact read-back mapping, and dependency compatibility. Author only the nonempty validated delta at the new boundary while retaining Base Name, LDG, existing slice starts and pre-existing historical boundaries, omitted fields, and children. Historical parent fields are preserved except for a requested Name whose product-managed scope is disclosed and reconciled under CVD-HDL07B. When Name changes, require a distinct nonblank requested Name, a complete zero-collision scan, and a fresh operation-local ValueDefnId; retain the old Name only as pre-change selection evidence and never ask the user for the ID. Do not author an edit to an existing date; only the expected service-managed closure of the selected terminal slice on the day before the boundary is permitted. Do not use calculation type, unit, child count, physical-slice count, or task-local production classification as business-shape gates. |
| A CVD-HDL07C Parent Delete is requested | Do not default the target or either physical date. Require explicit target selection, derive the exact start/end range from the fresh target receipt, and require complete evidence of zero children and exactly one physical slice. |
| A CVD-RBO18 Allowed Override Create is requested | Derive the child physical range from the fresh parent receipt, derive effectiveOf from that ISO start date, and set RestAction to POST. Resolve the parent and LDG identifiers internally for the DAT; never ask the user for them or reuse identifiers from proof evidence. |
| A CVD-RBO21 Override Usage Create is requested | Derive the child physical range from the fresh Allowed Override receipt, derive effectiveOf from that ISO start date, and set RestAction to POST. Resolve the Allowed Override, calculation component, and LDG identifiers internally for the DAT; never ask the user for them or reuse identifiers from proof evidence. Do not default Value Set. Omit ValueSetCode when optional and not requested; when the user supplies it or current registration metadata marks it mandatory, author only the exact live-resolved TABLE ValueSetCode after the current registration/template/attribute contract proves the field writable, non-hidden, non-excluded, correctly ordered, and read-back mapped. Never author ValueSetId. |
| A CVD-RBO26 Override Usage Correct is requested | Do not default any changed business value. Derive `overrideUsageMutationShape` from the explicit requested state, current template, live resolvers or typed-input rules, dependencies, and read-back mappings. Retain the exact seven pre-change item-key values from fresh reads, derive correction effectiveOf from the retained usage start, set RestAction to PATCH, and author only the changed/supporting fields in template order. If the component changes, keep the current component in `DCCDDirCardComponentDefId` as item-key identity and place the requested replacement in `DirCardComponentDefId`. Never ask for an ID or reuse proof identifiers. |
| A CVD-RBO27 Override Usage Update is requested | Require one explicit later effective boundary and do not default any changed business value. Derive `overrideUsageMutationShape` exactly as for CVD-RBO26. Retain the seven pre-change item-key values from fresh complete-timeline reads, derive `RangeMode=UPDATE` effectiveOf from the explicit boundary, set RestAction to PATCH, and author only changed/supporting fields in template order. Never default the boundary, ask for an ID, reuse proof identifiers, or accept an existing future slice. |
| A CVD-RBO32 Override Usage End Date is requested | Require one explicit inclusive end date and do not default it. Retain the exact terminal open-ended usage, all seven current item-key values, complete usage timeline, owning Allowed Override and parent, siblings, and unrelated-collection fingerprints from fresh reads. Derive `RangeMode=END_DATE;RangeEndDate={inclusive end date}` and PATCH only after `resolve_override_usage_end_date` passes. Author no business payload field: the row contains only the three hierarchy metadata sections, the seven current usage item-key fields, `AllowOverridesId`, derived `SysEffectiveDate`, `effectiveOf`, `RestAction`, and explicitly resolved `ValueDefnId`. Never ask for an ID, reuse proof values, or substitute direct Product REST. |
| A CVD-RBO34 Override Usage Delete is requested | Do not default the target, physical dates, or any business value. Retain one exact current usage, all seven current item-key values, complete logical history, owner/parent route, siblings, and unrelated-collection fingerprints from fresh complete reads. Derive `SysEffectiveDate` from the validated current ancestor receipt, `effectiveOf=RangeMode=ZAP`, and `RestAction=DELETE` only after `resolve_override_usage_delete` passes. Author no business payload field. Never ask for IDs, reuse proof values, impose terminal/open-ended/no-future or topology gates, or substitute End Date/direct Product REST. |
| A CVD-RBO33 Range Item or Range Item Override End Date is requested | Require one explicit inclusive end date and do not default it. Retain one exact terminal open-ended `RangeItems` row selected by parent and business values, its complete timeline and physical range, parent/LDG context, retained Calculation Type and result state, siblings, Allowed Overrides and Override Usages, and unrelated-collection fingerprints from fresh complete reads. Derive `SysEffectiveDate` and `RangeMode=END_DATE;RangeEndDate={inclusive end date}` from the boundary, set RestAction to PATCH, and inject ValueDefnId and RangeDefId internally only after `resolve_range_item_end_date` passes. The same routing-only contract applies when the row's Calculation Type differs from the parent. Author no business payload field and never ask for IDs, reuse proof values, require a disposable fixture, or substitute Product REST or native HDL. |
| A CVD-RBO22 Allowed Override Correct is requested | Do not default a changed business value. Derive `allowedOverrideCorrectionShape` from the explicit requested state, current template, live resolvers or typed-input rules, dependencies/collisions, and read-back mappings. Retain the exact pre-change item key and physical range from the fresh complete read, derive correction effectiveOf from that retained ISO start date, set RestAction to PATCH, and author only the changed/supporting fields in template order. Never ask for an ID or reuse proof identifiers. |
| A CVD-RBO28 Allowed Override Update is requested | Require one explicit later effective boundary and do not default a changed business value. Derive `allowedOverrideUpdateShape` from the requested state, current template, live resolvers or typed-input rules, dependencies/collisions, and read-back mappings. Retain the exact pre-change item key and physical range, derive `RangeMode=UPDATE` effectiveOf from the explicit boundary, set RestAction to PATCH, and author only changed/supporting fields in template order. Never default the boundary or assume whether Fusion will expose the changed value only from the boundary or across logical history; record the observed `allowedOverrideUpdateScope` after readback. |
| A CVD-RBO24 Allowed Override End Date is requested | Require an explicit inclusive end date. Retain the exact open-ended target, parent, Override Type, Prompt, physical range, prior timeline, and nested-usage fingerprints from fresh complete reads; derive END_DATE effectiveOf from the explicit ISO boundary and set RestAction to PATCH. Existing history and nested usages are preservation scope, not eligibility gates. Never default the boundary or substitute Delete. |
| A CVD-RBO31 Parent End Date is prepared | Require an explicit inclusive end date and one exact open-ended parent selected by business values. Retain the fresh operation-local ValueDefnId, physical start/end, complete timeline, expanded-child topology, target and topology fingerprints, and current root registration internally. Derive END_DATE effectiveOf and PATCH only after `resolve_parent_end_date` passes; author no business field or child section. Validate the one-row registered-root DAT as `scope=offline_only` and `executable=true`, then use the ordinary immutable preview, fresh approval, one-submission, terminal loader, and boundary-reconciliation lifecycle. Never reuse proof values, IDs, registration artifacts, or environment details. |
| A CVD-RBO25 Allowed Override Delete is requested | Retain the exact selected physical target, parent, Override Type, Prompt, complete physical range, full timeline, and nested-usage topology from a fresh complete read; derive DELETE_CHANGES effectiveOf from the retained ISO start and set RestAction to DELETE. Never default a target or substitute End Date. Multiple slices and nested usages are disclosed as potential product-managed Delete scope, not used as eligibility gates. |
| CVD-RBO23 Value Definition Group Create is requested | Require the user-supplied business Name and Base Name; do not derive one from the other. Resolve LegislativeDataGroupId from the exact current-operation LDG selection, derive RestAction as POST, and derive the flat-root discriminator/filename from the current validated registration. Apply no date, effectiveOf, LegislationCode, registration ID, or source-key default. |
| A CVD-RBO23 group is reconciled successfully | Offer its exact verified Name as the immediate next selection for a new, separate parent Create. Do not create the parent automatically, reuse the group archive/approval, or treat an existing group as permission to resubmit the group row. |
| CVD-RBO30 Value Definition Group Name Edit is requested | Require the exact current Name, Base Name, LDG, and distinct requested Name; do not default the target or requested value. Resolve ValueGroupId internally from the fresh exact lookup, derive RestAction as PATCH, and derive the flat-root discriminator/filename from the current validated registration. Retain Base Name, LDG, identity, and the complete reference fingerprint without authoring them. Apply no date, effectiveOf, LegislationCode, registration ID, or source-key default. |
| A CVD-RBO30 group is reconciled successfully | Report the requested Name only after one loaded/zero failed row, one exact requested-name match, zero former-name matches, stable ValueGroupId/BaseName/LDG, and unchanged references. Offer the verified new Name for subsequent business selection; do not automatically mutate a parent, reuse the archive/approval, or imply support for another group field. |
| CVD-RBO29 Value Definition Group Delete is requested | Require exact user-selected Name, Base Name, and LDG; do not default the target. Resolve ValueGroupId internally from the fresh exact lookup, derive RestAction as DELETE, and derive the flat-root discriminator/filename from the current validated registration. Author no mutable business field, date, effectiveOf, LegislationCode, registration ID, or source key. |
| A CVD-RBO29 group is reconciled successfully | Report permanent removal only after one loaded/zero failed row, complete exact target absence, and zero references. Do not offer End Date, automatically recreate the group, or reuse its archive or approval. |
| ValueUsages writes are requested | Apply no identity, date, action, payload, or DAT default. Return UNSUPPORTED and offer read-only expanded-parent inspection only. |
| RelatedElements writes are requested | Apply no identity, date, action, payload, or DAT default. Return UNSUPPORTED because RelatedElements is a query-only projection; offer read-only expanded-parent inspection only. |
| Another unsupported child create is requested | Do not apply historical REST defaults or construct an archive. Return CVD_HDL_ROUTE_FROZEN. |
| Range Item Override Delete, a registered-child request that changes unproved item-key/addressing semantics, or another child lifecycle mutation outside CVD-HDL09A, CVD-HDL09B, CVD-HDL09D, CVD-HDL12, CVD-HDL13, CVD-RBO22, CVD-RBO24, CVD-RBO25, CVD-RBO26, CVD-RBO27, CVD-RBO28, CVD-RBO32, CVD-RBO33, or CVD-RBO34 is requested | Do not infer a lifecycle or addressing shape from another operation or Product REST evidence. Return CVD_HDL_ROUTE_FROZEN. Range Item Override Delete and type-, parent-, LDG-, or addressing-changing Update shapes remain frozen. CVD-RBO34 applies only to exact payload-free ZAP Delete of one current Override Usage logical history and does not authorize another addressing strategy. |
| An unsupported parent or child lifecycle operation, or a Parent Update/Delete outside its exact released profile, is requested | Do not default RestAction, effectiveOf, RangeMode, an action verb, a key, or a row shape from historical REST. Return CVD_HDL_ROUTE_FROZEN. CVD-RBO31 Parent End Date is the released exception only after exact current target and registered-root validation; no other route may borrow its controls. Do not substitute Parent Correct for Parent Update. A Parent Correct or Parent Update with an unresolved target, empty delta, colliding proposed Name, unsupported or nonwritable live-template field, unresolved required lookup or typed-input contract, missing read-back mapping, or dependency incompatibility remains in validation/readiness and is not converted into a packaged-value restriction. |
| A native HDL parent, Range Item, or Range Item Override row is authored | Use delivered business-key labels and serialize every Date attribute as YYYY/MM/DD with `../scripts/date_contract.py`. Never copy the registered-BO ID-only shape or its ISO wire dates into native HDL. The released surrogate-key exception for a Parent Correct or Parent Update uses the freshly resolved operation-local ValueDefnId only when Name changes; that ID is not a user input or reusable default. For Parent Update, always derive and author the selected parent's retained LegislativeDataGroupName as reference-resolution context, including in the surrogate-addressed Name-change row. Never omit it because ValueDefnId is present or treat it as a requested LDG change. |
| A default is applied to a mutation plan | Recompute the plan fingerprint and require confirmation of the resulting preview. |
| CVD-MULTI-DAT-CONTINUATION has a reconciled load and at least one pending load | Do not default continuation, overall completion, or approval for the next archive. Report the completed/total count and remaining business effects, then ask whether to proceed with the next named load. A yes/proceed response permits preparation only; recompute the next load's current values, defaults, archive, preview, and approval independently. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CVD.APPLY_DEFAULTS | decision | 6 | apply_default | applied->CVD.ENFORCE_DESIGN;not_required->CVD.ENFORCE_DESIGN;invalid->CVD.HANDLE_ERROR | CVD.RESOLVE_REFERENCES | stop | Input, dependencies, and required references are ready |
