---
skill_id: "hcm.benefits-configuration.benefits-program-and-plan-hierarchy"
name: "Benefits Program and Plan Hierarchy"
description: "Routes supported Benefits plan creation requests to the plan-only workflow under the catalog's Benefit Programs task and value-set work through Benefits Common to the Application Value Set Foundation Skill. Benefits program creation is not implemented."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits Program and Plan Hierarchy"
functional_area_code: "ORA_BENEFITS_PROGRAM_AND_PLAN_HIERARCHY"
type: "orchestration"
execution_mode: "assisted"
owner_team: "HCM Benefits Configuration pillar team"
version: "0.3.3"
inputs: ["implementation_objective", "benefit_plan_requirements", "value_set_request", "fusion_environment_context"]
outputs: ["benefit_plan_import_result", "value_set_routing", "implementation_gap"]
depends_on: ["hcm.benefits-configuration.benefits-common"]
uses_core: []
persists_project_state: false
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact accounting is available"
  required_fields: ["activity_start_time", "skill_id", "task", "trigger", "artifacts_written", "files_read", "estimated_input_tokens", "estimated_output_tokens", "estimated_total_tokens", "estimation_method", "notes"]
side_effects: []
required_privileges: []
required_setup_tasks:
  - "BEN_MANAGE_BENEFIT_PROGRAMS_DETAILS"
---

# Benefits Program and Plan Hierarchy

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Route supported Benefits plan creation requests to the Benefit Programs setup task
and value-set work to Benefits Common.

## Routing

For requests to create a supported benefits plan, invoke
[Benefit Programs](benefit-programs/SKILL.md) explicitly. The task skill owns
template selection, preview and approval, import execution, and result
validation.

The task name follows the Fusion catalog. Program creation is unsupported;
do not interpret a request to create a Benefits program as a request to import
a plan package.

## Benefits Common Value Set Routing

When the request or a dependent program/plan hierarchy setup requires
`manage-value-sets`, `Vacation Selling User Value Sets`, or `Manage Value Sets`,
delegate to [Benefits Common](../benefits-common/SKILL.md)
(`hcm.benefits-configuration.benefits-common`) using its
[value-set routing contract](../benefits-common/manage-value-sets.md).
Consumer dependency: **Application Value Set Foundation Skill**, provided by
`core.fusion-api.apps-common.value-sets` and owned by
**Common Applications / ApplCore**.

Pass the consuming product, target environment, requested operation/outcome,
each exact product-required `ValueSetCode` unchanged, and its source evidence.
Both scoped references currently lack an exact code: record an input validation
gap and request authoritative product evidence; do not invent an identifier or
derive one from a label or FSM task code. Preserve `Manage Value Sets` as
Benefits FSM source metadata in the handoff and returned evidence.

Require Benefits Common to resolve the exact definition and query current values
through the foundation skill before proposing a change or a dependent hierarchy
configuration change. Missing identifiers, ambiguous results, failed reads,
unsupported operations, or insufficient privileges block the affected proposal
and execution. Return the provider gap and recommended action to the originating
request; retain provider evidence for the dependent task.

Root value-set definitions remain read-only under the existing provider contract.
For supported child-value mutations, follow Benefits Common's provider workflow:
present the exact target environment, operation, and payload and obtain explicit
approval immediately before execution. Do not retry a mutation automatically.
Return provider results and sanitized diagnostics to the originating request.
Do not bypass Benefits Common with direct core execution, REST, browser, FSM, or
loader calls for this work, or create a duplicate Benefits-specific core skill.

This delegation adds no catalog setup tasks or loader mappings and does not
replace the Benefit Programs plan import workflow or its approval gates.

## Setup Tasks

1. [Benefit Programs](benefit-programs/SKILL.md) (`BEN_MANAGE_BENEFIT_PROGRAMS_DETAILS`)
