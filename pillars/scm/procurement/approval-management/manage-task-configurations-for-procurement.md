---
task_code: "PO_MANAGE_TASK_CONFIGURATIONS"
task_name: "Manage Task Configurations for Procurement"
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

# Manage Task Configurations for Procurement

**Manual task — guidance only.** State this up front. The implementer performs
approved changes in Fusion. Do not open Fusion, operate a browser, call APIs,
generate loader samples, or execute imports or exports on the user’s behalf.

- Task code: `PO_MANAGE_TASK_CONFIGURATIONS`
- Purpose: Review and edit approval flow rules for Procurement workflow tasks.

Follow [shared.common.manual-tasks](../../../../shared/common/manual-tasks/SKILL.md).
Give the navigation, relevant steps, and validation directly, reusing supplied
context. Clarify only ambiguous task or change scope. Do not collect credentials,
configuration values, or completion confirmation in chat. The implementer obtains
missing approved values from the workflow administrator and enters them in Fusion.
Do not invent defaults or create another guide that repeats this one.

## Access the task

1. Sign in to the target environment with access to Setup and Maintenance and the required workflow administration functions.
2. Open **Navigator** > **Setup and Maintenance**, select **Procurement**, then **Approval Management**.
3. Find **Manage Task Configurations for Procurement** and open it. In BPM Worklist, locate the intended workflow on **Task Configuration** before editing.
4. If the task or workflow is unavailable, stop and ask the security or setup administrator to confirm access and offering features. Do not substitute a similarly named task.

The supplied Oracle overview also discusses generic task configuration in
Application Extensions and uses the singular label **Manage Task Configuration
for Procurement**. The repository catalog identifies the plural task above in
Procurement → Approval Management. Verify the actual environment label and
identity with the administrator if they differ.

## Manual configuration

Oracle describes workflow configuration for approval levels, hierarchy-based
assignees, approval groups, and notifications. Only configure the capabilities
applicable to the selected workflow and approved change.

1. Review the selected workflow and existing configuration with the administrator. Confirm the approved change, affected business process, and rollback approach; preserve unrelated rules and settings. These scope checks are implementation recommendations.
2. Inspect the relevant task settings and rules. Verify actual editor controls and supported attributes against current documentation for that workflow before entering approved values. Do not assume a rule, stage, participant, group, or notification setting exists from another task’s example.
3. Apply only the approved changes. Refer unresolved hierarchy, group membership, or access prerequisites to their owning administrator; changing those prerequisites is outside this guide.
4. Have the workflow administrator review the pending configuration and complete the current editor’s documented save and activation procedure. Do not assume controls or activation behavior from the separate Purchasing Document Approvals rule editor.

## Configuration versus migration

The catalog marks export/import and CSV export/import as unsupported (`N`).
This guide provides no FSM or Data Loader execution route.

Oracle’s overview recommends authoring rules through Procurement task
configuration in BPM Worklist when planning test-to-production migration, using
business keys instead of environment-specific IDs. This product guidance does
not establish a catalog-supported FSCR transfer route.

For a migration request, direct the implementer to the workflow administrator’s
approved manual procedure for the current release. Review source/target task
identity, existing target configuration, and rollback with that administrator.
Do not create, export, or import a migration artifact through this skill.

## Manual validation

The following are implementation recommendations. Use synthetic data in a safe,
authorized test environment to exercise the changed workflow. Compare expected
and actual approvers, routing sequence, notifications, and task outcome for the
approved scenario. Include a relevant boundary or nonmatching case when safe;
do not infer automatic approval from a nonmatch.

Check that unrelated workflow behavior remains unchanged. Record the environment,
implementer, workflow and changed rule/settings identifiers, test transaction,
expected and actual results, and activation evidence in the implementation evidence.
Mark testing deferred when no safe scenario is available. Refer failures to the
workflow administrator before retrying or changing additional settings.

## Sources and release verification

Primary reference supplied by the user:
[Overview of Managing Approvals and Notifications, 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/overview-of-managing-approvals-and-notifications.html).
The HTML topic could not be retrieved during authoring. Its corresponding section
was verified in [Implementing Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/implementing-procurement.pdf),
chapter 9, printed pages 225–226. The same guide documents the named Procurement
task navigation on printed page 363 and task selection in BPM Worklist elsewhere
in chapter 9. The overview is not a field-by-field configuration specification;
consult the selected workflow’s detailed current-release instructions for changes.

The [Oracle Procurement entry point](https://docs.oracle.com/en/cloud/saas/procurement/)
resolved to **26D** on **2026-11-20**. No older release was used.

Repository references:

- [Procurement product guidance](../../../../knowledge/product-guidance/pillars/scm/procurement/reference.md).
- [Manage Purchasing Document Approvals](manage-purchasing-document-approvals.md), the manual task format and execution boundary.
- Effective setup-task catalogs, for task identity, purpose, placement, and transfer flags.

Oracle documentation supplies the workflow capabilities and business-key migration
guidance. The manual-only boundary follows the repository pattern; scope review,
rollback planning, test cases, and evidence recommendations are implementation
recommendations. Reverify release and environment behavior when using this guide.
