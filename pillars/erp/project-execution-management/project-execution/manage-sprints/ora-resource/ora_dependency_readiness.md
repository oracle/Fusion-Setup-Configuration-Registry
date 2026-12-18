# Sprint Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Authorized Fusion connection | Verify the selected Fusion environment and authorized account before lookup. |
| 2 | Saved sprint or scoped absence | Resolve the sprint in that context. Verify a selected sprint by ID before using its values. |
| 3 | FSM import context | Use the selected project's active workflow context before delegating an import. |
| 4 | Downstream assignment | Establish the saved sprint ID and dates before a requirement or project task workflow uses the sprint. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SPRINT_IMPORT_CONTEXT | Active project and selected Manage Sprints task | Yes | Create or update enters the FSM workflow | Verify | Retained context supplied by the active project workflow | resolve_sprint_import_context | Use one project, profile and selected task throughout the handoff | Use the established context for Data Loader and Task Hook. Return the dependency to its owner if it is missing or inconsistent. | Run Book ID and server, generated task-context reference, task name, task code, task-context sequence |
| SPRINT_CONTEXT | Target access | Yes | The environment or authorized account is unverified | Blocked | Selected Fusion connection and access established by the owning workflow | | Reads depend on the target and account visibility | Use the same connection for dependent REST reads. Record the session language when the supported workflow reports it. An unreported language does not block lookup. | verified_target, authorized_connection |
| SPRINT_CANDIDATES | Complete sprint collection | Conditional | List, create, update or name-based selection | Lookup | Current Sprints REST collection through the authorized connection | find_sprints_in_scope | Visible names and scoped absence depend on complete paging | Resolve all pages before reporting a match or absence. | visible_sprints, candidate_sprint_id, expected_sprint_name, scoped absence evidence |
| SPRINT_SAVED | Independently read existing sprint | Conditional | Direct ID or a name match that resolves to an ID | Verify | Current Sprints REST item through the same authorized connection | read_sprint_by_id | Saved fields establish stable identity, comparison and preservation | Reconcile a changed or unavailable snapshot before using its values. | saved_sprint |
| SPRINT_ASSIGNMENT | Persisted sprint before downstream work | Conditional | A requirement or project task will reference this sprint | Verify | Read a saved sprint by its target SprintId | read_sprint_by_id | A proposed sprint has no saved target key | Verify the saved sprint and its dates before continuing through the owning assignment workflow. | saved_sprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Authorized target and account established | The applicable read may run. |
| Lookup | A list or name resolution is required | Only the declared collection read may run. |
| Verify | A supplied or resolved SprintId is available in the same context | Only the declared item read may run. |
| Verify | Retained import context agrees with the selected project, profile and task | Continue through the owning Data Loader workflow. |
| Blocked | The target, access or required saved values cannot be established | Stop the dependent work. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.SPRINT.TARGET | decision | 20 | resolve_dependency | collection_required->PJT.SPRINT.COLLECTION;item_required->PJT.SPRINT.ITEM;blocked->PJT.SPRINT.RETURN_ISSUES | PJT.SPRINT.VALIDATE_REQUEST | stop | Verify target access through SPRINT_CONTEXT. Select collection_required for list, create, plan_create, update by any selector or a name-only request. Use item_required for read or plan_update with a supplied SprintId. |
