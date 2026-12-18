---
skill_id: "cx.customer-data-management.trading-community-foundation.manage-party-usages"
name: "Manage Party Usages Setup Task Guidance"
description: "Answers task-specific Manage Party Usages setup questions and exports or imports the complete task data as one unfiltered Oracle Fusion FSM package. Give documented UI guidance for individual setup; reserve live execution for the controlled whole-task FSM export/import route, including core.data-loader validation and approval for imports."
layer: "pillar"
pillar: "CX"
offering: "Customer Data Management"
functional_area: "Trading Community Foundation"
functional_area_code: "ORA_HZ_CDM_FOUNDATION"
task_code: "HZ_MANAGE_PARTY_USAGES"
task_name: "Manage Party Usages"
parent_skill_id: "cx.customer-data-management.trading-community-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "CX customer data management pillar team"
version: "0.9.0"
inputs:
  - "natural_language_request"
  - "operation"
  - "project_id"
  - "fusion_environment_context"
  - "setup_data_zip_path"
  - "execution_options"
  - "execution_approval"
outputs:
  - "task_guidance"
  - "configuration_export"
  - "export_submission_record"
  - "data_load_execution_result"
  - "immutable_import_preview"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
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
  - "exports"
  - "reports"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/customer-data-management/trading-community-foundation/manage-party-usages/"
    versioning_policy: "append-only"
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-party-usages/current/"
    versioning_policy: "append-only"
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
  - "After explicit approval, creates and polls one whole-task FSM export process and writes its ZIP or process log to the project workspace."
  - "After Core Data Loader approval, imports the whole-task FSM ZIP through core.data-loader and retains its execution evidence."
  - "Writes redacted execution, diagnostic, run, artifact-registry, state, and token-usage records under the selected project workspace."
required_privileges:
  - "Fusion privileges to discover the setup task and run setup task CSV exports."
  - "Fusion privileges required by Core Data Loader for FSM upload, initiation and requested status retrieval."
---

# Manage Party Usages Setup Task Guidance

## Purpose and Boundary

Use this skill to answer documented, task-specific questions about `Manage
Party Usages`, or to export/import its complete FSM setup package. Fix the task
identity to `HZ_MANAGE_PARTY_USAGES` under `Trading Community Foundation`.

For informational requests, provide the advisory guidance in
[Task Information and UI Guidance](#task-information-and-ui-guidance). Do not
open Fusion, inspect a configured environment, invoke an API, or create a
project artifact merely to answer an informational question.

For live execution, support only whole-task FSM export/import. Refuse filtered
exports, templates, direct REST or loader execution, and record-level
maintenance through this skill. Validation is permitted only as mandatory
preflight for an export or import.

## Task Information and UI Guidance

### What this task configures

Party usages define how persons or organizations can be used in application
business flows. The task lets an implementer define the usage itself and the
rules governing when it can be assigned, coexist with another usage, or
transition to another usage.

**Task location**

- Offering: `Customer Data Management`
- Functional area: `Trading Community Foundation`
- Task: `Manage Party Usages`
- FSM task code: `HZ_MANAGE_PARTY_USAGES`

### Create a party usage

1. In **Setup and Maintenance**, open the task location above.
2. Select **Actions > Create**.
3. In **Overview**, enter a unique **Code**, a **Name**, a party-usage
   **Type**, and optionally a description. The code cannot be changed after
   the party usage is created.
4. In **Assignment**, configure the applicable behavior:
   - **Restrict Manual Assignment** when only identified business events may
     create the assignment.
   - **Unconditional Assignment** when bulk import or a manual assignment may
     create it. This option is unavailable for predefined party usages.
   - **Restrict Manual Update** when only identified business events may
     update the assignment.
   - **Relationship Causes Assignment** when creating a party relationship
     should assign the usage.
   Add the relevant descriptions when needed.
5. In **Exclusivity Rules**, define the effective from/to dates for exclusive
   assignment, if applicable.
6. In **Incompatibility Rules**, select usages that cannot coexist with this
   one and, when needed, their effective dates.
7. In **Transition Rules**, select the target party usage and its effective
   dates. A transition can end-date the prior party usage.
8. Select **Save and Close**.

### Edit and design guidance

- An existing party usage code is immutable; update its name, description, and
  rule configuration instead.
- Use incompatibility rules for mutually exclusive lifecycle states, such as a
  prospect usage that must not coexist with a customer usage.
- Use transition rules to make lifecycle changes explicit and time-bound.
- Evaluate changes to assignment controls and rule dates with the business
  owners of the flows that assign party usages before saving them.
- Party Usage Filter Rules are a separate setup task. Use **Manage Party Usage
  Filter Rules** when a group of usages is needed to filter parties in the UI.

### Advisory versus execution requests

| User request | Skill behavior |
| --- | --- |
| “What is Manage Party Usages?” or “How do I create/edit a party usage?” | Answer from this section; no Fusion call or project artifact. |
| “Which rules should I use?” | Explain assignment, exclusivity, incompatibility, and transition rules; identify business-design decisions for the implementer. |
| “Create/edit/delete this party usage in Fusion.” | Provide the UI procedure only; do not execute record-level maintenance. |
| “Export/import Manage Party Usages.” | Use the controlled whole-task FSM workflow below. |

## Supported Operations

Export the complete unfiltered task through `shared.setup-export.task-level-export`.
Import one original whole-task FSM ZIP through `core.data-loader`.
For individual setup questions, provide the task UI guidance. Reject filtered,
record-level, loose CSV and template imports.

## Preparation and Approval

Resolve the implementation project, configured environment, privileges and fixed
task context for `HZ_MANAGE_PARTY_USAGES` before execution. Validate canonical source and output
paths inside the selected project, including symlinks and overwrite conflicts.
Use `ora-resource/ora_reference_lookups.md` for the exact task lookup.
Authentication follows the declared Core workflow and its managed external token
cache. Keep credentials and token contents out of all project artifacts.

Exports require one approval binding source, task, whole-task scope, destination
and execution options immediately before the exporter runs. An export preview
binds the request fields because the output ZIP does not exist yet.
Imports use Core Data Loader's source review, Task Hook preflight and single
approval workflow. Task rules finish before Core renders the immutable preview.
Core owns approval recording, upload, initiation and recovery.

## Whole-Task FSM Export


1. Resolve or create `project_id`, then select the sole active environment from
   the configured Fusion properties without asking the user to restate it.
   Ask only if environment configuration is absent or genuinely ambiguous.
   Complete authentication and the read-only preflight defined by
   `ora-resource/ora_reference_lookups.md` and
   `ora-resource/ora_input_validation.md`. Search by the fixed task name with
   no offering or functional-area filters, then require exactly one row whose
   name/code are `Manage Party Usages` / `HZ_MANAGE_PARTY_USAGES` and whose
   availability and CSV-support flags are `Y`. Treat omitted live hierarchy
   fields as unavailable metadata, not as a mismatch; bind the offering and
   functional area from this task's fixed catalog-backed context. A nonblank
   contradictory live hierarchy value remains a blocking mismatch.
2. Fix `template_only=false` and `export_criteria=[]`. Refuse filters,
   business-object subsets, and template/specification requests.
3. Persist `export-approval-preview.json`, show the complete consolidated
   summary, and ask once for the standalone response `approve`. Do not create
   an export process before this approval.
4. After preview and approval verification, route exactly one submission
   through the shared exporter:

   ~~~bash
   python3 -u shared/setup-export/task-level-export/scripts/export_setup_task_csv.py \
     --data \
     --task-code HZ_MANAGE_PARTY_USAGES \
     --offering-name "Customer Data Management" \
     --functional-area-name "Trading Community Foundation" \
     --project-id "{project_id}" \
     --output-dir project/{project_id}/exports/customer-data-management/trading-community-foundation/manage-party-usages/ \
     --token-cache auto \
     --wait-seconds 300 \
     --poll-interval 10
   ~~~

5. Wait on the same process until it exits. Persist its `ProcessId` as soon as
   returned; never infer failure from an initially empty output buffer.
   Command-runner output yield is not process completion. When the runner
   returns a live session or cell identifier, retain it and resume that exact
   session until the exporter exits. Do not start a replacement command, mark
   the export pending, or give the user a final result merely because output
   temporarily stops or the orchestration wrapper yields control.
6. Interpret polling completion only from the exporter process exit:
   - exit `0`: retrieve and verify `FileContent`;
   - exit `3`: the declared 300-second polling window expired; persist the
     `ProcessId`, last status, and elapsed wait, then stop without resubmission;
   - any other nonzero exit: classify and persist the failure using
     `ora-resource/ora_error_handling.md`.
7. On success, verify the ZIP, calculate SHA-256, register it, and update project
   state. On timeout or uncertain response, preserve the same identifier and do
   not submit a replacement automatically.

## Whole-Task FSM Import Through Core Data Loader

1. Require one explicit original task ZIP and the exact target environment.
   Preserve the archive bytes and basename. Reject loose CSVs, multiple archives,
   edited/repacked packages and partial task scope.
2. Run the local package check before Core preflight. The task-specific validator
   uses Core's bounded ZIP/CSV processing and checks completed export metadata,
   task identity and populated data. This operation is local and read-only.

   ```bash
   python3 pillars/cx/customer-data-management/trading-community-foundation/manage-party-usages/scripts/validate_task_package.py "{setup_data_zip_path}"
   ```

3. Invoke `core.data-loader` with `dataloader_import_mode=FSM`, the fixed task
   context, project, target and exact validated ZIP. Follow its manifest for the
   current task-context, Run Book, privilege and metadata prerequisites. Complete
   the Core preflight below to persist the final immutable artifact. Then follow
   Core's Task Hook `data-load` route, evaluate all read-only rules and use
   `build-data-load-preview` for that exact artifact before requesting approval.
   Retain the preview and rule evidence internally. Run from the repository root.

   ```bash
   python3 core/data-loader/scripts/upload_and_initiate.py "{setup_data_zip_path}" \
     --preflight-envelope-output "{internal_preflight_envelope_path}"
   ```

4. Core presents its immutable archive preview and obtains approval. After the
   user's approval, follow Core's Task Hook `approve-data-load-preview` and
   `verify-approved-data-load-archive` steps. Write the returned envelope object
   unchanged to `{internal_task_validation_envelope_path}`. Do not construct or
   modify it manually. If it is missing or invalid, stop and return through Core's
   Task Hook workflow. Resume with both retained envelopes for the same artifact:

   ```bash
   python3 core/data-loader/scripts/upload_and_initiate.py \
     --approved-preflight-envelope "{internal_preflight_envelope_path}" \
     --task-validation-envelope "{internal_task_validation_envelope_path}" \
     --approve-upload
   ```

5. Core owns FSM classification, UCM upload, initiation, approved-artifact reuse
   and any supported retry. Apply only the options that Core exposes. Custom
   source-target revision overrides and task-local revision-mismatch retries are
   unsupported by this route. If the target rejects the Core FSM contract, stop
   with the diagnostic and retain accepted-upload/request evidence for recovery.
6. Persist the exact Core result, archive hash and external identifiers in the
   project. An accepted initiation is followed by Core's user-facing result.
   Retrieve status and FSM ProcessLog through Core when the user requests status,
   progress, results or errors. Reconcile uncertain outcomes before a new load.

## Error and Retry Contract

Follow `ora-resource/ora_error_handling.md` and the delegated service's error
handling. Retain partial successes and external identifiers. Report failure class,
target, task, last status, elapsed wait, diagnostic path and the supported recovery
action. A changed or missing approved artifact requires Core revalidation and
fresh approval. Keep logs redacted and register evidence through project services.

## Result and Evidence Contract

Store exports under `project/{project_id}/exports/customer-data-management/trading-community-foundation/manage-party-usages/`.
Store task checks, Core preflight references, load results and verification under
`project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-party-usages/`.
Register artifacts, update project reports and record durable runs and token usage.
Core owns transient approval-state retention and cleanup after evidence handoff.
Report initiated, pending, failed and verified outcomes accurately. A successful
HTTP response alone does not establish business correctness. On a verification
request, re-export and compare the approved whole-task setup.

## Golden Scenarios

- A matching completed original task export passes local validation and enters
  Core preflight before any upload approval.
- Wrong-task, incomplete, malformed, excessive or empty packages stop locally.
- Missing context, unsafe paths, privileges or Task Hook failures block approval.
- A later approval resumes the exact Core preflight and immutable archive.
- Core reports partial upload/initiation failures with evidence for reconciliation.
- An export timeout resumes the same captured process through the exporter.

## Sources

- `knowledge/setup-task-catalog/effective/setupTasksAll.json`
- `https://docs.oracle.com/en/cloud/saas/sales/fasqa/how-do-i-manage-party-usages.html`
- `https://docs.oracle.com/en/cloud/saas/customer-data-management/faicd/toc.htm`
- `shared/setup-export/task-level-export/SKILL.md`
- `core/data-loader/SKILL.md`
- `https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-fscmrestapi-resources-11.13.18.05-setuptaskcsvimports-post.html`
- `ora-resource/ora_reference_lookups.md`
- `ora-resource/ora_input_validation.md`
- `ora-resource/ora_error_handling.md`
