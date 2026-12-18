---
skill_id: "erp.project-financial-management.project-billing-base.specify-unit-of-measure-for-invoice-lines-sent-to-oracle-fusion-receivables"
name: "Specify Unit of Measure for Invoice Lines Sent to Oracle Fusion Receivables Setup Task Guidance"
description: "Views, creates or updates the Site UOM value for either or both Project Billing Receivables invoice profiles through the common Profile Options workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJB_UOM_USE_PJT_INVOICE_LINES_RECEIVABLES_PROFILE_OPT"
task_name: "Specify Unit of Measure for Invoice Lines Sent to Oracle Fusion Receivables"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.1"
inputs:
  - "fusion_environment_context"
  - "project_context"
  - "profile_uom_changes"
  - "execution_options"
outputs:
  - "profile_option_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/specify-unit-of-measure-for-invoice-lines-sent-to-oracle-fusion-receivables/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/specify-unit-of-measure-for-invoice-lines-sent-to-oracle-fusion-receivables/current/"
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
  - "Reads both fixed profile definitions, level capabilities, configured Site values and UOM references."
  - "After exact operation approval, delegates a Site value create or update separately for each changed profile; two writes are not atomic."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for profile creates or updates through the common Profile Options workflow."
---

# Specify Unit of Measure for Invoice Lines Sent to Oracle Fusion Receivables

## Purpose and Scope

View, create or update one Site UOM value per selected profile:

| Profile option | Meaning | Choice label | Stored value |
|---|---|---|---|
| PJB_AR_INVOICE_UOM | General invoice-line UOM sent to Receivables | Description | UOMCode |
| ORA_PJB_AR_INVOICE_LABOR_UOM_HOURS | Labor fallback when the project transaction UOM is Hours | UOM | UOMCode |

Both profiles permit Site-level value creation and updates only. They use the same eligible UOM codes;
the labor list is not limited to Hours or to a UOM class. Setting these profiles
does not create UOM definitions, change invoice lines, run invoice processes,
or establish a downstream invoice result.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Specify Unit of Measure for Invoice Lines Sent to Oracle Fusion
Receivables` under `Project Billing Base`. The implemented change route is the
common Profile Options workflow, selecting create or update from confirmed Site state.

Provide profile_uom_changes as zero, one or two records, each with an exact
ProfileOptionName and one nonblank UOMCode. An empty or omitted change list means
view both profiles. Omitting one profile preserves its current value or absence.
The two supplied codes may differ. Never copy one profile's value to the other.
A display label alone requires clarification to an exact code; never choose among
duplicate labels. Reject duplicate profile records even when their codes agree.

## Read Order

Load the common Profile Options skill and its reference, then these task resources:

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_reference_lookups.md
3. ora-resource/ora_dependency_readiness.md
4. ora-resource/ora_defaulting_rules.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md

Use the current compiled task registry with its owning validator's required
execution guide. The graph performs validation and returns view/no-op/preview
findings only. Its terminal never dispatches a write or certifies saved state.

## Preflight and Core Workflow Handoff

Preflight the selected target/project, exact allowlisted identities, input shape,
supported schema, current Site baselines, reference qualification and changed
codes before preparing side effects. Complete both requested profiles' checks
before dispatch. Reads, no-ops, validation, approval and execution remain distinct.

1. Resolve the selected implementation project, environment and authenticated
   identity through the active workflow. Validate input before external calls.
2. Through Codex directives, invoke
   `core.fusion-api.apps-common.profile-options` for the ordered schema,
   definition, levels, Site collection and conditional existing-item reads in the
   task lookups. Read both fixed profiles to establish the preservation baseline.
   Use the schema-confirmed profileOptionLevels child when parent convenience
   aliases are absent; conflicting aliases block. Never infer a favorable flag.
3. Classify each requested profile from a successful, complete Site collection:
   zero rows selects create; exactly one SITE row with a different code selects
   update; exactly one SITE row with the requested code is ALREADY_MATCHES.
   Failed/incomplete reads, multiple rows, wrong keys or collection/item mismatch
   block mutation. A null value on an existing row still selects update.
   View/no-op requires no mutation approval or proof of write privilege.
   Report an absent unrequested Site row as unset and preserve its absence.
4. For changed codes, invoke `core.fusion-api.rest-api-client` through its
   documented read-only workflow for the shared UOM lookup. Complete pagination
   and the task's exact-match and eligibility checks. Resolve all requested
   profiles before handing off any mutation. One blocked requested profile blocks
   the entire proposed change set before submission.
5. Return findings through `shared.validation.setup-data-validator` and
   `shared.validation.reference-data-validator` when those owning workflows
   request task validation. Input/reference validation does not grant approval.
6. For each changed profile, separately invoke the common Profile Options
   workflow with selected action create or update, level SITE, exact selected
   environment/project and validated UOMCode. Use this operation contract for
   either allowlisted profile:

   | Confirmed Site state | Selected action | Method | Resource suffix under profileOptions/{ProfileOptionName}/child/ |
   |---|---|---|---|
   | Zero rows from a successful complete collection | create | POST | siteProfileOptionValues |
   | Exactly one SITE row; requested code differs | update | PATCH | siteProfileOptionValues/SITE |
   | Exactly one SITE row; requested code matches | ALREADY_MATCHES | None | No write |

   Both write bodies are `{"ProfileOptionValue":"<validated-UOMCode>"}`.
   The prefix is `/fscmRestApi/resources/11.13.18.05/`. Substitute only an
   allowlisted profile name and validated code. The provider defaults hidden
   Site key fields to SITE/SITE; do not supply User/Product identity or upsert
   headers. No blind upsert or automatic POST/PATCH fallback is permitted.
   Show the exact environment, profile, current/desired code, level/key, selected
   action, method, resource and body. Obtain approval immediately before each
   operation through the provider's workflow. Refresh row presence/value,
   capability and UOM eligibility before the write. Material drift invalidates
   the preview and approval; reclassify and obtain fresh approval before any
   different operation. If already matching, return no-op without writing.
7. Core owns authentication, authorization, transport, submission and technical
   diagnostics. Fusion enforces the write privilege on the approved operation;
   do not add privilege introspection, administrator attestation or a probe write.
   Never implement a task-local client, executor, token handler or adapter, import
   internal framework Python functions, or call framework functions directly.
   Use only owning workflows or Codex directives. Never edit core/shared to run.
8. Independently reread both profiles' definitions, levels and Site collections,
   plus each present Site item, after each accepted create or update. Compare the changed
   value with its approved code and verify preservation of unrequested profiles,
   other planned values not yet submitted, definitions and level business fields.
   Server-managed audit fields may change. Stop on a mismatch or uncertain result.
   Do not automatically retry, compensate, switch routes or continue the second
   operation after a failure. Report partial success separately for each profile;
   there is no atomic two-profile transaction.
9. Report view, ALREADY_MATCHES, blocked, write accepted but verification pending,
   verified create, verified update, failure, or partial success distinctly. An HTTP success alone
   is not verified completion. Tell the user to re-login to Fusion to verify the
   change in their next user session, following the provider's notification
   contract. Setup completion needs saved Site readback and preservation, not
   invoice generation or transfer.

## Catalog Export/Import Boundary

Generated catalog metadata remains available=Y, export/import=Y,
CSV export/import=Y, dataloader_import_mode=FSM and businessObject empty.
These are catalog facts, not selection of an executable import route.

An explicitly requested read-only task export belongs to
`shared.setup-export.task-level-export`, with its prerequisites, approvals and
project export destination. FSM/CSV import is held in this skill until its native
package and operation semantics are qualified and separately approved. Do not
dispatch an import to Data Loader or synthesize a package from this guidance.
The unitsOfMeasure resource is a read-only reference here, never a Data Loader
business object for writing these profile settings. Do not copy the example
task's FSM route into this task by analogy.

## Persistence and Failure Discipline

Return profile_option_result as structured per-profile findings with
ProfileOptionName, level, requested, changed, selected_action, status, saved_value_verified and
preservation_verified. Include stage, failure_class, message, recommended_action
and sanitized artifact/correlation references in diagnostics. execution_result
records the overall status and an errors array; partial and unknown outcomes
must remain distinct from verified success. These results use the invoking
workflow's result contract, not a task-local executor.

Required reviewers are the Project Billing Pillar Lead/SME and an FSCR A-Team/core
reviewer, with QA review of live functional evidence before acceptance.

Persist sanitized validation results, baseline comparisons, per-profile outcomes,
operation correlation references and run/token-usage records under the selected
project's declared artifact/state locations. Required evidence persistence failure
blocks the handoff. Use the manifest's artifact versioning and token policy.

Classify input validation, catalog/metadata mismatch, auth/authz,
transport/environment, Fusion API, process timeout/failed, approval and artifact
persistence failures using the owning workflow. Retain partial successes with
an errors array; disclose dependent checks as Not assessed. Use finite timeout
and retry limits from the provider; no automatic mutation retry, including on
401/403 or transport uncertainty. Reconcile uncertain state through reads before
seeking approval for a new operation.

Never print or persist credentials, authorization headers, tokens/cache contents,
private keys, raw responses or customer configuration in reusable skill files.
Only configured HTTPS-origin links and validated same-origin pagination may be
followed through the owning client; a path or link does not independently
authorize an external call.

### Authentication identity boundary

Use the current authenticated Fusion identity selected by the owning workflow.
Retain that identity and the exact environment/service/client/scope context
through preflight, approval, submission and readback. This task does not accept
an alternate user, token-cache path or credential override. If a different
Fusion identity is intended, stop and use the owning authentication workflow's
documented fresh-login operation before acquiring a new baseline and approval.
Do not assume that an environment/client cache fingerprint proves a Fusion
username. Never inspect token-cache contents to infer identity.

The owning authentication service retains caches outside Git and project
workspaces, private to the current OS user, with context/expiry validation and
its supported private-storage checks. Stop if the required identity or target
cannot be established; do not create a task-local cache or authentication
implementation. Developer-only audit evidence and helper pins are under
`noship/audit-evidence/`; they do not select a live execution route.

## Refusal Rules

Reject unknown profiles, non-Site scope, blank/null/clear/reset values, duplicate
profile records, delete operations, edits to
profile definitions/levels, UOM maintenance and unsupported import routes.
Test creation requires an explicit value and a decision to retain the created
Site value after readback. Deletion is not automatic cleanup; this skill does
not restore original absence by deleting or clearing a newly created row.

Never supply seed EA, preparation fallback Ea, Hours, a baseline value or another
profile's value as an omitted input default. Preserve exact code case.
