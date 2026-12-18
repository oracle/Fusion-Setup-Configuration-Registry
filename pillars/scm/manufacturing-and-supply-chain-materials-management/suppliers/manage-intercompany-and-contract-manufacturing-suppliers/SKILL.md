---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.suppliers.manage-intercompany-and-contract-manufacturing-suppliers"
name: "Manage Intercompany and Contract Manufacturing Suppliers Setup Task Guidance"
description: "Guides implementers through manual supplier and site setup for intercompany transactions and contract manufacturing."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Suppliers"
functional_area_code: "ORA_EGP_SUPPLIERS"
task_code: "ORA_RCS_MANAGE_SUPPLIER"
task_name: "Manage Intercompany and Contract Manufacturing Suppliers"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.suppliers"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "advisory"
execution_mode: "advisory"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "manual_execution_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.common.manual-tasks"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/manage-intercompany-and-contract-manufacturing-suppliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/manage-intercompany-and-contract-manufacturing-suppliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges:
  - "Access to the named Setup and Maintenance task and maintenance access for the in-scope supplier and procurement business unit"
---

# Manage Intercompany and Contract Manufacturing Suppliers

## Purpose

Use this task to create or update the supplier and site records needed for an
approved intercompany transaction or contract manufacturing scenario.


The implementer performs the approved changes in Fusion. Use
`shared.common.manual-tasks` with the target environment, approved change, and
the procedure below as task-specific guidance.

## Before starting

Confirm the supplier identity, site address, authorized procurement business
unit (BU), and intended use. For intercompany, confirm the legal entity the
supplier represents and the BU and supplier site required by the approved
Financial Orchestration design. For contract manufacturing, confirm the
manufacturing locations, the requisitioning BUs that need them, and the
corresponding manufacturing plant if plant association is in scope.

## Manual task list

1. Open **Setup and Maintenance** > **Manufacturing and Supply Chain Materials
   Management** > **Suppliers**. Show **All Tasks** and open **Manage Intercompany
   and Contract Manufacturing Suppliers**. You can also search for the exact
   task name. Ask the setup administrator to check offering and task access if
   you cannot find it.
2. Search for the approved supplier and review any matching sites. Reuse the
   existing supplier or site when its identity matches. Create a supplier or
   site only when the approved record is missing. Resolve ambiguous matches
   with the supplier master data owner before saving.
3. Maintain the approved address, supplier site, and BU assignments. For
   **contract manufacturing**, use supplier type **Supplier**, create or reuse
   a site for each in-scope manufacturing location, and associate each site
   with its procurement BU. Add the approved requisitioning BU site assignments.
   For **intercompany**, use the approved internal supplier identity and
   maintain the site and assignments needed for the intended intercompany
   payables flow. Confirm any supplier classification with the master data owner.
4. Save, reopen the supplier, and verify the saved site and BU assignments.
   For **intercompany**, confirm with the Financial Orchestration owner that the
   supplier and site are available for the intended profit center BU
   relationship and payables invoice flow. For **contract manufacturing**,
   verify site availability for the approved requisitioning BU. If the
   supplier and site must be linked to a plant, use the separate
   [Associate Supplier with Contract Manufacturing Plant task](../../facilities/associate-supplier-with-contract-manufacturing-plant.md).
5. Record the environment, change reference, supplier number, site code, BU,
   scenario, and manual validation outcome. Where an authorized test is
   available, confirm the expected supplier and site on the in-scope
   transaction. Record deferred validation and its reason if the test is
   unavailable.

Use the project artifact and token-usage policies when recording evidence.
This advisory skill uses the manual workflow exclusively.

## Oracle Fusion Cloud 26D references

- [Set Up a Supplier for Contract Manufacturing](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faims/set-up-a-supplier-for-contract-manufacturing.html)
- [How You Set Up Manufacturing in Procurement](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/how-you-set-up-manufacturing.html)
- [Overview of Supply Chain Financial Orchestration](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/fauso/overview-of-supply-chain-financial-orchestration.html)
