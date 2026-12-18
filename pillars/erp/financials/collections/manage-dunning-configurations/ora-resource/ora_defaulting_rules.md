# Dunning defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag and CallbackFlag | No task-supplied default; require explicit intent. EO metadata N is not an FSM omission guarantee. | Create or selected choice | No |  |
| StageNumber | No allocation or renumbering; source EO expression is not an import default | Staged detail | No |  |
| CallbackDays | No seven-day default or automatic clear. Setter effects remain visible and require explicit pair handling. | Callback input | No |  |
| Language and SourceLang | No locale default and neither code is inferred from the other | Translation | No |  |
| Omitted update fields and rows | Preserve exact baseline values and the complete selected aggregate | Partial update | No implicit removal |  |
| Explicit blank, zero or false | Preserve explicit intent after the applicable type/requiredness checks; never treat as omission | Every operation | No silent backfill |  |

The reviewed callback setter stores the flag, assigns days 7 for Y and clears days for another non-null flag. The task does not simulate that as an omission default or claim generic FSM assignment order.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.DEFAULTS | step | 40 | apply_default | checked->DUN.DESIGN;blocked->DUN.RETURN_ISSUES | DUN.REFERENCES | stop | Selected Dunning task and applicable request |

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

## IncludeTrxCopy

Nullable native String transport, maximum 10 characters. Preserve every supplied string verbatim without an enum, trimming, Boolean mapping or default N. Explicit null or blank requests a blank CSV cell; omission leaves a new Create cell blank and preserves the existing value on Update. Require the immutable literal-value notice. Native persistence/clearing and invoice delivery need independent verification; this is not a business-code or delivery guarantee. Do not confuse the nearby EnabledFlag default N or the seeded plan values with a default for this field. The original request remains hash-bound; canonicalization changes explicit JSON null only to its blank-cell CSV representation for this nullable field. Other fields retain their existing null/type rules.
