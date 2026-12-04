# Dunning design enforcement

Execution-blocked static task guidance. Field, dependency and execution holds remain. Compiler completeness does not qualify candidate preparation or import.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and intended change | Resolve exact selected task, target plan and operation. |
| 2 | Source and prerequisite readiness | Use canonical field and reference contracts; preserve known blockers. |
| 3 | Design and execution boundary | Remain blocked until a separately qualified implementation and the active core workflow satisfy all hard controls. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any create/update request | Blocker |  | Task-specific matching, selected field operation or transport implementation of preservation/clear requirements is unqualified | Qualify exact task field/operation dispositions and transport outcomes; trust platform helper implementation without requiring definition review; preserve both operations as intended scope | No guessed fix |
| Detail/translation rows omitted from business input | Blocker |  | Candidate drops, replaces or changes an omitted row without separate explicit intent | Preserve omitted rows and reconcile them against the fresh baseline/read-back | No implicit deletion |
| Explicit blank business field | Blocker |  | Clear would violate requiredness, identity/key, history ownership, type or operation eligibility | Keep the clear request explicit and report its validation error; never silently ignore it or supply a default | Only a validated, qualified clear |
| EnabledFlag requested Y | Blocker |  | The bound source validator reports zero in-range detail rows for EnabledFlag Y; generic FSM invocation and transport behavior remain unqualified | Establish exact selected detail scope using DunningPlanEO.validateDunningPlanEO and DUN-SRC-FUP-PLAN. Do not infer complete rowset coverage from a partial package or invent additional stage-count rules | Only through a reviewed, qualified business change; existing operation holds remain |
| Route change or parent rename | Blocker |  | Requested identity consequences or child/reference revalidation are unqualified | Retain the requested intent and obtain exact behavior evidence before candidate construction | No implicit conversion |
| Bulk or mixed intent | Blocker |  | Supported operation/field scope or any selected row remains unresolved | Complete all-row preflight before a candidate; do not claim transactional rollback from preflight atomicity | No partial automatic submission |
| Seeded/shared or physical deletion request | Blocker |  | Requested FSM lifecycle action, seeded/shared change or operational-history treatment lacks a qualified contract | UI seeded-delete protection does not prove an FSM delete channel or a general seeded-update ban. No physical deletion declared supported | No |
| Plan and selected detail set reference | Blocker | resolve_dunning_reference_set | Required set dependency evidence is incomplete | Use the owning reference contract; source mechanism is separate from actual target values | No invented lookup or ID |
| Aged bucket and line reference | Blocker | resolve_dunning_aging_context | Required aging dependency evidence is incomplete | Verify parent/detail scope and eligibility through the owning contract | No invented lookup or ID |
| Selected plan methodology | Blocker | verify_dunning_methodology | Required methodology evidence is incomplete | Verify the exact code and applicable target/import contract | No invented lookup or ID |
| Selected detail letter | Blocker | verify_dunning_template_asset | Required template/numeric identity evidence is incomplete | Apply the independent template-name/numeric-ID contract | No invented lookup or ID |
| Selected translation | Blocker | verify_dunning_translation_language | Required translation reference/write evidence is incomplete | Verify independent codes and retain the operation/preservation hold | No invented lookup or ID |
| Selected bound switch | Blocker | verify_dunning_switch_values | Required field-specific switch evidence is incomplete | Use the actual lookup/list binding; keep IncludeTrxCopy separately unqualified | No invented lookup or ID |
| Correspondence outcome request | Blocker |  | Setup validation does not prove treatment selection, letter generation, child output, channel acceptance or recipient outcome | Qualify operational stages separately; no process or delivery action is authorized by this static draft | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_dunning_reference_set | Plan and selected details | Exact header/detail SetCode, selected context, owning resolution evidence and environment/time; no guessed SetId or implicit child-set fill | ora_reference_lookups.md |
| resolve_dunning_aging_context | Aged route | Parent SetCode/BucketName and each detail SetCode/BucketName/BucketSequenceNum, resolved ownership and eligibility evidence; cross-set behavior remains a separate hold | ora_reference_lookups.md |
| verify_dunning_methodology | Selected plan | Exact AgedStagedFlag and its IEX_AGED_STAGED binding, code/label, current enabled/effective evidence and operation-specific import contract | ora_reference_lookups.md |
| verify_dunning_template_asset | Selected detail | Exact report path and TemplateName, independent verified numeric pair or qualified omission, applicable layout/locale and operation; exported examples do not establish a new mapping | ora_reference_lookups.md |
| verify_dunning_translation_language | Translations selected | Exact parent link, distinct Language/SourceLang codes, unique installed/active matches and operation-specific write/omission/preservation evidence | ora_reference_lookups.md |
| verify_dunning_switch_values | Selected bound switch | Exact field/code and its actual lookup or fixed list, current effective eligibility where applicable and import contract; IncludeTrxCopy stays separately unqualified | ora_reference_lookups.md |

The lookup table specifies required evidence, not satisfied dependencies or an
operational resolver. All six dependency holds remain in force. Resolve missing,
ambiguous or stale evidence through the owning contract before preparation.

## Import identity and preservation boundary

The reviewed import hook calls updatePrimaryKeysInXML with the root VO AltKey
and false, then the detail VO AltKey and true. The root ViewKey maps to the
Name-only DunningPlanEONameKey. The detail ViewKey maps to its EO AltKey of
StageNumber, DunningPlanId and AgingBucketLineId, in that order. Preserve those
source identities; SetCode scopes prerequisite resolution, not an additional
plan-name key. Do not interpret key declarations as permission to rename,
reparent or change a stage/aging-line key through an ordinary field update.

The hook resolves references, may remove unresolved input rows with recoverable
errors, delegates readXML and conditionally commits at the root AM. Its catch
records a processing error; it contains no explicit rollback call. These source
observations do not qualify transaction atomicity or prove preservation of
omitted rows, explicit clears, audit transport or translations. Require exact
field/operation evidence and full requested/untouched-row reconciliation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.DESIGN | step | 50 | design_enforcement | accepted->DUN.EXECUTION_BOUNDARY;blocked->DUN.RETURN_ISSUES | DUN.DEFAULTS | stop | Selected Dunning task |

## Evidence

| Source ID | Location / revision | Supported claim |
|---|---|---|
| DUN-SRC-AMIMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |
| DUN-SRC-DUNNINGPLANEO | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanEO.xml | Entity metadata declares Name-only uniqueness, aged-bucket validation and enabled-plan detail validation callback. Annotation precision is not an import contract or a proven byte/character limit. |
| DUN-SRC-UI-BEAN | fusionapps/fin/components/receivables/iex/correspondence/ui/src/oracle/apps/financials/collections/correspondence/ui/bean/SearchPanelBean.java (logical view read; 261119.0600.S) | detailCreateActionListener creates/inserts UI row; UI processDelete refuses SEED_DATA_FROM_APPLICATION-created plans. This does not establish FSM delete support or a general seeded-update restriction. |
| DUN-DOC-OVERVIEW | https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/overview-of-dunning.html | Correspondence requires contact/address, template, notice, delivery method and BI Publisher readiness; these remain outside this exact FSM setup import. |
| DUN-DOC-TASK-STATUS | https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/collections-task.html | An open automatic Dunning Letters strategy task can mean Send Dunning Letters is already scheduled; cancelling the task does not stop letter sending. Do not use task cancellation as delivery cleanup. |

Source code evidence is scoped to FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, label 261119.0600.S where stated. Deployed-source and target-release parity remain unverified. A source link is a navigation pointer, not proof of a fresh search.

<!-- E2E-DISCOVERY:DUN-QUAL-PRESERVATION-003 -->
## Selected aggregate and whole-task verification

Do not use a populated whole-task export as an automatic import payload for a selected plan change. Qualify the intended parent scope and its required child/translation inclusion, preserve fresh audit inputs, and reconcile the whole-task baseline including excluded parent groups. The observed complete aged aggregate restoration preserved excluded groups, but this does not prove arbitrary child omission/deletion, unchanged native target audit values, other operations or cross-release behavior. Exact bucket names and same-set/line keys are significant; do not normalize whitespace or invent a cross-set fallback.
