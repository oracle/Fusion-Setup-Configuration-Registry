# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
| --- | --- | --- |
| 1 | Project, target and task | Resolve the active project and authorized exact Setup and Maintenance task. |
| 2 | Reserved write window for live code and DFF writes | Confirm the task owner's reservation before taking the live baseline and keep it through the last write in the staged request. |
| 3 | Reader access | Check the delivered parent before evaluating its complete child collection. |
| 4 | Native template | Verify the retained exact task's completed same-target template receipt and digest. |
| 5 | Approved native code write | Revalidate the reservation and compare a fresh complete snapshot before handoff. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.TEMPLATE_EXPORT | Approved project context, task access and CSV eligibility | Yes | Requesting a template export | Satisfied | Task Level Export workflow | | Establish the correct task and target for the export. | Delegate to Task Level Export in template-only mode. | Target profile and process receipt |
| PJT.MILESTONE.PACKAGE_TEMPLATE | Verified native parent and child layout | Yes | Preparing a candidate | Satisfied | Completed Task Level Export ZIP and receipt | | A CSV flag cannot establish the native lookup mapping. | Compare the task, release, member headers, types, keys and order. | Verified ZIP and digest |
| PJT.MILESTONE.WRITE_WINDOW | Reserved write window | Yes | Before the live code or DFF baseline and on continuation through completion | Verify | Task-owner confirmation retained with the selected project's request and run evidence | resolve_milestone_write_window | A live setup request depends on the saved parent and exact codes through separate submissions. | Reuse the current confirmation for this request and hold when its coverage cannot be established. | Confirmation reference and reserved scope |

## Recorded write window

1. Before taking the live baseline, resolve the task owner's confirmation through the selected project's [Project State Manager](../../../../../../core/project-mgmt/project-state-manager/SKILL.md) and [Artifact Registry](../../../../../../core/project-mgmt/artifact-registry-manager/SKILL.md). Bind it to the exact request, project, target, approved profile, Manage Milestones task, delivered lookup type and all requested code keys, including absent keys and already-matching bulk rows. Control competing changes to the parent and those keys through terminal import and any planned DFF writes and readbacks. A preview can use a read-only snapshot. For a later live write acquire its baseline inside the confirmed window.
2. Reuse the recorded confirmation on continuation while it covers the remaining phases. Check its scope, timing and any expiry, withdrawal, conflicting confirmation, request or profile change, or newer record that supersedes or ends the window. Hold if the task owner cannot confirm or maintain coverage. Use fresh evidence acquired within the applicable window.
3. Check the window before acquiring each submission snapshot and immediately before handoff. If sign-in or another delay interrupts a handoff, confirm the window and repeat the applicable read and recheck. If the reservation is breached after initiation, reconcile the existing process and fresh saved state before considering another write.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJT.MILESTONE.CHECK_EXPORT | decision | 35 | resolve_dependency | eligible->PJT.MILESTONE.DELEGATE_EXPORT;blocked->RETURN_ISSUES | PJT.MILESTONE.SELECT_OPERATION | stop | Resolve the selected project, authorized target, exact task, template mode and catalog support. |
| PJT.MILESTONE.CHECK_TEMPLATE | decision | 65 | resolve_dependency | ready->PJT.MILESTONE.PREPARED;blocked->RETURN_ISSUES | PJT.MILESTONE.PLAN_ROW | stop | Verify the completed template receipt and native archive before producing a local candidate. |
