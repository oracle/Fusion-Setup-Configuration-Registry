---
skill_id: "erp.financials.collections.manage-dunning-configurations"
name: "Manage Dunning Configurations Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Dunning Configurations under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_DUNNING_CONFIGURATIONS"
task_name: "Manage Dunning Configurations"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.collections"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-dunning-configurations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-dunning-configurations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Source-backed offline Create/Update preparation; live release qualification pending"
side_effects:
  - "Reads explicitly selected local Dunning packages using task-local bounded FSM handling, following the Collections sibling adapter path."
  - "Creates fresh inspection reports through the Collections guarded project-output workflow."
required_privileges: []
---

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_DUNNING_PLAN::Name, IEX_DUNNING_PLAN::Description, IEX_DUNNING_PLAN::StartDate, IEX_DUNNING_PLAN::EndDate, IEX_DUNNING_PLAN::EnabledFlag, IEX_DUNNING_PLAN::DunningLevel, IEX_DUNNING_PLAN::AgedStagedFlag, IEX_DUNNING_PLAN::IncludeCurrent, IEX_DUNNING_PLAN::IncludeDisputed, IEX_DUNNING_PLAN::IncludeTrxCopy, IEX_DUNNING_PLAN::IncludeCreditMemo, IEX_DUNNING_PLAN::BucketName, IEX_DUNNING_PLAN::SetCode, IEX_DUN_CONF_DETAIL::IEX_DUNNING_PLAN.Name, IEX_DUN_CONF_DETAIL::StageNumber, IEX_DUN_CONF_DETAIL::BucketSequenceNum, IEX_DUN_CONF_DETAIL::BucketName, IEX_DUN_CONF_DETAIL::SetCode, IEX_DUN_CONF_DETAIL::XdoTemplateId, IEX_DUN_CONF_DETAIL::CallbackFlag, IEX_DUN_CONF_DETAIL::CallbackDays, IEX_DUN_CONF_DETAIL::WaitDays, IEX_DUN_CONF_DETAIL::TemplateName, IEX_DUNNING_PLAN_TRANSLATION::IEX_DUNNING_PLAN.Name, IEX_DUNNING_PLAN_TRANSLATION::Name, IEX_DUNNING_PLAN_TRANSLATION::Description, IEX_DUNNING_PLAN_TRANSLATION::Language, IEX_DUNNING_PLAN_TRANSLATION::SourceLang -->
<!-- fscr-update-fields: IEX_DUNNING_PLAN::Description, IEX_DUNNING_PLAN::StartDate, IEX_DUNNING_PLAN::EndDate, IEX_DUNNING_PLAN::EnabledFlag, IEX_DUNNING_PLAN::DunningLevel, IEX_DUNNING_PLAN::AgedStagedFlag, IEX_DUNNING_PLAN::IncludeCurrent, IEX_DUNNING_PLAN::IncludeDisputed, IEX_DUNNING_PLAN::IncludeCreditMemo, IEX_DUNNING_PLAN::BucketName, IEX_DUNNING_PLAN::SetCode, IEX_DUN_CONF_DETAIL::XdoTemplateId, IEX_DUN_CONF_DETAIL::CallbackFlag, IEX_DUN_CONF_DETAIL::CallbackDays, IEX_DUN_CONF_DETAIL::WaitDays, IEX_DUN_CONF_DETAIL::TemplateName, IEX_DUNNING_PLAN_TRANSLATION::Name, IEX_DUNNING_PLAN_TRANSLATION::Description, IEX_DUNNING_PLAN_TRANSLATION::SourceLang, IEX_DUNNING_PLAN::IncludeTrxCopy -->

# Manage Dunning Configurations

## Purpose

Use this skill to prepare, validate and review Create/Update setup changes for
the exact Dunning FSM task. The adapter is offline. Run Book and Core Data Loader
own environment validation, immutable preview, approval, submission and native
result verification. Source-backed preparation does not certify a live release.

## Source-Backed Task Behavior

- Match plans by exact Name alone. SetCode is reference context, not an additional plan-name key. Never rename, reparent or edit system history through an ordinary update.
- Preserve every unspecified field, detail and translation in the selected aggregate and reconcile all baseline business rows. Do not import unrelated complete task data for a selected-plan change.
- Support source-backed Create/Update preparation with the field dispositions in references/field-operation-contracts.json. An excluded field remains explicitly unsupported as caller input or evidence-unresolved; it is never silently treated as a product-wide prohibition.
- Require explicit create methodology, enabled intent and reference set. Aged context, staged wait/stage values and enabled-plan detail requirements follow the owning input/reference contracts; no stage, callback-day or enablement default is invented.
- Reuse only an independently observed TemplateName/XdoTemplateId pair. New mappings require owning asset evidence; no numeric ID is derived, hashed, enumerated or defaulted.
- Supply Language and SourceLang independently. Explicit SourceLang Update requires an existing same-plan language row, explicit Name/Description intent and an immutable provenance notice. Do not infer translated text; preserve unchanged rows and verify the complete aggregate. No locale default, equality assumption or languageTag substitution is made.
- Offer exact informed application-validation acceptance only for eligible evidence-unresolved update fields. It cannot bypass identity, audit, ownership, known-invalid values, reference identity, native validation or candidate-specific import approval.
- Treat the staged detail SetCode as an import context whose export projection may be blank because the source VO joins it through optional aging context. Compare the source-backed staged identity and retain a projection-comparison record; do not claim this independently verifies hidden detail SetId.
- Require separate live qualification, fresh target/actor context, exact native approval, terminal native results and fresh readback before reporting a successful import. Do not execute correspondence, invent physical deletion or retry an uncertain mutation automatically.
- For the IncludeTrxCopy plan field, honor supplied strings exactly and represent explicit null as a blank cell; do not default N. Omitted Create stays blank and omitted Update preserves the existing value. For invoice-copy requests, use the native attachment contract in references/native-operation-contracts.md: the inspected delivery query uses the setup questionnaire threshold and existing printed invoice copies, not the plan IncludeTrxCopy flag. Do not infer a new flag code, change prerequisite setup implicitly or claim delivery from a plan update.
- Support explicit edits to an existing detail's template pair, wait days and callback settings through the nested FSM Update path, preserving its exact portable identity and every unspecified row/value. Require observed template identity and the existing complete-pair callback rules. This is separate from native root updateDunningPlan and identity-changing context migration; keep the latter guard until old/new matching and lifecycle behavior are established. See references/native-operation-contracts.md for the existing-detail edit contract.
- Recognize native deleteDunningPlan and the UI seeded-record guard without adding Delete to this CSV adapter. Require an established governed route with identity, eligibility, cleanup, recovery and exact approval contracts before enabling that lifecycle.

Read [Native Dunning operation contracts](references/native-operation-contracts.md) for invoice attachments, context migration or Delete. These native capabilities do not extend the declared CSV lifecycle or field allowlists.

## Workflow

1. Use the parent Collections skill and active implementation router/Run Book to select the exact task and existing project.
2. Obtain the applicable same-target current-data and empty-template exports through the approved shared export workflow; bind source identity and actual release separately from the requested release.
3. Read the six task resources and normalize explicit operations. Preserve the original customer request. Resolve only applicable dependencies, disclose exact missing facts and retain eligible update uncertainty in the immutable preview.
4. Prepare and validate the selected aggregate; check determinism and preservation. Offline PASS means artifact checks passed, not import approval or persisted state.
5. Use the active Run Book/Core Data Loader workflow only after its target, identity, validation, preview and approval gates pass. New or changed inputs require fresh validation/approval. No direct Fusion import executor is supplied.
6. Verify terminal native results and a fresh exact-task export. Reverse-update construction is limited to qualified changed fields and refuses selected-aggregate drift; it is a new proposal requiring its own review/approval. Create removal is not inferred.

## Offline package boundaries

Offline preparation follows the self-contained Collections sibling adapter path.
Packages permit exact task members, UTF-8 CSV, and stored/deflated ZIP entries;
limits are 10 MiB per member, 100 MiB per archive/expanded total, and compression
ratio 100. Sources must remain canonical single-link files and unchanged during
reading. This does not provide a live import executor.
Already-satisfied updates produce `NO_OP` with no candidate archive. In a mixed
request they remain unchanged while requested changes are prepared. Candidate
rows use stable portable-key ordering, including bulk Create/Update requests.

## Required Collections consumer boundary

The declared Collections parent supplies ../scripts/consumer_security.py and
../scripts/consumer_security_support/. Missing or linked dependencies stop work.
Use scripts/guarded_fsm_adapter.py --project-id <project_id> -- <adapter arguments>
for manifest, normalize, build, validate, determinism, rollback and reconcile.
Source files must be canonical single-link regular files; fresh outputs stay in
pinned project artifact/export directories. The underlying task module is the
offline implementation, not an alternate customer workflow.

After normal routing and governing approval, the task-bound guarded exporter and
guarded Data Loader wrappers require --expected-username <selected-account> and
the exact task/project context. They preserve the public Core identity check,
Task Hook and exact-artifact approval. No CLI token, unrestricted fallback,
private Core import or task-local authentication/transport service is provided.

Core owns token caching. Effective-actor cache isolation remains a separately
owned Core dependency; these task guards do not establish a global cache guarantee.

## Conditional limits

Explicit unresolved Create fields stop only their affected request. Eligible
unresolved Update fields require the exact informed-acceptance contract and
preview warning. Route, locale, key and audit boundaries cannot use that option.
New template mappings or unobserved language codes need owning evidence before
packaging. Target reference availability and deployed-release parity have not
been verified by the offline adapter. Customer use does not require noship files.

## Program audit metadata

ProgramUpdateDate is not a business-editable field. Reject an explicit Create or Update value and any attempt to authorize it through evidence-unresolved acceptance. Preserve existing transport values and leave new-row cells blank for the native service. Source: DUN-SRC-FOLLOWUP-IEX_DUNNING_PLANS_B, PROGRAM_UPDATE_DATE definition, and DUN-SRC-PLAN-IMPL. Other field-specific governed validation remains unchanged.

## Conditional context and translated-name updates

Writable plan context resolved by importData before readXML and matched by the unchanged Name alternate key. Offline Update is limited to a plan with no existing details; carry existing translations unchanged. Existing detail context migrations require a separately evidenced child lifecycle and remain blocked. Do not infer target reference existence or perform child deletion/rekeying.

Writable TL text with unchanged parent Name and Language key. Update only a non-session-language Name after explicit descriptionLanguage selects a baseline translation whose Name equals the parent Name. Preserve the selected-language name, parent identity, SourceLang, all other translations and children. Session-language rename remains forbidden; target locale and native uniqueness validation remain required.

## Callback assignment compatibility

Conditional Update: require both explicit fields. Y/7 and N/blank are invariant under either order of the reviewed flag/day setters and need no uncertainty override. Other explicit pairs retain exact informed acceptance of the unresolved XML assignment effect, immutable warning, native validation and separate candidate approval. Never insert 7 or clear a requested value as a default; positive-day and value-domain checks still apply.

Source: DUN-SRC-DETAIL-IMPL, setCallbackFlag and setCallbackDays. The flag setter maps Y to 7 and every other value to null; the day setter assigns its argument. The allowed fixed points therefore have the same final state under both orders. This proves only the explicit pair construction, not a general XML assignment order or a live result.

## Reviewed native contracts

See [Dunning contract review](references/dunning-contract-review.md) for the six source-backed dispositions and trusted Fusion library boundary. The task-relative reference is `references/dunning-contract-review.md`.

DunningLevel is an optional literal native string, maximum 30 characters, preserved verbatim for Create/Update with an immutable transport-only notice; omission remains blank/preserved under the existing aggregate rules. It is not the effective Customer/Account/Site selector in the inspected Dunning generation paths. IncludeTrxCopy preserves supplied native strings and explicit null/blank without a default; omission is blank on Create and preserved on Update. Its immutable notice separates literal transport from invoice delivery. Existing length, key, audit, reference, aggregate and exact native approval controls remain unchanged.

## Plan DunningLevel ownership

DunningLevel is an optional literal native string, maximum 30 characters, preserved verbatim for Create/Update with an immutable transport-only notice; omission remains blank/preserved under the existing aggregate rules. It is not the effective Customer/Account/Site selector in the inspected Dunning generation paths. IncludeTrxCopy preserves supplied native strings and explicit null/blank without a default; omission is blank on Create and preserved on Update. Its immutable notice separates literal transport from invoice delivery. Existing length, key, audit, reference, aggregate and exact native approval controls remain unchanged. For the concrete writer, lookup and consumer trace, see [DunningLevel source contract](references/dunning-level-source-contract.md). Do not automatically map the business words Customer, Account, Site, Bill-to or Delinquency into a plan field. Clarify a request to change the effective business level and route it to the owning customer/preference configuration. No preference mutation is performed by this task.

## Explicit source-language provenance update

Explicit provenance Update of an existing translation, with unchanged parent/Language key. Supply intended Name and Description explicitly, even when unchanged; select SourceLang from an existing language row in the same plan. Do not infer translation, text propagation or locale mapping. Exact immutable notice, full-aggregate reconciliation and separately approved reverse update are required. This is offline preparation support, not native persistence qualification. See [source review and remaining native contracts](references/four-gap-resolution.md).

## IncludeTrxCopy input preservation

Nullable native String transport, maximum 10 characters. Preserve every supplied string verbatim without an enum, trimming, Boolean mapping or default N. Explicit null or blank requests a blank CSV cell; omission leaves a new Create cell blank and preserves the existing value on Update. Require the immutable literal-value notice. Native persistence/clearing and invoice delivery need independent verification; this is not a business-code or delivery guarantee. The inspected UI model declares no default for this attribute and its setter assigns the supplied string. The N in shipped plan seeds is not a UI creation default. The UI screen has no inspected input for this field; this parity is with the model contract, not live UI qualification.
