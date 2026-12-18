---
task_code: "ORA_SVC_MANAGE_SERVICE_REQUEST_ASSIGNMENT_OBJECTS"
task_name: "Manage Service Assignment Objects"
parent_skill_id: "cx.service.communication-channels"
pillar: "CX"
offering: "Service"
functional_area: "Communication Channels"
functional_area_code: "ORA_SVC_COMM_CHANNELS"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
execution_blocker: "Manual guidance only; automated execution is unsupported."
---

# Manage Service Assignment Objects

## Scope: Manual Guidance Only

This task intentionally provides manual guidance and a human handoff. Accepted
configuration fields are not applicable. No automated configuration contract is
required for this guidance scope. This entry does not contain a detailed UI
procedure; use source-backed administrator instructions for the requested change.

The effective Fusion catalog marks this task available and export/import/CSV
supported (`Y`). Those flags do not enable automated execution here. No Data Loader
import mode is selected. Registry readiness covers request classification and
manual handoff only; it does not establish configuration readiness or completion.

## Manual Guidance Workflow

1. Retain the stated business objective, task identity, project and environment
   context. Ask for clarification when the requested intent is unclear; do not
   require configuration fields or invent values for a manual guidance request.
2. Explain that a human administrator owns configuration through the supported
   administration procedure. Use supplied source-backed instructions; when those
   instructions are absent, identify the procedure needed without inventing steps.
3. Return a manual guidance handoff and identify any missing administrator
   instructions. State that no configuration has been executed or verified and
   leave implementation completion to the owning project workflow and evidence.
4. For an automated validation, lookup, export, package preparation, preview,
   import or configuration request, return `UNSUPPORTED` and offer manual guidance.
   Do not request configuration fields or an execution contract to bypass this
   intentional scope. Approval or a readiness override does not enable automation.

## Execution Boundary

Do not invoke Data Loader, Task Hook preview, task export/import, REST,
UI/browser automation or another execution route for this task. Do not construct
an import package. The local rule graph classifies request intent only and routes
automated requests to an explicit refusal terminal.

## Catalog Identity

- Task: `Manage Service Assignment Objects`
- Task code: `ORA_SVC_MANAGE_SERVICE_REQUEST_ASSIGNMENT_OBJECTS`
- Offering: `Service`
- Functional area: `Communication Channels`
- Available / export-import / CSV flags: `Y / Y / Y` (catalog only)
- FSCR capability: manual guidance only; automated execution unsupported
- Data Loader import mode: not selected
