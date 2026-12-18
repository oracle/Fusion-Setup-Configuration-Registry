# Absence Types Design Enforcement

## Execution scope

This resource describes Absence business-object data. Apply the
[execution routing boundaries](../../references/execution-routing.md) before selecting an executor.
Data Loader instructions here do not route profile-option, lookup/value-set
definition, or flexfield-definition/deployment changes through an Absence
business object; enter the selected Apps Common provider for those operations.
Setting values in already-deployed business-record DFF/DDF segments remains
part of the owning Absence object workflow.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Interpret the business intent | For create, use resolve_absence_pattern to suggest from the name/description and obtain confirmation, or ask for a pattern when intent is ambiguous; preserve an explicitly supplied pattern subject to validation |
| 2 | Resolve required identities | Resolve legislation, legislative data group, pattern, and the conditional MAP event type through their documented LOVs |
| 3 | Resolve requested plan and reason associations | Require verified Absence Plans and Absence Reasons task output before mapping either child section; resolve a plans-child association status separately |
| 4 | Resolve requested event associations | Require one active Absence Management event condition and one Absence Type event response before mapping the `events` child; do not borrow the Absence Plan response LOV |
| 5 | Apply source-controlled defaults | Apply defaults only from ora_defaulting_rules.md and never overwrite a user-supplied value |
| 6 | Normalize date-effective operation | Validate the selected operation, exact record, and applicable explicit date; never accept a caller-authored date-control string |
| 6 | Refresh registered DAT template | Verify the current parent and included child/DFF headers and use only the date-effective controls that the live template exposes |
| 7 | Allocate create hierarchy keys | For a new type, set resolved-intent `hierarchyKeyStrategy` to `native-user-keys`. Omit root and child surrogate IDs. Bind direct children with `LegislationCode` plus `Name`; use unique `AbsenceRegionCode` for regions and unique `AbsenceUsageCode` for usages, with each usage carrying its owning `AbsenceRegionCode`. Verify these LOCAL/PARENT user-key alternatives against fresh registered metadata. Fusion allocates the IDs, so no client-generated-ID collision check or global collision endpoint is required. Include exactly one new type per archive. Retain all region and usage persona lookup/display/default fields from the fresh pattern. Omit standard rule rows and verify Fusion-generated rules after load; explicit rule creation is not supported by this key strategy. Existing-record operations continue to use exact returned IDs. Never automatically replay a create. |
| 8 | Enforce pattern-specific fields | Keep II-only and MAP-only attributes within the resolved pattern boundary |
| 9 | Enforce server-derived fields | Do not default Language or EffectiveEndDate |
| 10 | Hand off and verify | Submit only through core.data-loader after immutable preview and approval; monitor its terminal result and read back the exact target before reporting success |

## Design Rules

Existing-type certification association creation requires one identity-only
type CORRECTION carrier at the association date and a child POST bound to its
exact returned `AbsenceTypeId`. Reject a metadata-only parent, name-key child
binding, conflicting parent ID, mismatched carrier date or parent business
changes. A new type retains native parent user keys. Unlink targets only the
returned child association ID and must preserve the certification definition;
never reinterpret unlink as whole-certification deletion. Current metadata,
task validation, exact immutable approval and post-load reconciliation remain
mandatory; source validation does not establish live acceptance.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A create pattern is omitted or only suggested | Blocker | resolve_absence_pattern | No explicit selection or confirmed suggestion exists, including unclear, conflicting, pending, or rejected inference | Apply the recommendation/confirmation or ask-for-pattern flow owned by resolve_absence_pattern; block pattern-dependent defaults, DAT preparation, and preview until selection is resolved | Yes |
| Intent is sick leave, medical leave, workplace injury, or disability-related absence | Blocker | resolve_absence_pattern | The clarified purpose is illness or injury but the resolved pattern is not II | Explain the conflict and ask the requester to clarify the purpose or choose Illness or injury; never silently overwrite an explicit selection | Yes |
| Intent is maternity, childbirth, adoption, or foster placement | Blocker | resolve_absence_pattern | The clarified purpose is childbirth or placement but the resolved pattern is not MAP | Explain the conflict and ask the requester to clarify the purpose or choose Childbirth or placement; never silently overwrite an explicit selection | Yes |
| Intent clearly describes vacation, personal leave, bereavement, or another non-illness and non-placement leave | Blocker | resolve_absence_pattern | The clarified purpose is generic leave but the resolved pattern is not GENERIC | Explain the conflict and ask the requester to clarify the purpose or choose Generic pattern; FMLA or unpaid leave alone is not evidence of generic purpose | Yes |
| AbsencePatternCode is MAP | Blocker | resolve_map_event_type | MapEventTypeCode is missing, does not resolve to exactly one current event-type LOV row, or the recommended or user-selected event type is not confirmed | Retrieve all available event-type pages. Recommend the uniquely intent-matched Meaning and offer a change option; present alternatives only for ambiguity or a requested change. Keep the mapped LookupCode internal. | Yes |
| AbsencePatternCode is not MAP | Blocker |  | MapEventTypeCode is populated | Remove MapEventTypeCode | Yes |
| An `events` child is included | Blocker | resolve_absence_type_event_association | The condition is not an active ANC event, the response does not resolve through ORA_ANC_EVT_ABS_ACTIONS, or the child uses a code from the Absence Plan event LOV | Resolve the condition and response through their Absence Type contracts, then retain only returned values | Yes |
| AbsencePatternCode is II | Blocker | resolve_linkage_rule | LinkageRuleCode does not resolve through ANC_LINKAGE_RULE | Resolve and retain one supported illness linkage rule | Yes |
| AbsencePatternCode is not II | Blocker |  | LinkageRuleCode is populated | Remove LinkageRuleCode | Yes |
| LinkageUOMCode or LinkageStartRuleCode is supplied | Blocker | resolve_linkage_period_controls | LinkageRuleCode is not D or ORA_ANC_CHAIN, either linkage-period field fails to resolve, or one required linkage-period companion is absent | Retain both resolved linkage-period values only for the applicable linkage rule | Yes |
| LinkageReasonCode is supplied | Blocker | resolve_linkage_reason | The supplied checkbox/code does not resolve through ANC_YES_NO | Retain the resolved LookupCode only | Yes |
| EligibilityProfileId is supplied | Blocker | resolve_eligibility_profile | The supplied ID/name is absent, ambiguous, or conflicting | Retain only the resolved EligyPrflId | Yes |
| LegGroupCode is supplied | Blocker | resolve_legislative_grouping | The grouping does not resolve for the selected legislation | Retain only the legislation-compatible LookupCode | Yes |
| EmployeeMeasures or ManagerMeasures is supplied | Blocker | resolve_edit_restriction_measure | The corresponding restriction does not permit the measure or the measure does not resolve exactly once | Retain only the resolved measure LookupCode with its compatible restriction | Yes |
| Any HR assignment-update control is supplied | Blocker | resolve_hr_assignment_update_controls | ActionReasonId is supplied without ActionId, ActionId lacks AssignmentStatusTypeId, or any supplied value does not resolve on EffectiveStartDate | Resolve action and assignment status first, then resolve the optional action reason within that action | Yes |
| Every create request | Blocker | resolve_legislative_data_group | Legislative Data Group is missing after every page is resolved, ambiguous, or does not belong to the resolved legislation | Supply one LDG ID or exact name within the selected legislation | Yes |
| A plan association is requested | Blocker | resolve_associated_absence_plan | The Absence Plans task has not returned one exact current active/effective plan, the plan is incompatible with the type legislation or LDG, the association date is neither supplied nor derived from the resolved type EffectiveStartDate, a required current plans child field is not verified, or Priority is absent. The type status alone is not a blocking condition. | Complete the Absence Plans lookup-or-create workflow and retain its verified reference; use the supplied association date or resolved type start date, then provide a priority before preparing the type. Fusion validates duplicate plan and priority conflicts during the routed Data Loader operation. | Yes |
| A plans child is created or updated | Blocker | resolve_type_plan_association_status | The requested association status is missing, C or P, unresolved, ambiguous, inconsistent between code and meaning, or copied from the parent plan or absence type | Resolve the requested association status through the fully paged ANC_SETUP_OBJ_STATUS LOV with C and P excluded locally and map only its returned code and meaning to the plans child | Yes |
| A plans child row is prepared | Blocker | resolve_type_plan_association_status | The row uses a user-supplied or stale plan ID, generated AbsenceTypePlanId, association status not returned by the eligible lookup rows, unverified statutory display field, invented date-effective control, or unsupported template field | Use only the verified Absence Plans reference, the status returned by resolve_type_plan_association_status, the current plans child headers, and the requested priority. Preserve a duplicate plan or priority result returned by Fusion. | Yes |
| A reason association is requested | Blocker |  | The Absence Reasons task has not returned one exact current reason or a successfully loaded created reason | Complete the Absence Reasons search-or-create workflow and retain its verified reference before preparing the type | Yes |
| A reasons child row is prepared | Blocker |  | The row uses a user-supplied or stale AbsenceReasonId, invents parent/link identifiers, or an existing-type reason POST lacks its identity-only parent carrier | Use only the verified Absence Reasons reference and current registered child contract. For an existing-type reason create, require one identity-only type CORRECTION carrier at the association date and the same verified AbsenceTypeId on the reasons POST; omit parent business changes and child business-key alternatives. New-type reason children retain native parent user keys. Require fresh approval and dated readback before claiming live acceptance | Yes |
| A common-lookup-backed field is supplied or defaulted | Blocker |  | The value was not resolved through /fscmRestApi/resources/11.13.18.05/commonLookupsLOV using its documented lookup type | Use the strict common lookup endpoint and retain LookupCode | Yes |
| A Display Feature value is supplied in business language | Blocker | resolve_display_feature_usage_value | The field label is not uniquely identified, the value has zero or multiple plausible matches, the stored code is absent from that exact persona lookup, or a global substitution such as `enabled -> ENABLE` was used | Resolve the row within the selected pattern/UI section, use each requested persona's returned lookup type, and ask the user to choose from returned Meanings whenever no unique match exists | Yes |
| A lookup-backed Rules value is supplied in business language | Blocker | resolve_absence_usage_rule_value | The rule field has no exact lookup type, the value has zero or multiple plausible matches, a reference-date value ignores the owning usage's `RuleReferenceDateLookupType`, or the code came from another rule lookup | Use the exact UI rule-field lookup and retain only its returned code; ask the user to choose from returned Meanings when no unique match exists | Yes |
| LegislationCode is supplied or defaulted | Blocker | resolve_absence_legislation | The value was not resolved through /fscmRestApi/resources/11.13.18.05/territoriesLOV | Use the strict territories endpoint and retain TerritoryCode | Yes |
| Language is present as an automatically added value | Blocker |  | The workflow defaulted or synthesized Language | Omit Language and let Fusion derive it from the login context | Yes |
| EffectiveEndDate was not specifically supplied by the user | Blocker |  | The workflow synthesized an effective end date | Omit EffectiveEndDate and let Fusion derive it server-side | Yes |
| A date-effective operation is requested | Blocker | normalize_absence_type_date_effective_operation | The requested operation lacks live-template support, its `effectiveOf` is caller-authored or does not match the selected operation, an emitted date-control field is absent from its section header, or Fusion rejects it as non-writable | Treat EffectiveStartDate as a business input. For create, derive parent `effectiveOf=RangeStartDate=<YYYY-MM-DD>` and omit physical parent/Display Features child dates; for a non-create require the explicit business date. Use only the controls Fusion accepts for the selected section. | Yes |
| A non-create operation is requested | Blocker | find_absence_type_by_exact_name | The source has no exact current absence-type identity or the identity is ambiguous | Resolve exactly one current record before DAT preparation | Yes |
| A date-effective DAT section is included | Blocker | refresh_absence_types_dataloader_template | The parent or included child/DFF section does not support the requested operation, its derived effectiveOf control, or the final immutable DAT archive was not inspected | Refresh the registered UCM template and inspect the exact archive member before using only its supported fields and operation-derived effectiveOf value | Yes |
| A create includes the pattern hierarchy | Blocker | allocate_absence_type_create_hierarchy_keys | Supplied surrogate IDs, absent or ambiguous native metadata alternatives, duplicate business keys, unresolved parent binding, or explicit rule creation | Use `native-user-keys` with the current contract; stop on unsupported metadata rather than generating IDs or inventing a collision endpoint | Yes |
| A create has reached a terminal Data Loader result | Blocker | reconcile_absence_type_create_result | Exact-ID readback is absent when a serialized result supplied an ID; either exact-ID or exact-name read omits the intended `effectiveDate`; the exact-name predicate used `and`, an unquoted semicolon, raw source-value interpolation, or double encoding; bounded name-index reconciliation is incomplete; the exact-ID and name results conflict; the link-discovery read still used `onlyData=true`; returned child links or independent pagination receipts have not proved every region, usage, and rule collection complete; any requested hierarchy/value is missing; or the result is partial or ambiguous | Preserve the official loader result. Validate the serialized ID only as a read pointer, issue the exact parent read without `onlyData=true`, follow its returned child links, compare the independently paged complete hierarchy with the immutable archive, then run the correctly escaped, one-time encoded, and quoted semicolon-delimited name query and its bounded read-only retry schedule at the intended effective date. Report discovery-pending separately and never replay from an uncertain, incomplete, partial, conflicting, or pending result. | No |
| A non-create operation has reached a terminal Data Loader result | Blocker | reconcile_absence_type_non_create_result | The exact archive/hash, pre-submit baseline, exact operation/effective date, exact-ID and semicolon business-key readbacks, independent child pagination receipts, row-to-readback proof, returned-diagnostic correlation, slice boundaries, or only-requested semantic delta proof is absent, incomplete, or conflicting. A detailed object log is mandatory only when the result reports errors/diagnostics or a generic `{MESSAGE}`; otherwise require a zero-diagnostic receipt and counts. | Preserve the official loader status and run operation-aware reconciliation for every intended mutation row and identity carrier. Correlate every returned diagnostic to an intended row or owning top-level object without requiring one diagnostic per DAT row. For UPDATE, use a post-submit `effectiveDate=<D-1>` read or documented history route to prove the predecessor boundary in addition to the D slice, requested values, unchanged unrequested root values, and semantically unchanged complete child hierarchy apart from documented date/audit fields. Record per-row and batch classifications, evidence hashes, pagination receipts, and `noRetry=true`; block the next archive and every replay on any missing, extra, ambiguous, or partial result. | No |
| A Task Hook preview is built for a date-effective archive | Blocker | normalize_absence_type_date_effective_operation | The preview relies on caller-authored `ruleResults` without inspecting the final immutable DAT member for its refreshed header and `RestAction` | Verify the exact archive bytes before emitting a preview; do not accept declared pass status as evidence | No |
| An existing Display Features usage update is prepared | Blocker | resolve_existing_display_feature_hierarchy | The pre-submit hierarchy lacks a parent read without `onlyData=true`, returned child-link and pagination receipts, or the source has a parent MERGE, a region `AbsenceTypeId`, missing region `LegislationCode` or `Name`, a region carrier not using CORRECTION at its returned physical start, a composite surrogate ID, `SourceRef*` hierarchy linkage, a usage row without the exact returned IDs and complete three-persona UsageCode tuple, or a usage row without the requested operation/date | Follow returned links to prove the complete hierarchy, then rebuild one DAT member with a metadata-only root, one identity-only parent-user-key region CORRECTION carrier per target region, and only the exact target usage PATCH rows, each carrying Administrator, Manager, and Employee UsageCode values | Yes |
| Approval and approval-restart values transition | Blocker | resolve_existing_display_feature_hierarchy | One archive relies on Data Loader row order to change both `PROC_APPROVALS` and `PROCE_APPROVAL_RESTART`, or any intermediate state could violate the per-persona dependency | Treat the two usages as separate non-atomic rows and change at most one dependency field per persona in an archive. For Enabled/Enabled to Not Enabled/Not Enabled, disable restart and reconcile before disabling approvals. For Not Enabled/Not Enabled to Enabled/Enabled, enable approvals and reconcile before enabling restart. Require every intermediate state to be valid and each next archive to be rebuilt from refreshed readback. | Yes |
| Parent attributes and Display Features are combined in one update archive | Blocker | resolve_existing_display_feature_hierarchy | The archive contains both an `absenceTypes` parent MERGE and Display Features region/usage rows; current live probes return child `Not Found` and commit no state | Split the work into a parent-only immutable archive and, after exact reconciliation and hierarchy refresh, the proven metadata-root child archive | Yes |
| End date or delete a type record is requested | Blocker | find_absence_type_by_exact_name | The exact type and dated target are ambiguous; the requester has not distinguished end date, latest-row deletion, or complete deletion; a required operation date is missing; Fusion reports an action or dependency constraint; or a child lifecycle row is included merely to mirror the parent | Preserve the full operation choice. For end date, prepare only the exact absenceTypes parent PATCH with RangeMode=END_DATE and RangeEndDate equal to the explicit requested end date. For latest-row deletion, require the latest slice start plus an earlier slice to preserve and prepare only the parent DELETE with RangeMode=DELETE_CHANGES and RangeStartDate equal to that latest start. Treat independently dated child slices separately: if the approved intent includes their rollback, reconcile the parent, refresh the hierarchy, and prepare a separate metadata-root child DELETE_CHANGES archive. For complete deletion, require explicit whole-type destructive intent and prepare only the exact parent DELETE with RangeMode=ZAP. Before submission, show the selected operation, exact target, date or whole-type scope, and obtain explicit user confirmation through the immutable core.data-loader preview. Fusion enforces dependency restrictions during the approved Data Loader operation; no separate dependency-validation API is required. Do not invent a pre-check, claim no dependencies from empty child collections, or bypass a known application constraint. If Fusion rejects the operation, preserve its dependency error and reconcile the target before any further action; never retry automatically. After terminal result, verify the operation-specific parent result; for latest-row deletion also verify that the earlier slice and its prior values remain, and verify any separately requested child rollback. | Yes |
| DFF or legislative DFF data is supplied | Blocker | refresh_absence_types_describe | Current target-environment describe metadata is unavailable or the field is absent | Refresh describe and use only the current field contract | Yes |
| Any mutation is requested | Blocker |  | The operation attempts to use a direct REST client or bypasses the task's core.data-loader route | Use the core.data-loader workflow; do not perform a direct REST mutation. Require its preview and approval gates. | No |

## Design Lookup Requirements

**Display Features placement enforcement**

For `GENERIC`, `II`, and `MAP`, enforce the UI section-to-region placement in
`references/display-features-and-rules.md` before preview. A usage-code match
alone is insufficient: `SUPPL_BLOCKED_LEAVE_CANDIDATE` belongs to
`SUPPLEMENTAL_DETAILS` in all three patterns. Reject a proposed Additional
fields update that targets `ADDITIONAL_DETAILS`, even if the row exists there.
When the returned target hierarchy lacks the UI-rendered region, prepare no
ordinary PATCH; require a separately validated missing-hierarchy repair from
the same pattern template.

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_absence_pattern | Every create request | One pattern LookupCode and display meaning | ora_reference_lookups.md |
| resolve_absence_legislation | Every create request | One TerritoryCode | ora_reference_lookups.md |
| resolve_legislative_data_group | Every create request | One LegislativeDataGroupId and Name within the selected legislation | ora_reference_lookups.md |
| resolve_associated_absence_plan | A plan association is requested | One verified active/effective plan, current template-required child values, association date, and unique priority | ora_reference_lookups.md |
| resolve_absence_type_event | An events child is requested | One active ANC event-condition identifier | ora_reference_lookups.md |
| resolve_absence_type_event_response | An events child is requested | One ORA_ANC_EVT_ABS_ACTIONS response code and meaning | ora_reference_lookups.md |
| resolve_absence_type_event_association | An events child is requested after both live lookups resolve | One validated condition-and-response pair supported by the current events child | ora_reference_lookups.md |
| resolve_type_plan_association_status | A plans child is created or updated | One eligible ANC_SETUP_OBJ_STATUS LookupCode and Meaning for the association itself | ora_reference_lookups.md |
| normalize_absence_type_date_effective_operation | Every date-effective operation | One verified operation, selected record, and supported current-template controls | ora_reference_lookups.md |
| find_absence_type_by_exact_name | Every non-create operation or plan association | One exact GET absenceTypes identity, legislation, status, and effective dates | ora_reference_lookups.md |
| reconcile_absence_type_create_result | Every create after terminal Data Loader completion | Exact-ID-first committed-state evidence, bounded exact-name collection-discovery evidence, and an explicit verified, pending, real-failure, partial, or ambiguous classification | ora_reference_lookups.md |
| reconcile_absence_type_non_create_result | Every non-create operation after terminal Data Loader completion | Operation-aware exact-ID/business-key evidence, D-1 predecessor evidence for UPDATE, complete child pagination receipts, row-to-readback proof, returned-diagnostic correlation or a zero-diagnostic receipt, before/after semantic delta proof, per-row/batch classification, and `noRetry=true` | ora_reference_lookups.md |
| resolve_existing_display_feature_hierarchy | Every existing Display Features usage update or correction | Exact type name and legislation, complete independently paged hierarchy, UI-rendered region and usage IDs, and the region physical start date | ora_reference_lookups.md |
| resolve_single_persona_display_features | Every create containing a documented single-persona Display Feature | One authoritative standard live-action result, or an eligible audited US locked 3/5/4 catalog fallback whose placement is joined to one fresh exact live master template and whose `DO_NOT_DISPLAY` defaults are validated in the catalog-named fresh live lookups | ora_reference_lookups.md |
| resolve_display_feature_usage_value | Every user-entered Display Feature value | One exact target field plus one returned LookupCode/Meaning per requested persona lookup, or one shared result for a single-persona row | ora_reference_lookups.md |
| resolve_absence_usage_rule_value | Every user-entered lookup-backed Rules value | Exact rule field, exact UI/owning-usage lookup type, and one returned LookupCode/Meaning | ora_reference_lookups.md |
| allocate_absence_type_create_hierarchy_keys | A create includes pattern regions, usages, or explicit rules | Metadata-declared native root/region/usage business-key mapping with no generated numeric IDs | ora_reference_lookups.md |
| resolve_map_event_type | AbsencePatternCode is MAP | One selected ANC_MAP_EVENT_TYPE row; LookupCode retained internally and Meaning shown to the user | ora_reference_lookups.md |
| resolve_linkage_rule | AbsencePatternCode is II | One ANC_LINKAGE_RULE LookupCode and Meaning | ora_reference_lookups.md |
| resolve_linkage_period_controls | A linkage period UOM or start rule is supplied | Both supported linkage-period LookupCodes | ora_reference_lookups.md |
| resolve_linkage_reason | LinkageReasonCode is supplied | One supported LookupCode | ora_reference_lookups.md |
| resolve_eligibility_profile | EligibilityProfileId or profile name is supplied | One EligyPrflId and Name | ora_reference_lookups.md |
| resolve_legislative_grouping | LegGroupCode is supplied | One legislation-compatible LookupCode and Meaning | ora_reference_lookups.md |
| resolve_edit_restriction_measure | EmployeeMeasures or ManagerMeasures is supplied | One compatible measure LookupCode | ora_reference_lookups.md |
| resolve_hr_assignment_update_controls | Any HR assignment-update control is supplied | Resolved action, suspended assignment status, and optional action reason | ora_reference_lookups.md |
| refresh_absence_types_describe | DFF data is supplied or captured metadata may be stale | Current attributes, children, contexts, segments, and links | ora_reference_lookups.md |
| refresh_absence_types_dataloader_template | Every date-effective DAT preparation | Current UCM template sections and operation support | ora_reference_lookups.md |

## Compound-request completion gate

Before preparing any load, persist the full requested scope in the selected
project's Absence Types `current/` artifact: each parent change and requested
association, exact type identity, operation/date, plan reference, priority,
association status, and a separate outcome for each action. Keep unresolved
inputs explicit. Track actions as pending, awaiting approval, submitted,
verified, or blocked, with the owning request ID and readback evidence.
The scope comes from the full user request, not just the rows selected for the
first archive. Preserve it on status checks and across subsequent loads.

When correcting a type and adding a plan in separate loads, prepare the
parent-only correction first. After its terminal result, reconcile that
correction and refresh the exact type at the association date. Then continue
the pending plan association through the existing plan handoff, status lookup,
current template checks and core.data-loader approval workflow. Use a
key-only `absenceTypes` CORRECTION carrier with its verified AbsenceTypeId
and association date, plus a `plans` POST child bound through that same
AbsenceTypeId. The carrier contains only AbsenceTypeId, RestAction and the
derived effectiveOf control; it must omit Status and every business change.
Retain the child's requested date, verified plan, priority and association
status. Do not repeat the completed business correction, confuse attaching a
new plan with PATCHing an existing association, or assume atomicity.
A metadata-only type root left an existing-type plans POST held with no
logical parent (ParentLogicalLineId=0), zero loaded objects and no error text.
A separately approved key-only carrier plus parent-ID plans POST committed
the requested association in live readback and populated its logical parent.
The loader still reported inconsistent object counts with no error detail;
retain the official result and reconcile all intended values plus unchanged
type/hierarchy before claiming functional success. Never replay a committed
association. Source validation alone is insufficient. A successful first load is permission
to prepare the pending stage, not approval to submit it.

The completion gate applies to the full retained request. Mark each action
verified only after its own operation-specific readback. If an action remains
pending, automatically prepare its next supported stage and present the next
immutable approval through core.data-loader. If blocked, report the completed
action and the specific remaining blocker; never present a job's Succeeded
counts as completion of the whole request. No approval, failure, timeout or
missing evidence permits automatic replay of a submitted action.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AT.ENFORCE_DESIGN | decision | 80 | design_enforcement | eligible->AT.READINESS_GATE;blocked->AT.HANDLE_ISSUE | AT.REFRESH_DESCRIBE | stop | After input validation, identity/dependency resolution, date-effective normalization, template refresh, and defaulting |
