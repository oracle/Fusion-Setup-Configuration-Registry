---
skill_id: "erp.project-financial-management.project-foundation.manage-service-types"
name: "Manage Service Types Setup Task Guidance"
description: "Read and maintain service type lookup codes, supported lookup-code DFF values, and fixed lookup type text through Apps Common Lookups."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_SERVICE_TYPES"
task_name: "Manage Service Types"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.0"
inputs:
  - "project_context"
  - "target_environment"
  - "active_task_context_for_live_setup"
  - "operation"
  - "exact_lookup_code_for_read"
  - "records_or_lookup_type_text"
  - "complete_target_bound_snapshot"
  - "deployed_dff_evidence_when_requested"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "execution_result"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.runbook"
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-service-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-service-types/current/"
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
  - "Delegates approved single and bulk service type code creates and standard-field updates to Apps Common Lookups."
  - "Applies approved DFF changes to verified existing children after the required readbacks."
  - "Delegates approved changes to Meaning and Description on the fixed service type lookup."
  - "Prepares an explicitly requested native maintenance package for the owning Data Loader workflow."
required_privileges:
  - "Standard Lookup and applicable DFF read and maintenance privileges for PJF_SERVICE_TYPE."
---

# Manage Service Types Setup Task Guidance

## Purpose and scope

Maintain the lookup codes used to classify project service types.
Bind **Project Financial Management / Project Foundation**, catalog task
PJF_MANAGE_SERVICE_TYPES and existing extensible Standard Lookup PJF_SERVICE_TYPE.
Use Apps Common Lookups and the shared Fusion REST client for standard
reads and writes, including ordinary single and bulk creates. The catalog
export/import flags describe Fusion capabilities.

Apply the compiled [task rules](ora-resource/ora_rule_registry.json) in order and
load the owning resource tables for each applicable node. Require an active Run
Book and the exact Manage Service Types task context in the selected environment. Establish
identity, privileges and a genuine fresh snapshot using the
[read-only resolvers](ora-resource/ora_reference_lookups.md).

| Intent | Execution |
|---|---|
| Inspect the fixed lookup type or list its codes | Read the parent or the complete code collection through Apps Common Standard Lookups |
| Read an existing service type code | Read the exact code through Apps Common Standard Lookups |
| Validate | Check a proposed create batch and show the result without a write |
| Create one or more codes | Create absent codes under one approval for the batch |
| Create codes with DFF values | Approve the base creates and DFF intent together. Verify all bases before any DFF PATCH |
| Change saved standard fields | Use `update_code` on exact existing codes |
| Change saved DFF values or select an enabled context | Use `update_dff` and the [DFF workflow](references/dff-routing.md) |
| Change the lookup type's Meaning or Description | Use `update_lookup_type` on the fixed existing lookup |

## Intake and preview

Use one operation per request. For code validation and maintenance use a nonempty `records`
list. New codes require exact `LookupCode` and `Meaning`. Supported standard
fields are Meaning, Description, Enabled (Y or N), Start Date, End Date,
Display Sequence and Tag. For an absent code, include the default Enabled Y
when the flag was omitted. Leave other unsupplied fields out of the create
body. For an existing record, use only supplied changes or equality checks.
The [input rules](ora-resource/ora_input_validation.md) and
[defaults](ora-resource/ora_defaulting_rules.md) own the checks and values.

Preserve case and existing identifiers. For a new code with whitespace, ask
for a confirmed underscore-separated code before rechecking the whole request.
An existing code keeps its exact key, including embedded spaces. A standard update needs
an independently verified returned code item. DFF writes on existing codes
with whitespace are blocked. Code rename/delete, translations, lookup type
creation/deletion, and changes to another lookup type are outside the scope.

Use `scripts/plan_request.py` for offline planning. The task entry point binds
the fixed lookup and uses the Project Foundation
[lookup planner](../scripts/standard_lookup_plan.py). Supply the request file
from the selected project's artifacts or baselines with `--request`,
`--project-id` and `--environment`. Pass the latest applicable live snapshot
through standard input using `--snapshot -`. Use `--target-origin` for
code and DFF item PATCH proposals. Supply `--dff-evidence` for any absent
code or explicit DFF intent. The planner returns proposals with
`mutation_allowed: false`. Apps Common Lookups
owns preflight and live execution through its documented Standard Lookup route.

## Read the lookup or an existing code

For a lookup type read or list request, resolve the fixed parent. Report its
requested fields, or page the complete code collection with exact identities.
Use the run's selected target and return only the requested business fields.

Use `read_service_type_item` for a standalone read of a base lookup code.
The resolver checks the complete collection and can retry the item read with
the exact code encoded once if Fusion's returned link double-encodes spaces
or apostrophes.
Return the independently verified standard fields for the exact code. Keep the
selected GET and its failure evidence in runtime memory for this request.

## Ordinary single and bulk creates

Read the fixed parent and complete collection. For any absent code read the
deployed DFF metadata and check each new row through the [DFF workflow](references/dff-routing.md).
Use the ordinary create preview when the validated request has no pending DFF
changes. A matching existing row is an exact no-op. Hold an existing conflict
or duplicate Meaning before presenting the batch. Show `ordinary_create_preview`, the exact target, endpoints and
bodies, including resolved defaults. Obtain one explicit approval and retain
`ordinary_create_preview_sha256` in the live approval context. Disclose that
completed saves can remain if a later step fails.

Before each POST, refresh the parent and complete collection. Confirm that
protected state and earlier verified saves still match. Check the next code's
absence and Meaning uniqueness. Refresh deployed DFF metadata and replan the
next approved record. Require an empty pending DFF list and compare its
endpoint and body with the retained, fingerprint-verified batch preview.
Submit once with upsert disabled. Independently GET the saved item through
Fusion's returned self link and verify it against the collection before
proceeding. A changed scope or baseline requires reconciliation and fresh
approval. An all-matching batch or validate-only request requires no approval.

## Standard field updates

Read the exact code item via its returned self link after resolving the
complete collection. Compare requested and saved fields. For a date change
validate the effective date pair using the saved other date when omitted.
Fusion determines which otherwise valid fields are writable on the saved row.
Present the exact changed PATCHes for one batch approval. Recheck the code,
baseline and Meaning before each PATCH. Independently verify the saved changes,
omitted fields and protected state before continuing.

## Lookup type text updates

For `update_lookup_type`, supply a `lookup_type` object with Meaning,
Description, or both. Read the parent through Apps Common Lookups, including
LookupType, CustomizationLevel, Meaning, Description, ModuleId and
RestAccessSecured. The planner uses the parent snapshot. Independently capture
and compare the complete code collection to verify preservation after a write.

Only Meaning and Description can change in this operation. When neither value changes, return
`ALREADY_CONFIGURED`. Otherwise show the exact parent, current and proposed
text and approved PATCH body. Check the live parent again before sending one
PATCH, then independently verify changed and omitted text plus Module,
Configuration Level and REST Access Secured. Verify all prior code values
against their captured baseline.

## Explicit native maintenance

The separate native workflow remains available when the user explicitly
requests an FSM package or native maintenance, including a qualified
native Description or Tag clear. Resolve a fractional Display Sequence as
a business clarification before preparing a standard or native mutation.
Use the complete selected-route baseline to propose distinct nearby unused
integers, including disabled rows and batch reservations in the occupancy
check. Revalidate confirmed choices against current state.
Use the [native contract](references/native-fsm-contract.md) and its owning export and
Data Loader workflows. Select this route from explicit intent before
external work. DFF requests stay in the Standard Lookup workflow, and
a failed REST operation stays in read-only reconciliation. Apply the
owning task's native evidence checks to explicit native maintenance.

## Verification, recovery and evidence

For code operations, require independent item and complete collection reads.
For DFF changes also verify the saved DFF child and preserved values. Compare
business values and report what Fusion supplied for omitted new fields.
A batch is non-atomic. Stop remaining writes on the first failure, uncertain
response or mismatched readback. Reconcile with reads and retain outcomes per
code, including unattempted rows. A verified base with unverified DFF remains
`PARTIALLY_CONFIGURED`. A lost or indeterminate
write result is `UNKNOWN`. A corrective write needs a fresh preview and
approval. Never automatically retry or replay a submission. Recover a DFF-only
failure without replaying the base create.

Record the result with task code, environment, operation, route, requested and
observed values, verification and preservation status, per-code base and DFF
outcomes, diagnostics and artifact references. Register sanitized project
artifacts and run evidence using the declared project services. Redact
credentials, tokens, headers and sensitive setup values from results and
diagnostics. Keep opaque returned links in runtime memory and credentials
outside the project.

## Target acceptance

In an approved test environment, qualify the Service Types parent and permissions. Choose an exact existing code for read acceptance. Qualify
single and bulk code creation, exact no-op and conflicts, all supported code
fields, and Meaning/Description updates with protected controls preserved.
Use actual deployed DFF metadata to qualify all new codes and existing-code
updates. Verify an enabled-context write only where the context and segment are
deployed. Record live observations and any route limitations before rollout.
