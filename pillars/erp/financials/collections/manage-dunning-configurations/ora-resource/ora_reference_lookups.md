# Dunning reference lookups

Execution-blocked static task guidance. Field, dependency and execution holds remain. Compiler completeness does not qualify candidate preparation or import.

## Lookup Operations

These are source-backed authoring and evidence-handling contracts, not newly enabled operational resolvers. MigratorHelper and the exact ApplCore SetIdSetPVO are trusted platform dependencies; their implementation definitions do not require task-level review. No operational REST lookup is enabled by that trust decision. Authoring completeness does not satisfy the qualification holds listed below or the six Blocked dependency rows.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_dunning_reference_set | Collect evidence for the plan and each selected detail before candidate preparation; execution remains subject to DUN.SET and QUAL-SET | Exact SetCode for each selected header/detail, with task/environment/operation identity; do not fill a blank child code from the parent implicitly | Source import route: DunningServiceAMImpl.importData -> trusted SetIdSetPVO.SetIdSetCodeKey. Authoring preflight may use a separately approved Reference Data Sets export or owning verification workflow; no public REST path is declared | SetCode, resolved SetId and selected header/detail association; retain source, time and completeness | Pass exact SetCode to the trusted key. For export preflight require one exact matching code in the intended scope; do not normalize case/whitespace or infer access/eligibility from existence | The reviewed hook inserts returned SetId into input XML before readXML. Record that mapping as source evidence, never a user-guessed ID; target and transport qualification remain separate | Zero matches in complete scoped evidence means unresolved/missing selection; multiple matches mean ambiguity. Stop affected preparation and use the owning workflow. Header no-match records recoverable IEX_ATTR_NOT_EXISTS_TARGET_INS and removes input parent; child null-set path lacks an equivalent explicit error. Inaccessible/incomplete evidence is unavailable verification, not target absence |
| resolve_dunning_aging_context | Aged route, after exact parent/detail set context is established; DUN.AGING and QUAL-AGING remain holds | Parent SetCode/BucketName; each selected detail SetCode/BucketName/BucketSequenceNum, kept in its own supplied scope | Source import route: DunningServiceAMImpl.importData -> AgingBucketsVO.AltKey -> AgingBucketLinesVO.AltKey. Approved Aging Methods export or owning read-only evidence supplies preflight; no guessed public endpoint | BucketName, SetId and returned AgingBucketId; BucketSequenceNum, AgingBucketId and returned AgingBucketLineId; selected ownership and applicable active/effective evidence | Exact ordered keys are BucketName, SetId then BucketSequenceNum, AgingBucketId. Parent SetId comes from parent SetCode; child bucket resolution uses child SetCode. UI selection does not establish Common-set fallback or importer status filtering | The reviewed hook inserts AgingBucketId and AgingBucketLineId from owning results. Preserve reference ownership; do not substitute exported IDs for another environment or rewrite SetCode to force a match | Stop missing or ambiguous preflight; never choose the first row. Missing header bucket removes parent input with recoverable IEX_ATTR_NOT_EXISTS_TARGET_INS; missing line removes child input with that error. Not every missing child set/bucket branch explicitly rejects. Preserve QUAL-AGING until the affected caller/outcome is qualified; key uniqueness metadata alone is not a duplicate-result policy |
| verify_dunning_methodology | Selected plan methodology, before candidate preparation; DUN.METHOD and QUAL-METHOD remain holds | Exact AgedStagedFlag and the IEX_AGED_STAGED binding; retain supplied code and business label separately | Source selection path: DunningPlanVO.LOV_AgedStagedFlag -> AgedStagedCollLookupVO -> CollLookupVO.findByLookupType(IEX_AGED_STAGED). Use current owning lookup evidence or an approved Collections Lookups export for preflight; export omission does not establish seeded-value absence | LookupType, LookupCode, Meaning, EnabledFlag and effective dates where exposed; evidence source/environment/time and completeness | Require exact lookup type and one exact selected code with current enabled/effective evidence. The reviewed UI LOV filters EnabledFlag=Y and current-day dates; do not claim the importer applies those filters | Source seeds map A to Aged and S to Staged. UI displays Meaning and stores LookupCode; never store a label or DOM option index as the package code | Missing/ambiguous current evidence stops selection; access failure is a verification gap. The UI excludes invalid list choices, but actual FSM unknown-code failure and extensibility policy remain unqualified. Do not turn A/S branches into a universal closed-code importer rule |
| verify_dunning_template_asset | Selected detail letter or template change, before candidate preparation; DUN.TEMPLATE and QUAL-TEMPLATE remain holds | Exact TemplateName and report path /Financials/Collections/Correspondence/SendDunningBatchProcess.xdo; any supplied numeric ID is independent evidence | Source provider: DunningTemplateVOImpl.executeQueryForCollection -> BIP ReportService.getReportDefinition at the stated report path. Use approved current report/layout or UI evidence for authoring; no generic middleware URL, report execution or delivery fallback is enabled | Returned templateIds strings, selected TemplateName and TemplateNameDisplay; independent exact-row TemplateName/XdoTemplateId evidence or qualified omission; applicable layout/locale, environment and time | Verify the exact selected string against current owning asset evidence and require unambiguous selection. Verify a numeric pair independently for the exact row/operation; do not infer it from name, list position or report path | Provider copies each returned string to TemplateName and TemplateNameDisplay. No numeric XdoTemplateId derivation is proven; apply the Template Identity Contract and retain the candidate hold for missing numeric/omission evidence | Empty list or caught service exception is not proof of missing report. Missing/ambiguous asset or numeric evidence stops affected preparation; clarify through the owning workflow rather than selecting the first result, inventing an ID or assuming safe omission |
| verify_dunning_translation_language | When translations are selected; reference preflight only, with write/omission/preservation contracts still required before any candidate | Exact Language and SourceLang supplied independently or retained from the selected current row; parent Name link identifies the translation scope | GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client using the selected standard Fusion profile. Collect complete pages; no generated item keys and no operational import fallback | LanguageCode, LanguageTag, Description, InstalledFlag, ActivationStatus; retain collection completeness and source/time identity | Match each field independently and exactly to one LanguageCode. Verify installed/base and active status from current owning evidence; do not equate a language tag, label or browser locale with a package code | Retain the distinct verified code in Language and SourceLang. Language is the translation target; SourceLang is the language of original authorship. Neither is defaulted from the other | Zero or multiple exact matches, unverified installation/activity, incomplete pages or inaccessible evidence stop affected preflight; clarify rather than choose the first row or substitute LanguageTag. API failures remain verification gaps, not proof of an absent language |
| verify_dunning_switch_values | Selected bound field, before candidate preparation; DUN.SWITCHES and QUAL-SWITCHES remain holds | Exact field identity and supplied code: EnabledFlag/CallbackFlag use IEX_YES_NO source bindings; IncludeCurrent/IncludeDisputed/IncludeCreditMemo use pageDef fixed lists. IncludeTrxCopy has no qualified binding | Source paths: CollLookupVO via the field's IEX_YES_NO LOV, or CorrespondenceConfigCreatePageDef checkbox ValueList. Use current owning evidence for lookup choices and the reviewed fixed binding for inclusion codes; no invented REST resolver or callback UI control | Exact field, LookupType/LookupCode/Meaning and enabled/effective state for lookup-backed choices; fixed Y/N ValueList mapping for each named checkbox; environment/source/time where target evidence is required | Match the exact field's binding and one exact code, not a generic Flag-name heuristic. Lookup filtering is UI source behavior, not proven import enforcement. Missing callback controls on the observed page do not invalidate the source LOV declaration or prove target eligibility | Y maps to Yes/selected and N to No/unselected for the five named fields only. No implicit value is filled, no IncludeTrxCopy Boolean mapping is supplied and callback setter effects are not applied to the business request | Invalid known input or ambiguous code/label mapping stops preparation; inaccessible lookup evidence remains unverified. FSM invalid-choice behavior, callback target eligibility and IncludeTrxCopy semantics stay unqualified. Do not infer an importer validator from a UI list or the setter's else branch |

## Resolution Evidence

| Resolver | Mechanism reviewed | Source kind | Population | Limitation / next action | Source IDs |
|---|---|---|---|---|---|
| resolve_dunning_reference_set | DunningServiceAMImpl.importData -> SetIdSetPVO.SetIdSetCodeKey(SetCode) | table_or_view | customer_configured | Trust the exact ApplCore PVO/key and platform helper used by the reviewed caller; no definition review or substitute PVO is required. Verify the actual chosen SetCode and task-specific reference-error outcome in target through the supported workflow. | DUN-SRC-AM; DUN-SRC-AMIMPL |
| resolve_dunning_aging_context | DunningServiceAMImpl.importData -> AgingBucketsVO.AltKey(BucketName,SetId) -> AgingBucketLinesVO.AltKey(BucketSequenceNum,AgingBucketId) | table_or_view | customer_configured | Reference key declarations are reviewed and platform helper implementation is trusted. Incomplete task caller child-set/bucket error paths, task-specific active/effective-state enforcement and selected target values remain unresolved. Qualify the task contract/outcome and chosen bucket/set/line; do not require helper definition review or claim UI status filters are applied by the importer. | DUN-SRC-AMIMPL; DUN-SRC-AGING-VO; DUN-SRC-AGING-EO; DUN-SRC-AGING-LINE-VO; DUN-SRC-AGING-LINE-EO |
| verify_dunning_methodology | DunningPlanVO.LOV_AgedStagedFlag -> AgedStagedCollLookupVO -> CollLookupVO.findByLookupType(pLookupType=IEX_AGED_STAGED) | lookup_type | seeded | Choice binding and seeded labels/codes established. Do not turn A/S branch literals into proof the importer rejects every other string; extensibility policy and target lookup values unqualified. Retain A/S authoring choices with exact labels; verify target active values and import validation before executable resolver qualification. | DUN-SRC-UI-PLAN; DUN-SRC-LOOKUP-VO; DUN-SRC-LOOKUP-EO; DUN-SRC-LOOKUP-SEED; DUN-SRC-AMIMPL |
| verify_dunning_template_asset | UI DunConfDetailVO.LOV_TemplateName -> DunningTemplateVOImpl.executeQueryForCollection -> BIP ReportService.getReportDefinition(/Financials/Collections/Correspondence/SendDunningBatchProcess.xdo) | programmatic | customer_configured | Report/template UI selection source established; numeric XdoTemplateId mapping, locale/layout contracts and target asset availability unverified. Generic middleware REST doc retained as navigation only. Obtain target report/layout readiness and numeric ID contract through approved read-only evidence; no generation or delivery as a lookup probe. | DUN-SRC-UI-DETAIL; DUN-SRC-TEMPLATE-VO; DUN-SRC-TEMPLATE-IMPL; DUN-SRC-DUNCONFDETAILEO; DUN-DOC-POSTINSTALL |
| verify_dunning_translation_language | Dunning translation VO attributes map to IEX_DUNNING_PLANS_TL.LANGUAGE/SOURCE_LANG. Table column definitions identify target/original language-code roles; native languagesLOV GET corroborates existing code references and installed/active status | composite | seeded reference vocabulary; translated setup is customer_configured | Reference-code mapping and observed lookup availability are corroborated, not generic import defaults, omission, clearing, requiredness or preservation. A source table comment is not deployment parity or field-operation qualification. Keep the resolver Partial for those remaining claims | DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-TRANSLATION-COLUMNS; DUN-LIVE-LANGUAGE-READ; DUN-DOC-LANGUAGE-LOV |
| verify_dunning_switch_values | Enabled/Callback -> IEX_YES_NO via CollLookupVO; three inclusion checkboxes -> pageDef ValueList Y,N | composite | mixed | UI/package code mapping established; active target lookup values and importer choice validation remain unqualified. IncludeTrxCopy is not included because its binding is unreviewed. Verify selected target values and importer enforcement. No invented Boolean mapping for IncludeTrxCopy. | DUN-SRC-UI-PLAN; DUN-SRC-UI-DETAIL; DUN-SRC-LOOKUP-VO; DUN-SRC-LOOKUP-SEED; DUN-SRC-CREATE-BINDINGS; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-DUNNINGPLANEO |

## Template Identity Contract

Template display-name selection and numeric transport identity are separate
checks. The following source observations resolve how this skill handles the
two inputs; they do not establish omission behavior or a live-qualified
numeric-ID resolver.

| Contract | Source-backed finding | Required handling | Source IDs |
|---|---|---|---|
| Template-name selection | DunningTemplateVOImpl reads ReportDefinition.getTemplateIds() from SendDunningBatchProcess.xdo and places each returned string in TemplateName and TemplateNameDisplay | Verify the exact selected name against the current target report/layout evidence; an empty list or caught service error is not proof of absence | DUN-SRC-TEMPLATE-IMPL |
| Numeric identifier storage | DunConfDetailEOImpl exposes independent Long XdoTemplateId and String TemplateName setters. setTemplateName stores only TemplateName. The importer resolves set/bucket references and delegates XML ingestion; its reviewed method contains no template-name-to-number conversion | Never convert, hash, enumerate or otherwise derive XdoTemplateId from TemplateName, template-list position or a report path | DUN-SRC-TEMPLATE-ID-TRACE; DUN-SRC-AMIMPL |
| Export identity | DunningServiceAMImpl deliberately retains XdoTemplateId and comments that it is not sequence-generated | Treat a transported ID as a value to preserve and verify, not an ID that the adapter regenerates | DUN-SRC-AMIMPL |
| Missing numeric ID | The create UI VO declares XdoTemplateId not-null; the import VO and EO attribute do not declare that flag. The EO also retains a design-time not-null check description. Those declarations do not establish effective FSM omission/default behavior | If the ID is absent for a proposed create or template change, keep the request evidence_unresolved and block that candidate until controlled task evidence establishes a valid explicit value or permitted omission. Do not default to 0, 1, StageNumber or a seeded sample | DUN-SRC-TEMPLATE-ID-TRACE |
| Existing-row preservation | A current same-task export can establish the stored TemplateName/XdoTemplateId pair for that exact row and environment | Retain the pair for unrelated update intent. A template change requires new verified evidence for the requested pair; the source pair alone does not qualify reuse for a different template, environment or create | DUN-SRC-AMIMPL; SRC-FSM-PACKAGE |
| UI duplication of an existing pair | The reviewed CorrespondenceuiAMImpl DuplicateRow path directly copies XdoTemplateId and TemplateName from the selected existing detail | Existing-pair copying is not a new report/layout-to-number lookup, new-asset qualification or proof that an ID can be omitted. Keep QUAL-TEMPLATE blocked until selected operation evidence is complete | DUN-SRC-FUP-COPY |
| Seed examples | DunningPlanSD.xml contains explicit numeric IDs beside seeded template names | Use seed rows as source observations only; they are not a universal target-ID lookup or a default for customer-configured layouts | DUN-SRC-DUNNING-SEEDS |

The VM CodeSearch trace found no numeric mapping in the reviewed template
provider, entity setters or task import method. This is a bounded source
finding, not proof that no mapping exists anywhere in the platform. Numeric
omission, clearing, chosen-target eligibility and generic import preservation
remain qualification gaps; do not mark the overall template resolver Confirmed.

## Aging Reference Scope Boundary

Keep the plan's configuration-set identity separate from the referenced aging
method's owning set. A UI-visible method can belong to a shared/common set even
when the plan is owned by a different set. A failed exact-set export join is not
proof that the bucket is absent, and a selected UI value is not proof of FSM
import resolution. Record both scopes. Do not rewrite the plan or bucket SetCode
to force a match. Where the reviewed importer uses the plan's resolved SetId in
the bucket alternate key, cross-set behavior requires exact task qualification;
the UI observation alone does not establish a Common-set fallback.

## Translation Language Preflight Boundary

The lookup row specifies authoring evidence collection and a future reference
preflight contract. The native GET was executed through a separately selected
Core workflow. It does not enable a Dunning operational REST executor or change
this skill's planning/static scope; candidate and import execution remain blocked.

LanguageCode and LanguageTag are distinct fields of the published language LOV.
The translation table describes LANGUAGE as the target translation's language
code and SOURCE_LANG as the code of original authorship. Match both package
fields against LanguageCode, and retain them independently when they differ.
Do not replace SourceLang with the selected target language or session locale.
Do not normalize a tag into a code by case conversion or assume a locale suffix.

Current reference evidence must include each exact code's installed/base and
activation state, a unique match, environment and time, plus complete collection
coverage or an exact supported query. Preserve the raw status values. An unknown
status needs owning evidence rather than a guessed Boolean interpretation.
The recorded native read corroborates the existing exported references only;
it does not authorize new translations or establish generic import acceptance,
automatic SourceLang selection, clearing, create omission or cross-language
preservation. All 44 field operation dispositions remain unresolved.

## Lookup Execution Rules

### Callback presentation boundary

The captured CorrespondenceConfigCreate.jsff detail table and its pageDef expose
AgingBucketLineId, StageNumber, TemplateName and WaitDays, but no CallbackFlag
or CallbackDays control. This is consistent with the observed staged editor;
there is no callback selection list on that captured page to qualify manually.
The UI-model LOV declaration remains source evidence for a binding, not proof
that this page renders it or that the importer enforces its values. Keep callback
target/import eligibility open. Do not instruct users to change Type, save a row
or send correspondence to discover callback choices.

| Situation | What Happens |
|---|---|
| Aged/staged selection evidence | UI lookup IEX_AGED_STAGED stores A for Aged and S for Staged; seed customization level S is recorded without inferring an extension policy. This is not proof of a closed-set importer validator. |
| Enabled and callback selection evidence | UI IEX_YES_NO binds Y/Yes and N/No, filtered by enabled and current active dates. Three inclusion checkbox bindings use Y/N; IncludeTrxCopy mapping remains unresolved. |
| Template UI selection evidence | Programmatic DunningTemplateVO lists template IDs from /Financials/Collections/Correspondence/SendDunningBatchProcess.xdo; XdoTemplateId and locale mapping remain unresolved. |
| Language reference evidence | The native standard language-LOV GET and translation-column definitions corroborate exact code roles and observed installed/active references. LanguageTag is not a package code. This authoring evidence does not enable operational lookup execution or qualify import defaults/clearing. |
| Staged callback UI evidence | The observed staged editor exposes Stage, Letter Name and Wait Days, with no callback controls visible. Do not infer callback choices, defaults, eligibility or unsupportedness from that absence; keep callback qualification open. |
| Missing preflight | A missing public GET does not establish unsupported product behavior. Keep source-proven importer resolution separate from optional preflight and target-value existence. |

## Unresolved Qualification Holds

The following named holds replace no execution requirement. They make the
remaining work explicit after compiler-placeholder closure. All six dependency
rows retain Blocked status and the terminal graph returns issues only.

| Hold | Exact remaining question | Evidence needed before affected execution |
|---|---|---|
| QUAL-SET | Are selected header/detail set values and associations valid, and what is the task outcome for an unresolved child set? | Current exact-scope owning evidence and task-specific caller/outcome qualification; no helper-definition review |
| QUAL-AGING | How does the selected aged scope resolve, including cross-set use, active/effective eligibility and child set/bucket failure paths? | Exact parent/detail keys, current owning evidence and controlled task outcome where source does not decide it |
| QUAL-METHOD | Is the selected target code active/eligible and how does the FSM path handle unknown values? | Current owning lookup evidence plus source or controlled task validation evidence; UI A/S choices alone are insufficient |
| QUAL-TEMPLATE | What numeric identity or permitted omission is valid for the exact selected asset and operation? | Independent report/layout-to-ID or operation-specific omission evidence; do not derive an ID or reuse an unrelated exported pair |
| QUAL-LANGUAGE | What create/update/omission/clear and cross-language preservation behavior applies? | Exact operation transport evidence; existing active US/KO references prove their observed eligibility only |
| QUAL-SWITCHES | What does the task accept for callbacks and IncludeTrxCopy, and how are supplied/omitted values preserved? | Exact field binding/ownership and operation evidence, including callback setter/assignment-order effects |
| QUAL-DEFAULTS | Which observed EO defaults/setter expressions actually apply through the selected FSM path without changing explicit or unchanged values? | Field-specific invocation, omission, clear and preservation evidence; the task itself supplies no inferred defaults |
| QUAL-OPERATIONS | Which of the 44 transported field create/update contracts are supported, unsupported or still unresolved? | Exact source-backed operation dispositions and preservation/encoding evidence, keeping audit and parent-link boundaries intact |
| QUAL-RUNTIME | Is a task-owned adapter/candidate implementation available and qualified through the active Core workflow? | Approved implementation scope, offline tests, integrity/identity controls, governed design/candidate gates and persisted-state verification |
| QUAL-RELEASE | What source/release rules apply to the selected target environment? | Attributable applicability evidence or an explicit bounded qualification disposition; matching exports alone are insufficient |

No hold is satisfied by authoring completeness, an earlier semantic acceptance,
an export's existence or the absence of a public GET. Do not use compiler-ready
status or a readiness override as permission to execute.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.REFERENCES | step | 30 | reference_lookup | resolved->DUN.DEFAULTS;blocked->DUN.RETURN_ISSUES | DUN.DEPENDENCIES | stop | Selected Dunning task |

## Evidence

The following follow-up sources were read through the approved logical view
paths first; those files were unreadable, so central FPHDEV fallback was used.
Central LATEST was observed as 261122.1200.S. These are source observations,
not deployed-source or 26.10/27A compatibility evidence.

| Source ID | Source | Confirmed scope |
|---|---|---|
| DUN-SRC-FUP-PLAN | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanEOImpl.java:145,176,228,584,706 and DunningPlanEO.xml:501-505 | Bound enabled/detail validator, inspected typed setters and superclass delegation only; no general FSM field/transport qualification |
| DUN-SRC-FUP-DETAIL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEOImpl.java:202-209 | Callback setter side effects only; FSM invocation/order/default/clear remains unqualified |
| DUN-SRC-FUP-COPY | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/uiModel/applicationModule/CorrespondenceuiAMImpl.java:124-131 | UI DuplicateRow copies an existing numeric template/name pair and sets CallbackFlag before CallbackDays; no new template mapping or generic FSM order inferred |

| Source ID | Location / revision | Supported claim |
|---|---|---|
| DUN-SRC-AMIMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |
| DUN-SRC-AGING-EO | fusionapps/fin/components/receivables/iex/aging/model/src/oracle/apps/financials/collections/aging/model/entity/AgingBucketsEO.xml (logical view read; 261119.0600.S) | AltKey is BucketName, SetId, in that order; bucket persistence AR_AGING_BUCKETS. |
| DUN-SRC-AGING-LINE-EO | fusionapps/fin/components/receivables/iex/aging/model/src/oracle/apps/financials/collections/aging/model/entity/AgingBucketLinesEO.xml (logical view read; 261119.0600.S) | AltKey is BucketSequenceNum, AgingBucketId; persistence AR_AGING_BUCKET_LINES_VL. |
| DUN-SRC-LOOKUP-VO | fusionapps/fin/components/receivables/iex/shared/model/src/oracle/apps/financials/collections/shared/model/view/CollLookupVO.xml (logical view read; 261119.0600.S) | IEX_LOOKUPS_V, lookup-type bind pLookupType, enabled Y criterion and current-day start/end date filter; read-only reference entity. |
| DUN-SRC-LOOKUP-SEED | fusionapps/fin/iex/db/data/IexLookupTypeSD.xml (logical view read; 261119.0600.S) | IEX_AGED_STAGED seed A=Aged, S=Staged; IEX_YES_NO seed N=No,Y=Yes. CustomizationLevel S recorded verbatim, without inferring extensibility policy. |
| DUN-SRC-UI-PLAN | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/uiModel/view/DunningPlanVO.xml (logical view read; 261119.0600.S) | Create UI plan VO: AgedStagedFlag -> IEX_AGED_STAGED, EnabledFlag -> IEX_YES_NO, set and aging LOV bindings; does not establish FSM omission/default semantics. |
| DUN-SRC-UI-DETAIL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/uiModel/view/DunConfDetailVO.xml (logical view read; 261119.0600.S) | Create UI detail VO: TemplateName -> DunningTemplateVO, callback -> IEX_YES_NO, aging-line display -> ReportHeading1; UI XdoTemplateId not-null differs from EO optional annotation. |
| DUN-SRC-CREATE-BINDINGS | fusionapps/fin/components/receivables/iex/correspondence/ui/adfmsrc/oracle/apps/financials/collections/correspondence/ui/page/CorrespondenceConfigCreatePageDef.xml (logical view read; 261119.0600.S) | IncludeCurrent, IncludeDisputed and IncludeCreditMemo checkbox ValueList Y,N; no IncludeTrxCopy binding in reviewed create page. Commit/Rollback bindings are UI-only. |
| DUN-SRC-TEMPLATE-IMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/view/DunningTemplateVOImpl.java (logical view read; 261119.0600.S) | executeQueryForCollection calls BIPUtil.getReportService(null).getReportDefinition(/Financials/Collections/Correspondence/SendDunningBatchProcess.xdo); list of template IDs populates TemplateName and TemplateNameDisplay. Exceptions are logged/caught; no deployment/readiness success inferred. |
| DUN-SRC-TEMPLATE-ID-TRACE | VM ade codesearch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; logical sndeshpa_view_auditagent_attr reads of correspondence/model/entity/DunConfDetailEOImpl.java:158-168,314-316; correspondence/uiModel/view/DunConfDetailVO.xml:86; correspondence/dunningService/view/DunConfDetailVO.xml:103-108; correspondence/model/entity/DunConfDetailEO.xml:331-343 | Independent setters and differing metadata declarations; retained XDO_TEMPLATE_ID IS NOT NULL design-time check. No numeric derivation, default or safe omission established. Import/entity bytes match the captured 261119.0600.S source. |
| DUN-SRC-DUNNING-SEEDS | fusionapps/fin/iex/db/data/FinCollCorrespondence/DunningPlanSD.xml, logical view read after VM CodeSearch | Seeded detail rows explicitly pair names with numeric XdoTemplateId values. These examples do not define customer-configured target IDs, automatic conversion or defaults. |
| DUN-SRC-TRANSLATION-COLUMNS | fusionapps/fin/components/receivables/iex/correspondence/dbSchema/database/fusionDB/FUSION/iex_dunning_plans_tl.table:220-255; VM CodeSearch and central FPHDEV fallback after the exact logical view file was unreadable | LANGUAGE and SOURCE_LANG have distinct target/original language-code meanings. This clarifies field roles; table declarations do not establish import defaults, clearing, requiredness or deployed parity. |
| DUN-LIVE-LANGUAGE-READ | Project evidence dunning-readonly-followup-20261123/language-verification.json and languages-lov.json; native standard REST GET via the selected core client | Complete native language-LOV response corroborates the existing exported language/source-code references and their installed/active state. No write or translation import was performed; target-specific values remain in the ignored project evidence. |
| DUN-DOC-LANGUAGE-LOV | https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-languageslov-languagecode-get.html | Latest accessible Common Features guide verified as 26D for this review. LanguageCode, LanguageTag, InstalledFlag and ActivationStatus are separate fields. Discover collection items rather than inventing hashed item keys. |
| DUN-LIVE-REFERENCE-UI | Project evidence dunning-readonly-followup-20261123/ui and the four approved task export receipts | Read-only plan editors corroborate UI reference choices. Configuration-set and aging-method owning-set scope must be kept separate. No UI save or import qualification is inferred. |
| DUN-SRC-CALLBACK-PRESENTATION | fusionapps/fin/components/receivables/iex/correspondence/ui/public_html/oracle/apps/financials/collections/correspondence/ui/page/CorrespondenceConfigCreate.jsff:119-179 and ui/adfmsrc/oracle/apps/financials/collections/correspondence/ui/page/CorrespondenceConfigCreatePageDef.xml:51-60, under the same correspondence root; exact logical view paths unreadable, central FPHDEV fallback captured 23 November 2026 | No callback control or detail-tree attribute is exposed by this captured page/pageDef. This bounded source observation corroborates the UI absence, without proving all product screens lack callbacks or establishing deployed-source parity. |
| DUN-CANDIDATE-LANGUAGE | https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-languages-views-installedlanguage-get.html | Published GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage; optional languageCode plus paging/filtering. Response languageCode/languageTag/installed/activationStatus. Publication only; mapping to FSM Language/SourceLang and target availability remain unverified. |

Source code evidence is scoped to FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, label 261119.0600.S where stated. Deployed-source and target-release parity remain unverified. A source link is a navigation pointer, not proof of a fresh search.
