---
skill_id: "erp.financials.receivables.manage-receivables-document-sequences"
name: "Manage Receivables Document Sequences"
description: "Prepare and verify Receivables document-sequence definitions and assignments through the governed FSM workflow."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "ORA_AR_MANAGE_RECEIVABLES_DOCUMENT_SEQUENCES"
task_name: "Manage Receivables Document Sequences"
parent_skill_id: "erp.financials.receivables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.0"
inputs: ["implementation_objective", "project_context", "setup_task_scope", "setup_data_artifacts"]
outputs: ["setup_task_plan", "configuration_blueprint", "validation_result", "skill_run_record", "token_usage_record"]
depends_on: ["shared.setup-export.task-level-export", "shared.validation.setup-data-validator", "shared.validation.reference-data-validator", "core.data-loader"]
uses_core: ["core.project-mgmt.artifact-version-manager", "core.project-mgmt.artifact-registry-manager", "core.project-mgmt.project-state-manager"]
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields: ["activity_start_time", "skill_id", "task", "trigger", "artifacts_written", "files_read", "estimated_input_tokens", "estimated_output_tokens", "estimated_total_tokens", "estimation_method", "notes"]
state_updates: ["configuration_blueprints", "validation_results", "token_usage_records"]
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/blueprints/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/"
    versioning_policy: "major-new-version-minor-confirm-update"
applicability:
  industries: ["All"]
  countries: ["All"]
  fusion_releases: ["Target applicability must be verified from current task metadata and supported reference contracts"]
side_effects: ["Writes local project preparation and verification artifacts"]
required_privileges: []
---

# Manage Receivables Document Sequences

## Purpose

Prepare and independently verify one Receivables document-sequence definition, finite EndDate change or finite assignment while preserving the selected task's identity and unrelated setup data.

Use this task after the implementation router selects Financials / Receivables and the active project. Confirm exact task code `ORA_AR_MANAGE_RECEIVABLES_DOCUMENT_SEQUENCES`, FSM import mode and current CSV support. This skill prepares local artifacts; the active Run Book and core Data Loader own all external execution and approval.

## Normal task entrypoint

1. Load this manifest, the compiled [registry](ora-resource/ora_rule_registry.json) and its owning resource sections. The task-owned helper validates the compiled v3 contract, exact task identity, source anchors, routes, transitions and prerequisites before local preparation. It does not execute an authoring tool or substitute a graph check for actual runtime evidence. A stale or unready graph stops preparation.
2. Read [inputs](ora-resource/ora_input_validation.md), [dependencies](ora-resource/ora_dependency_readiness.md), [reference evidence](ora-resource/ora_reference_lookups.md), [defaults](ora-resource/ora_defaulting_rules.md), [business design](ora-resource/ora_design_enforcement.md) and [handoff/errors](ora-resource/ora_error_handling.md). Follow the graph; do not interpret its existence as passed runtime checks.
3. Through the selected shared/core workflows, obtain a header-only same-task template, complete fresh current export and required complete read-only reference evidence. Store them under the selected ignored project workspace. Root creation needs exact absence evidence; update and assignment need one existing exact parent. Assignment also needs qualified category/context and a complete cross-parent conflict scope.
4. Write one explicit business intent with `action`, `key`, `values` and `evidence` as described below. Run the task-owned local helper to normalize and review it. Resolve hard failures and disclose any remaining field/default/blank/release uncertainty for actual scoped acceptance before handoff.
5. If `changeRequired` is false, report that the requested value already matches and create no candidate. Otherwise present the exact plan. Record the actual standalone confirmation for its canonical SHA-256, then build one new candidate. Validate independently. Any source, runtime or plan change requires a new review/confirmation. No successful local command authorizes import.
6. Use the active Run Book/core Data Loader immutable preview and separate candidate approval. Submit once only through that route. Retain actual process identity and terminal results; never automatically retry an uncertain import.
7. Obtain fresh exact-task CSV and complete expanded parent/child REST readback through the selected workflow. Reconcile requested values, original parent identity/creation metadata, new child identity/cardinality when relevant and all unrelated baseline rows. Finish only after actual verified success.

The local helper is [scripts/document_sequences.py](scripts/document_sequences.py). It has no network, authentication, upload, import or retry operation. It is a task-owned customer tool, not a standard E2E adapter. Invoke its public CLI; do not import private governed core helpers.

```text
python <task>/scripts/document_sequences.py inspect --project <project> --package <current.zip> --output <source-summary.json>
python <task>/scripts/document_sequences.py plan --project <project> --template <template.zip> --baseline <current.zip> --intent <intent.json> --output <plan.json>
python <task>/scripts/document_sequences.py build --project <project> --plan <plan.json> --confirmation <actual-confirmation.json> --output <candidate.zip>
python <task>/scripts/document_sequences.py validate --project <project> --plan <plan.json> --candidate <candidate.zip> --output <validation.json>
python <task>/scripts/document_sequences.py reconcile --project <project> --plan <plan.json> --candidate <candidate.zip> --export <fresh-export.zip> --after-readback <complete-response.json> --output <reconciliation.json>
```

All paths are artifacts inside an existing project directly under this installation's `project/` directory, not files inside the reusable task. Never store tokens or credentials there. `inspect` supplies the source environment fingerprint without copying its raw runtime identity into the plan. The confirmation record must contain the actual `reply: confirm`, the canonical `planSha256`, `source: actual-user-input` and genuine `messageReference`. The exact candidate still needs the active core's separate mutation approval.

## Intent and supported preparation scope

| Action | Key | Explicit values and boundary |
|---|---|---|
| create-sequence | Name | ApplicationId, Type and StartDate; optional reviewed InitialValue, MessageFlag, ModuleId, EndDate and ValidateTransactionDate. No implicit business defaults or audit/table-name overrides. Root-only package retains the child header. |
| update-sequence | Existing Name | Finite EndDate only; preserve every other business cell. Clearing, rename, type/initial-value changes and bulk requests need separately qualified implementations. |
| create-assignment | FND_APP_DOCSEQ.Name, ApplicationId, CategoryCode, DeterminantValue, MethodCode, StartDate | Finite EndDate; include exact existing parent context with audit inputs blank. Resolve category/application/method/determinant and complete scope first. Optional key blanks must be explicit strings; missing/null is invalid. |

Each `evidence` entry names an actual selected-workflow response with `path`, `sha256` and source `environmentFingerprint` matching `inspect`. Use `parent` for a complete NameFinder response; assignments also use `category` and `assignment_scope`. The latter is a trusted workflow completeness receipt bound to the full export's `exportSha256` and exact applicationId/categoryCode/methodCode/determinantValue. It cannot be fabricated from incomplete data. File hashes bind bytes; the active workflow remains responsible for source identity and freshness.

The key tuples are the helper's conservative local identity/comparison contract. They do not claim to reproduce the importer's internal alternate-key algorithm. Only the generic/null parent determinant route and the explicitly qualified same-application assignment case are implemented. Missing determinant scope or alternate routes need separate qualification. All four REST child collections must preserve existing identities, values and placement; a new assignment must be the one intended addition in the generic collection.

This bounded helper does not establish every Fusion field, default, clearing rule, determinant variant or import-time error. A type-correct field is not automatically qualified for a target. Preserve actual expected values and scope uncertainty explicitly; never change the expectation afterward to make a result pass.

Controlled qualification has exercised root-only creation, explicit finite root EndDate creation, a finite EndDate update and independent restoration, and one generic assignment with a blank determinant. It verified actual CSV/REST outcomes and unrelated-row preservation on one nonproduction target. This does not establish every code/default, blank clearing, alternate determinant route, bulk behavior or cross-release equivalence. Keep detailed source receipts and identities in the project, outside this reusable skill.

## Product guidance and authority

Public Oracle guidance supports definitions/assignments and by-name setup movement, new/modified CSV records and preservation of omitted target records. It does not prove every task-specific field mapping or a future import outcome. The reviewed public documentation is 26D; repository maintenance identity and actual target runtime identity are separate and must be retained. Recheck applicability for the selected target.

- [Guidelines for Managing Document Sequences](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/guidelines-for-managing-document-sequences.html): modes, initial-value restrictions, date ranges, categories and assignment concepts.
- [Receivables ledger and legal-entity sequencing](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/ledger-and-legal-entity-document-sequencing-in-receivables.html): product-specific applicability; do not generalize a localization or transaction rule.
- [Business Objects for Moving Common Reference Objects](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/business-objects-for-moving-common-reference-objects.html): document-sequence definitions/assignments and name scope.
- [Export and Import CSV File Packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html): source format, new/modified records and header-only nonparticipating child files.
- [Setup export/import process behavior](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html): insert/update matching concepts and omitted-row preservation; not physical deletion.

This task does not create categories, ledger/legal-entity/business-unit prerequisites, system options or downstream transactions. It does not allocate numbers or provide a REST writer. Route those objectives separately. Keep complete operational evidence in the project and use actual target checks rather than shipping an environment's IDs or setup rows with this skill.
