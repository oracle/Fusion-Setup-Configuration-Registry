---
task_code: "HRT_MANAGE_TALENT_NOTIFICATIONS"
task_name: "Talent Notifications"
parent_skill_id: "hcm.hcm-tool.talent-profile-notifications-and-alerts-configuration"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Talent Profile Notifications and Alerts Configuration"
functional_area_code: "CUSTOM_TALENT_PROFILE_NOTIFICATIONS_AND_ALERTS"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Talent Notifications

Use the [parent skill](SKILL.md) for request classification, business clarification,
complete inventory review, selection, approval, and continuation. Creating a
runbook does not execute its configuration.

Only `inspect_current_settings` and `implementation` may reach authenticated
preflight and approved exports. The first ends at inventory review; only the
second may prepare changes and delegate submission to `core.data-loader`.

Task CSV export/import support is Y. Use
`shared.setup-export.task-level-export`, then
`shared.validation.setup-data-validator`, then (implementation only)
`core.data-loader`. Skip the auxiliary REST probe by default; only explicitly requested diagnostics
select the bounded GET, whose failures are advisory for FSM. It proves read capability, never notification
identity, current state, or readback. No REST writes, HDL, browser automation,
or task-local network adapter are permitted.

Preserve the parent's preparation, existing-record, proxy/Run Book recovery,
and automatic status-monitoring policies. Reuse valid native templates; obtain
fresh business-state evidence when required. Import status alone is not verified
configuration; saved-settings readback retains its own authorization.

See the [execution contract](references/execution-contract.md) for exact schema,
dynamic ProductCode HRT eligibility, provider-key rules, raw-row preservation,
minimal packaging, and verified readback. See the
[review contract](references/selection-review.md) for chat and selection CSV.
