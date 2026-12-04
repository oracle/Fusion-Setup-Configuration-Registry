---
task_code: "PER_MANAGE_ENTERPRISE_HCM_INFORMATION"
task_name: "Manage Enterprise HCM Information"
parent_skill_id: "cx.service.users-and-security"
pillar: "CX"
offering: "Service"
functional_area: "Users and Security"
functional_area_code: "ORA_ASK_USERS_AND_SECURITY"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
depends_on:
  - hcm.global-human-resources.enterprise.manage-enterprise-hcm-information

---

# Manage Enterprise HCM Information

## Setup Task Metadata

- Task name: `Manage Enterprise HCM Information`
- Task code: `PER_MANAGE_ENTERPRISE_HCM_INFORMATION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`


## Guard Rails

1. Require an authenticated Fusion user context before any Fusion operation; use `core.auth.fusion-oauth-authentication`.
2. Do not use `core.fusion-api.rest-api-client` to create, update, or delete records.
3. Do not use `shared.setup-import.task-level-import` to create, update, or delete records.
## Route To

Route to hcm.global-human-resources.enterprise.manage-enterprise-hcm-information.
