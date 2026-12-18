---
skill_id: "erp.grants-management.grants-management-foundation.manage-grants-personnel"
name: "Manage Grants Personnel Setup Task Guidance"
description: "Prepare and validate native FSM personnel configuration and keyword additions; resolve keyword references and preserve unrequested personnel values for Manage Grants Personnel."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_MANAGE_GRANTS_PERSONNEL"
task_name: "Manage Grants Personnel"
parent_skill_id: "erp.grants-management.grants-management-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP grants management pillar team"
version: "0.1.4"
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
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.data-loader"
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-grants-personnel/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-grants-personnel/current/"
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
side_effects:
  - "Delegates declared read-only lookups and native exports to their owning workflows."
  - "Delegates native FSM imports to Data Loader only after its source validation and exact preview approval."
required_privileges:
  - "Read access to Grants Personnel and Grants Keywords in the selected target."
  - "Security-scoped publicWorkers directory read access when conditional HCM identity resolution is required."
  - "Native setup-task export and FSM import privileges for approved operations."
  - "The active project and Run Book privileges required by core.data-loader."
---

# Manage Grants Personnel

## Purpose

Maintain grants-specific personnel details for existing people: Principal
Investigator, Conflict of Interest Review Completed, Certified Date and subject
keyword additions. Use the catalog task ORA_GMS_MANAGE_GRANTS_PERSONNEL under
Grants Management / Grants Management Foundation in ERP.

## Supported Scope

Use native FSM/CSV for template/data export and personnel configuration. Native
reconciliation creates an absent keyed grants-personnel record, updates supplied
configuration on a matching record and leaves identical configuration unchanged.
Accept desired values from normal language, a document, table or source file;
preserve which fields were supplied. No Read/Create/Update selector, operation
column or per-row intent is required. Apply create-only/update-only only when
explicitly requested; unresolved or conflicting restrictions hold the row.

Read-only inspection and keyword reference checks use the declared Fusion GET
workflows. Normally defer Person Name resolution to FSM during CSV import.
For bulk key collisions, name-only child linkage, omitted-field preservation, or
an explicit identity-resolution request, use resolve_hcm_worker_by_exact_name through the declared read-only HCM
workflow before immutable source preparation. This establishes a native business
PersonNumber, not a Grants Personnel baseline or a native PersonId column.

Name-only identity remains supported for a single native parent-reference pair.
Distinct names do not make repeated blank PersonNumber/EmailAddress pairs safe
in one archive. Require customer-supplied business Person Numbers or unique
email addresses or the unique PersonNumber established by the declared HCM
resolver for colliding rows. Do not invent keys, copy a manual comparison export,
split an agreed bulk silently or add native columns. An unresolved collision is
MGP.BULK_IDENTITY_REQUIRED and holds preparation. This is a package-identity
requirement; a singleton may still defer its name to FSM when no state-dependent
preservation or default decision is needed.

Principal Investigator and Review Completed are optional business inputs. A
person-only request is valid. For a verified absent Grants subset, retain the
native columns and use blank cells for omitted PI, review and date, allowing
native defaults rather than inventing Yes/No choices. For an existing person,
carry forward verified saved values for every omitted field and preserve all
unrequested keyword associations. Resolve identity and saved state before
preparation whenever omission could clear a matching record. Unknown or deferred
state is not absence; hold MGP.PRESERVATION_UNASSESSED rather than demanding PI
or review choices. Explicit clearing remains distinct from omission.

Business omission and native blank cells have different effects:

| Input or native value | Required handling |
|---|---|
| Omitted business field on an existing person | Carry forward the verified saved native value; never generate an empty cell merely because the requester omitted it |
| Empty native EligiblePi cell | Clears PI to null; this is not a no-change marker |
| Empty native ConflictOfInterestComplete cell | Resets review to false and clears Certified Date; native review uses true/false, not the PI field's Y/N representation |
| Empty native Certified Date cell | Clears the date, including quoted empty cells |

Require explicit clearing intent for existing values and disclose the review/date
side effect. Keep earlier live blank-clearing qualification distinct from later
new-person default and existing-person omission tests. Offline identity guards
and compiled-rule checks do not execute Fusion's clearing/reset behavior.

Personnel-row deletion and keyword-association removal are outside this native
FSM/CSV task scope. Do not offer those operations or include them as missing
FSM capabilities in task acceptance tests.

## Resource Read Order

Load the task rules selected by the owning Task Hook, including their source
anchors, in the order returned by its registry execution guide:

1. [Input and native package](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md).
3. [Dependencies](ora-resource/ora_dependency_readiness.md).
4. [Preservation and defaults](ora-resource/ora_defaulting_rules.md).
5. [Design rules](ora-resource/ora_design_enforcement.md).
6. [Errors and outcome gates](ora-resource/ora_error_handling.md).

The compiled ora-resource/ora_rule_registry.json is the executable task graph.
Its validation success returns control to the invoking owner; it never performs
an import or establishes saved-state success by itself.

## Preflight

Before any export dispatch or import handoff, confirm the selected environment,
exact task/catalog identity, required access, native package shape and intended
business effects through their owning workflows. Require project-contained
artifact destinations and the active project/Run Book binding applicable to the
selected operation. Complete declared read-only checks, assess field preservation
and explicit clearing, and reconcile any earlier uncertain outcome before preview.
An unresolved access, source, path, reference or approval condition blocks the
affected side effect; do not substitute an execution route. The preparation steps
below and task resources supply the detailed checks; the owning workflow enforces
its technical preflight and runtime approval controls.

Reuse the authoritative FSCR-bound project_id, initialized selected project root,
environment and task from the invoking workflow. Missing, conflicting or
uninitialized context is MGP.CONTEXT_MISSING and stops the affected operation.
Return that issue to the implementation owner; do not guess or create a project,
choose another destination or ask the requester to repeat established context.

## Preparation and Validation

1. Retain the selected task, project, target and requested business values.
   Interpret ordinary configuration using native reconciliation. Do not infer
   create-only from the word create. Require actual known state before claiming
   that an explicit existing-state restriction is satisfied.
   Before source preparation, run this task's read-only
   scripts/validate_personnel_source.py --business-input - with the complete
   original requests as JSON on stdin. Each request has a person object with
   supplied EmailAddress/PersonNumber/DisplayName, and retains configuration,
   keywords, restrictions, field presence/clear intent and any language/linkage
   intent as supplied. The wrapper is requests plus optional boolean
   consolidateIdentical, set true only for explicit user consolidation permission
   covering that batch. The helper does not resolve names or prepare files.
   Run the initial duplicate check before HCM resolution. If its only finding is
   MGP.BULK_IDENTITY_REQUIRED, complete the declared HCM resolver and rerun the
   guard with the original requests enriched only by proven PersonNumber values;
   retain original and resolved identity provenance. Any other blocked result
   holds the whole package before lookup/preparation. Use originalRowMapping only after
   a passed result; retain every original row. The duplicate/consolidation policy
   is owned by the Design Rules. Never silently deduplicate customer native CSV.
2. For an export request, delegate to shared.setup-export.task-level-export
   using this task's exact code, offering and functional area. Its template mode
   is the default; populated data export requires an explicit data request.
   Its owning workflow controls discovery, polling, download and project output.
   Require its destination checks before acquisition or writing and again at
   preparation/handoff. Initial exports, resumed downloads and failed-process logs
   belong only under the bound project's
   project/{project_id}/exports/grants-management/grants-management-foundation/manage-grants-personnel/.
   The owner must resolve canonical containment against that project/export root,
   reject traversal and escaping symbolic links, and enforce approved overwrite
   or version-conflict handling. Do not forward an output override that widens
   this scope. A failed or unavailable owner check is MGP.DESTINATION_UNSAFE;
   stop the affected operation and retain the actual owner diagnostic.
3. Obtain the current native package and assess the six parent fields, keyword
   references and retained metadata in the input contract. Before immutable source preparation,
   overlay requested changes on verified saved values where preservation is
   required. Blank cells clear or reset values; they are not no-change markers.
   A deferred singleton name never establishes a baseline. A conditional HCM
   match establishes identity only; obtain any required saved Grants Personnel
   values through read_grants_personnel_state after identity resolution. For
   omitted fields, distinguish verified absence (native blank/default) from an
   existing row (carry forward saved values). Resolve technical identity/state
   gaps or hold unassessed preservation; do not require omitted PI/review choices.
4. Use core.fusion-api.rest-api-client for conditional HCM identity resolution,
   performed before source preparation and retained for MGP.IDENTITY, and stable-key saved-state
   reads and exact grantsKeywords lookups declared in the reference resource.
   Complete all pages, distinguish inaccessible/incomplete/zero/ambiguous results,
   screen effective dates and retain the actual screening context. A date-only
   end equal to today does not establish all-day keyword eligibility.
5. Prepare one source row per intended native parent/keyword pair. Reject
   identical repeated source pairs; repeated new pairs can create duplicates.
   Preserve omitted existing associations. Do not equate a subset or header-only
   child member with replacement. Keep HCM information and keyword definitions
   unchanged by this personnel task.
   Run scripts/validate_personnel_source.py --native-archive <owner-prepared-zip>
   against the exact final immutable archive after Data Loader preflight and
   before Task Hook preview. Its passed identity/association result is required
   evidence for MGP.NATIVE; MGP.DESIGN also requires the original business-input
   guard result and consolidation mapping. Exit 2 holds the whole package.
   The helper is a task-specific read-only validator, not a writer, converter,
   importer, framework preflight replacement or approval authority. Continue all
   remaining owner and task checks. Changes require fresh normal validation.
6. Apply the declared input, dependency, default/preservation and design nodes.
   Preserve explicit field-clearing intent and disclose review-false date clearing.
   A task-specific or native-schema gap remains implementation-owned.

## Native Import Handoff

Delegate every import to core.data-loader using its current documented workflow
in the selected 26.10 checkout. Supply the source, exact task, generated task
context and its real sequence. The owner validates the active project/Run Book
binding and target, prepares the final immutable artifact, and produces and
verifies its preflight before invoking its single Task Hook `data-load` route.
Evaluate this task's read-only rules against that exact prepared native artifact
and the owner's execution guide, retaining its source identity and digest.
Do not modify it or substitute the original customer source during validation.

Return ordered ruleResults to the owning Task Hook workflow. The owner binds
its preview, artifact-bound approval and archive verification to the same
`finalData.archiveSha256` and selected task/environment/Run Book. Use only
owner-generated previews and owner-generated approval artifacts from its
documented public workflow; never create, reconstruct or alter them in this
task. No direct Task Validator calls or internal Python helper calls are allowed.
Any source, mapping, scope, context or artifact change restarts the owner's
required validation/approval lifecycle. After approval, do not reopen original
sources or repeat preparation; submit only the owner's verified artifact.

This is an explicit task compatibility contract for this checkout's documented
preflight/Task Hook lifecycle, not a fallback to another branch or runtime.
Do not require a different loader interface or introduce an adapter, alternate
importer or parallel approval flow. A missing public owner operation remains
MGP.EXECUTION_UNSUPPORTED. Requalify delegation before changing the selected
framework contract. Follow the owner's timeout, diagnostics and reconciliation
rules; never replay an uncertain upload or initiation.

Return Data Loader's user-facing preview and accepted-initiation reports verbatim.
An accepted initiation ends that submission request; do not automatically poll.
When results/status or end-to-end verification is explicitly requested, use the
owner's status/diagnostic workflow and the independent readback contract below.

## Completion and Resume

A native job can fail overall after a valid parent group persisted. Retain actual
accepted, rejected and unverified groups, process status and native error text.
Read back the exact resolved personnel values and keyword identities through the
declared GET workflow and, when explicitly requested, a native export. Verify
requested changes and unrequested-field/association preservation. A completed
process flag or successful submission alone is not business success.

FSM resolves supplied EmailAddress before PersonNumber before DisplayName.
Do not switch identity after a higher-priority resolution error. Report actual
import-time Person Name failures without inventing a pre-import lookup result.
An unresolved saved-state identity is MGP.VERIFICATION_UNAVAILABLE. Reconcile
prior partial/unknown outcomes before any proposed retry; do not promise batch
rollback or arbitrary replay safety.

## Consolidated Findings

Collect established independent blockers into one concise report with Problem,
Affected fields/rows/checks, Owner, Next action and User action. Deduplicate an
evidenced shared root cause. Mark dependent checks Not assessed; do not label
unread references invalid or infer their absence. Error codes and ownership are
in ora_error_handling.md. Ask the requester only for genuinely missing business
information; technical lookup or execution gaps belong to the implementation team.

## Outputs and Persistence

Return the task plan, native routing, validation findings, exact source effect
summary and verification requirements. Keep runtime data and redacted results in
the active project through the owning project/artifact workflows and manifest
persistence policy. Use the parent functional-area skill for cross-task sequencing.
No credentials or tenant records belong in reusable task resources.

Evidence uses only the same bound project's locations declared by its owning
artifact/state workflows. The export owner persists ZIPs and export logs in the
export directory above. Do not substitute /tmp, a checkout source folder,
another project or an arbitrary absolute directory. Preserve Data Loader's
artifact-material restrictions: no extra payload, preview or approval
copies. Use the supported owners for writes; missing persistence checks stop
affected work. Never fabricate a persistence receipt or replay an import to
repair missing evidence.
