---
skill_id: "erp.financials.budgetary-control-and-encumbrance-accounting.manage-encumbrance-types"
name: "Manage Encumbrance Types Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Encumbrance Types under the Budgetary Control and Encumbrance Accounting functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Budgetary Control and Encumbrance Accounting"
functional_area_code: "ORA_XCC_PUBLICSECTOR"
task_code: "ORA_GL_MANAGE_ENCUMBRANCE_TYPES"
task_name: "Manage Encumbrance Types"
parent_skill_id: "erp.financials.budgetary-control-and-encumbrance-accounting"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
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
uses_core:
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/budgetary-control-and-encumbrance-accounting/manage-encumbrance-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/budgetary-control-and-encumbrance-accounting/manage-encumbrance-types/current/"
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
  - "Routes approved exact-task exports and FSM imports through shared/core services; performs declared read-only reference checks."
required_privileges: []
---

# Manage Encumbrance Types

Use this task for generic encumbrance type definitions and their translations.
The runtime workflow is assisted and UI-free. The skill owns domain validation;
core services own authentication, Run Book binding, export/import, approval and
process reporting. It does not contain a private API adapter or runtime tools.

## Task Contract

| Item | Value |
|---|---|
| Pillar / offering | ERP / Financials |
| Offering code | XLE_FINANCIALS_JUR |
| Functional area | Budgetary Control and Encumbrance Accounting |
| Functional-area code | ORA_XCC_PUBLICSECTOR |
| Task | Manage Encumbrance Types |
| Task code | ORA_GL_MANAGE_ENCUMBRANCE_TYPES |
| Available / export-import / CSV flags | Y / Y / Y |
| Catalog scope flag | Y; does not imply a ledger or business-unit input |
| Data Loader mode / businessObject | FSM / empty string |
| Catalog hierarchy item | ORA_XCC_DEFINE_BUDGETARY_CONTROLS:ORA_DEFINE_ENCUMBANCE_ACCOUNTINGORA_GL_MANAGE_ENCUMBRANCE_TYPES |

Validate this identity against the effective catalog composition (release minus
pre-release removals, plus pre-release and custom items) and current target
metadata. Preserve the catalog's exact spelling of the hierarchy item. Catalog
scope support does not establish the meaning or necessity of a scope parameter;
use only scope explicitly resolved by the routed workflow and native metadata.
Do not copy identifiers or field mappings from a different setup task.

## Read Order and Ownership

Read every resource in full, then execute the compiled task graph through
Task Hook. The compiler/planner establishes readiness and order; the assisted
validator interprets the rules and performs the applicable checks.

1. [Input validation and native schema](ora-resource/ora_input_validation.md)
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
3. [Reference lookups](ora-resource/ora_reference_lookups.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and completion evidence](ora-resource/ora_error_handling.md)
7. [Compiled registry](ora-resource/ora_rule_registry.json)

## Supported Scope

Prepare creates with an optional code and explicit materialized enabled value;
prepare stable-name/stable-code updates only after resolving one current target
identity. Support translated names/descriptions with same-package parents and
eligible application language codes. Preserve disabled records in duplicate
checks. Keep names and codes exact, including case and significant spaces.
An update may identify the existing type by exact name or code; resolve the
other value through the declared current lookup before preparing native rows.

Retain the native DFF columns, but populated DFF values are conditional on a
current authoritative owner contract. Deployed segment labels, mappings,
requiredness and value-set limits are environment configuration. They cannot be
learned once and hardcoded generically. Block that part of a request until the
input resource's metadata gate is satisfied. Do not claim unexposed DFF fields
were verified by the public LOV.

Rename, rekey, delete and inferred seeded-record edits are outside this import
contract. Physical database keys and UI editability do not establish FSM
migration matching semantics. A request outside this boundary requires a
supported contract before execution.

Observed form behavior permits custom-type name edits and clearing optional
description/flexfield values. The code is not an editable business field in that
form. These observations do not establish a native CSV rename or clearing
contract; use the import rules and post-load evidence for the requested action.

## Routed Workflow

1. Enter through `router/implementation-router/SKILL.md`. Select the active
   project, exact task and target. Use the parent functional-area skill for
   cross-task planning; this task graph never determines cross-task order.
   Follow the router's run-or-skip prevalidation choice and record a skip as
   unverified. Readiness checks do not prove native import compatibility.
2. For import, obtain the normal `core.runbook` binding and exact task context.
   A template/export request follows its declared shared export route; do not
   create a Run Book solely to evade or replace an export approval gate.
3. Use fresh declared reference reads to resolve identity, duplicates and
   language eligibility. A complete supported duplicate read is sufficient.
   Use a qualified full-data export only after a failed preferred read or a
   recorded field-coverage gap, including preservation of omitted update data.
   Complete zero-row full-data exports mean absence; template-only exports do
   not establish existence.
4. If import needs a template and no explicit compatible exact-task/same-target
   context exists, route a fresh **template-only** export through
   `shared.setup-export.task-level-export`. Present the concrete request and
   obtain its required approval before the export POST. Preserve native
   metadata bytes. Do not edit native environment, process, service or object
   metadata to manufacture compatibility.
5. Prepare the business rows using the native schema in input validation.
   Materialize defaults, preserve omitted update values, validate parent links,
   quote CSV correctly and record expected parent/child counts. Keep native
   audit columns empty for newly authored business imports. Store exports under
   the active project's exports directory and final payload/evidence under its
   ignored artifact workspace; never add runtime data to this skill.
6. Run the normal `core.data-loader` task-routed **FSM** preflight for the final
   archive. Confirm its target, active Run Book, mapping, source paths and
   digest. Invoke `core.data-loader.task-hook` only with the retained valid
   preflight. A ready plan still requires execution of every applicable rule.
   Follow prerequisites and declared transitions; record evidence and one
   ordered result per planned logical resource. Do not create passing results
   merely because compilation succeeded.
   If defaulting or consistency repair changes a serialized field, prepare a
   new archive and restart Data Loader preflight before building its preview.
7. Build the concrete Task Hook preview from evaluated results and the final
   archive SHA-256. Request the normal core approval for that exact artifact.
   After approval, use Task Hook approval and archive verification, then pass
   its returned envelope unchanged to Data Loader with the retained approved
   preflight. Do not rebuild payloads, repeat lookups or change scope after
   approval; a changed artifact requires fresh validation and approval.
8. Use the normal status route when requested to verify completion. Require
   terminal native and Data Loader success, every submitted row accounted for,
   none failed or skipped, and inspect available import logs. Reconcile root
   aggregate counts with the per-member inventory; verify child translations
   independently. Use declared supported reads for resulting values. Report
   unresolved fields as unverified. Initiation is not completion, and the
   task-rule success terminal is not native import success.
9. Persist concise diagnostics, validation artifacts, one lifecycle run record
   and token usage through the declared core project services. Keep target
   identities, test data, external IDs and historical outcomes in the ignored
   project only. Reuse core-managed authentication without copying tokens or
   configuration into artifacts. Never mutate task data through direct REST or
   use Fusion UI/browser verification in the reusable workflow.

## Sources and Contract Boundaries

[Oracle Financials documentation](https://docs.oracle.com/en/cloud/saas/financials/)
and [Applications Common documentation](https://docs.oracle.com/en/cloud/saas/applications-common/)
currently resolve to 26D. Recheck the latest available release when applying
release-sensitive rules. A published quarterly release and a target's native
internal release string are different evidence; neither proves the other.

- **Published documentation:** the resource files cite public ADF, BOSS,
  business-object, product and table topics at the point of use. The
  [26D Applications Common REST catalog](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/rest-endpoints.html)
  documents setup CSV template export/import and process/log resources. These
  APIs are consumed by shared/core workflows, not reimplemented here.
- **Published extract metadata:**
  [JournalEncumbranceExtractPVO](https://docs.oracle.com/en/cloud/saas/financials/26d/oadsr/JournalEncumbranceExtractPVO.html)
  describes read/extract attributes and an ID key. It is not a write schema or
  a promise of a BOSS mutation endpoint.
- **Observed target contract:** native member names, parent-link structure,
  explicit required native flag, server code generation and skipped-child
  behavior are retained as reusable compatibility checks. Form defaults and
  duplicate behavior inform policy but do not define CSV importer semantics.
  Revalidate against the fresh template and terminal import evidence.
- **FSCR policy:** input canonicalization of booleans, omitted-create flag Y,
  eligibility checks, conflict blockers, preservation and approval discipline
  are labeled in their owning resources. They can be stricter than native
  acceptance.
- **Implementation-source gap:** no verified implementation-source revision or
  supported CodeSearch mapping is included. The live task's navigation flow
  metadata is not implementation-source proof. Do not invent a source URL,
  migration key, deployed revision or private service contract.
- **Remaining source limits:** individual current-release base/TL table topics
  were not located; older topic releases are identified beside their use.
  Rename/rekey semantics and arbitrary deployed DFF value contracts remain
  outside the supported generic import boundary. Locale fallback alone cannot
  prove translation persistence.
