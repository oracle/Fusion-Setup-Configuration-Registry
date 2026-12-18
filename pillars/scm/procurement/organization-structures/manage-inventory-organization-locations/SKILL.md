---
skill_id: "scm.procurement.organization-structures.manage-inventory-organization-locations"
name: "Manage Inventory Organization Locations Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Inventory Organization Locations under the Organization Structures functional area."
layer: "pillar"
pillar: "SCM"
offering: "Procurement"
functional_area: "Organization Structures"
functional_area_code: "ORA_ASK_ORGANIZATION_STRUCTURE"
task_code: "PO_MANAGE_INVENTORY_ORG_LOCATIONS"
task_name: "Manage Inventory Organization Locations"
parent_skill_id: "scm.procurement.organization-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM procurement pillar team"
version: "0.1.0"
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
  - "hcm.global-human-resources.locations.manage-locations"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/organization-structures/manage-inventory-organization-locations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/organization-structures/manage-inventory-organization-locations/current/"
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
  - "Delegates location operations to the existing HCM Manage Locations skill and its declared approval gates."
required_privileges: []
---

# Manage Inventory Organization Locations Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Inventory Organization Locations` under `Organization Structures`.

## Setup Task Skill Contract

- task_code: `PO_MANAGE_INVENTORY_ORG_LOCATIONS`
- task_name: `Manage Inventory Organization Locations`
- parent_skill_id: `scm.procurement.organization-structures`
- pillar: `SCM`
- offering: `Procurement`
- functional_area: `Organization Structures`
- functional_area_code: `ORA_ASK_ORGANIZATION_STRUCTURE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Inventory Organization Locations` under `Organization Structures`.

## Setup Task Metadata

- Task name: `Manage Inventory Organization Locations`
- Task code: `PO_MANAGE_INVENTORY_ORG_LOCATIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## HCM Manage Locations Routing

Route location planning, reads, searches, creation, edits, deletion, and validation
to [HCM Manage Locations](../../../../hcm/global-human-resources/locations/manage-locations/SKILL.md)
(`hcm.global-human-resources.locations.manage-locations`). Load that skill and
its applicable declared resources before preparing or executing the operation.

The supplied [manage-locations.md](../../../../hcm/global-human-resources/tests/task-level/manage-locations.md)
is the HCM task's static test contract. It identifies the source skill above;
it is not an executable workflow or authorization for live Fusion operations.

Pass `implementation_objective`, the active `project_context`,
`setup_task_scope`, and `setup_data_artifacts` to HCM. Preserve the selected
environment, requested operation, supplied location values, effective date,
and resolved identity/reference evidence in that context. Retain the originating
SCM task `PO_MANAGE_INVENTORY_ORG_LOCATIONS` for sequencing and audit, while
using HCM task `PER_MANAGE_LOCATIONS` for its delegated execution contract.
Ask only for business inputs that remain unresolved under the HCM rules.

HCM owns location field and reference validation, live schema retrieval,
date-effective behavior, preview, execution, and verification. Delegate every
location operation to that HCM skill, which owns the registered business object
`Location` and its operation-specific execution choices. This SCM wrapper does
not select or invoke an API, Apps Common skill, or loader. The generated FSM
metadata describes the SCM catalog task and does not override the HCM route.

Carry a create, edit, or supported date-effective delete through the HCM
workflow, including its preflight, immutable preview, approval, and verification
requirements. Leave approval collection to the owning workflow without
requesting duplicate approval. Preserve HCM's
restrictions on physical deletion, effective dates, and optional child/EFF
changes. Export only when explicitly requested. Oracle Search setup or
re-ingestion remains a separate explicit request governed by HCM's own plan
and approval gates.

Return the HCM plan, routing, validation results, and artifact/run references
to this SCM task. Keep durable evidence in the active project workspace and
record token usage under the declared policy. Stop on unresolved identity,
missing prerequisites, unsupported operations, or delegated failures; preserve
sanitized diagnostics and follow the owning workflow's retry and recovery
rules. Do not bypass a blocker with another environment, browser, direct REST
call, or alternate loader. Never persist credentials or tokens in project
artifacts.

## Export, Import, and Validation Delegation

For location export, import, setup-data validation, or reference-data validation,
use the same HCM Manage Locations handoff above. HCM determines its applicable
shared/core dependencies, business-object metadata, and approval gates. Export
requires an explicit user request. Do not initiate a second execution path from
this wrapper or interpret its generated FSM field as an import instruction.

`CSVExportImportSupportedFlag` is `Y` for the SCM catalog task. This capability
flag is catalog metadata; actual execution follows the delegated HCM contract.

Preserve this originating task metadata in the HCM handoff:

- Offering: `Procurement`
- Functional area / Setup Object: `Organization Structures`
- Setup task name: `Manage Inventory Organization Locations`
- Setup task code: `PO_MANAGE_INVENTORY_ORG_LOCATIONS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `scm.procurement.organization-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
