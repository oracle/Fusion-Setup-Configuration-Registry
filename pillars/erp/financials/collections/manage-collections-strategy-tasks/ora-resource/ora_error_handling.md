# Collections Strategy Task error handling

## Authority and boundaries

Source IDs refer to the exact reviewed source register below. Package structure establishes serialization only. UI defaults and ListBindings establish UI behavior only. Unresolved import behavior remains TBD and cannot silently become a supported value, operation or default. Run Book owns input and orchestration; core.data-loader owns package processing, immutable preview, approval and writes.

## Error Situations

If the requested parent value persists but a translation differs from the confirmed design, retain terminal import success separately from reconciliation FAIL. Obtain and preserve a fresh export of the resulting state. Do not revise the original expected values after execution, silently ignore translation differences, reuse the candidate, or turn a failed forward run into VERIFIED to permit cleanup. Prepare any recovery only through the current Tester/Run Book/core.data-loader supported path with explicit outcome review, new design confirmation and exact-candidate approval. SRC-LIVE-DESCRIPTION-TRANSLATION-20261029 establishes the observed Description effect and original preservation failure; it does not establish successful recovery.

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous business input | Ask bounded follow-up questions. Do not make an immutable candidate while material input remains unresolved. |
| FND:::FND_CMN_POSITIVE_OR_ZERO | Report exact affected row/field and negative wait value; fresh design required. SRC-CODE-EO. |
| IEX:::IEX_STRATEGY_TASK_UNIQUE | Report duplicate Name; do not silently upsert, rename or resubmit. SRC-CODE-EO. |
| IEX:::IEX_TRX_LVL_WT_CDN_ERR | Explain exact source-backed transaction-level condition/wait violation and retain supplied values. SRC-CODE-BCS. |
| Application rejects unresolved contract | Retain terminal diagnostics and failed candidate; fresh export for partial persistence; return exact gap for a new business decision. A failure is not permission for retry. |
| Upload accepted | Upload is not import success. Require terminal success, row counts, no unresolved warnings and fresh export reconciliation. |
| Core handoff unavailable or invalid | Stop before submission. Use maintenance Data Loader preflight and Task Hook's prescribed preview, approval and archive-verification commands. Persist and pass only its verified taskValidationEnvelope unchanged; never construct an envelope manually, bypass an archive/Run Book mismatch or substitute direct browser submission. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Business design | Complete normalized design, exact scope, requested operations/values, evidence gaps and cleanup limitations |
| Candidate approval | Environment, exact task, filename, SHA256, row counts, business changes, validation and cleanup plan; one approval binds one immutable candidate |
| Completion | Terminal process/request result, failed/warning counts, fresh-export reconciliation and preservation evidence; cleanup or retained-data status |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX_TASK_RESULT | step | 6 | execution_gate | success->IEX_TASK_DONE;failure->IEX_TASK_RETURN_ISSUES | IEX_TASK_DESIGN | stop | After all exact task checks and active core governance |
| IEX_TASK_DONE | terminal | 7 | terminal | none | IEX_TASK_RESULT | stop | All reached task checks satisfied; this terminal does not authorize a Fusion write |
| IEX_TASK_RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Any blocking issue; return exact evidence and question |

## Reviewed source register

| Source ID | Title | Exact Source | Authority | Release |
|---|---|---|---|---|
| SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105 | Controlled optional-create persisted observation | Native Tester verified run; Core request 193301; FSM request 193303; fresh export 193304; immutable evidence pins retained in the authoring source register | Exact values/context and preservation observed; no general default, cleanup or other-release inference | CPTCXCSQY-PKCE / 11.13.27.01.0 |
| SRC-CATALOG-HIERARCHY | Effective hierarchy catalog | knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json | Task placements and cross-listing authority. | 46d4fb8663bfad90942d0670f8db4a18657f12a7 |
| SRC-CATALOG-TASKS | Effective task master | knowledge/setup-task-catalog/effective/setupTasksAll.json | Task identity and catalog flags. | 46d4fb8663bfad90942d0670f8db4a18657f12a7 |
| SRC-FSM-PACKAGE | Same-task export/template/metadata/results | Exact-task export/template ASM_SETUP_CSV_METADATA.xml; obtain fresh through shared.setup-export.task-level-export | Package members, fields, keys, nodes and process evidence. | 11.13.27.01.0 |
| SRC-CODE-SERVICE | StrategyTaskServiceAM.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/strategyTaskService/applicationModule/StrategyTaskServiceAM.xml | Migration root and translation view usage/link registration. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-IMPORT | StrategyTaskServiceAMImpl.java | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/strategyTaskService/applicationModule/StrategyTaskServiceAMImpl.java | Actual import hook calls updatePrimaryKeysInXML with AltKey,false then readXML(-1,true,true); helper internals unavailable. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-IMPORT-VO | StrategyWorkItemVO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/strategyTaskService/view/StrategyWorkItemVO.xml | Imported root fields, AltKey Name, hidden primary key, audit updateability and EO mapping. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-EO | StrategyWorkItemEO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/model/entity/StrategyWorkItemEO.xml | Root EO requiredness, lengths, unique Name, nonnegative waits and DB mapping. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-BCS | StrategyWorkItemEO.bcs | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/model/entity/StrategyWorkItemEO.bcs | Transaction-level execution-condition validation expressions only. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-TL-VO | StrategyWorkItemTranslationVO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/strategyTaskService/view/StrategyWorkItemTranslationVO.xml | Translation fields and hidden parent key; package dependency. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-TL-EO | StrategyWorkItemTranslationEO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/model/entity/StrategyWorkItemTranslationEO.xml | Translation keys, lengths and not-null fields. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-UI-VO | StrategyWorkItemVO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/uiModel/view/StrategyWorkItemVO.xml | UI defaults, ListBindings and ViewAccessors; no import-default inference. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-UI-AM | StrategyWorkItemAM.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/uiModel/applicationModule/StrategyWorkItemAM.xml | UI view usage registration. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-UI-IMPL | StrategyWorkItemAMImpl.java | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/uiModel/applicationModule/StrategyWorkItemAMImpl.java | UI initialization and task flow implementation; separate from FSM import. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-UI-PAGE | StrategySetupConfigSearch.jsff | fin/components/receivables/iex/strategySetup/ui/public_html/oracle/apps/financials/collections/strategySetup/ui/page/StrategySetupConfigSearch.jsff | Create/edit labels, bindings and control conditions. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-UI-BINDINGS | StrategySetupConfigSearchPageDef.xml | fin/components/receivables/iex/strategySetup/ui/adfmsrc/oracle/apps/financials/collections/strategySetup/ui/page/StrategySetupConfigSearchPageDef.xml | UI iterator and data control mapping. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-UI-BEAN | StrategySetupBean.java | fin/components/receivables/iex/strategySetup/ui/src/oracle/apps/financials/collections/strategySetup/ui/bean/StrategySetupBean.java | UI action handlers; no inference that physical delete is an FSM operation. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-CATEGORY | CategoryTypeLookupVO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/uiModel/view/CategoryTypeLookupVO.xml | Category/work-type CASE mapping in UI lookup query. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-WORKTYPE | CollLookupWorkTypeVO.xml | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/uiModel/view/CollLookupWorkTypeVO.xml | Enabled/date-active and external feature filtering of work type lookup. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-LOOKUP | CollLookupVO.xml | fin/components/receivables/iex/shared/model/src/oracle/apps/financials/collections/shared/model/view/CollLookupVO.xml | Lookup type code/meaning query; configured values require environment verification. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-DUNNING | DunningTemplateVOImpl.java | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/uiModel/view/DunningTemplateVOImpl.java | Programmatic BI Publisher getReportDefinition/getTemplateIds lookup. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-BO | SetupBusinessObjectSD.xml | fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml | Exact BO service, export file and root node registration. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-TASK | SetupTaskSD.xml | fin/fun/db/data/FinFunShared/SetupTaskSD.xml | Exact FSM task identity and strategy task flow. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-TASKBO | SetupTaskBusinessObjectSD.xml | fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml | Exact FSM task-to-BO mapping. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-CODE-SEEDS | IexLookupTypeSD.xml | IexLookupTypeSD.xml | Seed lookup definitions; U-configurable seeds are not a closed environment domain. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |
| SRC-HELP-INDEX | Financials latest public documentation index | https://docs.oracle.com/en/cloud/saas/financials/26d/index.html | Latest unversioned index redirected to26d; target environment is27A, so public semantics require target reconciliation. | 26D |
| SRC-HELP-CREATE | Create a Task | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/create-a-task.html | Task setup UI/business concepts; no FSM field import acceptance proof. | 26D |
| SRC-HELP-STRATEGIES | Collections Strategies | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/collections-strategies.html | Strategy concepts and task relationships. | 26D |
| SRC-HELP-PROCESS | Processing Strategies | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/processing-strategies.html | Runtime processing states are distinct from setup lifecycle. | 26D |
| SRC-HELP-STRATEGY-CREATE | Create a Collections Strategy | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/create-a-collections-strategy.html | Adjacent strategy prerequisites only, not this task CSV contract. | 26D |
| SRC-HELP-TASK | Collections Task | https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/collections-task.html | External task prerequisites and manual task escalation context. | 26D |
| SRC-UI-CREATE | Exact target task Create dialog; cancelled without saving | project/collections-strategy-tasks-fscr-authoring/artifacts/ui-evidence/create-dialog.txt | Visible defaults, required indicators and labels only; no create/import executed. HTML option values are ADF indexes, never package codes. | CPTCXCSQY-PKCE / 11.13.27.01.0 |
| SRC-FSM-PLATFORM-INDEX | Applications Common26D latest public index | https://docs.oracle.com/en/cloud/saas/applications-common/26d/index.html | Unversioned index redirected to26D; target27A live compatibility remains to be tested. | 26D |
| SRC-FSM-CSV-CONTRACT | Export and Import CSV File Packages | https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html | CSV task import permits new/modified setup, requires exact package format and all CSV members; no task-specific defaults or field mutability inferred. | 26D |
| SRC-FSM-UPDATE-RULES | Key Information About Setup Data Export and Import Processes | https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html | Platform-level record creation/update and omitted-record preservation; not blank-field semantics, helper flag meanings or independently qualified live task behavior. | 26D |
| SRC-CODE-TRANSLATION-LINK | Root-to-translation view link | fin/components/receivables/iex/strategySetup/model/src/oracle/apps/financials/collections/strategySetup/strategyTaskService/view/link/StrategyWorkItemVOToStrategyWorkItemTranslationVO.xml | Root-to-child association uses WorkItemTempId. Root registered migration node and read-only collection accessor define the dependent traversal boundary; no independent translation business action inferred. | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 |

## Optional create contract

An optional-create release mismatch or explicitly blank optional value stops offline preparation. Missing unit or TemplateName target evidence still requires bounded clarification. FulfilTempId/FulfilTempName cannot bypass the create allowlist through an update override. Source-backed offline preparation on 11.13.27.01.0 is not live qualification; do not report a persisted create before terminal success and fresh-export reconciliation.

## Correspondence binding scope

Report missing target TemplateName/reportContext evidence for the correspondence path rather than a blanket FulfilTemp* blocker. Explicit unqualified FulfilTemp* writes remain rejected and must not be silently replaced. The documented correspondence create has successful controlled persistence evidence on 11.13.27.01.0 (SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105). Other values/operations/releases and the full campaign remain separate qualifications.
