---
skill_id: "erp.financials.financial-reporting-structures.manage-archive-and-purge-policies"
name: "Manage Archive and Purge Policies Setup Task Guidance"
description: "Prepare and validate Accounting Data retention updates and ledger or BSV purge override additions, updates and explicit deletions through native FSM import."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "ORA_MANAGE_FINANCIALS_BUSINESS_OBJECTS_ARCHIVE"
task_name: "Manage Archive and Purge Policies"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.3.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-archive-and-purge-policies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-archive-and-purge-policies/current/"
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
oracle_supplied_guidance_files:
  - purpose: "Policy input and review requirements"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Retention design constraints"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Oracle sources and policy inheritance"
    location: "ora-resource/ora_design_advisory.md"
  - purpose: "Failure handling and execution boundaries"
    location: "ora-resource/ora_error_handling.md"
  - purpose: "Exact ledger and supplied legal-entity identity resolution"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Ledger and BSV override creation defaults"
    location: "ora-resource/ora_defaulting_rules.md"
oracle_supplied_guidance_status: "Reviewed native FSM mappings, retention updates, override upserts and explicit omission deletions, reference resolution, defaults, retained-set cleanup limits and actual-state verification."
side_effects:
  - "Delegates approved task exports to shared.setup-export.task-level-export."
  - "Resolves new override ledgers and supplied legal-entity names/IDs through the framework's read-only Fusion REST route."
  - "Delegates immutable native FSM imports to core.data-loader after its preview and approval."
required_privileges:
  - "Privileges required by the selected FSM export and Data Loader workflows."
  - "FUN_GET_ENTERPRISE_STRUCTURES_REST_SERVICE_PRIV for applicable ledger and legal entity lookups."
---

# Manage Archive and Purge Policies

## Purpose and Scope

Plan, validate and route native FSM retention-policy setup for Accounting Data
using task ORA_MANAGE_FINANCIALS_BUSINESS_OBJECTS_ARCHIVE. Support only
ORA_ACCOUNTING_DATA under Financials / Financial Reporting Structures
(ORA_ASK_FIN_REPORTING_STRUCT).

Support updates to archive and purge retention on the existing BO policy,
ledger and ledger/BSV purge override additions and retention updates, and
explicit ledger-wide or single-BSV override deletions, including combined
requests. All operations reuse the native FSM package and core.data-loader.
Deletion uses omission of explicitly selected target tuples from the complete
detail set; preserve every other row. At least one valid incoming detail must
remain for each BO affected by deletion. The reviewed CSV route cannot delete
the last override set for a BO. Do not create a new BO policy or infer deletion
intent from missing input rows alone.

## Read Order

1. [Input and native CSV rules](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md) for new/changed ledger identities, deletion ledger scope and supplied legal-entity names or explicit IDs.
3. [Override defaults](ora-resource/ora_defaulting_rules.md) when planning a BSV create.
4. [Retention and complete-set design checks](ora-resource/ora_design_enforcement.md).
5. [Purge precedence](ora-resource/ora_design_advisory.md) when explaining effective duration.
6. [Errors and verification](ora-resource/ora_error_handling.md).

The generated ora-resource/ora_rule_registry.json supplies AP.INPUT ->
AP.LEDGER -> AP.DEFAULT -> AP.DESIGN -> AP.SUCCESS, with AP.ERROR -> AP.ISSUES failure handling. Follow
its declared prerequisites and outcomes; require task readiness ready before
handoff. Read supporting resources when their conditions apply.

## FSM Mapping

| Value | Native CSV | Attribute |
|---|---|---|
| Archive retention | ORA_ARCHIVE_AND_PURGE_POLICY.csv | TransactionRetentionYears |
| BO purge retention | ORA_ARCHIVE_AND_PURGE_POLICY.csv | RetentionYears |
| Ledger or ledger/BSV purge override | ORA_ARCHIVE_AND_PURGE_POLICY_DETAIL.csv | RetentionYears |

All durations are whole fiscal-year counts from 1 through 100 inclusive.
Parent purge and every associated detail purge must be at least the final
parent archive duration, including unchanged rows. Equality is valid.

## Preflight and Failure Handling

Before Fusion calls, preflight the selected project/target binding, exact task
and CSV support, requested operations, complete native baseline/package,
required access and the owning workflow's approval. Use the selected core/shared
services for authentication, timeouts and retries. Follow
[errors and verification](ora-resource/ora_error_handling.md) for partial commits,
no automatic import retry, diagnostics and redaction of credentials and tokens.

## Workflow

1. Begin execution through router.implementation-router and reuse the selected
   project, target, task context and shared/core workflow.
2. When that workflow reaches export, use shared.setup-export.task-level-export
   for the exact task. Keep exports under project/{project_id}/exports/ and
   verify completed same-target provenance, native members, headers and metadata.
3. Interpret input through shared.validation.setup-data-validator, select the
   requested operations, and merge changes with the complete baseline by the
   identities in ora_input_validation.md. For deletion, select exact exported
   removal tuples: every row of the ledger for a ledger-wide request, or one BSV
   tuple while retaining its ledger row. Do not request a retention duration for
   a deletion. For a new/changed identity or deletion ledger scope, AP.LEDGER uses shared.validation.reference-data-validator
   and the declared ledger resolver. Resolve a supplied LE name by Name or an
   explicit LegalEntityId by that attribute through legalEntitiesLOV, then use
   the returned LegalEntityIdentifier in the detail CSV. Use the declared
   legal-entity resolver; do not copy names or numeric IDs into the identifier.
   Do not invoke additional FSM tasks
   for ledger-to-BSV or BSV-to-LE assignment validation. Preserve a supplied
   blank LegalEntityIdentifier; it does not block a BSV override.
4. In AP.DEFAULT, for a BSV create, apply the required ledger-row defaulting rules
   before final retention checks. Preserve existing ledger purge unless changed;
   a new ledger row defaults to final BO purge when no ledger duration is supplied.
   Do not recreate rows selected for deletion. Resolve conflicting operations
   before preparing the candidate.
5. Evaluate the complete final parent/detail set and allowed differences. For
   combined archive reductions and purge updates, apply the
   [staged retention import rules](ora-resource/ora_design_enforcement.md#staged-retention-imports)
   before packaging; do not assume purge validation uses an archive value in
   the same import. Before
   importing details, compare every included BO's complete current target set
   using BusinessObjectCode, LedgerName, BalancingSegmentValue and
   LegalEntityIdentifier. Treat missing target tuples as proposed deletions,
   including other ledgers under that BO; retain them unless removal is explicitly
   requested. If a current target export is unavailable, report deletion impact
   as unverified and stop before import. Follow the design resource's approval
   and deletion-protection rules, including a valid retained detail row for each
   deletion BO. Preserve parent values for deletion-only work and validate the
   complete surviving set. Produce the exact add/update/remove preview. Return
   NO_OP only when all three change sets are empty; a no-op needs no import.
6. Hand the native ZIP, including ASM_SETUP_CSV_METADATA.xml, to core.data-loader
   for FSM preflight. For a task-routed load, follow the loader's Task Hook
   workflow after it captures the immutable artifact. Evaluate the returned
   registry rules and verify native identities against captured lookup evidence
   before building the Task Hook preview. After approval, use the verified
   task-validation envelope returned by Task Hook to submit the same artifact
   through the loader. Rebuild the candidate and repeat validation and preview
   if baseline drift is detected.
7. When Data Loader accepts initiation, return its in-progress result and
   retain the request ID for follow-up. On a user-requested status or results
   check, use the loader's status workflow and inspect object and row errors.
   After completion, use the supported same-target export to verify actual
   parent values and the complete override set. Complete this verification
   before preparing the next staged import. For deletions,
   confirm requested tuples are absent and unrelated tuples/values preserved.
   Parent/detail
   commits may be separate; report partial/unverified results and do not
   automatically retry or assume rollback.
8. Register project artifacts and run evidence through the declared project
   services, and append the token-usage record. Preserve unrelated user work.

## Review Scenarios

These synthetic scenarios describe expected validation/preparation outcomes,
not proof of an imported target state.

| Scenario | Expected Result |
|---|---|
| Archive 10, BO purge 10, child purge 10 | Retention comparisons pass; equality is valid. |
| Archive changed to 10, unchanged child purge 9 | Block and identify the child; do not alter its duration. |
| Archive 10, BO purge 20, ledger purge 15, BSV purge 10 | Retention comparisons pass. |
| Any required duration is blank, 0, 101 or fractional | Block the final package. |
| A detail matches zero or two BO parents | Block the parent relationship. |
| Same BO/ledger/BSV appears twice with different LE identifiers | Block duplicate business scope. |
| Create BSV purge 12, BO purge 20, no ledger row or ledger duration | Plan a ledger row with purge 20 and a separate BSV row with purge 12. |
| Create BSV purge 12, existing ledger purge 15 | Preserve ledger purge 15 unless explicitly changed. |
| Ledger-level row | Use BSV -99 and blank LegalEntityIdentifier. |
| BSV 0010 with supplied blank LE | Preserve BSV text and blank LE; no assignment-mapping validation is claimed. |
| Supplied LE name resolves uniquely | Match legalEntitiesLOV.Name and write the returned LegalEntityIdentifier to the detail CSV. |
| Explicit LegalEntityId resolves uniquely | Match legalEntitiesLOV.LegalEntityId and write the returned LegalEntityIdentifier, preserving numeric-looking names as names. |
| Supplied LE name/ID returns zero, multiple or incomplete matches | Block resolution; obtain corrected or distinguishing input before packaging. |
| Candidate omits an unrelated existing detail | Block unrequested removal. |
| Candidate includes one ledger but omits another ledger's rows for the same BO | Treat all missing four-field tuples as proposed deletions and retain complete target rows unless their removal is explicitly requested. |
| LE identifier changes for an existing BO/ledger/BSV | Show the old four-field tuple as a proposed deletion and the new tuple as an addition; do not hide removal behind business-scope matching. |
| Current target export is unavailable | Report deletion impact unverified and stop before import. |
| Delete all overrides for one ledger while other ledgers remain under the BO | Remove its -99 ledger row and all its BSV/LE tuples; preserve other ledgers, parent values and metadata. Use the native FSM loader preview and approval. |
| Delete one existing BSV | Remove its exact exported four-field tuple, preserve the ledger row and other overrides, and apply no creation defaults. |
| Deletion has no matching target rows and no other changes are requested | Return NO_OP without import. |
| Candidate differs only by explicitly requested removals | Process it as a deletion change; do not return NO_OP merely because there are no additions or updates. |
| Deletion leaves no retained detail for an affected BO, even if another BO has rows | Block unsupported empty-set deletion before import. |
| Add and delete target the same scope | Block conflicting intent before candidate preparation. |
| Archive already equals request and no other parent/detail change or removal is requested | Return NO_OP without import. |
| Parent values unchanged; a requested ledger or BSV override is missing | Add the requested override; the whole request is not a no-op. |
| Existing ledger or BSV override receives a new purge duration | Update its RetentionYears; preserve its identity and every unrelated override. |
| Archive is reduced from 98 to 10 and requested override purge 12 / BO purge 15 are below the current archive | Plan separate imports: archive 10 first, requested overrides 12 next, BO purge 15 last. Verify each stage before preparing the next; preserve all out-of-stage fields and rows. |
| Archive reduction also requests override additions or explicit deletions | After verifying the archive stage, reconcile all requested override additions, updates and removals in the detail stage, including required ledger defaults and retained-row deletion checks; verify that stage before changing BO purge. |
| BO purge changes while archive and overrides are unchanged | Update parent RetentionYears and validate the complete final set. |
| Import parent succeeds but details fail | Report partial outcome and verify actual state before recovery. |
