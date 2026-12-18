---
skill_id: "hcm.workforce-absence-management.absence-management-common.manage-common-lookups"
name: "Manage Common Lookups Setup Task Guidance"
description: "Provides Absence common lookup scope and acceptance guidance, delegating supported type, code and translation operations to the Apps Common Lookups provider."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Absence Management"
functional_area: "Absence Management Common"
functional_area_code: "ORA_ABSENCE_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_COMMON_LOOKUPS"
task_name: "Manage Common Lookups"
parent_skill_id: "hcm.workforce-absence-management.absence-management-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce absence management pillar team"
version: "1.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "lookup_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
depends_on:
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.lookups"
uses_core:
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence-management-common/manage-common-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence-management-common/manage-common-lookups/current/"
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
  - "Delegates supported common lookup type or code creation, update, or deletion to the core Lookups provider after exact approval."
required_privileges:
  - "Access to read the selected lookup resource and the provider privileges required for the requested type or code operation."
---

# Manage Common Lookups Setup Task Guidance

## Purpose

Provides Absence common lookup planning, provider routing, and acceptance
guidance under `Absence Management Common`. The pillar owns Absence scope and
acceptance; the core provider owns supported operations and technical execution.

## Product Guidance Consumption

**Use when:** analyzing or performing explicit common lookup type or code setup
for an Absence Management requirement.

Read **Absence Management Setup Document** in the
[reference catalog](../../../../../knowledge/product-guidance/pillars/hcm/absence-management/reference.md#absence-management-setup-document)
and apply the offering's [consumption contract](../../SKILL.md#product-guidance-consumption).
Use the lookup topic listed in Oracle's
[setup-task guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faiam/setup-tasks-for-implementing-absence-management.html)
to identify the requested setup purpose and consuming Absence field. Distinguish
lookup configuration from selecting an existing LOV value. Keep the declared
Common lookup view and core provider's customization restrictions; a product
guide's global-absence task label does not authorize a different view or route.
Report any required lookup change as a separate explicit dependency rather
than creating a code to repair an empty LOV result.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_COMMON_LOOKUPS`
- task_name: `Manage Common Lookups`
- parent_skill_id: `hcm.workforce-absence-management.absence-management-common`
- pillar: `HCM`
- offering: `Workforce Absence Management`
- functional_area: `Absence Management Common`
- functional_area_code: `ORA_ABSENCE_MANAGEMENT_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill for explicit common lookup type or code configuration, or
supported translation inspection. Distinguish a type from one of its codes and
confirm the requested operation before selecting the provider workflow.

## Setup Task Metadata

- Task name: `Manage Common Lookups`
- Task code: `FND_MANAGE_COMMON_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- Catalog CSV export/import eligibility: `Y`; not an execution route or approval
- Data Loader import mode: `FSM`
- Business Object: ``

## Direct Core Lookups Workflow

Read [Apps Common](../../../../../core/fusion-api/apps-common/SKILL.md), the
[Lookups provider](../../../../../core/fusion-api/apps-common/lookups/SKILL.md),
and its [Common Lookups reference](../../../../../core/fusion-api/apps-common/lookups/references/common-lookups.md)
before execution. Follow Global Human Resources' direct-provider pattern:
`core.fusion-api.apps-common` → `core.fusion-api.apps-common.lookups`, with
the Common lookup view for this task. Do not select another offering's lookup
skill or duplicate transport, authentication, endpoint, or payload construction
in this pillar.

The selected provider requires environment, lookup request and execution
options. Standalone lookup operations do not require a Run Book, setup-task
planner, Task Hook or FSM import. Keep the Absence metadata below for project
traceability. Catalog FSM mode and export/import flags remain metadata; do not
use a loader, browser, direct client call, or alternate import to bypass the
provider's missing capability, identity, privilege or approval checks.

| Request | Current core Common lookup capability |
| --- | --- |
| Read, create, update or delete a common lookup type | Supported provider operation, subject to current metadata, privileges and exact write approval |
| Read, create, update or delete a code in a common lookup type | Supported provider operation with resolved type/code identity and exact write approval |
| Read lookup-code translations | Supported read with resolved code and language |
| Write a translation or configure a different lookup view | Follow the selected core view's declared capability; stop if the required operation is undeclared |

The current [Oracle Common Lookups endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-common-lookups.html)
and [lookup-code endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-common-lookups-lookup-codes-adf.html)
document type and code operations. A documented endpoint does not establish
that a seeded resource or field is editable in the selected environment.

1. Confirm project context, exact target environment, explicit operation,
   lookup view and `LookupType`. For an existing code, require its exact code or
   enough meaning/context to resolve one code. For a new code, require its
   proposed code and meaning; a new type requires its own explicit definition
   request. Preserve supplied country, language or reference-data-set scope
   and resolve how the selected provider supports it. Do not silently turn
   missing scope into a confirmed global value or invent a country finder.
2. Delegate authoritative discovery and identity resolution to the provider.
   Match type/code exactly; when resolving a meaning, require one complete
   case-insensitive match in the requested scope and language. Inspect current
   status/dates when deciding availability. Zero results mean missing;
   multiple matches mean ambiguous. Do not accept a partial match, derive an
   item identity from a meaning, or reuse keys from another environment.
3. For a create, read the intended scope and prove absence of the proposed
   type/code, including disabled and expired records; reject conflicting
   matches. Do not create a missing type while
   adding a code unless that separate operation was explicitly requested and
   approved. For update/delete, re-read the exact current item and use the
   provider's supported resource keys or returned item link.
4. Let the provider validate its current fields, required inputs, customization
   restrictions, privilege and minimal request body. Preserve unrequested
   update values. Verify configuration-level and delivered-code restrictions
   against the current [Oracle lookup rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/overview-of-lookups.html).
   Do not rename identity keys, change the lookup's configuration level or
   relax seeded/security restrictions to make a change possible. A mutable
   field hint alone is not proof that the selected seeded item can be changed.
   Upsert requires explicit selection
   of the documented behavior; an ordinary create must not silently become an
   update. Translation reads do not imply translation-write support.
5. Present the exact environment, operation, type/code or returned identity,
   current state, delta and provider-owned payload or immutable artifact.
   Obtain approval immediately before a supported write and invoke it once.
   If identity, current state, metadata or the approved payload changes, obtain
   new approval for the revised action. Do not retry an uncertain mutation
   automatically; read-only discovery does not require mutation approval.
6. Re-read through the same provider to verify the requested state, including
   confirmed absence after delete. Preserve partial or uncertain outcomes and
   safe error details. Persist the selected route, scoped identities, artifact
   references, validation result and next action in this task's project
   workspace. Redact credentials and sensitive lookup values.

The core provider owns discovery across Common, Standard, Generic and
Set-Enabled views when the lookup view is genuinely unresolved. Follow its
declared read-only discovery order and stop on its first exact match. A `401`
or `403` is an authentication/authorization failure, not proof of absence;
never switch views or create a resource to evade that failure.

## Absence Integration Boundary

Use this task when the requester explicitly wants to manage lookup setup.
Ordinary LOV selection in the six Absence setup skills keeps its existing
field-specific resolver and business-object workflow. Missing LOV results do
not authorize adding codes or changing their meanings, status or dates. Treat
an explicitly requested configuration change as a separate dependency with
its own provider preflight and approval; refresh the owning task's resolver
after the change before resuming its setup operation.

Use this task metadata when invoking those skills:

- Offering: `Workforce Absence Management`
- Functional area / Setup Object: `Absence Management Common`
- Setup task name: `Manage Common Lookups`
- Setup task code: `FND_MANAGE_COMMON_LOOKUPS`




## Failure and Recovery

Classify missing inputs, unsupported fields or undeclared operations as input
validation; conflicting lookup view or task metadata as catalog mismatch; and
missing exact write approval as an approval blocker. Delegate auth/authz,
transport and Fusion API handling to the provider. Stop on ambiguity, missing
capability or restricted metadata. Reconcile an uncertain write before a
separately approved retry; do not add job polling or a recovery import unless
the provider declares that workflow. Record safe diagnostics and next action
under the project; preserve prior values and successful partial results.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `lookup_request`
- `execution_options`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `execution_result`
- `diagnostics`
- `audit_summary`

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-absence-management.absence-management-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
