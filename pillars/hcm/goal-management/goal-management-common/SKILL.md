---
skill_id: "hcm.goal-management.goal-management-common"
name: "Goal Management Common Implementation Guidance"
description: "Provides HCM Goal Management implementation guidance for the Goal Management Common functional area."
layer: "pillar"
pillar: "HCM"
offering: "Goal Management"
functional_area: "Goal Management Common"
functional_area_code: "ORA_GOAL_MANAGEMENT_COMMON"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM goal management pillar team"
version: "0.1.0"
inputs:
  - "goal_management_rest_execution_preview"
  - "implementation_objective"
  - "project_context"
  - "goal_management_common_scope"
  - "goal_management_common_requirements"
outputs:
  - "goal_management_rest_execution_result"
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.data-loader"
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/goal-management-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/goal-management-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/goal-management-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "FND_MANAGE_PROFILE_OPTIONS"
  - "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
  - "FND_MANAGE_COMMON_LOOKUPS"
  - "FND_MANAGE_VALUE_SETS"
  - "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
  - "FND_MANAGE_REFERENCE_DATA_SETS"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "The owning Goal Management task may delegate supported writes to Core Data Loader and retain sanitized project evidence."
required_privileges:
  - "Fusion privileges appropriate to the owning Goal Management operation."
---

# Goal Management Common Implementation Guidance

For create/update, [provider capability routing](mutation-routing.md) is authoritative: use supported Core Data Loader providers and follow the declared pre-submission HDL recovery. Direct REST mutation and recovery are disabled.

## Purpose

Provides HCM Goal Management implementation guidance for the Goal Management Common functional area.

## When to Use

Use this functional-area skill after Goal Management scope is confirmed and the project needs common setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Goal Management` (`ORA_GOAL_MANAGEMENT`)
- Functional area / Setup Object: `Goal Management Common` (`ORA_GOAL_MANAGEMENT_COMMON`)

## Setup Tasks

1. [Manage Profile Options](manage-profile-options/SKILL.md) (`FND_MANAGE_PROFILE_OPTIONS`)
2. [Manage Administrator Profile Values](manage-administrator-profile-values/SKILL.md) (`FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`)
3. [Manage Common Lookups](manage-common-lookups/SKILL.md) (`FND_MANAGE_COMMON_LOOKUPS`)
4. [Manage Value Sets](manage-value-sets/SKILL.md) (`FND_MANAGE_VALUE_SETS`)
5. [Manage Descriptive Flexfields](manage-descriptive-flexfields/SKILL.md) (`FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`)
6. [Manage Reference Data Sets](manage-reference-data-sets/SKILL.md) (`FND_MANAGE_REFERENCE_DATA_SETS`)

## Retired registrations

The former Currency, Extensible Flexfield, and Key Flexfield registrations are
retired from Goal Management. Their original content is retained as deprecated
reference documentation, not executable skills. See the
[retirement and dependency review](skill-retirement-review.md) for the catalog
evidence, archived content, migration guidance, and pending owner approvals.
Do not discover or execute these references as setup tasks.

## Inputs

- `implementation_objective`
- `project_context`
- `goal_management_common_scope`
- `goal_management_common_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

For a Goal Management REST mutation, ESS submission, or other live operation,
apply the shared [Goal Management approval convention](approval-convention.md).
Keep fingerprints and structured approval envelopes as internal integrity
bindings; never require a consultant to copy a SHA-256 value to approve an
unchanged preview. A `core.data-loader` route continues to use Core's
authoritative approval contract.

## Current Common-task routing

The generated child skills preserve catalog task identity and add Goal
Management business context. They are delegation facades, not owners of shared
setup REST mutations. Read and apply
[Goal Management Dependent Setup Routing](dependent-setup-routing.md) before
selecting any Common dependency operation.

Goal Management may invoke an owning provider's read interface to resolve an
existing value needed by a Goal Management object. Any create, update, delete,
deployment, import, or setup maintenance request must leave Goal Management as
an independent child route. `Manage Reference Data Sets` remains a
catalog-backed identity, but its execution belongs to
the owning Common workflow. Do not register its mutation APIs as
Goal Management-owned.

When a prompt contains a product-object request and Common work, create two
independent child routes. Approval for one child never authorizes the other.
For multiple dependency changes, use only the owning provider's declared bulk
or setup-import route; never loop single-record REST writes from this skill.

## Goal Management mutation execution boundary

Use [the loader-only execution boundary](rest-execution.md). Direct REST writes, batches
and saved REST recovery approvals cannot execute. Existing REST payload and
preview guidance describes domain validation only. Use the registered Core Data
Loader operation with all owning business checks and Core approval; stop with a
capability gap if that operation is unsupported. Read/search and delegated
provider workflows retain their declared contracts.

## Loader mutation validation

All four owning object skills use [loader-validation.md](loader-validation.md)
and `scripts/goal_management_loader_guard.py:GuardedApproval` for their Core
Data Loader session handoff. Core keeps transport and approval ownership; the
local guard checks shared policy execution and fresh business preconditions.

Library Goal staged identity repair follows
[library-goal-identity.md](library-goal-identity.md), including its explicit
terminal-upload-failure evidence gate for recovery. Recovery plans grant no write approval;
uncertain submissions remain blocked and Core owns fresh session authentication,
preview, approval and submission.

## Error handling and redaction

Follow [the error-handling guidelines](../../../../governance/error-handling-guidelines.md). Classify failures,
preserve verified partial outcomes, and stop on unsupported capability, missing
approval, or an uncertain submission. Core owns authentication, bounded retries,
polling, and provider diagnostics; never replay a live load or ESS request to
recover an unknown result.

Redact diagnostic output before displaying or persisting it. Never print or
persist credentials, authorization headers, tokens, token-cache contents, private
keys, tenant secrets, full base64 payloads, or sensitive employee/customer details.
Do not copy raw request/response bodies or provider logs into reports. Retain only
the sanitized failure class, stage, environment identifier, endpoint path, safe
object/job identifiers, status, ECID when available, artifact references, and
recommended action under the active project workspace. If a provider log contains
sensitive data, summarize the error safely rather than reproducing that data.

## Execution preflight

Before any side effect, resolve the active project and exact Run Book task,
approved scope, target environment/profile, current privileges, and supported
provider contract. Apply the owning task registry and [loader validation
handoff](loader-validation.md) to the captured source: verify current metadata,
identity, duplicates, references, dates, variant, child relationships, usage and
concurrency, payload/ZIP shape, and canonical source/destination containment.
Block missing or ambiguous evidence before dispatch; never waive a failed check.
Refresh these checks immediately before forwarding Core's contextual preview
approval through the retained guard. Do not reopen source files to substitute
for captured content, reconstruct lost approvals, or use direct REST writes.
