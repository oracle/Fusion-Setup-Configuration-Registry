---
task_code: "PER_USER_AND_ROLES_SYNCHRONIZE_DETAILS"
task_name: "Run User and Roles Synchronization Process"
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

# Run User and Roles Synchronization Process

## Setup Task Metadata

- Task name: `Run User and Roles Synchronization Process`
- Task code: `PER_USER_AND_ROLES_SYNCHRONIZE_DETAILS`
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
