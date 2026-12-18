---
task_code: "ORA_PO_MANAGE_WORK_CONFIRMATION_APPROVALS"
task_name: "Manage Work Confirmation Approvals"
parent_skill_id: "scm.procurement.approval-management"
pillar: "SCM"
offering: "Procurement"
functional_area: "Approval Management"
functional_area_code: "ORA_PO_APPROVAL_MANAGEMENT_FA"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Work Confirmation Approvals

**Manual task — guidance only.** State this up front. The user makes approved
changes in Fusion; no automated export/import, API calls, or browser actions.
Catalog flags and generated loader metadata do not authorize automation.

- Task code: `ORA_PO_MANAGE_WORK_CONFIRMATION_APPROVALS`
- Purpose: Configure approval routing and manage approval rules for work confirmations.

Use the standard manual workflow in
[shared.common.manual-tasks](../../../../shared/common/manual-tasks/SKILL.md).

Give navigation, task-specific steps, and validation directly. Reuse supplied
context; clarify only an ambiguous task or scope. Do not request configuration
values, credentials, or completion confirmation in chat. The implementer obtains
missing approved values from the administrator and enters them in Fusion.
Do not invent defaults or create separate guides to repeat these steps.

## Access the task

1. Sign in to the target Fusion environment with access to Setup and Maintenance and the named approval task.
2. Open **Navigator** > **Setup and Maintenance**, select **Procurement**, and locate **Approval Management**.
3. Search for **Manage Work Confirmation Approvals** and open that exact task. Do not substitute Purchasing Document Approvals.
4. If unavailable, ask the security or setup administrator to confirm access and offering enablement before proceeding.

## Configuration versus migration

The effective catalog marks export/import and CSV export/import as unsupported
(`N`). Do not generate a Data Loader sample or route this task to FSM or Data
Loader. For migration, refer the implementer to the workflow administrator’s
approved manual procedure for the target release. This guide does not create
or import migration artifacts.

## Manual steps

1. Review the existing work confirmation rules and the approved change. Preserve unrelated configuration and obtain administrator review of the intended scope.
2. In the available rule editor, select the appropriate participant and change only approved conditions and routing actions. Verify the actual stages, participants, and controls in the target release; do not copy purchasing-document rules or assume seeded approvers.
3. Where required by the approved policy, use available work confirmation attributes such as document-currency amount, functional-currency amount, or line-level total progress percentage. Confirm the currency basis and level before entering thresholds.
4. Save the rules. Where the page provides separate **Save** and **Deploy** controls, saving alone does not activate them. Review all pending changes with the administrator before deploying; deployment applies saved changes across participants. Check deployment status before testing and stop on failure.

If the existing configuration uses BPM Worklist, consult the workflow
administrator before changing editors or migrating rules. Do not switch editors
as a workaround or assume saved changes are active.

## Manual validation

The following are implementation recommendations. Use a safe, authorized test
environment and approved work confirmation scenario. Have the administrator
confirm applicable purchase order and document-style prerequisites first;
changing those prerequisites is outside this task.

Submit a work confirmation matching the changed rule and compare expected
versus actual approvers, routing order, status, and approval history. Where safe,
test relevant amount or progress boundaries and a nonmatching case. A nonmatch
does not imply automatic approval. Account for downstream receipt creation when
testing approval; use synthetic transactions approved for that purpose.

Record the environment, implementer, changed rule identifiers, work confirmation
identifier, expected and actual results, and deployment evidence in the active
implementation evidence. Mark validation deferred when no safe test is available.
Refer unresolved routing or deployment failures to the workflow administrator
before retrying; do not change unrelated rules to force a successful test.

## Sources and release verification

Repository pattern: [Manage Purchasing Document Approvals](manage-purchasing-document-approvals.md).
Repository product guidance: [Procurement references](../../../../knowledge/product-guidance/pillars/scm/procurement/reference.md).
Task identity, purpose, and unsupported transfer flags come from the effective
setup-task catalog; the offering/functional-area hierarchy places it in
Procurement → Approval Management.

Oracle’s [Procurement documentation entry point](https://docs.oracle.com/en/cloud/saas/procurement/)
resolved to **26D** on **2026-11-20**; the
[26D All Books catalog](https://docs.oracle.com/en/cloud/saas/procurement/26d/books.html)
was also verified. Sources:

- [Implementing Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/implementing-procurement.pdf), chapter 9, **Work Confirmation Attributes** (printed page 327) and approval-rule saving/deployment (printed pages 235–236): available condition attributes and activation behavior.
- [Using Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/using-procurement.pdf), **Create Work Confirmations for Purchase Orders with Progress Payment Schedules** (printed pages 286–287): work confirmation routing and downstream receipts.

The manual-only boundary follows the repository reference pattern. Scope
preservation, administrator review, boundary tests, and deferred validation are
implementation recommendations. Verify current-release UI controls and task
availability when using this guidance; do not infer undocumented stage names,
approvers, or fallback routing.
