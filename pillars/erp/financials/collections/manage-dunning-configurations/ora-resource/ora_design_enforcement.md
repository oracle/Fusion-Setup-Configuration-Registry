# Dunning design enforcement

## Native-operation contract boundary

Read [Native Dunning operation contracts](../references/native-operation-contracts.md) when the request concerns invoice attachments, existing-detail context migration or physical Delete. The confirmed native root service and delivery interfaces are evidence for those specific capabilities; they do not extend this adapter's Create/Update operations or field allowlists. Do not translate a service method name into a CSV instruction. Preserve current migration/identity, approval and reconciliation guards. Invoice attachments depend on their owning questionnaire/document workflows and are not proved by a plan-flag update.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_DUNNING_PLAN::Name, IEX_DUNNING_PLAN::Description, IEX_DUNNING_PLAN::StartDate, IEX_DUNNING_PLAN::EndDate, IEX_DUNNING_PLAN::EnabledFlag, IEX_DUNNING_PLAN::DunningLevel, IEX_DUNNING_PLAN::AgedStagedFlag, IEX_DUNNING_PLAN::IncludeCurrent, IEX_DUNNING_PLAN::IncludeDisputed, IEX_DUNNING_PLAN::IncludeTrxCopy, IEX_DUNNING_PLAN::IncludeCreditMemo, IEX_DUNNING_PLAN::BucketName, IEX_DUNNING_PLAN::SetCode, IEX_DUN_CONF_DETAIL::IEX_DUNNING_PLAN.Name, IEX_DUN_CONF_DETAIL::StageNumber, IEX_DUN_CONF_DETAIL::BucketSequenceNum, IEX_DUN_CONF_DETAIL::BucketName, IEX_DUN_CONF_DETAIL::SetCode, IEX_DUN_CONF_DETAIL::XdoTemplateId, IEX_DUN_CONF_DETAIL::CallbackFlag, IEX_DUN_CONF_DETAIL::CallbackDays, IEX_DUN_CONF_DETAIL::WaitDays, IEX_DUN_CONF_DETAIL::TemplateName, IEX_DUNNING_PLAN_TRANSLATION::IEX_DUNNING_PLAN.Name, IEX_DUNNING_PLAN_TRANSLATION::Name, IEX_DUNNING_PLAN_TRANSLATION::Description, IEX_DUNNING_PLAN_TRANSLATION::Language, IEX_DUNNING_PLAN_TRANSLATION::SourceLang -->
<!-- fscr-update-fields: IEX_DUNNING_PLAN::Description, IEX_DUNNING_PLAN::StartDate, IEX_DUNNING_PLAN::EndDate, IEX_DUNNING_PLAN::EnabledFlag, IEX_DUNNING_PLAN::DunningLevel, IEX_DUNNING_PLAN::AgedStagedFlag, IEX_DUNNING_PLAN::IncludeCurrent, IEX_DUNNING_PLAN::IncludeDisputed, IEX_DUNNING_PLAN::IncludeCreditMemo, IEX_DUNNING_PLAN::BucketName, IEX_DUNNING_PLAN::SetCode, IEX_DUN_CONF_DETAIL::XdoTemplateId, IEX_DUN_CONF_DETAIL::CallbackFlag, IEX_DUN_CONF_DETAIL::CallbackDays, IEX_DUN_CONF_DETAIL::WaitDays, IEX_DUN_CONF_DETAIL::TemplateName, IEX_DUNNING_PLAN_TRANSLATION::Name, IEX_DUNNING_PLAN_TRANSLATION::Description, IEX_DUNNING_PLAN_TRANSLATION::SourceLang, IEX_DUNNING_PLAN::IncludeTrxCopy -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and field scope | Validate the exact operation, entity ownership, portable key and field disposition |
| 2 | Aggregate and references | Apply known source rules and conditional reference contracts |
| 3 | Offline preview and governed handoff | Bind the immutable design and artifact; live validation/approval remains separate |

## Design Rules

Description Updates must also satisfy
`references/description-projection-contract.md`: explicitly select the parent
projection language and explicitly change both parent and matching translation
when needed. Reject conflicting values before producing any candidate; do not
silently translate or update another language.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Identity or audit edit | Blocker |  | Caller changes a business key, parent link or history-owned field | Preserve identity and history; no override | No |
| Partial update | Blocker |  | Unspecified values, details or translations are removed or changed | Preserve the complete selected aggregate and all other baseline business rows | No implicit deletion |
| EnabledFlag Y | Blocker |  | No selected detail row exists | Supply the intended valid detail aggregate; never enable implicitly | Explicit reviewed design only |
| Unresolved business field | Blocker |  | Exact eligible informed-acceptance contract is absent or attempts to bypass a hard rule | Use field-specific warnings and normal application validation for an eligible update; unresolved Create values stop | Only eligible update uncertainty |
| Callback change | Blocker |  | Complete explicit flag/days pair or exact informed uncertainty acceptance is missing | Retain source setter uncertainty; never assume a seven-day default or silent clear | Explicit pair and governed validation |
| New template or language mapping | Blocker | verify_dunning_template_asset | Required independent identity/code evidence is absent | Resolve only the affected mapping; keep unrelated supported operations available | No guessed ID or locale |
| Route/reference context change | Blocker |  | Existing methodology, set, bucket or locale change lacks its qualified relationship contract | Preserve it and obtain exact operation evidence | No generic field override |
| Batch request | Blocker |  | Any selected row fails preflight | Validate all rows before producing a candidate; do not claim native transaction atomicity | No partial automatic submission |
| Live execution | Blocker |  | Fresh target/actor context, native validation, exact candidate approval or applicable qualification is absent | Return the offline preview; follow the active Run Book/Core Data Loader workflow only after its gates pass | No direct import or automatic retry |
| Correspondence outcome | Blocker |  | Setup evidence is used to infer letter generation, sending, recipient or downstream outcome | Keep correspondence execution separate | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_dunning_reference_set | Plan and selected details | Exact SetCode for each owning row; selected same-target baseline and current native validation context | ora_reference_lookups.md |
| resolve_dunning_aging_context | Aged plan or aged details | Header SetCode/BucketName; independent detail SetCode/BucketName/BucketSequenceNum | ora_reference_lookups.md |
| verify_dunning_methodology | Explicit methodology input | Source IEX_AGED_STAGED seed and task UI binding, DUN-SRC-LOOKUP-SEED and DUN-SRC-UI-PLAN | ora_reference_lookups.md |
| verify_dunning_template_asset | Selected detail or template/ID change | Immutable selected same-target task baseline; independently observed exact TemplateName/XdoTemplateId pair | ora_reference_lookups.md |
| verify_dunning_translation_language | Selected translation | Independent Language and SourceLang codes from the immutable same-target task baseline language evidence | ora_reference_lookups.md |
| verify_dunning_switch_values | Bound switch input | IEX_YES_NO for EnabledFlag and CallbackFlag; source page-definition Y/N lists for IncludeCurrent, IncludeDisputed and IncludeCreditMemo | ora_reference_lookups.md |

Create and Update preparation are source-backed operations. A prepared ZIP, compiled graph or accepted field uncertainty is not an import approval or live qualification. No physical deletion is declared.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.DESIGN | step | 50 | design_enforcement | accepted->DUN.EXECUTION_BOUNDARY;blocked->DUN.RETURN_ISSUES | DUN.DEFAULTS | stop | Selected Dunning task and applicable request |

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

## Conditional context and translated-name updates

Writable plan context resolved by importData before readXML and matched by the unchanged Name alternate key. Offline Update is limited to a plan with no existing details; carry existing translations unchanged. Existing detail context migrations require a separately evidenced child lifecycle and remain blocked. Do not infer target reference existence or perform child deletion/rekeying.

Writable TL text with unchanged parent Name and Language key. Update only a non-session-language Name after explicit descriptionLanguage selects a baseline translation whose Name equals the parent Name. Preserve the selected-language name, parent identity, SourceLang, all other translations and children. Session-language rename remains forbidden; target locale and native uniqueness validation remain required.

## Callback assignment compatibility

Conditional Update: require both explicit fields. Y/7 and N/blank are invariant under either order of the reviewed flag/day setters and need no uncertainty override. Other explicit pairs retain exact informed acceptance of the unresolved XML assignment effect, immutable warning, native validation and separate candidate approval. Never insert 7 or clear a requested value as a default; positive-day and value-domain checks still apply.

Source: DUN-SRC-DETAIL-IMPL, setCallbackFlag and setCallbackDays. The flag setter maps Y to 7 and every other value to null; the day setter assigns its argument. The allowed fixed points therefore have the same final state under both orders. This proves only the explicit pair construction, not a general XML assignment order or a live result.

## Reviewed native contracts

See [Dunning contract review](../references/dunning-contract-review.md) for the six source-backed dispositions and trusted Fusion library boundary.

DunningLevel is an optional literal native string, maximum 30 characters, preserved verbatim for Create/Update with an immutable transport-only notice; omission remains blank/preserved under the existing aggregate rules. It is not the effective Customer/Account/Site selector in the inspected Dunning generation paths. IncludeTrxCopy preserves supplied native strings and explicit null/blank without a default; omission is blank on Create and preserved on Update. Its immutable notice separates literal transport from invoice delivery. Existing length, key, audit, reference, aggregate and exact native approval controls remain unchanged.

## Plan DunningLevel ownership

DunningLevel is an optional literal native string, maximum 30 characters, preserved verbatim for Create/Update with an immutable transport-only notice; omission remains blank/preserved under the existing aggregate rules. It is not the effective Customer/Account/Site selector in the inspected Dunning generation paths. IncludeTrxCopy preserves supplied native strings and explicit null/blank without a default; omission is blank on Create and preserved on Update. Its immutable notice separates literal transport from invoice delivery. Existing length, key, audit, reference, aggregate and exact native approval controls remain unchanged. For the concrete writer, lookup and consumer trace, see [DunningLevel source contract](../references/dunning-level-source-contract.md). Do not automatically map the business words Customer, Account, Site, Bill-to or Delinquency into a plan field. Clarify a request to change the effective business level and route it to the owning customer/preference configuration. No preference mutation is performed by this task.

## Explicit source-language provenance update

Explicit provenance Update of an existing translation, with unchanged parent/Language key. Supply intended Name and Description explicitly, even when unchanged; select SourceLang from an existing language row in the same plan. Do not infer translation, text propagation or locale mapping. Exact immutable notice, full-aggregate reconciliation and separately approved reverse update are required. This is offline preparation support, not native persistence qualification. See [source review and remaining native contracts](../references/four-gap-resolution.md).

## IncludeTrxCopy input preservation

Nullable native String transport, maximum 10 characters. Preserve every supplied string verbatim without an enum, trimming, Boolean mapping or default N. Explicit null or blank requests a blank CSV cell; omission leaves a new Create cell blank and preserves the existing value on Update. Require the immutable literal-value notice. Native persistence/clearing and invoice delivery need independent verification; this is not a business-code or delivery guarantee. The inspected UI model declares no default for this attribute and its setter assigns the supplied string. The N in shipped plan seeds is not a UI creation default. The UI screen has no inspected input for this field; this parity is with the model contract, not live UI qualification.

## Existing-detail update preservation

An explicit existing-detail edit preserves the row's portable identity. Template pair, wait-day and callback edits use the existing nested Update path; native root Update availability is not a prerequisite for this already implemented detail path. Keep every unspecified sibling/detail/translation and parent value, independently validate the candidate and reconcile the full aggregate. Reject unexpected sibling drift and refuse automatic reverse preparation against drifted current data. Methodology/bucket/set changes and physical removal remain separate capability contracts; do not perform them implicitly.
