---
task_code: "ASXS_MANAGE_JOB_ROLES"
task_name: "Manage Job Roles"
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
  - common.security-console.manage-job-roles

---

# Manage Job Roles

## Setup Task Metadata

- Task name: `Manage Job Roles`
- Task code: `ASXS_MANAGE_JOB_ROLES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`





## Purpose

Retain the CX Service Manage Job Roles task identity while routing role creation, updates, retrieval, and deletion requests to Common Security Console Manage Job Roles.
## Guard Rails

1. Require an authenticated Fusion user context before any Fusion operation; use `core.auth.fusion-oauth-authentication`.
2. Do not use `core.fusion-api.rest-api-client` to create, update, or delete records.
3. Do not use `shared.setup-import.task-level-import` to create, update, or delete records.
## Route To

Route to common.security-console.manage-job-roles.
