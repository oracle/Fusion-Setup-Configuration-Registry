---
skill_id: erp.project-financial-management.project-foundation.manage-project-foundation-descriptive-flexfields
name: Manage Project Foundation Descriptive Flexfields Setup Task Guidance
description: Inspects Project Foundation DFF exports, prepares supported native packages and delegates approved scope-verified FSM imports, controlled nonproduction tests and exact-target API deployment to existing services.
layer: pillar
pillar: ERP
offering: Project Financial Management
functional_area: Project Foundation
functional_area_code: ORA_PJF_PROJECT_FOUNDATION_FA
task_code: PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS
task_name: Manage Project Foundation Descriptive Flexfields
parent_skill_id: erp.project-financial-management.project-foundation
available_flag: Y
export_import_supported_flag: Y
csv_export_import_supported_flag: Y
dataloader_import_mode: FSM
businessObject: ''
source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json
type: planning
execution_mode: hybrid
owner_team: ERP project financial management pillar team
version: 0.1.2
inputs:
  - implementation_objective
  - project_context
  - setup_task_scope
  - setup_data_artifacts
  - fusion_environment_context
  - dff_segment_or_context_specification
  - requested_operation
outputs:
  - setup_task_plan
  - setup_data_routing
  - validation_checkpoints
  - resolved_dff_blueprint
  - validation_result
  - diagnostics
  - skill_run_record
  - token_usage_record
depends_on:
  - core.fusion-api.apps-common.descriptive-flexfields
  - core.fusion-api.apps-common.value-sets
  - shared.setup-export.task-level-export
  - shared.validation.setup-data-validator
  - shared.validation.reference-data-validator
  - core.data-loader
  - core.runbook
  - core.fusion-api.rest-api-client
uses_core:
  - core.project-mgmt.artifact-version-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.project-state-manager
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: per_skill_run
  artifact_type: token_usage_record
  default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
  estimation_method: chars/4 estimate unless exact tokenizer or API accounting is available
  required_fields:
    - activity_start_time
    - skill_id
    - task
    - trigger
    - artifacts_written
    - files_read
    - estimated_input_tokens
    - estimated_output_tokens
    - estimated_total_tokens
    - estimation_method
    - notes
state_updates:
  - setup_task_sequence
  - configuration_blueprints
  - validation_results
  - token_usage_records
workspace_outputs:
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-foundation-descriptive-flexfields/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-foundation-descriptive-flexfields/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: skill_run
    default_location: project/{project_id}/state/runs/
    versioning_policy: append-only
  - artifact_type: token_usage_record
    default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
    versioning_policy: append-only
applicability:
  industries:
    - All
  countries:
    - All
  fusion_releases:
    - Current Oracle Fusion Cloud release
side_effects:
  - Writes project blueprints, validation results and diagnostics; authorized task export creates an export job and downloads its package.
  - An approved FSM import changes supported configuration and may trigger wider automatic deployment; production requires established affected scope, while a controlled nonproduction test may accept disclosed uncertainty.
  - A separately approved deployment API call targets the confirmed application/code pair under the common contract with current PJF target confirmation.
required_privileges:
  - Fusion privileges appropriate to the selected task export, definition import and DFF deployment; checked by each owning service.
---

# Manage Project Foundation Descriptive Flexfields

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

Reviewers: Project Foundation functional SME and FSCR automation/core reviewer.

## Purpose and scope

Inspect exported configuration and prepare a native difference package for one
existing Project Financial Management / Project Foundation DFF. Delegate import,
authentication, approvals, polling and diagnostics to the existing owners.
The exact task is PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS, offering
PJF_PROJ_MNG, functional area ORA_PJF_PROJECT_FOUNDATION_FA.

| ApplicationId | Registered DFF | Character storage boundary | Context column |
|---|---|---|---|
| 10037 | PJF_PROJECTS_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_PROJECT_CLASS_CODE_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_TASK_STRUCTURE_DFF | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_RBS_HEADERS_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_CLASS_CATEGORIES_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_CLASS_CODES_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_COMP_DETAILS_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_COMP_RULE_SET_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_EVENT_TYPES_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_EXP_CATEGORIES_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_EXP_TYPES_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_EXP_TYP_CLASS_LNKG_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_IND_COST_CODE_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |
| 10037 | PJF_NONLAB_RES_DESC_FLEX | Resolve actual registered character storage | Resolve actual registered context storage |

These are product registration boundaries, not current free slots. Bind retained
versioned registration evidence to the selected release and use fresh task
exports for assignments. Never allocate from a static example or an omitted row
alone. This adapter changes only qualified character storage; other registered
storage types remain outside its write scope and must be preserved.

The controlled scope includes ordinary context create/update, global and
context-sensitive character segment create/update, and unseeded segment-label
create/update under [design profiles](ora-resource/ora_input_validation.md#supported-branches).
Segments can use existing unsecured FORMAT or INDEPENDENT character value sets,
explicit CONSTANT defaults, required/read-only flags, TEXT_BOX, TEXT_AREA or
independent DROP_DOWN_LIST. Apply the Foundation design rules to the entire
observed and proposed batch before native materialization. Preserve posted
identifiers, segment columns/value sets, context/label keys and BIObjectName.

Deletion, native clearing, new non-character storage, dependent/table/custom
validation, parameter/SQL/Groovy defaults or derivation, discriminator/root
registration changes, BI/reporting/service exposure, EFF, sandbox publication,
transaction-value loading remain held. Production FSM import requires verified
applicable current-state/protection and full affected-scope evidence with owning
approval; it cannot use the controlled nonproduction exception. Creating a
segment label does not enable reporting. Do not infer broader execution from a
shared template member or a sibling rule.

## Operation-specific scope

Follow the common API targeting precedent adopted by the other PFM DFF skills
and selected through the common target contract with confirmation from the current PJF request. Standalone DFF deployment
targets the exact ApplicationId 10037 and selected supported code. Record
api_target_scope_source=current_request_confirmation; this is contract evidence, not a live
deployment receipt or independent source verification. Do not carry FSM automatic
redeployment uncertainty into this API-only operation. A complete environment
inventory, new value-set lookup, column allocation or import ZIP is not required
for deployment of independently verified configured state or a status read.

FSM import remains separate. Use complete applicable registration/protection,
current-state and affected-set evidence for normal scope-verified imports,
including production. If those facts cannot be obtained through a declared
supported owner, stop that import with the exact missing evidence and owner;
do not invent a reader. Only a specifically approved nonproduction test may
accept disclosed residual coverage/impact uncertainty. Failed reads, known
conflicts and unsupported fields cannot be waived by that exception. Missing
prerequisites block only the dependent operation.

## Workflow

1. Begin with router.implementation-router and reuse the active project, approved
   decisions and confirmed target. Read the registry and six ora-resource tables.
   For an FSM load follow the owning Data Loader Task Hook contract.
2. Apply the [Apps Common DFF workflow](../../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md)
   for common design rules, reference checks, and execution routing. Pass the
   exact task, application, DFF code, operation, and the Foundation registration,
   storage and protection evidence. Request both template and populated baseline
   through its shared task-level export route. Keep immutable exports under the active
   project's exports/project-financial-management/project-foundation/manage-project-foundation-descriptive-flexfields/.
   Retain task/environment/release, completed process, source hash and logs.
3. Inspect every exported branch including disabled rows. Combine versioned
   registration with actual existing value-set evidence. Follow
   [discovery and test scope](ora-resource/ora_reference_lookups.md): complete live
   discovery is optional for a disclosed nonproduction test; known conflicts,
   failed reads and missing required registration/reference facts block. Keep
   availability/deployment completeness flags false when coverage is partial.
4. For native preparation/import, apply the Foundation design checks to the
   complete proposed batch before packaging. The local validator can check
   the bound design with scripts/validate_design.py --input.
   Follow [design profiles](ora-resource/ora_input_validation.md#supported-branches) and
   [native package preparation](#native-package-preparation) to assemble the minimal
   delta. Apply the finished-package checks to the final archive. On a supported
   local host, scripts/validate_design.py --native-zip runs those CSV checks.
   Bind the finished-package check to the immutable same-target/release blank
   template and independently inspected populated baseline, as described below.
   It supplements logical design and framework validation.
5. For preparation only, return the immutable candidate/hash, before/after design,
   evidence and limitations with configuration_submitted=false and submission_ready=false.
   Import approval is not required merely to prepare a candidate.
6. For FSM import, require a confirmed target, active task-bound Run Book and
   positive sequence. Select fsm_import only with verified applicable current-state,
   protection and full affected-set evidence; otherwise select controlled_test only
   for a specifically approved nonproduction exception. Delegate source validation, final preview, exact-artifact
   approval and one submission to core.data-loader. During Task Hook evaluation
   apply the native presence rules to the exact Core-prepared immutable ZIP,
   with its bound template/baseline and verified archive SHA256, before preview.
   Return evaluated ordered ruleResults to build-data-load-preview; obtain the
   preview, approval and taskValidationEnvelope only from public Task Hook commands.
   Disclose established FSM impact or, for the controlled test only, accepted
   metadata/automatic-deployment uncertainty. Production cannot use that exception.
   No additional task approval is needed.
7. Obtain native FSM result, warning and process logs from Core Data Loader.
   DataLoader SUCCESS alone
   is insufficient. Retain actual status/logs and independently export to compare requested and
   preserved business fields. Failed/uncertain imports need the same reconciliation
   before a separately approved correction; do not assume atomic rollback.
   Each supported profile needs native acceptance/readback before a live-success claim.
8. Reconcile any uncertain prior import/deployment first. Separate deployment follows
   core.fusion-api.apps-common.descriptive-flexfields through the declared REST
   client for application 10037, DFF and the selected code, using string
   forceDeployment=false unless explicitly reviewed otherwise. Use the exact-target API contract above with current PJF target confirmation; obtain the common route's exact environment,
   endpoint/payload approval immediately before POST. Poll getDeploymentState every
   10 seconds for at most 300 seconds. An API-only deployment of independently
   verified configured state needs no new FSM import or FSM uncertainty acceptance.
   Report configuration comparison,
   job/deployment/validation/errors, synchronization, wider impact and transaction
   evidence separately. A missing job does not prove absent configuration.

PJO import or deployment approvals and live receipts do not authorize or prove
a PJF action. Record current PJF confirmation only when actually supplied;
reuse of common validation does not create an approval receipt.

A ready plan is not native acceptance or approval. Production FSM requires its
verified applicable current-state/protection and affected-scope evidence and
owning approval. The targeted API uses its own configuration/privilege/approval
checks; a previous FSM impact gap does not invalidate that API contract.
Transaction save/reopen requires its own selected supported route and evidence;
its absence does not invalidate separately verified configuration/deployment.

## Native package preparation

Use the [CSV package contract](ora-resource/ora_input_validation.md#native-csv-package-contract),
[logical validator input](ora-resource/ora_input_validation.md#logical-design-validator-input)
and [preservation rules](ora-resource/ora_design_enforcement.md#design-rules).

1. Keep immutable source exports under the active project's exports. Inspect
   the completed populated export using [the inspection steps below](#completed-export-inspection).
   Retain the current template metadata, members, and headers separately.
2. Resolve one existing registered parent, current exported baseline, candidate
   storage and compatible existing value set when segment work requires them.
   Validate all explicit fields and registration facts. Record unobserved/protected/undeployed coverage under
   ora-resource/ora_reference_lookups.md; missing full coverage is not complete proof.
3. Use ordinary local ZIP/CSV/XML tools to create a new project artifact: current
   ASM metadata, required parent linkage, minimal intended supported branch delta and
   unused header-only native members. Do not edit the source ZIP, create a new
   transport or call private core functions. Preserve header order from the
   template while omitting permitted untouched and audit columns from active rows.
   Every included flexfield parent carries its verified unchanged Name and
   Delimiter as well as exact keys. Resolve these from the current baseline;
   missing/blank values hold preparation. Parent business changes remain outside
   this linkage-only profile. Include an actual matching ordinary-context data
   row for every ordinary segment, even when the context already exists in Fusion.
4. Inspect CRC, archive safety, member names, exact task metadata, valid headers,
   row widths, application-qualified links, intended delta and baseline
   comparison. Preview exact supplied/derived/preserved values, candidate reason,
   source provenance, limitations and the immutable ZIP SHA256. No upload or
   import validation is invoked merely to perform these local checks.
5. Apply the [finished-package checks](ora-resource/ora_input_validation.md#finished-package-ancestry-and-template-order)
   to the exact candidate bytes before preview. They require one parent with verified unchanged Name/Delimiter,
   matching unique root/context ancestor data rows, template-ordered column
   subsets and mapped composite-key order, valid CSV widths and no audit or
   wholly unused blank columns in populated members. Unused members retain
   original headers. Mixed-row optional fields still need logical/native
   validation. Header-only ancestors and baseline existence do not satisfy
   package ancestry. Retain row counts and candidate/template/baseline hashes.
   Any correction creates a new candidate and requires fresh checks and the
   applicable owning preview/approval; never silently reorder approved bytes.
6. Delegate the unchanged immutable artifact to core.data-loader for its source
   validation, Task Hook, preview, approval, upload, submission and reconciliation.
   Before preview, apply the finished-package checks to the exact Core-prepared
   immutable archive and bound template/baseline, verifying all three hashes.
   During Task Hook evaluation, use the owning assisted evaluator to apply
   the same complete native-table checks to those archive bytes: ancestor
   presence and identity, preserved parent values, allowed members and fields,
   row widths and links, duplicate keys, per-row native flags, template column order and composite
   ancestor-key order. Record the actual check outcomes and evidence before
   preview. Bind the ordered resource results and finalData.archiveSha256 in
   build-data-load-preview. After owning approval, verify-approved-data-load-archive
   verifies the same final ZIP; pass its unchanged taskValidationEnvelope to
   the approved retained-preflight upload. Do not reopen original sources,
   rebuild the archive, rerun lookups or reconstruct approval outputs.
   A violation blocks the existing preview/approval route. These checks supplement
   template/task/target binding, field/reference rules and preservation comparison.
   Normal import approval requires verified applicable state/protection and full
   accommodated affected scope. Only a concrete nonproduction test may instead
   accept disclosed coverage/automatic-deployment uncertainty. Return a prepared
   candidate without submitting when execution was not requested or approved.

```sh
python3 pillars/erp/project-financial-management/project-foundation/manage-project-foundation-descriptive-flexfields/scripts/validate_design.py --project-id <active-project-id> --native-zip project/<active-project-id>/artifacts/<candidate.zip> \
  --template-zip <bound-blank-template.zip> --baseline-zip <inspected-baseline.zip> \
  --environment <confirmed-environment> --expected-sha256 <candidate-sha256> \
  --expected-template-sha256 <template-sha256> \
  --expected-baseline-sha256 <baseline-sha256>
```

The owner must bind these receipts to the exact task, target, release and current
request; local hashes do not authenticate provenance or establish freshness.
For a completed template whose helper alone reports unknown status, apply
find_pjf_dff_template_result in ora_reference_lookups.md to the original process.
Confirmed failures and timeouts remain held under the export owner's recovery.

## Completed-export inspection

Use the shared export receipt and the completed, immutable ZIP in the active
project. Read ZIP members in place through the workflow's ordinary read-only file
tools and apply [the native inspection rules](ora-resource/ora_reference_lookups.md#exported-state-inspection).
Return the selected parent, linked child rows, counts, and source hashes to the
calling workflow. Use those observations directly for design and readback and
retain required evidence through the active project's artifact workflow.
For Task Hook evaluation apply the separate finished-package checks to the exact
Core-prepared archive with its bound template and baseline.

On Linux or macOS, the existing offline inspector can apply the export checks
and return the result as JSON to the caller. Capture its stdout within the
calling workflow because the result contains current configuration. A separate
inspection JSON file is optional.

```sh
python3 scripts/inspect_native.py \
  --zip <project-export.zip> \
  --template-zip <same-target-release-template.zip> \
  --expected-template-sha256 <immutable-template-sha256> \
  --project-id <active-project-id> \
  --environment <confirmed-environment> \
  --flexfield-code <selected-supported-code> \
  --expected-sha256 <immutable-export-sha256>
```

Run from this task's folder. Both export and template must be under the same project's exports.
The parser checks native archive
safety, exact task/target/release metadata, row widths, keys and links. It retains
disabled rows and literal values, and leaves registration completeness, free
storage, deployment scope and submission false. Do not promote those flags.

## Persistence and recovery

Register versioned blueprints, local checks, diagnostics and durable runs through
project services under the declared workspace paths; log the token estimate.
Preserve Run Book state and prior decisions. Keep customer exports untracked and
credentials/token caches outside the repository. Retain Core-prescribed
preflight/validation outputs privately and pass its returned approval/archive
verification envelope unchanged under the Core persistence contract.

Follow ora_error_handling.md and owning services for preflight, authorization,
bounded recovery and process diagnostics. On failure classify the error, stop the
dependent step and record the recovery action under the project workspace. Redact
secrets, tokens, credentials, private keys and sensitive payloads from diagnostics.
Retain safe environment/task/process/job,
last status, elapsed wait and next-action references. No automatic mutation retry,
assumed rollback, deletion/restoration or alternate UI/SQL/loader route.

## Native import effect disclosure

An FSM import can automatically deploy other already-ready DFFs/KFFs beyond
the supplied rows. Before its existing preview/approval, disclose this inherent
effect and verified scope or remaining uncertainty. Omitting a separate
deployment API call does not guarantee no deployment. Bind the selected
approval to the immutable artifact and this effect; do not ask a second generic
approval for the same unchanged action. Record import, configuration readback,
wider deployment and transaction/UI results separately. Never launch a second
deployment merely to fill an evidence gap.
