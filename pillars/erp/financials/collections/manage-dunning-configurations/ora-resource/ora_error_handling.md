# Dunning error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Package, task, source binding, type or identity mismatch | Stop before creating a candidate and return the exact affected contract |
| Evidence-unresolved field/reference | Disclose the exact field/mapping. Block only the affected request unless the exact eligible governed update choice is accepted. Do not call a missing contract a product prohibition. |
| Reference failures during native execution | Retain row errors and processing diagnostics, inspect partial outcomes and reconcile all requested/untouched rows. Never infer success from initiation or status substrings. |
| Timeout, lost response or failed import | Do not retry automatically. Preserve the original accepted identity and reconcile before a new business decision. |
| Unsafe output or existing artifact | Do not overwrite; use the guarded project-output workflow and retain any reported partial artifacts |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Malformed package, type, key or field contract | Correct exact inputs and prepare again |
| evidence_unresolved | Applicable source/value contract is incomplete | Obtain the named evidence or exact eligible informed update decision |
| approval_blocker | Mutation or retry lacks native approval | Return the immutable preview through the owning workflow |
| artifact_persistence | Fresh project artifact cannot be retained safely | Stop and preserve diagnostic paths |
| process_failed_or_timeout | Native attempt is unsuccessful or uncertain | Inspect the original attempt and reconcile; no automatic resubmission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.EXECUTION_BOUNDARY | decision | 60 | execution_gate | prepared->DUN.RETURN_PREVIEW;blocked->DUN.RETURN_ISSUES | DUN.DESIGN | stop | Selected Dunning task and applicable request |
| DUN.RETURN_PREVIEW | terminal | 70 | terminal | none | DUN.EXECUTION_BOUNDARY | stop | Selected Dunning task and applicable request |
| DUN.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Selected Dunning task and applicable request |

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

## Program audit metadata

ProgramUpdateDate is not a business-editable field. Reject an explicit Create or Update value and any attempt to authorize it through evidence-unresolved acceptance. Preserve existing transport values and leave new-row cells blank for the native service. Source: DUN-SRC-FOLLOWUP-IEX_DUNNING_PLANS_B, PROGRAM_UPDATE_DATE definition, and DUN-SRC-PLAN-IMPL. Other field-specific governed validation remains unchanged.
