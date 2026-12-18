---
skill_id: "hcm.hcm-security.hcm-security-profile.manage-document-type-security-profile"
name: "Manage Document Type Security Profile Setup Task Guidance"
description: "Read Document Type Security Profiles through shared FSM export, resolve existing selection primary keys through Core GET for in-place updates, and route every write exclusively through core.data-loader FSM import. Deletion awaits model-side support."
layer: "pillar"
pillar: "HCM"
offering: "HCM Security"
functional_area: "HCM Security Profile"
functional_area_code: "ORA_HCM_SECURITY_PROFILE"
task_code: "PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE"
task_name: "Manage Document Type Security Profile"
parent_skill_id: "hcm.hcm-security.hcm-security-profile"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "validation"
execution_mode: "hybrid"
owner_team: "HCM hcm security pillar team"
version: "0.11.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fsm_package_or_acquisition_context"
  - "operation_and_exact_target_environment"
  - "profile_identity_and_requested_criteria"
  - "existing_selection_and_country_when_applicable"
outputs:
  - "profile_read_markdown"
  - "setup_task_plan"
  - "setup_data_routing"
  - "data_loader_source_artifact"
  - "data_loader_validation_and_submission_result"
  - "single_profile_xlsx"
  - "validation_checkpoints"
  - "fsm_identity_and_operation_assessment"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
uses_core:
  - "core.data-loader"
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
  - artifact_type: "other"
    default_location: "project/{project_id}/exports/hcm-security/hcm-security-profile/manage-document-type-security-profile/"
    versioning_policy: "append-only"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/current/"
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
  - "Acquires approved task data/templates through shared.setup-export.task-level-export."
  - "Reads existing selection primary keys and update reference/readback evidence through the Core REST client."
  - "Prepares project-local FSM import packages and task validation evidence."
  - "Delegates approved upload and import initiation exclusively to core.data-loader."
  - "Creates a single-profile review XLSX locally from a supplied FSM package."
required_privileges:
  - "Effective Manage Document Type Security Profile access for the selected environment."
  - "Read access to existing profile/selection primary keys and update reference/readback data through the Core REST client."
  - "Privileges required by the shared FSM export and core.data-loader FSM import workflows."
---
# Manage Document Type Security Profile

## Purpose

Read and prepare Document Type Security Profile setup using the native FSM
package contract. Resolve existing selection primary keys through Core GET for
identity-preserving updates, and delegate every approved write to Core Data
Loader in FSM mode. Preserve unrequested settings and selections; refuse
deletion until the model supports it.

## Exclusive route

Begin implementation work with `router.implementation-router`; bind the active
project, environment, Run Book and task
`PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE`. Every supported create and update
uses **FSM import through `core.data-loader` only**. The authoritative
manifest values are `dataloader_import_mode: FSM` and `businessObject: ""`.

| Request | Selected workflow |
|---|---|
| Create a profile or selection | Prepare a supported task-specific FSM ZIP; validate and submit through Core Data Loader |
| Update profile settings | Preserve the existing profile and all unrequested settings/rows; submit FSM through Core Data Loader |
| Update a selected document type | GET the existing record through the Core read client, copy its selection and parent primary keys into the native FSM CSV, and submit the in-place update through Core Data Loader |
| Delete a selected row or whole profile | Unsupported until the model-side enhancement request is implemented; report this limit before package preparation or submission |
| GET/read settings | Acquire a current data package through shared FSM export, then resolve and render the exact profile locally |
| Missing package | Use shared FSM acquisition for the native layout/baseline |

The user's confirmed update contract permits read-only product GET through
`core.fusion-api.rest-api-client` for update identity, reference resolution and
same-row readback. Follow [Primary-key update](references/primary-key-update.md).
This permission does not enable product REST CUD, registered REST/ADF_VO/HDL
loading, native MERGE/DELETE directives or direct FSM import APIs. Core owns
the approved FSM upload and import transport.

Routine profile reads and native FSM layout/baseline acquisition use shared
export. Selection updates additionally GET the existing primary keys; every
write remains a Core Data Loader FSM import. Export and GET acquire evidence;
neither applies the requested update. The model does not currently support
deletion. Do not invent an enhancement-request number or a deletion encoding.

## Project reuse and prevalidation choice

For routine GET, create and update requests, reuse the selected
initialized project and its active Run Book. A different profile name, changed
operation, missing FSM package or import failure does not by itself start a new
implementation project or repeat its environment-prevalidation checkpoint.
Do not reset an existing Run Book or change its recorded readiness history.

Do not add an environment-prevalidation step or run-or-skip prompt to these
task operations. When the user explicitly asks to skip it, including an earlier
instruction in the active session, honor that choice without asking again or
invoking a readiness assessment. Reuse matching registered skip evidence for
the same project, target and scope; do not retroactively label an active
project's earlier assessment as skipped or passed. This manifest is not itself
an approval or evidence that a future user chose to skip anything.

If a genuinely new project is needed, retain the owning router/initializer
checkpoint. Supply an explicit task-specific skip choice from the current
request/session without another prompt; otherwise let the owner resolve its
project decision. Persist a skip for that exact project, configured environment,
scope and task mapping with `prevalidation_status: SKIPPED` and
`readiness: unverified`. Do not copy mismatched assessment evidence, manufacture
a passing report or mark prevalidation as executed. Keep earlier reports and
failures if present; subsequent non-task scope follows its owning workflow.

Skipping optional environment assessment does not waive active Run Book
binding for imports, authentication, effective privileges, catalog/task identity,
package and operation semantics, preservation checks, shared export approval or
Core Data Loader's validation, immutable preview and approval. Task Hook/source
readiness checks are execution prerequisites, not a new prevalidation choice.

## Package acquisition

Follow the same shared-acquisition/local-resolution pattern as
[Candidate Security Profiles](../candidate-security-profiles/ora-resource/ora_dependency_readiness.md).
Do not ask users to invent or supply an FSM ZIP when the declared acquisition
workflow can obtain it. Do not hardcode an earlier run's ZIP filename, use an
unchecked `next(glob(...))`, treat a missing ZIP as profile-not-found, or silently
present a retained snapshot as current.

1. Bind an initialized active project, configured target, catalog flags and
   authentication through the owning workflows. A partially present project
   folder without `state/project-state.json` is not an initialized workspace;
   use the routed initializer before acquiring anything. Keep the no-browser
   preference and Core authentication boundary.
2. For routine GET and current create/update baselines, select **data** mode.
   For a missing schema only, select **template-only** mode. A completed data
   package can supply both layout and baseline; do not create a redundant
   template process when its schema already suffices. A template is not data
   and cannot prove a profile is absent.
3. Before process creation, show the configured environment, exact export
   target/payload and task-wide scope, and obtain AGENTS.md's immediate approval.
   Data mode selects `setupTaskCSVExports`; template mode selects
   `setupTaskCSVTemplateExports`. Both use
   `{"TaskCode":"PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE","SetupTaskCSVExportProcess":[{"TaskCode":"PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE"}]}`.
   GET/current-state requests authorize the data scope, but do not replace this
   export-process approval gate. Only the requested profile is displayed.
4. Execute only the shared adapter. For current data:

   ```bash
   python3 shared/setup-export/task-level-export/scripts/export_setup_task_csv.py \
     --task-code PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE \
     --offering-name "HCM Security" --functional-area-name "HCM Security Profile" \
     --project-id "<active-project-id>" --data \
     --token-cache auto --no-open-browser --wait-seconds 300 --poll-interval 10 \
     --output-dir "<active-project>/exports/<this-run>"
   ```

   For schema acquisition replace `--data` with `--template-only`. Bind the
   returned ProcessId, completion, FileContent and actual written path to the
   current workflow. A ProcessLog is a failure artifact, not a package. On
   timeout retain the process and use the shared result-resume path; do not
   create another process automatically.
5. Run the offline inspector on the exact downloaded path:

   ```bash
   python3 pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/scripts/fsm_package.py \
     --project-root "<active-project>" --environment "<configured-environment>" \
     --purpose data --package "<downloaded.zip>" --profile-name "<exact-name>"
   ```

   Use `--purpose template` without a profile for schema-only inputs. If a
   source path was not supplied or disappeared, the helper returns
   `needs_acquisition` (exit 3) with the shared provider handoff; it never runs
   the provider itself. Invalid/wrong-environment/wrong-task packages fail with
   a concrete diagnostic instead of being reused. Only a complete data export
   and exact-name resolution may establish not-found. Bind freshness and mode
   from the completed shared operation; local package metadata alone is not a
   live-state assertion. The inspector reports `not_found_in_package` and
   `current_read_verified: false`; only the outer current data-export evidence
   can turn that into a current not-found result. It cannot determine data vs
   template provenance from an empty ZIP's row counts alone.
   When country display names are absent, pass a reviewed local code-to-name
   JSON reference using `--country-labels-file`; unknown labels remain an
   evidence gap and must never be displayed as global scope.
   Stop after a provider/auth/approval failure rather
   than asking for an upload or substituting a different package provider.
   The separate primary-key GET for an update does not supply native FSM layout.

## Source and operation contract

Read [FSM import contract](references/fsm-import-contract.md), then the task
rules in order: [input validation](ora-resource/ora_input_validation.md),
[design enforcement](ora-resource/ora_design_enforcement.md), and
[error handling](ora-resource/ora_error_handling.md).

Acquire or validate a task template/package and sufficient scoped baseline/reference
data from the exact intended environment, with observation time and provenance.
Keep source ZIPs under the active project's `exports/` directory as untracked
source artifacts; keep plans, decisions and diagnostics under `artifacts/`.
A previously retained package may be reviewed as a dated snapshot; do not use
it for a live change when freshness or target identity is unknown.

Validate task/catalog identity, native members/headers/metadata, target, exact
profile, Include/Exclude intent, Enabled/View All flags, country ambiguity and
the complete selection list. Blank exported IDs do not block a selection update:
the user's model contract requires GET of the existing record first, then
`DocTypeSecProfDocTypeId` and its parent `DocTypeSecurityProfileId` in the FSM
CSV. Use the verified Core GET contract and retain environment, observation time,
exact record match and complete sibling/settings evidence. Never generate IDs,
borrow another row's keys or use a name-derived GroupingKey as the primary key.

Prepare selection updates with the offline builder after capturing that GET
evidence and the current FSM baseline:

```bash
python3 pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/scripts/fsm_selection_update.py \
  --project-root "<active-project>" --environment "<configured-environment>" \
  --package "<current-fsm-package.zip>" --identity-evidence "<core-get-evidence.json>" \
  --profile-name "<exact-profile-name>" --document-type Adoption --legislation-code "" \
  --new-document-type Birth --new-legislation-code "" \
  --output-zip "<active-project>/exports/<this-run>/selection-update.zip"
```

Use the actual requested values; blank legislation is explicitly global. Omit
`--new-legislation-code` to preserve the resolved source country. Use `--dry-run`
for preparation checks before writing the package. The builder never
authenticates, calls Fusion, approves or submits. It copies the existing
selection/parent PKs and changes only the requested reference on that existing
row. Preserve all profile settings, sibling rows and their identities. The
canonical operation is `update-selection`; historical `replace-selection` has
the identical in-place meaning. No addition, removal, collapse or profile
recreation satisfies it. Equal source/destination is a no-op; reject an existing
destination collision instead of merging rows.

Use `scripts/fsm_package.py --operation update-settings` with `--rule` and/or
`--enabled` for ordinary parent-setting assessment. Its package-only identity
inspection does not replace the GET evidence required for selection updates.
Missing or mismatched GET evidence is an identity-validation failure, not proof
that PK-backed FSM updates lack a contract. Deletion remains unsupported until
the model-side enhancement is implemented; never prepare a delete package,
omit rows to imply removal, invent action columns or switch write adapters.

## Core Data Loader FSM handoff

1. Prepare the current-template FSM ZIP only after input and operation semantics
   pass. Preserve its native package members, headers, metadata and parent-child
   linkage. The review XLSX is not an import source.
2. Read [Data Loader](../../../../../core/data-loader/SKILL.md) and its
   [session protocol](../../../../../core/data-loader/references/session-protocol.md).
   From `core/data-loader`, start its persistent session:

   ```bash
   python3 -B scripts/upload_and_initiate.py --interactive-session \
     "<fsm-import.zip>" --task-context "<task-context.json>" \
     --task-name "Manage Document Type Security Profile" --sequence <sequence> \
     --token-cache auto --no-open-browser
   ```

   Use the actual active task-context sequence. Core must classify the captured
   source as FSM for this exact task; stop if it resolves as a native, REST or
   other load type. No business-object override is supplied. Authentication is
   owned by Core; preserve the backend-only/no-browser preference and stop for
   its declared authentication prerequisite when needed.
3. Retain the session handle. Evaluate Core's returned Task Hook resources using
   the captured FSM native members and scoped evidence, not reread disk input.
   `ora_rule_registry.json` compiles local validation only. Return the ordered
   resource results to that same pending process. Readiness is not approval.
4. Request Core's preview and display its Markdown verbatim. Core owns approval,
   immutable artifact binding, upload and initiation. After contextual approval,
   approve the same preview ID on the same process. Do not add a second approval
   question, restore a lost session or replay approval from an audit file.
   A changed target/source/scope or lost session requires a fresh validation and
   preview through Core.
5. Return the accepted-initiation report immediately. Submission acceptance is
   not completed configuration. Do not poll automatically. When status or
   verification is requested, use Core's declared FSM status/error workflow,
   including available ProcessLog, and supplied supported after-state evidence.
   For requested selection-update verification after Core success, use the
   declared Core GET readback to confirm the same selection and parent PKs,
   requested reference, and unchanged siblings/settings. Shared current FSM
   export remains available for full package reconciliation. If evidence is
   missing or the read fails, report business-state verification as incomplete.

## Current read and review workbook

Acquire current task data through the package workflow, then read it locally.
A user-supplied or retained package may also be reviewed with its observation
time and environment disclosed; it is current only when freshness is established.
Select exactly one requested profile and all of its document-type rows. Present
Environment, Profile, Enabled and Rule, followed by Document Type and Country.
Show View All only when explicitly true. Keep internal keys out of chat. If a
country name cannot be established from the source scope/reference data, report
the evidence gap. Missing source selects shared acquisition, never not-found.

For a requested review workbook, use the local converter:

```bash
python3 pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/scripts/profile_export_xlsx.py \
  --export-zip "<supplied-fsm-package.zip>" --profile-name "<exact-profile-name>"
```

The historical script/argument name describes its input format; it performs no
export, authentication or network call. Verify its one-sheet workbook, exact
profile and complete rows. This workbook is for review, never FSM import.
The converter publishes the destination atomically and never overwrites an
existing or concurrently created workbook.
`profile_rest.py` retains pure presentation compatibility only; every former
REST CLI command fails closed before authentication, network or file writes.

## Failures and persistence

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, timeout, process failure, artifact persistence and approval blockers.
Use Core's preflight, retry and diagnostic policy. Do not retry uncertain imports,
change routes or issue compensating writes automatically. Preserve partial
results and external request IDs safely, with secrets redacted.

Record project-owned runs, source references, requested/verified changes and
blockers under `project/{project_id}`; register durable artifacts, update project
state and append the prescribed token-usage log. Do not alter Data Loader or
make it persist artifacts outside its contract. An authoring request does not
authorize a live load or demonstrate successful FSM create/update execution.
