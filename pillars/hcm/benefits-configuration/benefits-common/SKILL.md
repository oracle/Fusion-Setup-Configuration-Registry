---
skill_id: "hcm.benefits-configuration.benefits-common"
name: "Benefits Common"
description: "Routes Benefits manage-profile-options, manage-common-lookups, and manage-value-sets requests to the existing Application Profile Option, Application Lookup, and Application Value Set Foundation Skills; other Benefits Common capabilities remain unsupported."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits Common"
functional_area_code: "ORA_BENEFITS_COMMON"
type: "advisory"
execution_mode: "advisory"
owner_team: "HCM Benefits Configuration pillar team"
version: "0.1.5"
inputs: ["implementation_objective", "profile_option_request", "lookup_request", "value_set_request", "fusion_environment_context"]
outputs: ["profile_option_routing", "lookup_routing", "value_set_routing", "implementation_gap"]
depends_on: ["core.fusion-api.apps-common.profile-options", "core.fusion-api.apps-common.lookups", "core.fusion-api.apps-common.value-sets"]
uses_core: ["core.fusion-api.apps-common.profile-options", "core.fusion-api.apps-common.lookups", "core.fusion-api.apps-common.value-sets"]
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
---

# Benefits Common

## Purpose

Route Benefits Common profile-option, common-lookup, and value-set
requests to the corresponding Application Foundation Skills through
the Benefits routing contracts. Preserve each foundation skill's
validation, execution workflow, and approval gates. Record requests
outside these supported capabilities as implementation gaps for the
HCM Benefits Configuration pillar team.

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Status

Benefits Common (`ORA_BENEFITS_COMMON`) supports the profile-option, lookup, and value-set
delegation below. Other capabilities remain placeholders.

## Profile Option Routing

For `manage-profile-options` / `Manage Profile Options`, follow
[the Benefits profile-option routing contract](manage-profile-options.md).
The contract includes known options as advisory references and accepts other
consultant-supplied exact codes without a prefix restriction.
Consumer dependency: **Application Profile Option Foundation Skill**, provided
by `core.fusion-api.apps-common.profile-options`. The owning core-skill team is
**Common Applications / ApplCore**. Do not create a Benefits-specific core skill.

## Lookup Routing

For `manage-common-lookups` / `Manage Common Lookups`, follow
[the Benefits lookup routing contract](manage-common-lookups.md).
Consumer dependency: **Application Lookup Foundation Skill**, provided by
`core.fusion-api.apps-common.lookups`. The owning core-skill team is
**Common Applications / ApplCore**. Do not create a Benefits-specific core skill.
Pass each consultant-supplied exact `LookupType` unchanged, including types
outside the known Benefits examples. Query current values through the provider
before proposing a change.

## Value Set Routing

For `manage-value-sets`, `Vacation Selling User Value Sets`, or `Manage Value Sets`,
follow [the Benefits value-set routing contract](manage-value-sets.md).
Consumer dependency: **Application Value Set Foundation Skill**, provided by
`core.fusion-api.apps-common.value-sets`. The owning core-skill team is
**Common Applications / ApplCore**. Do not create a Benefits-specific core skill.
Pass the exact consuming product's `ValueSetCode` unchanged. Both scoped references
currently have a validation gap for that identifier; labels are not codes.
Preserve `Manage Value Sets` as Benefits FSM source metadata.

## Handling Requests

For requests outside profile-option, lookup, and value-set delegation, explain that the requested
Benefits Common implementation guidance is not yet available.
Record the requested capability as an implementation gap and refer it to the
HCM Benefits Configuration pillar team. Do not infer task codes, business-object
mappings, API endpoints, or load instructions from this placeholder.

This advisory routing skill performs no external operations itself. Delegate
profile-option, lookup, and value-set reads and approved writes to each foundation skill's workflow.
