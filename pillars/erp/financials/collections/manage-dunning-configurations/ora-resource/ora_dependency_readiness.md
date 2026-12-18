# Dunning dependency readiness

A defined source contract is not proof of selected target values or live readiness. Resolve only applicable dependencies; an unused dependency never blocks an unrelated supported operation.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task and baseline | Bind exact task, selected target context and immutable source artifacts |
| 2 | Applicable reference contracts | Evaluate only the references used or changed by this request |
| 3 | Preview and application validation | Carry unresolved target availability and exact field warnings to the normal Run Book/Core Data Loader validation and approval workflow |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DUN.SET | Reference-data set | Yes | Plan and selected details | Source mechanism defined; target availability requires normal validation | Owning FSM set-key resolver | resolve_dunning_reference_set | Native numeric set resolution | Supply exact SetCode; do not infer BU access or per-set plan-name uniqueness | SetCode; native SetId only from the owning resolver |
| DUN.AGING | Bucket and line | Conditional | Aged route | Source mechanism defined; selected values require normal validation | Owning FSM aging-key resolvers | resolve_dunning_aging_context | Native bucket/line resolution | No new cross-set/cross-bucket relationship without qualification; preserve existing known context | Exact parent/detail context keys |
| DUN.METHOD | Methodology | Yes | Explicit methodology input | Source code/label contract defined; deployed parity unverified | Reviewed Oracle seed/UI binding | verify_dunning_methodology | Aged/staged branch selection | Only reviewed A/S scope; no claim about other strings in Fusion | Explicit source-qualified method code |
| DUN.TEMPLATE | Correspondence asset | Conditional | Detail selected | Conditional contract: observed pairs reusable; new pairs require evidence | Selected immutable task baseline plus owning BIP asset evidence | verify_dunning_template_asset | Independent name and numeric identity | Never infer ID from a template name; only the affected missing pair blocks | Exact independently observed pair |
| DUN.LANGUAGE | Translation context | Conditional | Translation selected | Conditional contract: observed independent codes reusable; new codes require evidence | Selected immutable task baseline and owning language evidence | verify_dunning_translation_language | Independent target and original languages | No locale default, languageTag substitution or equality assumption | Explicit Language and SourceLang |
| DUN.SWITCHES | Bound choices | Conditional | Bound field selected | Per-field source code/label contract defined; native eligibility unverified | Reviewed lookup/UI-list binding | verify_dunning_switch_values | Correct code semantics | IncludeTrxCopy preserves supplied string/null values; no Boolean inference or default | Exact source-bound field and code |

## Conditional native-operation dependencies

For invoice-attachment intent, follow [Native Dunning operation contracts](../references/native-operation-contracts.md). The native attachment query uses SEND_DUNNING_TRX_THRESHOLD from the set-0 questionnaire and existing printed transaction-copy documents. Establish those values/assets through their owning workflows; do not assume the seed value is the target value, change them implicitly, or equate the plan IncludeTrxCopy flag with successful attachment delivery. This downstream dependency does not block an unrelated supported plan update and does not add a task CSV field or an automatic resolver.

For context migration with existing details or physical Delete, the same reference records the confirmed native interfaces and the missing aggregate/route contracts. Native service availability alone does not satisfy old/new matching, cleanup, recovery or execution approval. Keep the adapter's existing boundaries until an applicable governed operation is established.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| source_contract_defined | Mechanism and its scope are documented | Only the owning declared workflow; no implicit prerequisite creation |
| evidence_unresolved | A selected mapping/value needs evidence | Stop the affected request or use its explicitly eligible governed validation path |
| missing_or_ambiguous | Authoritative result has zero or multiple matches | No automatic correction or creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.DEPENDENCIES | step | 20 | resolve_dependency | ready->DUN.REFERENCES;blocked->DUN.RETURN_ISSUES | DUN.INPUT | stop | Selected Dunning task and applicable request |

## Evidence

| Source ID | Location / revision | Supported claim |
|---|---|---|
| DUN-SRC-AM | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAM.xml | Observed complete AM definition wires plan, detail, translation, set and aging VOs and child links; exposes import/export hooks. Service CRUD flags alone do not prove FSM operation support. |
| DUN-SRC-AMIMPL | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |
| DUN-SRC-DUNNINGPLANVO | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/view/DunningPlanVO.xml | Plan transport maps to DunningPlanEO and joined set/aging reference entities; AltKey delegates to DunningPlanEONameKey. |
| DUN-SRC-DUNCONFDETAILVO | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/view/DunConfDetailVO.xml | Detail transport maps to DunConfDetailEO and joined aging line/bucket/set entities; AltKey delegates to detail EO. |
| DUN-SRC-DUNNINGPLANTRANSLATIONVO | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/view/DunningPlanTranslationVO.xml | Translation transport maps to DunningPlanTranslationEO; carries Name/Description/Language/SourceLang and audit fields. |
| DUN-SRC-DUNNINGPLANEO | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanEO.xml | Entity metadata declares Name-only uniqueness, aged-bucket validation and enabled-plan detail validation callback. Annotation precision is not an import contract or a proven byte/character limit. |
| DUN-SRC-DUNCONFDETAILEO | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEO.xml | Entity metadata defines StageNumber/DunningPlanId/AgingBucketLineId AltKey; positive stage; aged line required; staged WaitDays required and nonnegative; TemplateName required; callback Y requires positive CallbackDays. |
| DUN-SRC-DUNNINGPLANTRANSLATIONEO | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanTranslationEO.xml | Translation entity identifies DunningPlanId+Language and history-owned audit metadata; no inferred omission or clearing semantics. |
| DUN-SRC-UI-PLAN | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/uiModel/view/DunningPlanVO.xml | Create UI plan VO: AgedStagedFlag -> IEX_AGED_STAGED, EnabledFlag -> IEX_YES_NO, set and aging LOV bindings; does not establish FSM omission/default semantics. |
| DUN-SRC-UI-DETAIL | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/uiModel/view/DunConfDetailVO.xml | Create UI detail VO: TemplateName -> DunningTemplateVO, callback -> IEX_YES_NO, aging-line display -> ReportHeading1; UI XdoTemplateId not-null differs from EO optional annotation. |
| DUN-SRC-UI-BEAN | fin/components/receivables/iex/correspondence/ui/src/oracle/apps/financials/collections/correspondence/ui/bean/SearchPanelBean.java | detailCreateActionListener creates/inserts UI row; UI processDelete refuses SEED_DATA_FROM_APPLICATION-created plans. This does not establish FSM delete support or a general seeded-update restriction. |
| DUN-SRC-DETAIL-IMPL | fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEOImpl.java | Task entity lifecycle/setter implementation; only reviewed source behavior, not live qualification |
