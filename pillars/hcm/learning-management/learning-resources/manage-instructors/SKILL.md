---
skill_id: "hcm.learning-management.learning-resources.manage-instructors"
name: "Manage Instructors Setup Task Guidance"
description: "Create Learning instructors from selected HCM people, maintain Training Supplier or status through guarded transitions, and add or update optional account-only VILT provider-account associations through separately approved Data Loader operations. Inactivation requires live capability checks, an explicit warning when dependency impact is unverified, exact approval and readback; VILT execution requires a verified deployed child BO mapping. Template-aware creation validates the provider and selects the sole DEFAULT or an explicit returned template before creating a VILT account with its nested template in one separately approved Fusion REST batch. Existing accounts use a separate template-only batch part and are never recreated. Person identity, clears and DFF updates remain excluded."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Resources"
functional_area_code: "ORA_LEARNING_RESOURCES"
task_code: "CUSTOM_MANAGE_INSTRUCTORS"
task_name: "Manage Instructors"
parent_skill_id: "hcm.learning-management.learning-resources"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningInstructors"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "0.7.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "active_instructor_page"
  - "instructor_maintenance_result"
  - "validation_checkpoints"
  - "provider_user_validation_result"
  - "meeting_template_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-resources/manage-instructors/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-resources/manage-instructors/current/"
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
    - "26.10 or newer"
side_effects:
  - "Declared shared GETs may authenticate and read accessible people, instructors, VILT providers, safe account display fields and metadata after target/readiness checks."
  - "Root creation and supported root Instructor updates use the shared Data Loader exact-artifact approval workflow. Template-aware VILT writes use only the separately declared, approved batch adapter."
  - "Optional provider-user validation calls the source-backed validateProviderUser POST through Core only after its separate live approval; it may perform provider OAuth and write validation logs, and is never retried automatically."
  - "Template-aware VILT creation and existing-account template saving use a single allowlisted Fusion REST batch part through Core service-bound authentication, their own exact live preview/approval, one dispatch and independent preservation readback. No HAR credentials or unrelated root/DFF writes are replayed."
required_privileges:
  - "WLF_MANAGE_TRAINING_RESOURCES"
  - "WLF_MANAGE_TRAINING_RESOURCES_DATA"
  - "PublicPerson data access and applicable shared Data Loader privileges"
---

# Manage Instructors Setup Task Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

For an explicitly requested native template save, use the new
[native template-save route](references/instructor-vilt.md#native-template-save-route).
This is a separate execution route with its own approval. Template-aware new VILT
accounts include their selected template in one batch part; root creation and
explicit account-only workflows keep their existing Core Data Loader routing.

## Purpose

Prepare standalone instructors from explicitly nominated HCM people, using shared
FSCR reads, validation and Data Loader approval. Existing instructor maintenance uses the separate
[Instructor maintenance extension](../references/instructor-maintenance.md).
Creation continues through the existing creation adapter.

## Setup Task Skill Contract

- task_code: `CUSTOM_MANAGE_INSTRUCTORS`
- task_name: `Manage Instructors`
- parent_skill_id: `hcm.learning-management.learning-resources`
- pillar: `HCM`
- offering: `Learning Management`
- functional_area: `Learning Resources`
- functional_area_code: `ORA_LEARNING_RESOURCES`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `learningInstructors`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

At the initial Set-filtering check, follow the shared
[no-access recovery workflow](../references/resource-set-filtering.md#required-no-access-workflow-for-all-three-resources).
Enabled filtering with no accessible Sets blocks creation and prompts for
privilege-checked Set assignment; if unavailable, offer separately approved
Learning filtering deactivation or an administrator handoff. Preserve intake.

For multiple existing instructors, route to the parent
[Bulk Update workflow](../references/bulk-update-workflow.md) and its packaged
coordinator. Preserve this task's person visibility, field restrictions and
individual live approval; never pass multiple rows to the single-resource adapter.
For inactivation, use the shared
[10-per-page selection dialogue](../references/interactive-intake.md#inactivation-selection-for-all-learning-resources).
Offer List Instructors, Search by name or number, and Cancel when the target is
missing; retain a supplied instructor number. The directory lists existing
instructor resources with their returned statuses, without an ACTIVE-employment
filter. This takes precedence over general update and list-all rules below;
explicit Excel/bulk requests retain their workbook route. Status-only inactivation
preserves VILT associations without prompting for unrelated VILT modifications.

When the user asks to list all instructors for a general update, follow the parent intake
rule and deliver a populated Excel update template. Users edit supported values
in one or more rows and upload the same file; unchanged rows mean Keep. Do not
require a separate selection workbook or Yes/No step. Otherwise ask for the
specific instructor name/number and missing change, retaining supplied details.
Honor an explicit Excel or guided-chat choice.

Use `../scripts/bulk_update_workflow.py export-directory --resource instructor`
for requested list-all workbooks, then `initialize-upload` and
`collect-foundations` for uploaded changes. Use the parent reference's complete
arguments and private-runtime contract; no local helper script edits are needed.

Use this skill to prepare standalone instructors, find a nominated person, check
an existing instructor or verify a separately requested creation result.

For update/edit requests, first read the
[Instructor maintenance extension](../references/instructor-maintenance.md) and
use `../scripts/instructor_maintenance.py`. It supports one existing instructor's
Training Supplier replacement and verified status transitions. For a general Update
Instructor journey, VILT provider/account association is an optional add/update
choice; follow [Instructor VILT](references/instructor-vilt.md) for configured
provider/account selection, child BO verification and the separate Data Loader
session. Declining VILT changes preserves existing associations.
For a general Update
Instructor request without a target, ask which existing instructor to update;
do not list all unless requested. For a supplied name/number, use its read-only
`browse` route and show matching Active instructor records in pages of at most 10.
Apply a supplied name/number to this
existing-instructor list; do not start with a workersLov person search. Require
explicit selection, then read the selected instructor and validate its linked
person before replacement intake. Exact instructor numbers and explicitly
requested reactivation retain the direct existing-target route. Person identity/name,
clears, Set and DFF changes remain blocked. Inactivation follows
[guarded inactivation](../references/resource-inactivation.md), retaining targeted
blockers for verified unsupported dependencies; unknown impact requires the explicit warning
and exact load approval for Fusion validation. Provider-account changes
use the separate VILT child route, never the root maintenance adapter.
Show current values and use the shared
[readable question layout](../references/interactive-intake.md#readable-question-layout-all-learning-resources).
Do not apply the creation-only intake, duplicate exclusion or create template to
updates. Existing creation sections below retain their current scope.

## Setup Task Metadata

- Task name: `Manage Instructors`
- Task code: `CUSTOM_MANAGE_INSTRUCTORS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `learningInstructors`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Generate the customer business-input spreadsheet

Use this workflow when the customer needs a spreadsheet to enter instructor business values.

1. Confirm that `learningInstructors` is the exact registered Data Loader business object.
2. Generate the validated business-friendly XLSX through the parent pillar processor:

   ```bash
   python3 pillars/hcm/learning-management/learning-resources/manage-instructors/scripts/instructor_business_template.py \
     generate-template --resource instructor \
     --output-dir "<project-artifact-directory>"
   ```

3. Present only `Learning_Instructors_Input.xlsx`. Never include a Set column. Select an accessible Set in the skill and populate internal `setId` with `instructor_intake.py bind-set-selection`; current mapping, proposal, capture and readback checks still apply. Add only applicable DFF columns; unmapped fields remain mapping pending. Optional VILT columns collect separate workflow answers and are never root attributes.
4. Do not expose generic editable, attribute-details or key-fields workbooks. They are internal technical artifacts, not customer intake. When internal Instructor or Location dependency workbooks are needed on Windows, follow [workbook compatibility](references/workbook-compatibility.md) to reuse the existing Learning writer for all three files.
5. Parse the completed friendly workbook, resolve each Person through the existing workflow, and build the exact root-only DAT internally before Data Loader approval.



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

Use the parent functional-area skill `hcm.learning-management.learning-resources` for functional-area sequencing and scope decisions.

## Oracle Resource Read Order

Read `ora-resource/ora_input_validation.md`, `ora_reference_lookups.md`, `ora_dependency_readiness.md`, `ora_design_enforcement.md`, and `ora_error_handling.md` before preparing a proposal. Stop creation preparation if the compiled registry or execution plan reports a reachable `TBD` lookup contract; never invent an endpoint or infer a person from contextual clues. Independent discovery follows the read-only route below, not the create graph.

Use the [shared two-profile Set contract](../references/resource-set-filtering.md) for enabled/disabled decisions and accessible Set listing.

## Functional Workflow

For implementation-time VILT contract inspection, use
`scripts/instructor_workflow.py inspect-vilt --expected-environment <environment>
--expected-origin <origin>`. This read-only route inspects the catalog-declared
learningProviders describe and learningInstructors describe through the shared
client with exact target binding. It grants no creation or write readiness.
Provider setup remains outside this skill; only instructor association support
is in scope. Follow advertised metadata links rather than guessing account paths.
`list-vilt-providers` uses the same independent read-only target checks and
bounded pagination to list configured provider types, category and status through
learningProviders. It reads no credentials and enables no writes. Provider and
account choices require an explicit selection and current exact resolution.

VILT provider/account association is optional for both instructor creation and
updates. An instructor-only request does not require it. A selected VILT request
requires configured-provider and dependent account selection. Follow
[Instructor VILT](references/instructor-vilt.md) for the executable adapter and
its target BO prerequisite; root-only restrictions below apply to the root adapter.

First enforce [Mandatory prerequisites](../references/mandatory-prerequisites.md),
including Excel-template delivery, even for complete inline input.

Before business intake, run the parent pre-intake access assessment. Only a
missing, not-yet-attempted Person lookup may remain pending through the early
gate; do not require the person before delivering the template that collects it.
After selection and before proposal/loading, require fresh row-specific
`workersLov` visibility for every proposed instructor and the complete foundation
gate. A lookup for one row cannot satisfy another row. Access remediation retains
its separate approval and fresh readback requirements.

Follow the [deterministic intake order](references/intake-flow.md#deterministic-intake-order)
for the stages around this create graph. An instructor has no editable Location
input. A requested classroom is a separate resource with its own Location
dependency; it does not become a prerequisite for instructor creation.

First read the parent [intake contract](../references/intake-and-templates.md),
[foundation assessment](../references/foundation-assessment.md), and
[capability boundaries](../references/capability-boundaries.md), including on
direct invocation. Always generate and present the prerequisite Excel template; do not ask for quantity
or a route. Existing root-only adapter restrictions remain in force until verified
contracts and corresponding validator/schema changes are implemented together.
Run the foundation reference's offline evidence gate before marking the proposal
ready; it does not override this adapter's narrower configuration checks.

1. Extract one row per instructor using a supplied full name, person number, person ID or partial-name search. Email resolution is not enabled. Never infer a person from job, department, location, supplier, manager or another row.
2. Resolve the person against accessible HCM data. Show display name, person number, department, location when available, and worker-assignment status. Require user selection for ambiguous matches.
3. Check whether the resolved person already has an instructor resource. Show its identifier and status and exclude that row from creation.
4. Offer optional Training Supplier and Related Materials (files or URLs, administrators only) alongside the Person input and template link. Use [attachment intake](../references/related-materials.md#collect-materials-during-resource-intake), retain supplied materials outside the root loader and honor earlier optional-field decisions. Use `lookup-supplier` to find matches for a name or partial name/number; show matching titles, numbers and statuses, and ask the user to select an active supplier. Preserve its ID and resolve it exactly before proposal preparation. Exact unique titles, numbers and IDs remain supported. Blank or Skip omits the association. Declining new shared custom fields does not decline Training Supplier.
5. Require configured mandatory flexfields and an accessible Set when enabled. Never default the Set; disclose that it is immutable after creation.
6. Ask explicitly, unless already answered: "Would you like to create a VILT account association for this instructor?" Offer "Yes, add a VILT account" and "No, continue without VILT". Retain this decision separately from root loader values; declining supplier, materials or shared custom fields does not answer the VILT question. For Yes, follow [Instructor VILT](references/instructor-vilt.md): list configured enabled providers and Active accounts under the selected provider, retain unchanged selections, then resolve the instructor's provider username using its list-first user lookup guidance. Distinguish the integration account from the individual user; explain an unsupported user lookup before offering manual entry. Retain the source-verified association status and verify the deployed child BO mapping. Only after those checks may the existing approved root creation/readback be followed by the separately approved account-only child load or template-aware batch. Keep the request pending on missing mappings or provider-specific contracts unless explicitly deferred. Do not invent choices or silently omit accepted VILT. Retain materials for their declared post-create route.

Use the VILT adapter's `creation-handoff` after successful root readback. Supply
the retained person's ID, expected supplier and VILT intent from that root
request. It reads the unique actual instructor and returns a child request with
no load authority. Its target cannot be overridden inside VILT intent. If root
readback or choices are incomplete, retain the successful root and pending child;
never create the instructor again to retry VILT. This declared journey is two
separately approved loads and does not promise atomic creation.
7. Only ACTIVE assignments are enabled in this increment. Inactive/terminated assignment execution is not verified through the current create finder; suspended is not silently treated as active. Block these cases pending verified contracts.
8. Present a versioned proposal showing the verified person identity, assignment status, supplier, Set and flexfields, warnings, and proposed action.
9. Use one shared Data Loader approval for the final immutable artifact and current proposal. Earlier identity confirmation is not upload approval; do not ask for an additional generic proposal approval.
10. Return the shared initiation report, then follow the parent runbook contract to monitor the accepted load using the separate shared status operation and perform person-based readback. Compare the retained supplier ID (or verified omission), generated identifiers and status. Report unknown defaults and unverified scheduling availability separately. Never resubmit an uncertain load.

Never ask for system-generated instructor number, ID, status, availability, person display values, department, location, or audit fields. Never automatically retry a failed or uncertain create. Track token usage using the manifest policy.

## Standalone implementation boundary

This increment implements local intake, candidate/identity rules, proposal versions,
readback evaluation and root-archive cross-checks. It does not certify live creation.
The root-only configuration resolver accepts a live exact Set-profile definition
HTTP 404 or a uniquely resolved current-session effective N as disabled. Effective
Y requires a supported Set mapping; errors and legacy deferrals remain blocked.
It requires live evidence of optional global DFF fields without an
advertised context default. Run `validate-configuration` as described in
[prerequisite inspection](references/prerequisite-inspection.md) before every
create preview. A planned graph is not a passed check. Do not treat unknown
configuration as disabled or fabricate a Task Hook result. Set-enabled creation uses the live registered root `setId` mapping and accessible Set choices returned by `validate-configuration`. Pass that result as `configuration` to `build_proposal`; select `setId` explicitly for every row. Preserve it through capture and readback. Supplied/required custom values still need their declared mappings.

For an explicit person search or duplicate check, `lookup` and `check-existing`
use independent read-only readiness from [person-resolution](references/person-resolution.md).
Require the selected environment AND exact origin, validate person input, and
use only the declared shared GET client and fixed source-backed queries. A pending
Run Book, unknown create-only Set/DFF configuration or invalid loader template does
not block these reads. Read readiness never clears the create graph, Task Hook,
privileges, artifact validation or approval. Post-create `readback` retains its
existing graph gate. No upload or write command is introduced.

For an explicit request to inspect prerequisites, the separate metadata-only route
in [prerequisite inspection](references/prerequisite-inspection.md) uses its own
target/operation checks. It can read the declared instructor describe endpoint
without claiming the create graph is ready. Metadata inspection alone does not enable
person lookup, uploads, deployments or create validation; person discovery uses
the separate checks above.

For supplied administrator-only Related Materials, retain them outside the root
adapter and use [Related Materials maintenance](../references/related-materials.md)
only after successful instructor creation/readback, live child validation and
separate exact-material approval. This does not enable other root adapter fields.

Provider accounts use the separate [VILT adapter](references/instructor-vilt.md),
which requires current deployed child BO support and its own exact-artifact load
approval. Email resolution and unsupported lifecycle writes remain unavailable;
retain those inputs pending correction or explicit deferral. Required tenant configuration cannot
be deferred: the minimal root adapter blocks additional mandatory fields until a
verified mapping is implemented.

For chat VILT intake, do not ask whether to add a meeting template. Follow the VILT reference's
[meeting-template workflow](references/instructor-vilt.md#optional-meeting-template-association).
It retains supported choices from separately approved provider validation and
adds the selected template through an explicitly approved ADF batch. A new
account and its template are saved together; an existing account receives only
the selected template. A fresh catalog containing only `DEFAULT` is automatically
selected and reported without a question. Multiple templates require explicit
selection; a lone non-default template also requires selection. Empty results
remain pending. Present `meetingTemplateSelection` only when its state is
`selection_required`; use `template-choices --page` for additional choices.
Automatic default selection does not approve a load, rewrite the instructor/account,
or establish scheduling readiness. Honor earlier explicit deferrals and Skip.

For the accepted chat VILT/template journey, use the local
[journey coordinator](references/instructor-vilt-journey.md) to retain progress,
select the next adapter and reconcile existing successes before continuing.
It never authorizes execution. Excel VILT answers use the intake packet's separate
`viltIntake` records; root creation uses only `creationRequest`. Retain supplied
answers across chat and Excel, resolve configured choices, and ask only for gaps.
Set selection stays in the skill, outside the workbook. Core remains unchanged.

## Implementation read order

- Read [person-resolution](references/person-resolution.md) for identifiers,
  partial names, explicit candidate selection and bounded shared GETs.
- Read [create-contract](references/create-contract.md) before preparation,
  Task Hook, approval, submission or separately requested readback.
- Read [acceptance-matrix](references/acceptance-matrix.md) for implemented versus
  blocked/deferred behavior. Source behavior is not target acceptance.
- Read all five task-local ora-resource files and the shared execution guide
  before executing the graph. Use the shared planner without overrides.

## Local tools and privacy

Requires Python 3.11+. `scripts/instructor_workflow.py --help` lists intake,
readiness, lookup, existing-instructor, readback and archive-check commands.
`scripts/instructor_validation.py` supplies pure business rules, not network code.
No command uploads or creates an instructor. Follow the shared handoff in the
create-contract reference; do not interpret a local pass as write readiness.

Example local intake: `python3.11 <skill>/scripts/instructor_workflow.py
validate-request --input <private-request.json>`. The request schema is in
`schemas/instructor-request.schema.json`. The helper returns exit 2 on a blocker,
0 on a local result; inspect pagination completeness and verification status too.

Keep real-person candidates, proposals and load files in protected untracked
runtime storage outside `project/`; use only synthetic people in tracked tests.
Project records contain sanitized counts, hashes, source references and outcomes,
not identities, raw responses or authentication material. Runtime results shown
to an authorized requester are not permission to store a personnel roster.

Reviewer: HCM Learning pillar reviewers; shared service ownership remains central.

## Intake implementation

Read [the maintained intake flow](references/intake-flow.md) before requesting business inputs. Use the same repository for all helpers; reuse current, target-bound prerequisite evidence through the existing gate.

## Interactive template and dialogue

Use the shared [interactive intake contract](../references/interactive-intake.md)
for the polished template, guided chat, and List values selection. In guided chat, use
`functions.request_user_input_async` for pop-up intake questions when available;
plain text or the HTML dialogue tab is not an equivalent pop-up experience. Preserve supplied
answers and optional-field decisions across modes and login. Load this contract
when the user asks to create resources or requests template/dialogue intake.
The editor hands business inputs to the existing prerequisite, Excel and Data
Loader workflow; it does not execute or authorize creation.

## Preflight, failure handling and redaction

Before a declared read or Data Loader handoff, validate the selected environment
and exact origin, operation, required privileges, task catalog flags, input and
reference identities, registry readiness, source/ZIP shape and destination paths.
Use the packaged Learning rule planner for create/readback readiness; independent
read-only discovery retains its documented narrower checks. Preview the exact
immutable artifact and follow the shared Data Loader approval workflow before
submission. Missing mappings, ambiguous identities and overwrite conflicts block
execution.

On failure, stop the affected stage, preserve partial results and return nonzero
status. Classify input validation, catalog mismatch, auth/authz, transport, Fusion
API, process timeout, process failure, artifact persistence and approval blockers
using [the governance guidelines](../../../../../governance/error-handling-guidelines.md).
Delegate cached-token recovery to the shared client, at most once for 401/403;
never automatically retry a live or uncertain load. On polling timeout, retain
the environment, operation, request/ProcessId, last status and elapsed wait, then
report the separate next-check path. Retrieve failed-job logs when available.

Persist sanitized diagnostics under the selected project's run/artifact directory
with status, stage, failure class, recommended action, artifact references and
external IDs. Redact tokens, credentials, private keys, authentication URLs, raw
personal query values and sensitive payloads from logs and user-facing output.
