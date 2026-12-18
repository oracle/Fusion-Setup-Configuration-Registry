---
skill_id: "erp.project-financial-management.project-billing-base.manage-revenue-methods"
name: "Manage Revenue Methods Setup Task Guidance"
description: "Create and maintain Project Billing revenue methods; validate classifications, rate sources and extension/configurator assignments, then delegate FSM export/import to owning FSCR workflows. Use for Manage Revenue Methods, including task PJB_MANAGE_REVENUE_METHODS."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJB_MANAGE_REVENUE_METHODS"
task_name: "Manage Revenue Methods"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.4.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "assignment_choice_per_method"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-revenue-methods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-revenue-methods/current/"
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
side_effects:
  - "Delegates approved status updates for verified routed variation rows to the Run Book skill."
  - "Prepares reviewed method configuration artifacts and delegates approved Revenue Method configuration writes to core.data-loader."
required_privileges: []
---

# Manage Revenue Methods

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Create revenue methods with optional billing-extension or Process Configurator
assignments, validate applicable business rules and references, and delegate
approved FSM imports to core.data-loader.

## Run Book completion for routed variations

Check the current request and task handoff for the originating variation before preparing the execution preview. A direct parent request follows the regular parent workflow and preview. A variation row already in a Run Book is eligible only if the current request and handoff include its catalog task code.

- `PJB_MANAGE_INTERCOMPANY_BILLING_INDICATOR_ON_REVENUE_METHODS`
- `PJB_MANAGE_REVENUE_METHOD_BILLING_EXTENSION_ASSIGNMENTS`

1. Keep the parent and each requested variation in the plan. Before presenting the parent execution for approval, use the selected Fusion profile and Run Book to resolve their assigned rows by catalog task code. Record the Run Book ID, the parent and variation `ParentWorkerJourneyId` and `WorkerJourneyTaskId` values, and the exact requested change for each variation in the project execution context. If a row is missing or ambiguous, report its unresolved tracking and leave it pending.
2. Add the exact variation row and proposed **Completed at 100% after successful readback** update to the same preview as the parent execution. Present the setup and Run Book updates for approval together. An explicit end-to-end auto-approval for the current request covers the exact conditional Run Book updates disclosed in this preview. An approval scoped to import covers that import alone.
3. After the approved parent execution reaches terminal success, independently verify the saved setup for each requested variation through this skill's supported readback. Resume this step from the saved execution context when verification happens in a later turn. Reread the recorded parent and variation rows in the same Run Book.
4. When the parent is Completed and the exact approved variation is verified and still Not Started, call the [existing Run Book task update](../../../../../core/runbook/SKILL.md#update-the-current-task) with that variation's allocation and task IDs and the payload `{"status":"completed","taskPercentage":100}`. Skip a row already Completed. Leave rows with missing evidence, unexpected status, or a missing approval pending and explain the reason. For an uncertain write, read the row and follow the Run Book recovery procedure before any further action.
5. Refresh the live Run Book after reconciliation and show its actual statuses. Keep the preview, readback, update result and final Run Book read with the execution evidence.

## Scope and current readiness

Define revenue methods under discriminator R. The create profile supports one or more new custom methods across all six classifications: the four ordinary classes in either assignment mode, and the two percentage classes with their matching required revenue extensions. Ordinary Extension Based methods may have no assignments or eligible Current/ITD/custom extensions. Process Configurator Based methods may reference eligible active revenue configurators and nonadjustable revenue events. Use the qualified readers below; never infer reference eligibility from an existing assignment. A native ZIP may contain multiple intended parents and children; validate every identity and the exact intended set independently.

Allow Transaction Type (event type) changes on existing configurator assignments in Revenue Methods, subject to event eligibility validation and preservation of all unrelated values. Use the event-only preparation contract in [assignment preparation](ora-resource/ora_assignment_preparation.md): copy complete current native parent/assignment/translation state, keep every existing assignment key, and change only the requested EventTypeName plus its derived transient EventAdjustFlag. Other existing-state updates/additions, explicit translation maintenance, percentage replay, clearing, renaming/deletion, delivered mutation and mode/classification transitions remain held automation scope. Return EXEC_UNSUPPORTED for those operations without dropping records. Local validation or graph readiness does not establish live import/UI acceptance of a new branch.

Delivered revenue extensions use the structured lookup in [delivered extension references](ora-resource/ora_delivered_extension_lookup.md). Their absence from FSM export is expected and does not block reference validation. Exact delivered names resolve locally; any qualified current observation takes precedence. Custom extensions still use current owning-task evidence. Product definitions are not proof of saved assignments.

## Read order

1. Read this manifest and confirm the supported operation, exact task and selected project/target.
2. Read ora-resource/ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md.
3. Use the compiled ora-resource/ora_rule_registry.json and current owning planner result. Require current source integrity and ready reachable nodes. Do not compile, repair or override readiness at runtime.
4. For assignments, read [assignment preparation](ora-resource/ora_assignment_preparation.md) and [guided input](ora-resource/ora_assignment_intake.md). After the Project artifact boundary checks below, run scripts/validate_assignments.py using qualified current evidence. For creation, every included extension must pass inclusive effective-date checks against qualified target application-date context. Ordinary methods with no assignments need no extension/date context. For event-only updates use complete current native state and validate the new event; unchanged references are preserved rather than reselected. Retain normal parent checks, baseline, graph execution, template checks and Data Loader approval.

## Runtime rule evaluation

Use the documented core.data-loader workflow and its public Task Hook directives.
After normal immutable artifact preparation, let Task Hook resolve the current
task plan. Require ready task guidance with valid source resources; readiness
alone is not completed validation. Stop on missing, stale or inconsistent rules.
Do not compile, repair or override the registry during execution.

Evaluate the current plan from its start node, applying each node's owning
resource and all prerequisites before following its declared outcome transition.
The success path validates inputs, resolves applicable references/dependencies,
applies documented defaults, enforces design and reaches the handoff gate.
An issue follows the error path and returns consolidated findings; it cannot
reach an upload. Retain visited nodes, outcomes and qualified evidence.

Use Task Hook's documented build-data-load-preview, approve-data-load-preview
and verify-approved-data-load-archive directives for the exact immutable ZIP.
Pass the returned envelope unchanged to the Data Loader workflow. A successful
validation terminal means ready for that handoff; business Pass still requires
native terminal status and an independent full saved-state comparison.
Invoke framework workflows through their public directives or documented CLIs;
never import internal Python functions or reproduce a framework service here.

## User assignment choice

Before preparation, capture assignment_choice for each method: NONE, BILLING_EXTENSION or PROCESS_CONFIGURATOR. If missing, prompt the user; never infer NONE from an empty child list, select an extension from the reference catalogue, or select a configurator from a lookup result. An explicit choice already supplied in the user's request is valid input: normalize and retain its evidence without asking again. If an association is selected, obtain its exact identity and applicable details (status; configurator event and order). Missing details produce an input request, not an invented value. The validator returns input_requests and stops before reference lookup when choice is absent. This business field is not a native CSV column.

On creation, when assignment_choice is NONE and calculation level is omitted, default it to Associated Project (PROJECT_CONTRACT_LINKAGE) and disclose that default in the preview. Preserve an explicit compatible level; do not replace an explicit blank or invalid value. When BILLING_EXTENSION or PROCESS_CONFIGURATOR is selected, ask for Associated Project or Line Level (LINE) only if not already supplied. If Extension Based is selected, display eligible bundled delivered and current custom extensions. If Process Configurator is selected, display current active PJB_REVENUE configurators and eligible event types from eventTypesLOV. Obtain the user's names and unique positive processing orders. NONE is valid and adds no optional child. An event-only update preserves the stored level and does not repeat create-intake questions.

For percentage methods explain the matching predefined extension required by the selected classification. NONE means no additional optional association; it does not remove the required child. Process Configurator is unavailable for percentage classes. Materialize required percentage children only after capturing the optional-assignment choice and disclose them in the preview.

## Business ownership

- Method creation requires a name, classification, applicable rate sources and selected mode inputs. Both labor and nonlabor are required for Rate Based. No actual rate-schedule instance is selected by this method task.
- Rate Based, Amount Based, As Incurred and As Billed support either assignment mode. Ordinary Extension Based may have no optional child. Percentage methods require their matching revenue extension and Extension Based mode.
- Only referenced extensions, revenue configurators and eligible event types are conditional upstream dependencies. Event types can be delivered or customer-created through FSM when eligible. Manage Billing Extensions owns its Percent Spent financial plan type.
- Contracts, revenue plans, invoice methods, budgets/forecasts, period profiles, spread curves and Generate Revenue are downstream or separately owned. They are not prerequisites for method creation. Plan association alone does not block an event-only update. Parent protected fields and assignment removal have separate usage protections and remain outside this update contract.

## Normal workflow

1. Enter through router.implementation-router and retain exact task, target, request intent and applicable project scope. Live mutation requires the owning active Run Book workflow.
2. Capture the user assignment choice and any selected association details per method, prompting only for missing input. Resolve the supported operation; preserve supplied spelling, omitted versus empty values, and every unrelated parent/child/language row. Never interpret explicit create as merge/no-op.
3. Reject any operation outside the current implementation profile with its exact implementation gap. Then follow the ready registry graph. Resolve current complete target state and applicable upstream references through their qualified owning read contracts. Template-only files, source definitions and active-only LOVs never establish absence.
4. Apply channel-specific defaults per record. Native new-parent blank type defaults to EXTENSION_BASED while UI starts PROCESS_CONFIG_BASED. Materialize an explicit type on every native parent; never carry the previous row's type. Preserve stored type on update.
5. Acquire the selected task's native template/data artifacts through shared.setup-export.task-level-export and its documented FSM CSV owner. Distinguish template from populated data, scope R explicitly and retain exports under the current project's exports folder. Qualify actual target capability; a reference ZIP does not certify runtime acceptance.
6. Retain exactly ASM_SETUP_CSV_METADATA.xml and the three native members ORA_PJB_BILLING_METHOD.csv, ORA_PJB_BILLING_ASSIGNMENTS.csv and ORA_PJB_BILLING_METHOD_TRANSLATION.csv. Preserve target-native headers/order and metadata. Match child parent references by exact discriminator/name; do not copy source numeric IDs. Include required percentage children explicitly in native context. A metadata placeholder such as -999 is not a server process ID.
7. Hand the native FSM ZIP and validated intent to core.data-loader through its documented public workflow/directive. It owns conversion/classification, Task Hook evaluation, immutable artifact/preflight, exact approval, UCM upload and initiation. Never import or call core Python functions, implement a parallel importer, invoke a private helper, or fall back to a legacy shared importer/direct REST/browser write.
8. Preserve the owner's public result and identities. Initiation is not completion. Status runs only through the requested owning status flow. After completion or error independently read all affected/preserved R parents, assignments and translations, including inactive rows. Compare defaults and preservation; reconcile uncertain/partial state before any later approved retry.

If the task-level export wrapper fails during local metadata discovery before
submission, delegate to the
[shared FSM task-code workflow](../../../../../shared/setup-export/fsm-csv-export/SKILL.md)
for `PJB_MANAGE_REVENUE_METHODS`. Confirm task CSV support, retain the
selected project and safe export directory, and preserve the requested mode.
Use template-only mode for the native template. For populated data, retain
the authorized Revenue Methods scope and qualify that the returned artifact
covers discriminator R. Do not broaden a scoped export. If Fusion returned a
`ProcessId`, resume that export through the owning workflow. Reconcile an
uncertain submission before starting another export.

For an Amount Based, Extension Based create with no optional assignment, the
`11.13.27.04.0` native template was verified with a header-only translation
member on a target with American English and Korean installed. Fusion
initialized both language rows with the source name and `SourceLang=US`.
Treat those rows as source-text initialization. Verify saved language rows
and text in the fresh after-export, and keep this qualification scoped to the
tested create shape and compatible target template.

## Project artifact boundary

Before invoking the local helper, use the selected initialized project's public
Artifact Registry Manager workflow to qualify its input and output paths.
Inputs must be qualified artifacts of that project with retained checksums and
reference provenance. Resolve paths canonically and reject traversal, links,
reparse points, unexpected hard links and another project's paths. A JSON value
does not authorize following a file or changing the selected project.

Preflight the new result destination through the documented public directive:

```text
python core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py --project-root project/<project_id> --output <new-project-artifact-path>
```

Invoke the helper only after preflight succeeds, using the same resolved path.
Revalidate immediately before persistence and register the resulting artifact
through that owning workflow. The helper creates its output exclusively and
returns exit 2 if creation fails; it never replaces an existing result.
Its CLI is local preparation within this workflow, not a standalone bypass of
project containment checks. Use the owner workflow for artifact versioning;
no cleanup or removal operation is introduced.

Use the same assignment preparation CLI on Windows, macOS and Linux. On
Windows it uses native file handles through Python's standard library to pin
path ancestors, reject reparse points and hard links, and create a new private
result. On macOS and Linux it uses directory-relative POSIX file access.
No third-party Python package is required by the local helper.

## Test evidence

Offline regression and portability tests belong under the offering's
noship/tests directory and are not runtime dependencies. Local validation proves
preparation behavior only; retain governed import and independent readback
evidence separately for exercised live branches.

## Error, approval and recovery contract

Failure classes, task messages, missing/ambiguous references and safe next actions are in ora_error_handling.md. Report a lookup/service gap as implementation-owned, not bad customer data. Consolidate independent causes and mark dependent checks Not assessed. No blanket batch-atomicity or rollback guarantee is established.

Delegate timeouts, token policy and bounded read recovery to the selected core owner. Never retry a live POST/import or recreate a Run Book on uncertainty. Any target, intent or artifact change returns to the owner's normal preparation and approval flow. Design approval is separate from exact load approval.

Persist redacted blueprint, reference evidence, diagnostics, validation and skill-run records through declared project services. Track token estimates per the manifest. Do not store secrets, private research or raw source in this skill or the project.

## Interface boundary

Use the target-native task template and the declared owning FSM workflows. Validate actual saved behavior through independent readback; reference definitions alone do not establish UI/native import parity.

No direct revenue-method setup CRUD REST resource is established. Contract RevenuePlan REST selects an already-created method in downstream contract context.
