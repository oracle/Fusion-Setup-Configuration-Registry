---
skill_id: "erp.project-financial-management.project-foundation.manage-resource-classes"
name: "Manage Resource Classes Setup Task Guidance"
description: "Prepares preserving spread updates/no-ops for one to four seeded classes or one additive seeded-class expenditure default through the approved native FSM route."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES"
task_name: "Manage Resource Classes"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.2.0"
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
  - "core.fusion-api.apps-common.lookups"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-resource-classes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-resource-classes/current/"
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
    - "26.10 maintenance"
side_effects:
  - "May read approved setup exports and prepare native update artifacts."
  - "For Equipment defaults, reads the authoritative PJF_UNIT HOURS meaning through Apps Common Lookups and the Core REST client."
  - "May change class defaults only through the owning approved FSM Data Loader route after all readiness gates pass."
required_privileges:
  - "Authorized target setup-task export privileges."
  - "Read access to Standard lookup PJF_UNIT and its complete lookupCodes collection in the selected language."
  - "Authorized target setup-task import privileges for separately approved mutations."
---

# Manage Resource Classes Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Resource Classes` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`
- task_name: `Manage Resource Classes`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Resource Classes` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Resource Classes`
- Task code: `PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Apply Runtime Rule Execution below to the shipped registry and require ready source/graph consistency. Load the task-local error guidance before preview.
2. Obtain the current native template and complete data export through `shared.setup-export.task-level-export`. Use Spread Curves for a spread request. For an expenditure-default request, use Project Unit Organizations, Project Units, Project Unit Set Assignments and Expenditure Types, plus Spread Curves when the selected seeded parent is omitted. Bind completed receipts, no user filtering and checksums to the exact target/task. A failed or incomplete read cannot select the seed fallback.
3. Select exactly one supported request shape below. Validate the selected parent, unchanged exported children and requested delta through `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`. If a qualified export omits a selected seeded parent, prepare its seeded FSM row. Return a verified spread no-op only when the exported assignment matches. Hold a known existing class/unit pair under the additive route.
4. Return the validated proposal to the invoking `core.runbook` workflow. Use the existing `core.data-loader` immutable preview and exact-artifact approval workflow for the selected FSM operation, then submit once. The task graph itself performs no import.
5. Report accepted initiation separately from terminal success. Require fresh independent native task export/readback comparing every requested class, all child defaults and every preserved class before reporting completion. Native groups can succeed independently; partial results hold completion.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Resource Classes`
- Setup task code: `PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task Scope and Execution Readiness

Maintain defaults for the existing seeded classes: Labor (1), Equipment (2), Material Items (3) and Financial Resources (4). Class creation, renaming, translation maintenance and parent deletion are outside this task. Expenditure-default rows use the unique Resource Class and Project Unit pair; changing Expenditure Type updates that pair rather than creating a second default.

These are the only four resource classes and their identities are fixed. Financial Resources covers financially relevant resources that do not fit Labor, Equipment or Material Items. A spread-curve update is independent of expenditure-default rows and other defaults and affects only the selected resource class. Do not require new or changed expenditure defaults, material references or planning-usage lookups for a spread-only request. Preserve all other defaults and classes; this business independence does not establish how the native CSV package represents untouched child rows.

Executable scope is either nonblank spread-curve assignments for one to four existing seeded classes (including verified no-ops), or exactly one new seeded-class/project-unit expenditure-default association. The canonical spread request is `{"updates": [{"resource_class": "Labor", "spread_curve": "Exact Curve A"}, {"resource_class": "Equipment", "spread_curve": "Exact Curve B"}]}`. Each entry has exactly those two fields; the top level has only `updates`. Each class may appear once, even when duplicate entries agree. The legacy single object with only `resource_class` and `spread_curve` remains accepted. All entries share one target, release, baseline and qualified application date if supplied. Validate the entire batch before preparing any artifact; any invalid entry blocks the whole preparation. Additive requests have resource_class selecting any of the four seeded classes, explicit project_unit_code, optional corroborating exact project_unit_name and explicit expenditure_type. Reject mixed shapes, existing-pair updates/replacements, removals, material changes, unrequested parent mutations and master creation. No happy-path execution is certified until terminal load and independent readback succeed.

Read the task resources in this order: [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaults](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), and [errors and handoff](ora-resource/ora_error_handling.md). Check the shipped registry against the current source rows before using it; any inconsistency stops execution pending a maintained package.

## Native Package and Presence Contract

The selected route is the owning task export, validation and core Data Loader FSM workflow. CSV is the native FSM format. An independent REST setup-write resource, FBDI workbook, HDL object or standalone ESS contract is not enabled by this task.

| Member | Ordered native columns |
|---|---|
| PJF_RESOURCE_DEFAULT.csv | ResourceClassId, EnabledFlag, ObjectId, ObjectType, Name, CatalogCode, ClassificationCode, EffectiveStartDate1, EffectiveEndDate1, Name2 |
| PJF_RESOURCE_DEFAULT_EXP_TYPE.csv | PJF_RESOURCE_DEFAULT.ResourceClassId, ResourceClassId, ClassificationCode, Name, ExpenditureTypeName, EffectiveStartDate |
| ASM_SETUP_CSV_METADATA.xml | Preserve the original current target metadata; identify parent/child by object name and XML path, without imposing parent-before-child NodeSequence numbering |

In the parent member, Name is the spread-curve name, CatalogCode identifies the catalog and Name2 identifies the inventory master. In the child member, Name identifies the project unit and ExpenditureTypeName identifies its requested default. Both child ResourceClassId columns must agree with the selected parent. Preserve target business identities and native date representations; do not copy generated IDs from another environment or add internal-ID columns.

Omitted user values preserve the freshly exported current values. Build one native proposal from every changed class's complete parent row and all its current children; preserve all columns and native blank/date representations, changing only each requested parent Name. Keep both native CSV members and the original ASM metadata. Exclude no-op and unrequested groups from submission; an all-no-op request writes no artifact and submits nothing. In particular, an inactive current curve's no-op exception belongs only to its own class and must not be resubmitted with changed groups. Parent matching uses the existing ResourceClassId; child matching uses ResourceClassId plus Project Unit. Reject blank requested curve names, explicit-null clearing, physical child removal, hidden-field changes and any additional changed cell. This preserving route does not enable arbitrary omission, clearing or replacement operations.

That Name-only delta is the spread contract. For an additive seeded-class request,
preserve the entire selected parent and every existing selected-class child, then append
exactly one newly resolved child. Resolve native child ClassificationCode, Name
and EffectiveStartDate from the same current organization identity; the date is
the organization start, not classification start or an association business date.
Require implemented membership, active classification, unique exact transaction-
set assignment and independently eligible explicit OT/ST expenditure type with
exact assigned-set membership. No default set or COMMON fallback is permitted.

Use [scripts/native_association.py](scripts/native_association.py) and
[its reference contract](scripts/native-association-contract.md) for this separate
additive path. Four actual owning export schemas are pinned in
`scripts/native-association-schema.json`. The assignment task permits only its
intrinsic determinantType=PU scope, no extra predicates. A qualified date checks
the organization/information/classification intervals. Without one, use the
same native organization Name/classification/start-date occurrence in the fresh
Resource Classes baseline, whose child VO filters the current organization
interval, and require information/classification to cover that entire interval.
This is organization corroboration only; type linkage/set eligibility is resolved
independently. For an omitted seed parent with no exported occurrence, require overlapping unit intervals and defer current effectivity to Fusion. SysEffectiveDate is not a proven clock reader. Missing evidence
holds; nothing is guessed or created.

## Execution and Completion

Resolve current references, enforce usage restrictions, and bind target, operation, old/new values, preserved rows and final ZIP SHA256 to the normal immutable preview and approval. The rule graph prepares a handoff; it performs no import. A changed target, artifact or current state invalidates the preview. Allocate the durable receipt before submission, save returned process IDs immediately, and reconcile unknown outcomes before any retry.

Migration can reject an entire class-default group because one parent or child reference is invalid while other groups succeed. Require terminal process/log evidence and a fresh independent task export comparing each requested class/unit pair and every preserved value. Submission acceptance alone is insufficient. Identical independently verified spread state returns a no-op without another write; an additive request never silently updates an existing pair. Partial, unknown or mismatched results hold downstream planning setup.

### Seeded defaults omitted by the export

All four Resource Classes and their default rows are seeded. A qualified FSM data export can omit unchanged seed rows, even if its CSVs contain only headers. Prepare an FSM update using the selected `ResourceClassId`, seed `ObjectId=1` for every class, `ObjectType=CLASS`, `EnabledFlag=Y` and blank optional seed fields. For a spread request, write the resolved requested curve Name. For an expenditure default, resolve the target Name of seeded `PRORATED_EVEN` and carry it unchanged because a blank Name can clear the spread. Keep the original XML, header order and all exported rows required for selected groups. Prefer an exported parent verbatim, including its ObjectId and material settings. Disclose the seed source in preview and require fresh readback of the requested changes and previously exported state.

Source evidence comes from `ProjectPlanningResourceDefaultSeedSD.xml` in PJF Resources, ID 1 in PJO's `SpreadCurveSD.xml`, and the seed exclusion and alternate-key import behavior in `ResourceClassServiceAMImpl.java`.

## Local Native FSM Checks

[scripts/native_fsm.py](scripts/native_fsm.py) implements offline preserving preparation,
proposal validation and full-baseline readback comparison for the spread-only scope.
Read [the helper contract](scripts/native-fsm-contract.md) before using it. It checks the
actual native ordered headers, XML parent/child paths, types and valid descriptor enumeration, selected
seeded identity, exact curve identity/date shape and unchanged child/default values.
It makes no Fusion calls, grants no approval and performs no import. A local result
does not establish authentic acquisition, current state, server acceptance or live
parity. The invoking workflow must qualify the current export receipts, full target
origin and privileges before preparing a change, and
must persist its diagnostics/run/token evidence using the existing project services.

For a new spread selection, a supplied qualified application date is checked
locally, inclusively; malformed or out-of-range supplied dates block and are never
discarded. Without one, preparation returns `currentEligibility: deferred_to_fusion`
and `locally_prepared_pending_native_validation`. This explicitly delegates current
eligibility to the existing native FSM exact-name resolver, whose public-view
predicate uses `SYSDATE`; it does not claim eligibility is verified. The unchanged
inactive current assignment may still produce a no-op without import. Read the
[source-grounded date ownership contract](scripts/native-date-ownership.md).
The UI uses `TRUNC(SYSDATE)` while the import view uses `SYSDATE`; an end-day boundary
may therefore differ. This is a source finding, not a live parity result. Graph
readiness grants only preparation/approval handoff; native terminal validation and
independent readback remain required before completion.

The two artifact-inspection Task Nodes use the existing `evaluate_result` action,
whose compiler-defined route is `local`. The lookup definitions retain their names;
no REST lookup is enabled. Recompile the registry from the maintained task sources
after changing them. No verified independent setup REST write contract is shipped.

## Happy-Path Handoff

After readiness is resolved, use one approved nonproduction case: update two existing classes to currently eligible nonblank spread curves, preserving their item references, hidden fields and all expenditure-default rows. Choose concrete target references from current evidence, preview the one exact native artifact, obtain the owning execution approval, submit once and independently export/read back every requested and preserved class. A fifth disposable class is not a valid fixture. Status remains not-run until that complete flow succeeds.

## Error, Retry and Diagnostic Policy

Apply `governance/error-handling-guidelines.md` with the task-local error guidance. Classify input validation, catalog/metadata mismatch, invalid or expired authentication, authorization/access rejection, transport/environment failure, Fusion API error, process failure, timeout, artifact persistence and approval blockers separately. A generic HTTP 403 does not establish a particular missing privilege.

The owning export/core authentication workflow may refresh a rejected cache-managed token once for a declared read. Never replace an explicitly supplied token or add a task-level retry around Data Loader. The owning core workflow controls its documented protocol handling; an uncertain import must be reconciled before a separately approved corrective write. There is no automatic rollback or compensating write.

Data Loader returns after accepted initiation. Report in-progress status and use a separately selected owning status workflow for later checks; this task starts no polling loop. Require finite wait and polling limits for any selected export/status workflow. On timeout, stop and report target, operation, task code, process/request ID, last status, elapsed wait and a safe next-check action.

Persist sanitized diagnostics in the declared project validation/run artifacts with status, stage, failure class, message, recommended action, environment, skill ID, artifact references and returned process/request IDs. Retain endpoint path, HTTP status, safe response summary and ECID when available, and retrieve available failure logs through the owning core service. Record partial successes and an errors array; hold completion and downstream setup on any mismatch.

Never print or persist credentials, authorization headers, access or refresh tokens, token-cache contents, client secrets, private keys, wallet files, full Base64 payloads or sensitive customer details. Keep raw protected responses out of reusable skill files and audit reports.

Public guidance: [Planning resource breakdown structure prerequisites](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/how-you-set-up-planning-resource-breakdown-structures.html).
The latest public Project Management documentation root and this exact 26D topic
were verified on 2026-11-10. Public 26D guidance, target native metadata release
11.13.27.01.0 and indexed FPH source are separate evidence; this public page does
not establish an executable runtime contract or deployed-source parity.

## Runtime Rule Execution

Use this task's shipped `ora-resource/ora_rule_registry.json` and its owning
Markdown sources for assisted execution. Development compilation and generated
plan checks do not run during setup execution. A ready flag alone is not proof
of source consistency or permission to act.

1. Select exactly one schema-version 3.0 task matching this manifest's task
   code and name. Require task and node readiness `ready` with no blocking
   reasons. Incomplete contracts, TBDs and unresolved source findings hold the
   affected operation; do not use a readiness override or repair rules at runtime.
2. Before external calls, verify unique node IDs, a valid start node, supported
   action types (validate_input, resolve_dependency, reference_lookup,
   apply_default, design_enforcement, evaluate_result, execution_gate,
   error_handler and terminal), existing prerequisites and transition targets, terminal nodes
   with no outgoing transitions, and a graph with no cycles or unreachable rules.
3. Read every reachable source file and heading under this task's ora-resource.
   Compare its Rule ID, sequence, action type, execution route, applicability,
   prerequisites, failure policy and outcomes with the owning Task Nodes row.
   Require each named resolver's unique definition in ora_reference_lookups.md.
   A missing source, stale anchor, undefined resolver or mismatch stops execution.
4. Start at start_node. Require each prerequisite to have passed in this run;
   comma-separated prerequisites are an AND join, never alternatives. Then
   evaluate applicability, and apply only the owning source rule. Reference
   lookups use only their declared read through the selected Core capability,
   including pagination, matching and output mapping. Defaults require their
   documented condition and override policy. Never infer another lookup or write.
5. Record the observed declared outcome and follow exactly transitions[outcome].
   Unknown outcomes stop. End at the selected terminal. A validation terminal or
   execution gate does not grant approval, submit a mutation or prove persistence.
   The task-specific execution contract in this manifest remains the only permitted handoff.
6. Retain a sanitized task-local run record with exact task code/name, status,
   current/terminal node and action type, completed path and outcomes, request
   fingerprint, resolver/default evidence references, blockers, preview/approval
   fingerprints, verified effects and one safe next action plus resume context.
   Exclude credentials, tokens, raw payloads, protected responses, opaque links
   and ETags. On resume, compare request/target/baseline bindings, refresh
   time-sensitive evidence and reconcile uncertain mutations through reads.

Preserve all task-specific scope holds, preparation checks, exact preview and
approval gates, once-only execution and independent verification. This guidance
selects no new execution route and cannot turn an incomplete contract or an
unrun live case into supported production behavior.
