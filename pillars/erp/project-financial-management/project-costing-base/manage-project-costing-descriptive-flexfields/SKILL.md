---
skill_id: "erp.project-financial-management.project-costing-base.manage-project-costing-descriptive-flexfields"
name: "Manage Project Costing Descriptive Flexfields Setup Task Guidance"
description: "Inspects Project Costing DFF configuration, validates customer-field plans, and delegates approved nonproduction FSM tests and separately approved exact-target API deployment to shared services."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJC_MANAGE_PROJECT_COSTING_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Project Costing Descriptive Flexfields"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.4.19"
inputs:
  - "target_environment_and_requested_operation"
  - "project_context"
  - "exact_application_and_flexfield_identity"
  - "branch_and_explicit_field_presence"
  - "current_task_template_and_verified_baseline"
  - "conditional_reference_and_registration_evidence"
outputs:
  - "read_only_current_configuration_and_difference_plan"
  - "field_default_dependency_validation_results"
  - "route_hold_and_safe_resume_status"
  - "stage_specific_configuration_and_deployment_receipts"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.rest-api-client"
  - "erp.project-financial-management.project-costing-base.manage-project-costing-value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.apps-common.value-sets"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.apps-common.value-sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-costing-descriptive-flexfields/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-costing-descriptive-flexfields/current/"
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
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Reads exact-owner PJC DFF definition/context/segment metadata through the task-owned lookup procedure and existing public REST-client workflow when assignment verification is selected."
  - "Creates local plans and read-only export jobs; an explicitly approved nonproduction FSM test writes the requested supported DFF configuration and may trigger broader automatic deployment."
  - "A separately approved common DFF deployment API call targets the confirmed application/code pair under the user-confirmed contract. Runtime transaction writes require a separately declared API adapter."
required_privileges:
  - "Authorized setup-task read/export access for the selected target."
  - "For selected writes, authorized FSM setup import or DFF deployment access; verify effective privileges through the owning shared service before submission."
---

# Manage Project Costing Descriptive Flexfields

Reviewers: Project Costing functional SME and flexfield platform owner.

## Purpose and Supported Scope

Inspect current eligible Project Costing descriptive flexfields, validate supplied parent/context/segment/label/validator changes and prepare a difference plan. Application PJC is the task scope. Resolve ApplicationId and DescriptiveFlexfieldCode from the selected registration; the task seed or an example ID is not a replacement.

FSCR uses the shared Data Loader FSM route for configuration and the common DFF REST deployment/status route. Browser/UI configuration, deployment and transaction mutations are not selected. Standalone API deployment follows the user-confirmed exact application/code targeting contract used by the Project Control and Project Standard Cost Collection DFF skills. Record api_target_scope_source=user_confirmation; this is contract evidence, not independent implementation verification or a live deployment receipt. Resolve the exact registered owner, independently verify configured state, reconcile uncertain prior operations, verify privileges and obtain the common workflow's exact environment/endpoint/payload approval immediately before POST. Complete environment or cross-enterprise inventory is not an API-only prerequisite. Preserve observed target conflicts and failed reads as blockers; confirmation cannot override them. Keep FSM import-triggered automatic redeployment separate under the Controlled FSM/API Test Contract.

### Parameter validation stages

Direct PARAMETER defaults and parameter-based derivation accept the exact
intended native parameter code. Automatic parameter discovery or business-alias
resolution is not supported; hold an ambiguous or unspecified code rather than
guess. Preserve the exact requested code and verified owner/storage binding.
Current existence, enabled state and compatibility are adjudicated by Fusion's
native DFF validators during the approved FSM import, not by Data Loader's local
ZIP checks. Follow Native Parameter Validation in ora_reference_lookups.md.
Record parameter_registration_status=pending_fsm_validation before import;
never describe it as a verified reference or a passed native validation then.
No browser, parameter-definition REST reader or owner-supplied capture is
required by this route. Failed/partial imports require reconciliation and fresh
readback; no automatic retry or atomic-rollback claim is permitted.

### Checksum-only preparation

FSM upload/import and standalone API deployment have separate operation-specific checks. An unresolved selected operation remains held. Neither hold prohibits
declared read-only exports, reference verification, local native package assembly,
schema validation or checksum review. When the requester stops at FSM checksum,
continue those preparatory steps after their own identity, column, value-set,
presence and package-contract checks pass. Mark the artifact
`configuration_submitted=false`, `deployment_scope_verified=false` and
`submission_ready=false`; disclose any actual unresolved operation prerequisite in its preview.
Do not invoke import validation that uploads or submits to Fusion as a local check.

Native archive inspection establishes exported configuration only. It does not establish complete registration, unused registered storage or deployment scope; unavailable evidence is not a finding that configuration is invalid. Resolve preparatory evidence through declared owning-task exports and
registration evidence; record provenance, freshness and excluded/protected-row
coverage. If those sources cannot establish a necessary prerequisite, report
that exact gap as a preparation blocker. No column or value set may be guessed.

Root registration/storage creation, EFF page/category design, transaction data loading, deletion through omitted CSV rows, and sandbox publishing are outside this skill. Global, discriminator and ordinary context-sensitive branches remain separate. Coordinate overlap with the dedicated standard cost-collection task so the same change is owned once.

The existing Apps Common dependency is consumed unchanged. This skill supplies
fully resolved PJC-specific defaults and additional safety preconditions before
handoff; it does not replace or bypass Common validation. If an unchanged Common
rule conflicts with the required type/control or lacks a needed execution
contract, hold that affected branch and report the dependency-owner issue. Do
not edit Common files or claim that a task-local rule repairs the dependency.

## Read Order

1. This manifest's Task Rule Execution Contract.
2. This task manifest and ora-resource/ora_rule_registry.json.
3. The current exact-task registry graph validated under the Task Rule Execution Contract. For a selected FSM import, consume Data Loader Task Hook's exact-task plan; targeted API/read branches retain their existing owning workflow without a Data Loader prerequisite.
4. ora_input_validation.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_dependency_readiness.md, ora_design_enforcement.md and ora_error_handling.md in ora-resource/.
5. core/runbook/SKILL.md and shared/setup-export/task-level-export/SKILL.md before their selected read-only operation.

6. The existing core/fusion-api/rest-api-client workflow before the task-owned PJC Definition Read Procedure. Read core/fusion-api/apps-common/descriptive-flexfields for its unchanged FSM handoff and deployment/status workflows; apply that owner before deployment execution.

## Customer Field Configuration

The parent definition is the first layer. Its Name, Description and Delimiter
are not customer fields. Configure customer fields as global segments or as
segments of an exact existing/new user context. The context discriminator
selects context and is not a customer segment. Keep these three native branches
separate when inspecting rows, allocating columns or preparing differences.

Definition setup and deployment are this skill's delivery scope.
For a new field, collect the customer's business intent before demanding
technical references: field name/prompt, global versus conditional visibility, allowed values and
required/default behavior. Derive exact registration and native keys from
verified evidence. Reporting, search and business-object service exposure are
separate conditional requirements, not implicit consequences of deployment.

For Project Allocation Rule, the public storage mapping identifies
PJC_ALLOC_RULES_ALL and PJC_ALLOC_RULES_DESC_FLEX: ATTRIBUTE_CATEGORY stores
context and ATTRIBUTE1 through ATTRIBUTE15 store character segment values.
Each segment storage column is VARCHAR2(150); the context column is
VARCHAR2(30). These are storage limits, not a reservation of any column for a
new customer field. Verify current registered column eligibility and existing
assignments; do not infer a number/date column or an available ATTRIBUTE1.
Other PJC flexfields require their own mapping and constraints.

Use this skill's Native ZIP Inspection procedure after the exact task export to
return parent, contexts, discriminator, global segments and context-sensitive
segments separately. The export's absence of custom segments must not count
the reserved Context Segment as a customer field, or prove that excluded or
protected configuration is absent. Registration, value-set compatibility and
deployment scope are separate checks.

## Current Assignment Verification

Before suggesting or validating a new storage column, execute
find_costing_flexfield_assignments from the task-owned lookup contract. Resolve
the requested DFF to its exact application/code identity, read all owner-linked
contexts and segments, and reconcile assignments with the native baseline.
Do not filter protected or disabled rows; each returned mapping remains occupied.
Protection is inspected at its actual parent/context level. A separate
protected-only discovery query is unnecessary for normal task execution.

A scoped, release-bound confirmation can make protected-context testing Not
Applicable for the confirmed PJC scope; retain its provenance only in the private
project decision record. It is not a permanent product invariant or complete
assignment-visibility proof. Unexpected protection or a scope/release change
requires requalification before allocation. Registration, value-set compatibility,
source conflicts, full returned paging and remaining coverage gates still apply.

## Task Rule Execution Contract

For native imports, hand the reviewed package, exact task and target, requested changes, validation findings and supporting evidence to `core.data-loader`. Use its documented workflow; Data Loader owns validation, preview, approval, artifact integrity, submission and status. This skill retains its domain rules and the separate Apps Common deployment route and gates.

Before the start node, validate exact task/environment identity, supported
operation and inputs, current registry readiness ready without override, graph
start/terminal nodes, every reachable node/source anchor/resolver, prerequisites
and transition targets against the task's current Markdown. Reject missing,
stale, ambiguous or inconsistent facts; do not repair a graph at runtime or
invent an outcome, resolver or external route.

Start at start_node and follow only transitions for the actual declared
outcome. All comma-separated prerequisites must pass together (AND); they are
not alternatives. Evaluate applies_when before the node and retain any skipped
check with its reason. Apply these action semantics:

| Action | Required behavior |
|---|---|
| validate_input | Check operation-required fields, scope, presence/null intent and supported prepared representation. |
| resolve_dependency | Confirm each applicable prerequisite from its declared current evidence; missing or unsafe evidence follows the declared failure path. |
| reference_lookup | Use only the selected workflow's declared read-only source; apply its exact match/paging/mapping rules and retain provenance. |
| apply_default | Apply a documented default only when its condition holds and the user has not supplied a competing value; preserve existing state as required. |
| design_enforcement | Enforce the task's protection, compatibility and operation restrictions against resolved input/state. |
| error_handler | Classify and retain the failure, partial successes and safe next action; never turn missing evidence into a successful lookup. |
| execution_gate | Check the source-defined preparation handoff; it does not replace the owning executor's later exact-action approval. |
| evaluate_result | Compare the actual evidence with the source-defined expected result and preservation requirements. |
| terminal | Stop at the declared validation outcome; never infer import/deployment success from a ready plan or passed rule path. |

Retain each reached node ID, source file/heading, evidence provenance,
input/default/change facts, declared outcome, failure and skipped-check reason.
Require the selected plan's node/source/resolver facts to match the current
registry and Markdown. Return ordered per-resource validation findings with source,
status, issues and changes to the owning workflow. Preserve blockers and
original external identities for reconciliation. A generic execution guide
does not expand this task's allowed lookups, waiver policy or write routes;
missing readiness is not waived here.

For a selected FSM import only, Data Loader owns source validation, final
immutable artifact preparation, Task Hook preview, approval and one-attempt
submission under its installed 26.10 contract. Other declared API/read/export operations keep
their existing owning workflow and approval gates. Never use a validation
terminal as approval, switch transport after failure or automatically retry an
uncertain write. Retain sanitized diagnostics and resume/reconcile the original
request through its selected route; business completion needs independent
readback of requested and preserved state.

During Task Hook evaluation, apply the [prepared archive ancestry and flag checks](ora-resource/ora_input_validation.md#prepared-archive-ancestry-validation) to the exact Core-prepared ZIP. Bind the outcome to the final archive SHA-256 before returning the design result for preview.

## Native ZIP Inspection Within This Skill

This task carries its native inspection procedure here. It requires no added core script or core documentation change. Use the calling agent's ordinary read-only file tools and Python standard-library zipfile, csv and XML parsing capabilities on the declared completed export. Do not install a parser, create a persistent runtime helper, call Fusion from inspection or write back to the source ZIP. The unchanged Data Loader remains the final immutable-archive validation/execution owner.

1. Bind the completed export receipt's exact task, target, mode, ProcessId and SHA-256 to the downloaded ZIP. Verify CRC/integrity and the thirteen native CSV members declared in this task's Native Package Contract, plus ASM_SETUP_CSV_METADATA.xml. Reject absolute/traversing/symlink/encrypted members, duplicate member basenames, unsupported XML DTD/entity declarations or an unreasonable expanded size before reading. Read bytes in place without extraction; do not accept a filename alone as task identity.
2. Read ASM metadata and require exactly the calling task's ObjectShortName. Read CSV using UTF-8 (allow BOM), comma separation and standard double-quote escaping. Require nonempty unique headers and row widths matching the header. Preserve the source's literal blanks and whitespace. Never treat audit actor/date fields as requested business changes; retain original bytes privately.
3. Select exactly one parent in FND_APP_DESCRIPTIVE_FLEXFIELD.csv using ApplicationId plus DescriptiveFlexfieldCode. Filter every child with its FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId and FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode parent columns. Compare decimal application identities canonically; do not collapse codes or context keys by case. A missing parent means not exported, not unregistered; ambiguity or conflicting duplicate native keys blocks the plan.
4. Keep native branches separate: contexts in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv, discriminator in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv, globals in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv and ordinary segments in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv. Ordinary segments join their ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode to the exact selected context. Global Data Elements and Context Data Element are reserved branches, not normal context rows. Preserve validators, labels and other exported child members under their own keys. Unresolved child links need reconciliation, not guessed creation.
5. For each selected segment, retain exact branch/context/SegmentCode, ColumnName, ValueSetCode and all requested/preserved settings. Duplicate segment keys or column allocations within their applicable scope block; the same ordinary slot in different contexts is not automatically a duplicate. Never count the context discriminator as a customer field. For Standard Cost Collection, existing disabled USER_DEF_ATTRIBUTE placeholders are update candidates only after unused business state is verified; an assigned placeholder is not a free column for a second insertion.
6. Return a private current-state record with source archive hash/task/target/process binding, selected parent and branch-keyed child values, counts, column/value-set assignments and unresolved links. Record configuration_submitted=false. Inspection establishes exported state only. Registered availability, protection/exclusion coverage, value-set compatibility and deployment scope require their separately declared evidence. Do not manufacture verification flags or infer absence from omitted protected rows. Compare this same business projection against an independent post-operation export, preserving all unspecified parent/child values.

## Workflow and Execution Gates

1. Use router/implementation-router/SKILL.md to select the project and active task-bound Run Book. Persist task evidence, decisions, validation and token-usage artifacts according to the manifest.
2. Normalize explicit target, operation, branch, exact keys and supplied/omitted/null values. Load and evaluate the compiled task graph; its local planning readiness is not approval or live configuration readiness.
3. Use shared.setup-export.task-level-export for fresh task template/data exports through the Run Book. Retain current metadata, target/task/process binding and integrity. For a selected completed task-template export with unknown helper status, apply find_costing_flexfield_template_result under CDFF.BASELINE before classifying template acquisition; preserve the original diagnostic and all remaining preparation gates. Resolve the baseline through the declared lookup; do not treat excluded/protected rows as missing.
   Native baseline inspection follows this skill's local ZIP procedure for exact parent-qualified child joins; that inspection adds no external operation and does not prepare an import archive.
   For a completed export missing the exact parent, apply [Completed Export Missing the Selected Flexfield](ora-resource/ora_reference_lookups.md#completed-export-missing-the-selected-flexfield) before deciding whether the supported deployment workflow can unblock a fresh export.
   Before a new allocation, CDFF.ASSIGNMENTS executes the task-owned exact-owner REST metadata lookup through the public REST client and reconciles it with the native baseline; include every returned protected/disabled mapping. Lookup mechanics remain in ora_reference_lookups.md.
4. Apply branch-specific field validation, required groups, defaults, conditional dependencies and design rules. Native CSV and UI defaults/events are independent contracts. Value sets/columns/labels must be verified where requested; parameter registration follows the declared native-import stage and remains pending before submission. Other unavailable prerequisite evidence blocks only its dependent branch.
5. For read-only inspection, return verified facts and local differences with configuration_submitted=false. Select the approved routes in step 6; hold only operations outside those contracts or missing an actual prerequisite. Retaining before-state evidence is advisory and cannot waive mandatory verification.
6. For a new FSM import, use the specifically approved nonproduction Controlled FSM/API Test Contract and core.data-loader's immutable package/Task Hook flow. For deployment of already verified configuration, independently select core.fusion-api.rest-api-client using the common DFF REST Deployment and Status contract with the confirmed exact application/code identity and its immutable target/payload preview and approval; no FSM uncertainty acceptance is required for API-only deployment. No UI fallback, automatic retry or assumed deployment completion is allowed.
7. For a selected FSM import, review its native FSM result and warning/process log, then obtain a fresh independently completed saved-state export and compare requested and preserved fields before configuration success; DataLoader SUCCESS alone is insufficient. Reconcile uncertain submissions with the same identifier and current business state. Never replay automatically. Verify requested and preserved configuration by exact field comparison. Verify persisted deployment status/date/error for the requested configuration; for a separately selected API operation verify the confirmed application/code target. Record an unselected API branch Not Applicable rather than requiring its checks or submitting an extra deployment. The controlled FSM exception may retain broader impact Unverified; report that separately and do not claim complete deployment impact or overall end-to-end success from import completion.

## Input Intent

| Field Group | Meaning | Required When | Synthetic Example |
|---|---|---|---|
| ApplicationId; DescriptiveFlexfieldCode | Exact registered parent identity; numeric identifier plus code, read from current task scope. | Every branch. | Illustrative only: 10036; EXAMPLE_COST_DFF |
| Name; Description; Delimiter | Parent display name, optional description and delimiter; changes supplied by the requester. | Only when changing editable parent properties. | Costing attributes; Additional costing detail; . |
| ContextCode; ContextIdentifier; Name | Context business identity, API identifier and display name. Identifier is required on creation; ContextCode is unique within its parent. | Create or update a context. | CAPITAL; CapitalContext; Capital costs |
| SegmentCode; SegmentIdentifier; ColumnName | Segment identity, API identifier required on creation, and an existing registered storage column. | Global or context-sensitive segment. | COST_SOURCE; CostSource; ATTRIBUTE1 |
| Prompt; ShortPrompt; Description; TerminologyHelpText; InFieldHelpText | Display text and help text supplied by the requester. | Prompt and ShortPrompt are required for segments; help text is optional. | Cost source; Source |
| SequenceNumber; EnabledFlag; RequiredFlag; ReadOnlyFlag | Display order and explicit Y/N settings. | Global and context-sensitive segment configuration; context discriminator has fixed order and enablement. | 10; Y; N; N |
| DisplayType; DisplayWidth; DisplayHeight | Display control and positive dimensions where supported. | A segment requiring a particular display control. | TEXT_BOX; 30; 3 |
| ValueSetCode; UomClassCode | Exact reference codes. CSV carries codes rather than environment-specific value set identifiers. | Value set required for global and context-sensitive segments; unit-of-measure class only when applicable. | EXAMPLE_COST_SOURCE; Quantity |
| DefaultType; DefaultValue; DefaultValueNumber; DefaultValueDate; DefaultValueTimestamp | Default rule and canonical or typed value. Do not provide conflicting representations. | A default is requested; typed forms apply to compatible global or context-sensitive storage. | CONSTANT; INTERNAL |
| DerivationValue; RangeType; CheckboxCheckedValue; CheckboxUncheckedValue | Conditional segment settings requiring compatible references and display type. | Only when the selected branch needs them. | LOW; Y; N |
| BIEnabledFlag; BIEqualizationTag; SegmentLabelCode; BIObjectName | Reporting enablement and label mapping; label is a separate child of the same parent. | Reporting exposure or equalization requested and supported by the registration. | Y; COST_SOURCE; COST_SOURCE; CostSource |
| ValidatorCode; ValidatorExpression; ErrorMessage | Cross-segment validator identity, expression and business error. | Only after validator semantics and target support are fully verified. | EXAMPLE_RULE; expression pending validation; Enter a valid combination |
| Target environment; requested operation; current state | Fresh target identity and change scope required for preview and approval. | Any future configuration action. | Approved test target; update existing segment |

## Runtime Channels

| Channel | Import support | Export support | Role and supported scope | FSCR route and limitations |
|---|---|---|---|---|
| FSM | Supported for upsert and nullable clearing under the controlled nonproduction test contract | Supported; template and populated export acquired | FSM owns the task-level Application Descriptive Flexfield package. XML and CSV exports differ. | Use the existing FSM adapter. Broader automatic deployment impact remains unresolved; explicit test acceptance and checksum approval are required. Other imports remain held. |
| CSV | Supported within FSM for upsert and nullable clearing; no row deletion directive | Supported as the FSM package format | CSV is the format of the FSM task ZIP, not an independent flat-file loader. | One shared FSM + CSV contract below. Separate pipe-delimited bulk flexfield import is not this template. |
| ESS | Not applicable to this setup import contract | Not applicable to this setup export contract | The task uses native FSM migration, not a separately registered ESS configuration loader. | Reporting extension is a conditional downstream dependency; no analytics job is selected or invented by this task review. |
| REST | No independent configuration CRUD route | No independent configuration export route | Shared REST client transports FSM and the selected DFF deployment/status API | Use the user-confirmed exact application/code contract, verified configured state and privileges, concrete preview/approval and terminal status/readback. No full environment inventory is required for API-only deployment; keep FSM automatic redeployment scope separate. |
| FBDI | Not applicable to this native task contract | Not applicable to this native task contract | The task registers Application Descriptive Flexfield migration with its native FSM package; no FBDI workbook/interface is part of that registration. | Do not substitute transaction-data FBDI for flexfield definition setup. No FBDI generation or execution is selected. |
| HDL | Not applicable to this native task contract | Not applicable to this native task contract | The PJC task maps to native flexfield migration, not an HDL discriminator/section contract. | No HDL generation or execution is selected; do not invent METADATA, MERGE or DELETE records for this setup. |

## Native Package Contract

Use the current target native template, UTF-8 comma-separated CSV, double-quote escaping and doubled quotes. Empty/quoted-empty cells send null; spaces, #NULL and the text null remain literal values. Omitted columns preserve existing attributes only where the member rules permit omission; every included flexfield parent must carry verified Name and Delimiter even when unchanged. Omitted rows do not delete. Require exact parent-qualified keys, unique headers and valid row widths; no arbitrary aliases. Select/write columns in their current bound native-template CSV header order, keeping permitted omissions as an ordered subset; never sort headers or derive their order from dictionaries, business input or ASM XML. Composite ancestor-key order must agree across mapped parent/child headers under the pre-preview check below. Keep ASM_SETUP_CSV_METADATA.xml and task/native filenames, deliberate member selection and all required parent rows. Before preview, CDFF.DESIGN must validate the finished ZIP under Prepared Archive Ancestry Validation in ora_input_validation.md; source-export parent existence and header/CRC checks alone do not satisfy package ancestry. Audit fields are not requester inputs. The thirteen-member common template does not make its EFF categories/pages/usages valid standard-DFF writes.

| Native Member | Exact Template Headers |
|---|---|
| FND_APP_DESCRIPTIVE_FLEXFIELD.csv | DescriptiveFlexfieldCode, ApplicationId, Name, Description, Delimiter, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, ContextIdentifier, Name, Description, InstructionHelpText, EnabledFlag, MultirowFlag, AdvancedQueryFlag, TranslatableFlag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, DisplayType, DisplayWidth, RequiredFlag, DefaultType, DefaultValue, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, DisplayHeight, CheckboxCheckedValue, CheckboxUncheckedValue, RequiredFlag, RangeType, DefaultType, DefaultValue, DefaultValueNumber, DefaultValueDate, DefaultValueTimestamp, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode, UomClassCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, ValidatorCode, ValidatorExpression, ErrorMessage, Description, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, SegmentLabelCode, Name, Description, BIObjectName, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, FlexfieldUsageCode |
| ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, ValidatorCode, ValidatorExpression, ErrorMessage, Description, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, CategoryCode, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, FlexfieldUsageCode, ViewPrivilegeName, EditPrivilegeName, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode, CategoryCode, PageCode, ProtectedFlag, SequenceNumber, Name, Description, InstructionHelpText, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, DisplayHeight, CheckboxCheckedValue, CheckboxUncheckedValue, RequiredFlag, RangeType, DefaultType, DefaultValue, DefaultValueNumber, DefaultValueDate, DefaultValueTimestamp, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, IndexedFlag, MultirowUniqueKeyFlag, ShowValueDescription, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode, UomClassCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode, ContextCode, ContextCategoryCode, SequenceNumber, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |

## Field Mapping

| Output field | Source field or default value | Transformation |
|---|---|---|
| Parent-qualified ApplicationId and DescriptiveFlexfieldCode | Verified existing parent identity | Repeat exactly in each child record; no task-level identifier substitution. |
| Parent-qualified ContextCode | Selected user context | Repeat exactly for context-sensitive segment and context-validator linkage. |
| Global ContextCode | Global Data Elements | Fixed branch value. |
| Discriminator ContextCode; SegmentCode | Context Data Element; Context Segment | Fixed branch values. |
| ValueSetCode; UomClassCode | Verified reference codes | Native alternate reference lookup; do not substitute guessed database IDs. |
| Name, prompts, description and help | Explicitly reviewed business input | Retain text within the field-specific limits; do not silently truncate. |
| Context ProtectedFlag | N | Importer supplies this flag; no context CSV field is exposed for it. |
| DefaultValue and typed default columns | A single reviewed default | Use the reviewed value-set canonical representation or compatible typed form. A changed typed form wins when both forms change. Use yyyy-MM-dd for typed Date and yyyy-MM-dd HH:mm:ss[.fraction] for typed Timestamp. |
| CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin | Audit metadata | These service-view fields are read-only history attributes, not customer inputs. Preserve original exported metadata when retaining a package; do not invent audit values or use history as a business default. |
| Other native columns | Explicit reviewed branch input where applicable | The complete headers are shown below; presence alone does not approve a field or establish defaults. Common EFF category, usage and page design is outside this standard-DFF operation contract. |

## Synthetic Native Examples

These examples demonstrate intentional fields and width only; they do not prove import acceptance or release the hold. Untouched fields, storage/value-set reassignment and audit fields are omitted. The explicit nullable-clearing sample supplies one empty cell deliberately.

```csv
DescriptiveFlexfieldCode,ApplicationId,Name,Description,Delimiter,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,ContextIdentifier,Name,Description,InstructionHelpText,EnabledFlag,MultirowFlag,AdvancedQueryFlag,TranslatableFlag,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Description,Prompt,ShortPrompt,TerminologyHelpText,InFieldHelpText,DisplayType,DisplayWidth,RequiredFlag,DefaultType,DefaultValue,DerivationValue,ReadOnlyFlag,BIEnabledFlag,BIEqualizationTag,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin,ValueSetCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Description,Prompt,ShortPrompt,TerminologyHelpText,InFieldHelpText,SequenceNumber,EnabledFlag,DisplayType,DisplayWidth,DisplayHeight,CheckboxCheckedValue,CheckboxUncheckedValue,RequiredFlag,RangeType,DefaultType,DefaultValue,DefaultValueNumber,DefaultValueDate,DefaultValueTimestamp,DerivationValue,ReadOnlyFlag,BIEnabledFlag,BIEqualizationTag,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin,ValueSetCode,UomClassCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,ValidatorCode,ValidatorExpression,ErrorMessage,Description,CreatedBy,CreationDate,LastUpdateDate,LastUpdateLogin,LastUpdatedBy
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,SegmentLabelCode,Name,Description,BIObjectName,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,FlexfieldUsageCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,ValidatorCode,ValidatorExpression,ErrorMessage,Description,CreatedBy,CreationDate,LastUpdateDate,LastUpdateLogin,LastUpdatedBy
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,CategoryCode,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,FlexfieldUsageCode,ViewPrivilegeName,EditPrivilegeName,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode,CategoryCode,PageCode,ProtectedFlag,SequenceNumber,Name,Description,InstructionHelpText,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Description,Prompt,ShortPrompt,TerminologyHelpText,InFieldHelpText,SequenceNumber,EnabledFlag,DisplayType,DisplayWidth,DisplayHeight,CheckboxCheckedValue,CheckboxUncheckedValue,RequiredFlag,RangeType,DefaultType,DefaultValue,DefaultValueNumber,DefaultValueDate,DefaultValueTimestamp,DerivationValue,ReadOnlyFlag,BIEnabledFlag,BIEqualizationTag,IndexedFlag,MultirowUniqueKeyFlag,ShowValueDescription,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin,ValueSetCode,UomClassCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode,ContextCode,ContextCategoryCode,SequenceNumber,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
DescriptiveFlexfieldCode,ApplicationId,Name,Delimiter
EXAMPLE_COST_DFF,10036,Costing attributes,.
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,ContextIdentifier,Name,EnabledFlag
EXAMPLE_COST_DFF,10036,CAPITAL,CapitalContext,Capital costs,Y
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,SegmentCode,SegmentIdentifier,Name,Prompt,ShortPrompt,SequenceNumber,EnabledFlag,DisplayType,RequiredFlag,ReadOnlyFlag,BIEnabledFlag
EXAMPLE_COST_DFF,10036,Global Data Elements,COST_SOURCE,CostSource,Cost source,Cost source,Source,10,Y,TEXT_BOX,N,N,N
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,SegmentCode,SegmentIdentifier,Name,Prompt,ShortPrompt,SequenceNumber,EnabledFlag,DisplayType,RequiredFlag,ReadOnlyFlag,BIEnabledFlag
EXAMPLE_COST_DFF,10036,CAPITAL,CAPITAL_REASON,CapitalReason,Capital reason,Capital reason,Reason,20,Y,TEXT_BOX,N,N,N
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,SegmentCode,SegmentIdentifier,Name,Prompt,ShortPrompt,DisplayType,RequiredFlag,ReadOnlyFlag,BIEnabledFlag
EXAMPLE_COST_DFF,10036,Context Data Element,Context Segment,CostContext,Cost context,Cost context,Context,HIDDEN,N,N,N
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,SegmentLabelCode,Name,BIObjectName
EXAMPLE_COST_DFF,10036,COST_SOURCE,Cost source label,CostSource
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,ValidatorCode,ValidatorExpression,ErrorMessage,Description
EXAMPLE_COST_DFF,10036,Global Data Elements,EXAMPLE_ALWAYS_TRUE,true,Example validation failed,Illustrative constant predicate; replace with reviewed business rule
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,ValidatorCode,ValidatorExpression,ErrorMessage,Description
EXAMPLE_COST_DFF,10036,CAPITAL,EXAMPLE_CONTEXT_RULE,true,Example context validation failed,Illustrative constant predicate; replace with reviewed business rule
```

```csv
DescriptiveFlexfieldCode,ApplicationId,Description
EXAMPLE_COST_DFF,10036,
```

```csv
DescriptiveFlexfieldCode,ApplicationId,Name
EXAMPLE_COST_DFF,10036,Revised costing attributes
```

## Failure, Timeout and Recovery Policy

Classify input/catalog, auth/authz, transport/environment, Fusion process, timeout, artifact persistence and approval failures through the owning shared service. Use its bounded polling contract; report the same process, last state and next read on timeout. External operations are declared reads/exports plus the separately approved FSM test and targeted deployment API. No blind import/deployment replay is allowed. Partial parent-group persistence, sandbox copy commits, conflict warnings and deployment errors require exact reconciliation as specified in the resources. Preserve redacted diagnostics and shared safe artifact references; never put tokens or raw customer fixtures in this skill.

## Business Test Specifications

This is a reusable test catalog, not a mandatory live suite for every change. Select meaningful checks for the changed rules and requested behavior; all applicable runtime validation remains mandatory. The catalog itself establishes no executed result.

| Scenario | Given and when | Expected result |
|---|---|---|
| Global text next column | ATTRIBUTE1 is assigned and current assignment/protection coverage is complete; propose a new optional global text segment. | Propose ATTRIBUTE2 only if registered and compatible; preserve the existing assignment and retain availability evidence. |
| Disabled rows and numeric ordering | ATTRIBUTE9 and disabled ATTRIBUTE10 are assigned; prepare another global character segment. | Propose ATTRIBUTE11 after all-branch conflict checks; disabled rows count and string sort does not select ATTRIBUTE2. |
| Global column conflict or exhaustion | A candidate is assigned in an ordinary context, or the highest suffix is ATTRIBUTE15. | Do not reuse the conflicting column or invent ATTRIBUTE16; hold the dependent preparation without silent gap filling. |
| Protected context returned for the requested owner | Existing protected context has child segment mappings; no protection-only discovery was requested. | Read and count its assignments through the unfiltered owner hierarchy; no occupied column is suggested. Requalify a contradicted scope confirmation before allocation. |
| Disabled or read-only assignment | A segment is disabled or read-only, including under a disabled context. | Its ColumnName remains occupied; do not drop it from the assignment union. |
| Scope confirmation expires | Target release/scope changes or a protected PJC parent/context is returned. | Keep the mappings; invalidate the prior no-protected applicability finding and hold new allocation until requalified. |
| Incomplete assignment coverage | Parent seed protection is N but excluded/protected current state cannot be accounted for. | Keep available_columns_verified false; return a pending blueprint, not a ZIP based on guessed free storage. |
| Shared compatible reference | A business request needs a value set found outside the PJC-owned export. | Verify its actual validation/data type, bounds and restrictions against the requested behavior and registered storage; map its resolved code rather than a copied numeric ID. |
| Short, ambiguous or incomplete reference | A candidate does not support the requested length/type, multiple candidates remain, or a page/request fails. | Distinguish incompatibility, unresolved selection and failed/incomplete acquisition; no truncation, first-match selection or automatic reference creation. |
| Definition versus child availability | Compatible FORMAT root has no unsupported ActiveFlag or EnabledFlag property. | Do not invent a root availability requirement; check the owner's actual definition contract and keep applicable missing compatibility data unresolved. |
| Full label and technical precision | A valid display name is longer than the technical code/API-name precision. | Preserve the complete requested display text; independently derive or obtain valid reviewed technical identities before ZIP preparation. |
| Sandbox copy identity and reuse | Use an active flexfields sandbox with the selected registered ApplicationId and DescriptiveFlexfieldCode; repeat after its completed-copy record exists; separately use a missing/mainline target or missing source branch. | Copy only the exact flexfield family; exclude usage registrations. The initial completed-copy check skips recopying; invalid branches fail and prevent normal continuation. Do not treat copy success as deployment or publishing. |
| Sandbox independent commits and race | Copy succeeds but the later edit fails; separately another session completes the copy between the initial check and inner recheck. | Earlier copy commits remain after the edit failure. The inner race reports failure; reconcile exact sandbox/flexfield state and requested edits before proposing a retry. |
| Sandbox partial-copy cleanup | An ordinary copy error occurs after one table committed, first for a USB-prefixed sandbox and then another sandbox identifier. | The USB case replaces the prior backup for the same identity and moves partial rows to that backup; the other case deletes partial target rows. Cleanup commits per table, so verify active and backup state and capture any cleanup error; never report atomic rollback. |
| Sandbox protected-data guard failure | ORA-20605 occurs during copying or cleanup after earlier commits. | Stop with the original guard failure. Earlier commits may remain; remaining cleanup and temporary merge-routing reset are not guaranteed. Sandbox/platform owner reconciles state before approved recovery; no automatic replay. |
| Groovy runtime switch polarity | System override is N; otherwise request cache has a setting; otherwise profile is N, absent, or unreadable. | System N bypasses validation. Otherwise use the cached setting; without it, profile N bypasses and absent/unreadable profile enables validation. Under enabled validation only Boolean true accepts. |
| Delimiter and bind grammar | Delimiter is . then /; SQL uses :{FLEXFIELD.APPLICATION_ID}, an unlisted FLEXFIELD name, a lowercase prefix, and bind-like text inside a single-quoted literal. | Accept the allowed delimiter/name when other rules pass; reject the unlisted delimiter/name and malformed case-sensitive form. Literal text is not a dependency. Preserve branch-specific restrictions on SEGMENT and VALUESET binds. |
| Typed input boundaries | Date is 2026-09-24 then an invalid calendar date; Timestamp has an explicit time then a date-only value; integer dimensions are 1, 0, -1 and 1.5. | Preflight requires a valid calendar value and integer positive dimensions; reject invalid date, zero, negative and fractional dimensions. Native timestamp date-only fallback is midnight, so the selected automation form includes time explicitly. |
| Readback receipt loss | The response is lost after submission, or a returned execution identifier cannot be durably saved. | Report unknown/incomplete, reconcile the existing operation and exact business state, and do not submit again blindly. |
| Same-request runtime authorization | Existing approval names the identical target, action and immutable package; then one supplied field changes. | Reuse only the identical bound approval. A changed field invalidates the package approval; design sign-off alone never authorizes the write. |
| Context advanced-query boundary | A standard-DFF context supplies AdvancedQueryFlag Y, N, then omits it while its existing value is empty. | Reject Y and N because MultirowFlag cannot be Y here; omission preserves the empty setting. |
| Context whitespace | ContextCode CAPITAL is supplied, then a leading-space or trailing-space version. | Accept the unpadded code when other rules pass; reject padded codes without silent trimming. |
| Identifier persistence and seed ownership | A new row omits its identifier and derivation fails; an existing identifier is explicitly cleared; a customer changes a seeded identifier. | Reject missing required new identity, reject clearing a posted identifier, and reject the seeded identifier change by a non-seed user. |
| Native field declaration boundaries | For each native field listed in section 3, supply the stated maximum text length and one extra character, a null for each nonnull field, and a changed insert-only field on an existing row. | Accept length boundaries only if other conditions pass; reject overflow and required null. Hold insert-only changes. Omitted existing fields retain their current values; audit fields remain omitted. |
| Native sample field intent | The eight existing-row examples are checked against their native member headers and existing exact keys. | All supplied values are intentional and nonblank; audit, storage-column and value-set reassignment columns are omitted. Only the separate Description clearing example contains an intentional empty cell. No create-time or live acceptance is claimed. |
| Uniqueness scope | Two segments in one context share a Prompt, ShortPrompt or SequenceNumber; two labels in one parent share BIObjectName. | Reject the collisions. A different context has its own segment alternate-key scope; other global overlap rules still apply. |
| Internal value set | A segment names a $FLEX$-prefixed internal value set. | Reject assignment in global, ordinary and discriminator branches. |
| Select exact costing identity | PJC task scope and one matching ApplicationId/DescriptiveFlexfieldCode. | Use that identity; a task-level identifier never substitutes for it. |
| Missing or ambiguous parent | Zero or multiple exact matches, or incomplete pagination. | Hold and distinguish missing, ambiguous and unreadable state. |
| Context identifier boundary | CapitalContext is supplied, then 1Capital and an identifier of 31 characters. | Accept the syntax of CapitalContext; reject leading digit and overlength values before execution. |
| Reserved normal context | ContextCode is Global Data Elements or Context Data Element in the normal-context branch. | Reject that normal context; reserved branch records remain separate. |
| Segment text boundaries | Name length 60 then 61; Prompt and ShortPrompt length 80 then 81. | Accept boundary lengths when other rules pass; reject overflow without truncation. |
| Explicit flags and dimensions | EnabledFlag is Y then YES; DisplayWidth is 1 then 0. | Accept Y and positive width; reject YES and zero. |
| Context default restrictions | GROOVY_EXPRESSION is proposed for the context discriminator. | Reject it; discriminator allows CONSTANT, PARAMETER or SQL only. |
| Global parameter compatibility | DefaultType PARAMETER uses an exact intended parameter code, then a missing, disabled or wrong-type code. | Preflight validates explicit code, owner/storage and package binding; record native registration validation pending. The approved native FSM import checks existence, enablement and type. Require terminal result, native messages and fresh saved-state/no-change checks as applicable; no live case is implied by source review. |
| Constant representations | CONSTANT has no canonical or matching typed value; then both canonical and typed forms change. | Reject the missing default. The changed typed form determines persisted canonical value; preflight rejects conflicting supplied forms to avoid an unintended result. |
| Existing defaults preserved | Existing BIEnabledFlag Y and SequenceNumber 10 columns are omitted from an update. | Preserve them; do not apply new-row N/999 defaults. Supplying those headers with empty cells instead explicitly sends null and may fail required validation. |
| Value set dependency | ValueSetCode is absent, ambiguous, incompatible or uses view-object validation for a global segment. | Block and resolve the reference before preview. |
| Template completeness | Downloaded ZIP is for metadata and all thirteen exact CSV headers. | Pass structure inspection; this does not prove load acceptance. |
| Protected export omission | A protected context exists but is absent from CSV. | Do not infer it is missing or create a replacement. |
| Native null and deletion | Description header contains an empty cell; then Description column is omitted; then an entire segment row is omitted. | First sends null and clears if nullable; second preserves existing Description; third does not delete the segment. A blank required key is a diagnostic, not a delete instruction. |
| Literal null-like text | Description contains spaces, #NULL or the text null, including quoted variants. | Treat as literal field content, subject to field validation; do not silently clear or normalize it. |
| Required and read-only | RequiredFlag Y and ReadOnlyFlag Y have neither a default nor derivation. | Reject. A valid default or derivation is required; a UI checkbox labelled read-only represents Y when selected. |
| Context and global uniqueness | A global column/code overlaps an ordinary segment; then two distinct user contexts reuse a column/code. | Reject the global overlap; evaluate reuse within distinct contexts under their own keys and other constraints. |
| Discriminator storage | ContextCode fits nominal 80-character precision but exceeds a registered context storage column. | Reject the code before deployment; nominal field precision is insufficient. |
| SQL and dependency order | SQL uses an undefined parameter, later segment, cross-context DFF segment or returns two columns. | Reject invalid scope/order/shape. One compatible column does not certify one runtime result row. |
| Groovy validation result | A configured validator returns true, false, null or an incompatible type with feature enabled. | Only Boolean true accepts; test actual runtime variables and the configured business error. A disabled runtime feature bypasses this validation. |
| UOM reset | A NUMBER format-only segment with UOM changes to a non-format value set. | Clear UOM through persisted preparation and disclose the reset. |
| Branch applicability | An ordinary DFF row supplies MultirowUniqueKeyFlag N or a context supplies TranslatableFlag N. | Do not assume N means unused: these standard-DFF settings require null where their owning context/registration does not support them. |
| Broad patch deployment | A one-flexfield import is proposed while another application has a ready DFF/KFF or a pattern-matching code. | Do not constrain the impact to the package. Hold automated import without complete affected-set visibility, including pattern expansion. |
| General and dedicated task overlap | A change targets the standard cost-collection flexfield found in the general export and dedicated task scope. | Assign one owning change and prevent duplicate application; do not exclude the flexfield from the general task by assumption. |
| Import versus deployment | Import completes while deployment state is failed or unknown. | Return incomplete/failed overall outcome; reconcile deployment without blind reimport. |
| Partial import persistence | One parent group commits and a later group fails. | Retain the failure outcome, read both groups independently and report the actual changed state; do not claim full rollback. |
| Importer conflict warning | A supplied name or sequence conflicts and native conflict resolution succeeds. | Inspect the warning and stored name/order; a changed value must not be mistaken for an exact requested-state match. |
| Repeat and timeout | The same request is repeated after timeout or with identical verified state. | Reconcile timeout first; identical state is a no-op candidate after complete readback. |
| Approval invalidation | Target, operation or final package changes after approval. | Require renewed approval for the new concrete preview. |
| Conditional reporting | BI is requested on an unsupported registration or without required label readiness. | Hold reporting branch and resolve dependency; do not run a guessed scheduled process. |
| Candidate practice behavior | Before-state comparison is available, declined or cannot be evaluated. | Allow, advisory warning or hold respectively, while preserving all mandatory requirements. |

## Customer Field Preparation

Collect the requested business field name and prompt, global or context-dependent
visibility, data type and allowed values, length or numeric/date restrictions,
required/read-only/enabled behavior, default intent and applicable display,
reporting or dependency requirements. Resolve the exact flexfield and branch;
conditional visibility needs its actual context identity. Do not impose a global,
optional, editable, text-only or no-default profile on another valid request.

Resolve registration, compatible storage, current assignments and references
through the task's declared lookups. Apply the native branch-specific field,
precision, presence/null, default, dependency and uniqueness rules. Explicit
business choices take precedence over applicable preparation defaults; preserve
unspecified existing values. Missing task-specific mapping or reference evidence
holds only the dependent operation, not unrelated supported inspection.

Show a business blueprint with the requested and proposed values, provenance,
resolved references, technical code/API name, column, sequence and parent/child
associations. Preserve the full valid display label; technical identifiers must
independently satisfy their syntax, precision and collision rules. Keep
ShortPrompt in its native mapping. Pending choices may appear in a plan but
block dependent ZIP preparation. Neither a registration example nor an earlier
test supplies defaults for a different field or parent.

Prepare only the requested native branch changes and the package's required
parent/discriminator structure. Preserve other parent/child business values.
After an approved import, independently export and compare requested and
preserved values. Reconcile exact-target deployment separately.

## Public Workflow Delegation

Invoke the owning skills' documented workflows/directives for task export,
live value-set definition reads, Data Loader/Task Hook and deployment.
Do not import or call internal framework Python functions, reconstruct approval
state, copy authentication/transport code or create a second importer. Local
ZIP inspection remains the read-only procedure above. This task's rules and
registry control domain validation; the owning framework retains execution
approval and submission durability. Required task behavior, field mapping, references, public execution contracts
and independent readback must be established. Inspection of generic parser,
serializer or REST-provider implementation bodies is not itself a runtime
prerequisite when the public owner contract and task-specific evidence establish
the selected behavior. Retain uninspected internals as research limitations;
never claim their source closure or waive an unresolved task-specific semantic,
security, mapping or execution requirement.

## Public Functional Guidance

- [Flexfield components and segment/context behavior](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/flexfield-components.html)
- [Project allocation-rule storage mapping (26A; current-release table-page gap noted in the registration profile)](https://docs.oracle.com/en/cloud/saas/project-management/26a/oedpp/pjcallocrulesall-31499.html)
- [Overview of Flexfields](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/overview-of-flexfields.html)
- [Flexfield deployment and persisted status (26C; corresponding 26D topic not verified)](https://docs.oracle.com/en/cloud/saas/applications-common/26c/oaext/overview-of-flexfield-deployment.html)
- [Configuration, deployment and migration](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/how-flexfields-work-with-oracle-application-cloud-architecture.html)
- [Project Management reporting flexfields (26C; corresponding 26D topic not verified)](https://docs.oracle.com/en/cloud/saas/project-management/26c/fapca/descriptive-flexfields-for-project-management.html)

Check current target/release capabilities before execution; the FSM REST resource version is not a product-release identifier.
