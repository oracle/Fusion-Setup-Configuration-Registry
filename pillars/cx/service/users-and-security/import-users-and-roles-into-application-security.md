---
task_code: "ORA_ASE_IMPORT_USERS_AND_ROLES"
task_name: "Import Users and Roles into Application Security"
parent_skill_id: "cx.service.users-and-security"
pillar: "CX"
offering: "Service"
functional_area: "Users and Security"
functional_area_code: "ORA_ASK_USERS_AND_SECURITY"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
depends_on:
  - common.security-console.user-security-common

---

# Import Users and Roles into Application Security

## Setup Task Metadata

- Task name: `Import Users and Roles into Application Security`
- Task code: `ORA_ASE_IMPORT_USERS_AND_ROLES`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`


## Guard Rails

1. Require an authenticated Fusion user context before any Fusion operation; use `core.auth.fusion-oauth-authentication`.
2. Do not use `core.fusion-api.rest-api-client` to create, update, or delete records.
3. Do not use `shared.setup-import.task-level-import` to create, update, or delete records.
## Route To

Route to common.security-console.user-security-common.
