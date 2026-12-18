---
skill_id: "erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet"
name: "Manage Workflow Rules in Spreadsheet Setup Task Guidance"
description: "Infers the workflow, offers manual seeded-template copies or SOP-assisted JSON preparation for manual Excel import, and converges both ZIP paths on upload, attachment and ESS completion with delayed-job monitoring."
layer: "pillar"
pillar: "ERP"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "Financials SRC team with consuming product review"
version: "0.25.0"
inputs: ["workflow_request", "preparation_mode", "seeded_template_choice", "fusion_environment_context", "verified_src_service_route", "ess_job_contract", "prerequisite_evidence", "local_rule_zip", "attachment_association_context", "execution_options", "policy_document", "project_context", "fsm_task_context", "workflow_profile", "product_knowledge", "src_template", "complete_supplied_rule_configuration", "execution_approval", "native_or_placeholder_preview_mode", "optional_text_view", "json_validation_scope", "json_output_encoding", "workbook_review", "optional_subject_context"]
outputs: ["qualification_report", "engine_implementation", "capability_report", "compiled_template_contract", "capability_assessment", "workflow_selection", "task_requirements", "seeded_template_list", "template_working_copy", "template_copy_evidence", "ess_outcome", "upload_registration_result", "attachment_result", "ess_execution_result", "outcome_evidence", "policy_source_evidence", "policy_text_view", "template_selection", "rules_json", "authoring_integrity_report", "populated_excel_template", "spreadsheet_review_request", "combined_rule_zip", "validation_result", "upload_handoff", "placeholder_package", "upload_flow_preview", "skill_run_record", "token_usage_record", "manual_excel_import_handoff", "workbook_review"]
depends_on: ["core.fusion-api.rest-api-client", "core.fusion-api.ucm-rest-client", "core.fusion-api.ess-job-submitter", "core.project-mgmt.artifact-registry-manager", "core.project-mgmt.project-state-manager", "core.auth.fusion-oauth-authentication", "core.runbook"]
uses_core: ["core.fusion-api.rest-api-client", "core.fusion-api.ucm-rest-client", "core.fusion-api.ess-job-submitter", "core.project-mgmt.artifact-version-manager", "core.project-mgmt.artifact-registry-manager", "core.project-mgmt.project-state-manager", "core.auth.fusion-oauth-authentication", "core.runbook"]
persists_project_state: true
state_updates: ["configuration_blueprints", "validation_results", "reports", "token_usage_records"]
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/"
    versioning_policy: "append-only"
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact accounting is available"
  required_fields: ["activity_start_time", "skill_id", "task", "trigger", "artifacts_written", "files_read", "estimated_input_tokens", "estimated_output_tokens", "estimated_total_tokens", "estimation_method", "notes"]
offering: "Financials"
functional_area: "Application Extensions"
functional_area_code: "ORA_ASK_APPLICATION_EXTENSIONS"
task_code: "ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET"
task_name: "Manage Workflow Rules in Spreadsheet"
parent_skill_id: "erp.financials.application-extensions"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "ESS"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
applicability:
  industries: ["All"]
  countries: ["All"]
  fusion_releases: ["Maintained seeded templates for onboarded workflows"]
side_effects:
  - "Verifies the customer-generated Excel ZIP and binds it to approved workflow rules before deployment."
  - "Lists current seeded templates and creates independent working copies; never modifies seeded source workbooks."
  - "Creates versioned local policy/rules/workbook/ZIP artifacts and redacted project evidence."
  - "Prepares the import JSON and review evidence for manual operations in desktop Excel."
  - "Reads selected workflow and upload/attachment status through core clients after route and privilege checks."
  - "When explicitly requested, resolves registered policy business references through read-only core REST before preparation, with target-bound evidence and no fixture creation."
  - "Uses core OAuth with the configured service scopes; optional subject context is retained for correlation without a UserInfo request."
  - "Coordinates approved SRC service registration and attachment phases, direct WCC transfer and ESS submission through core clients, and SRC service recording of the accepted request ID."
required_privileges:
  - "For explicitly requested business-reference resolution, standard-service read access to the registered organization and expenditure-type resources; assignments are not inspected."
  - "Selected product-task seeded role or approved custom role, plus its associated configuration privileges from securityRequirements"
  - "Selected operator's BOSS policies per references/manage-workflow-rules-security.md"
---

# Policy to SRC workflow rules

## Purpose

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Workflow Rules in Spreadsheet` under `Application Extensions`.
Its catalog flags do not authorize FSM/CSV export or import; SRC uses the declared
workbook, attachment and ESS route.

## Security prerequisites

Resolve `securityRequirements` from the selected workflow's registered product
task. Display its seeded job role and associated configuration privileges by name
and code, including the approved custom-role option. Read the
[security contract](references/manage-workflow-rules-security.md) for source
ownership and required BOSS policies; do not check assignments or request access evidence.

## Common workflow profile

Use the [common profile contract](references/workflow-profile.md) for shared defaults,
path conventions and product-owned Markdown exceptions. `--profile` selects the
registered workflow directory; no per-workflow JSON configuration is required.

## Reuse by other setup tasks

This task owns the reusable SRC preparation and upload implementation. Product
tasks invoke it instead of copying scripts or procedures. See the
[caller contract](references/caller-contract.md) for inputs, onboarding and evidence.
The owning catalog task remains `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET`;
the selected product profile carries its originating task identity through the run.

Prepare rules through either the manual-template or SOP-assisted path below.
Both use the same upload, attachment and ESS procedures in [step selection](#step-selection).
The requested outcome ends at ESS: report quick terminal success, or say submitted
when delayed and keep monitoring the same request. Do not add activation,
BPM/FARE readback, persisted-rule comparison or transaction tests as completion gates.

## Preflight and redaction

WCC ZIP upload and download and ESS use the configured standard OAuth scope.
ERP Data Insights ingress requires a user-context token for its accepted scope.
The endpoint uses a delegated BOSS OAuth token for the authenticated caller. Preserve
the approved target, artifact identity, signed parameters and correlation evidence.

The [bundled execution contract](references/src-upload-contract.md) defines the
supported BOSS resources, public payloads, attachment sequence and ESS binding.
Use it with the bundled adapters; no other local repository or backend checkout
is required. Check each exact plan against that contract and bind it to the
configured target, accepted workbook and recorded deployment authorization.
For every API call in this workflow, use the selected operation's contract
exactly, substituting only its declared parameter values. Preserve method,
resource path, query keys, field projections, headers, payload names/types and
response handling. Use the bundled adapters and preserve parameter values
when quoting shell arguments.
The adapters perform the declared target lookups and response/readback checks
at their owning stages. Do not invent an extra deployment-certification gate,
require a separate contract-verification adapter, or ask the user to verify or
resupply contracts already defined here. A concrete target mismatch, missing
configured input or adapter, or failed normal operation still blocks its stage;
do not mark an unperformed runtime check as passed or probe writes for discovery.

Before side effects, verify the selected workflow/profile, initialized project,
source hashes, safe artifact paths, template capabilities and complete payload.
Native workbooks, scratch files and ZIPs belong under that project's `exports/`;
plans and redacted evidence belong under `artifacts/` or `state/runs/`.
Present the independently verified workbook and obtain explicit content acceptance
before deployment preparation. Then bind the exact target environment and caller identity
to the bundled operation contracts and their stage checks. Bind spreadsheet
acceptance and exact deployment authorization to the immutable ZIP and declared
operations. Follow the
[review contract](references/steps/workbook-review.md) and
[execution checks](references/upload-execution.md); fail closed on missing evidence.

Redact diagnostics before persistence: exclude credentials, tokens, private keys,
authorization headers, signed transfer parameters and raw policy or recipient data.
Retain safe hashes, artifact references, stage/status and external correlation IDs.
Customer artifacts remain untracked in the selected project; secrets never enter
the repository or project. Follow [persistence and recovery](references/steps/persistence-and-recovery.md)
for failure classification, partial progress and retry boundaries.

## Choose the workflow and preparation option

Infer the workflow from the user's objective and known project/task context.
Use `scripts/policy_workflow.py select-workflow --request "<request>"` with
`--workflow-code` and `--task-code` when already known. Exact registered aliases
assist selection; the assistant interprets other wording and verifies its choice
against the directory. Unknown or multiple matches require clarification; never
default to Invoice Approval or infer a workflow from a shared task code alone.

Immediately after task/workflow selection, present the complete applicable
[task requirements and check ownership](references/task-requirements.md) once,
including the selected product's enablement/security requirements, known inputs,
missing inputs and known adapter gaps. `select-workflow` returns that checklist;
listing it does not assess or approve the requirements. On resume, report changes
only and reuse prior valid evidence. The security portion must be displayed
in chat using the selected product task's `securityRequirements` together with
[shared execution security](references/manage-workflow-rules-security.md); follow the
[selection display checkpoint](references/steps/select-context.md#requirements-at-selection).
A link, tool output or statement that requirements were loaded does not satisfy
this display checkpoint. If it was omitted earlier, display it on resume before
the next operation. Coordinate technical checks within this
skill execution; do not routinely send the consumer away to certify permissions
or perform technical validation. Present the seeded role or custom-role
privileges and required BOSS policies. Ask the user to confirm these requirements
in the same prompt as exact ZIP deployment approval. Require both answers before
dispatch. Never probe writes for access. On a downstream
error, present these requirements as possible checks for the user to perform;
do not assert that missing access caused the failure or request proof of access.
Handle actual authorization failures from normal operations through the declared
error path. For Excel flows, inspect an already-running session without launching
Excel just to count workbooks. Open the staged copy directly on cold launch;
do not create Book1 as a readiness check. Ask to save/close a workbook only when
an actual unrelated workbook blocks isolation; never close consumer workbooks.
Explain required file-access, macro and success-message prompts once. When the
consumer accepts assisted handling, continue the same import after those prompts
without another readiness question or another macro invocation.
Disclose unsupported non-access verification as a specific
framework limitation at entry, and retain the declared live-operation gates.

For an apply-after-review request, confirm the intended target, workflow and
complete replacement at intake. Explain that the consumer will review the
saved spreadsheet and then authorize deployment of the exact ZIP. Follow the
[review contract](references/steps/workbook-review.md) and honor review-only requests.

Offer the selected registration's returned preparation options (or honor a
supported preparation mode already supplied). Display its `preparation.limitations`
as onboarding context. Assess the actual authored policy with the
[operation capability contract](references/operation-capabilities.md) before
offering Excel import; the directory's legacy `bounded` flag does not decide
whether that document is supported:

1. **Use a seeded template yourself.** List the selected workflow's templates
   with `list-templates --profile <profile>`. After the user chooses, use
   `copy-template --profile <profile> --name "<listed-name>" --output-dir <project>/exports/<new-dir>
   --project-root <project>`. Deliver a link to that fresh working copy. Ask the
   user to fill/import the complete desired rules, generate the native ZIP and
   supply it here. Preserve the workflow/task selection in project evidence for
   resume; continue at rule-upload entry when the ZIP arrives.
2. **Provide a rule SOP for assisted preparation.** Accept the document, load
   product metadata, and author SRC JSON. Hand off the JSON and a fresh Basic
   Template copy for the customer to import in Excel. Verify the saved workbook,
   record acceptance, then verify the ZIP the customer generates in Excel.

Seeded workbooks are immutable sources. Never open them for editing, import into
them, save over them or generate rule files from them. All desktop operations
use working copies. Reading source metadata is permitted. The seeded list is
maintained as current: use the declared Basic Template for assisted preparation,
without asking users about releases or versions. Retain identity/hashes for
integrity and resume. Copy/list commands support `--help`; copy supports a
nonwriting `--dry-run`. Register copies and selection evidence through the normal
project persistence procedure. Package validation is not product sign-off.

## Supported workflows and reference navigation

Start with the [supported workflow directory](references/supported-workflows.md).
It lists onboarded workflow codes, profile paths, product reference roots and
their current capability limits. Select the workflow from the implementation
objective, originating task and supplied template; never default to a product.
Resolve an ambiguous selection before interpreting policy or preparing artifacts.

After selection, follow that entry's reference navigation and load its profile,
policy semantics, template contract, enablement guidance and acceptance cases.
Load object/attribute dictionaries, associations, flexfields and dependent objects
only when the policy requires them. Carry the same selected workflow, profile and
reference root through every step, including prepared-ZIP and resumed flows.
Pass the selected profile explicitly to commands that accept `--profile`.

This is one shared workflow across products. Product entries supply knowledge
and capability boundaries; they do not define separate copies of this process.
An absent or incomplete entry is an onboarding blocker, not permission to reuse
another workflow's mappings or execution contract. Follow the
[product onboarding checklist](references/product-onboarding.md) to add support.

## Policy interpretation and required output

When the consumer requests target resolution of policy names, select
[business reference resolution](references/steps/reference-resolution.md)
before executable JSON preparation. Its declared GET route is an exception to
the local-only preparation default; it does not authorize upload or ESS.
Inputs are the registered profile, exact business names, effective date, project
and expected configured environment/origin. Outputs are target-bound reference
bindings and redacted page receipts. Missing/ambiguous values block preparation.

Apply the maintained [interpretation defaults](references/interpretation-contract.md#established-interpretation-defaults)
before raising ambiguity questions: omitted currency is USD, an unspecified
between range is lower-inclusive and upper-exclusive, and Assets comma-separated
User recipients and the three FYI forms follow the product semantics. Show
applied defaults in the review; do not ask consumers to reconfirm them. Explicit
policy wording or a later user instruction takes precedence. Defaults do not
resolve conflicting outcomes, missing tenant bindings or adapter coverage gaps.

The LLM interprets the end user's policy using the selected workflow's product
references and actual template metadata. Accept any source format that available
readers can interpret faithfully; do not prescribe document structure, extraction
steps, a typed intermediate language or deterministic policy conversion.
Consider any policy-relevant supported attribute, not only fields from examples.
Resolve ambiguity and unsupported requirements without inventing or omitting
policy intent.

Author the complete SRC rules JSON directly, following
[interpretation considerations and the output contract](references/interpretation-contract.md).
Every `ruleDescription` must start with a letter and contain only letters,
numbers or spaces (`[A-Za-z][A-Za-z0-9 ]*`), without underscores or punctuation.
For example, use `Finance Approval 1000`. Validate this before workbook preparation;
do not silently rename rules in supplied JSON.
Keep source references, binding evidence and unresolved decisions in a separate
sidecar. Validate the output structure and template compatibility; validation
does not make policy decisions. The existing
[local validator's coverage](references/local-validation-limits.md) is a technical
limit, not the product's attribute inventory or an interpretation recipe.

For a policy-to-JSON-only request, complete [step 1](references/steps/doc-to-json.md)
and stop at the requested local deliverable. `policy_workflow.py intake` can
optionally produce a DOCX/TXT/MD text view; it does not interpret policy.
`prepare --validation-scope authoring` checks native JSON structure and references
for advanced template features and preserves the authored values. It produces an
`authoring_checked` draft with explicit binding/semantic review requirements,
never a native-import or deployment success. The default `prepare` retains the
native-stage validator and policy-specific operation assessment. Both paths use
the same CLI, profile and evidence. Preparation saves the compiled template
contract and operation assessment alongside the candidate; resume rejects stale
contracts and assessments. Use `assess-capabilities` for a read-only assessment
before preparation. See [operation capabilities](references/operation-capabilities.md).
Declare that distinction when delivering JSON; do not describe shape checks as
successful policy simulation or verified import readiness.

Deliver the rules JSON emitted by `prepare`, which defaults to **UTF-16LE with
BOM** for SRC file import on Mac and Windows. Keep rule content unchanged and
retain the emitted-byte hash. UTF-8 is an explicit override for a verified
compatible consumer; do not select encoding from the host OS alone. See
[step 1](references/steps/doc-to-json.md) for encoding checks and troubleshooting.

## Full replacement: tell the user at entry

At the start of every policy or prepared-ZIP flow, state this before collecting
rules or preparing an upload:

> Only complete rule uploads are accepted. Applying this upload replaces the
> entire existing rule configuration for the selected workflow with the supplied
> rules. It does not append or merge rules. Any existing rule omitted from the
> supplied configuration will not be retained. Include every rule you want to keep.

Treat the supplied rule configuration and dependencies as the complete desired
replacement unless the user explicitly describes a delta or incomplete draft.
Inform the user that existing rules will be replaced; never offer partial
replacement or ask full-versus-partial confirmation. For an explicit delta,
request the complete desired configuration because this route does not merge
existing rules or retrieve them to fill omissions. Reuse an already confirmed scope.
An approval stage may intentionally contain no rules when at least one other
stage contains a rule. Retain every template stage, use `ruleBlock: []` for an
empty stage and an empty `blockParticipant` where that field is exposed, and
verify that its saved rule cells and participants are empty. Do not add a skip
or approval rule to fill it. An entirely empty approval workflow is rejected.
For Invoice Approval, populate Invoice Approval Rules, Invoice Request Approval
Rules, or both; a complete replacement does not require both stages to contain
rules. Honor the user's stated stage scope without a separate empty-stage
confirmation. Ask only when the intended scope is ambiguous. See the product's
[stage guidance](../../payables/references/workflows/invoice-approval/policy-interpretation.md#approval-stage-scope).
Completeness means the user's full intended rule set, not a requirement to test
every available attribute or cover every possible value. Amount conditions are
optional. Preserve rules that do not use amount, and do not demand a missing-amount
fallback or add one solely because other rules use amount thresholds. Treat an
omitted condition as unconstrained, not as a missing policy input. Clarify only
ambiguity that affects an expressed requirement or a required execution field.
Verify block headings by their layout, not their text alone; block names may
legitimately match stage names. If readback fails, preserve the saved artifact
and resolve the mismatch before requesting review. Changed rules, recipients,
template or macro content require fresh verification and acceptance.

This entry notice is informational; include the exact replacement scope and
intentional removals in the existing execution review/approval, without adding
a separate approval round. Test exceptions never waive complete-rule scope.

## End-user flow

### Manual Excel import and ZIP generation

Use a supported desktop Excel environment for the selected template. The
non-approval templates, including Payables Queue Management, require Windows.
Use the [platform guidance](references/non-approval-platform-support.md) and
the selected workbook's Instructions sheet.

1. Prepare and validate the import JSON. Give the customer the working workbook,
   import JSON and instructions from [JSON to workbook](references/steps/json-to-workbook.md).
2. When the customer returns the saved workbook, verify its rule cells against
   the prepared candidate. Provide the exact workbook link, operating instructions
   and business summary, then stop for explicit policy acceptance. Preserve the
   workbook and candidate hashes with the customer's response.
3. After acceptance, ask the customer to generate the rule ZIP in Excel. Verify
   the ZIP workbook and rules JSON against the approved rules. Complete target
   prerequisites and obtain approval for the exact ZIP before any live deployment.

### Resolve normal inputs internally

Use the existing configured Fusion environment by default: resolve `environment`
and `restBaseUrl` from `core/auth/fusionEnv.properties` through the declared core
configuration/authentication helpers. State the environment name and sanitized
HTTPS origin in the initial requirements summary: "I will use the configured
environment <name> (<origin>). Tell me explicitly if you want a different
environment." Continue without a separate target-selection confirmation. An
explicit target already chosen for the current run takes precedence. Ask only
when configuration is missing/invalid or conflicts with an existing project/run
binding; never silently switch a bound run or rewrite configuration. A requested
target change requires the normal trust/context and artifact binding checks.
Include the resolved target in the spreadsheet review and exact ZIP authorization.

For Invoice Approval policy requests, reuse the selected project's target,
workflow, originating task and configured identity. Resolve technical resources,
the current host, exact IDs and hashes through the declared steps; do not ask
the consumer to supply these when they are already available. The product
profile declares `seededTemplates` and `basicTemplate`; select that maintained
Basic Template under `pillars/erp/financials/payables/references/workflows/invoice-approval/seeded-templates/`.
Do not use Downloads, another consumer's files or modification time as the
default template source. Pin the selected path, version and SHA-256 for the run;
resumed runs retain that template. Missing or ambiguous Basic Templates are
specific blockers, not reasons to silently pick another product.

Run `prepare` with the selected workflow profile, then follow the manual import,
workbook review and ZIP procedures below. Display the commands' returned
`customerInstructions` and links to the exact files. The customer performs the
Excel actions and returns the saved workbook and generated rule ZIP.

Use `src-policy-readback-v1` to verify the saved rule cells against the prepared
candidate and the workflow/template identity against the pinned template. Require
the macro payload and record its hashes. Verification of the customer-generated
ZIP also checks the embedded workbook and its exported rules before deployment.

Record acceptance for the exact saved workbook and obtain separate authorization
for the exact ZIP and target. Continue through upload, WCC transfer, attachment
association, ESS submission and terminal monitoring. An existing ZIP can enter
at rule-upload entry. A placeholder preview serves local planning only.

Use the [step procedures](#step-selection) for commands and checks.

This Financials capability is shared across consuming products; product semantics
stay with the product, SRC-specific preparation and verification stay in this skill, and Fusion
transport stays in core. The shared flow retains the originating FSM task identity. Reviewers: Financials SRC maintainer,
consuming product SME and FSCR core reviewer. This is not a new FSM task code.

SRC technical implementation belongs here: `scripts/excel_runner.py` and its
platform scripts execute SRC macros. `workflow_rule_upload.py` runs the approved
deployment, `src_service.py` calls the ERP Data Insights Workflow Rule Deployment endpoint and core WCC
transport, and `ess_status.py` reads status for an existing request. Reuse the unchanged core authentication, REST,
UCM and ESS primitives. Do not extend their manifests or add a common workbook
skill for SRC-specific behavior.

Read [SRC attachment execution](references/boss-file-attachment.md) and
[workbook automation](references/workbook-automation.md) as selected by this flow.
These technical references belong here. Product references stay under their
owning product; callers supply references rather than duplicating implementation.

## Step selection

### Task resource read order

For task-rule validation, run `scripts/rule_plan.py` from this skill. It uses
the existing public Run Book resolver and compares the compiled
[rule registry](ora-resource/ora_rule_registry.json) with current Markdown node
tables. Require a fresh `validation.status: ready` plan and retain its source
hashes. Load the returned [task-local execution guide](references/task-rule-execution.md)
before interpreting nodes. Read the source
tables for the selected stage in this order:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md).
3. [Defaulting rules](ora-resource/ora_defaulting_rules.md).
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Execution gates and error handling](ora-resource/ora_error_handling.md), also
   before any preview or live operation.

These resources own the stage-readiness rules; the procedures below retain
processing, payloads and approved execution. A ready rule plan or SRC.READY
terminal does not authorize a write or establish ESS completion. Live lookup
rows apply only after the active route reaches their declared checks and
approvals; local preparation and workbook review do not trigger target calls.

### Execution procedures

Use these documents as phases of this single skill, not as independent skills.
Read [context selection](references/steps/select-context.md) first and
[persistence and recovery](references/steps/persistence-and-recovery.md) before
creating durable artifacts or performing live operations. Load only the current
step and its required references; follow its exit checks before advancing.

| Step | Procedure |
| --- | --- |
| Optional references | [Resolve registered business references on explicit request](references/steps/reference-resolution.md) |
| 1 | [Policy document to JSON](references/steps/doc-to-json.md) |
| 2 | [JSON to populated workbook](references/steps/json-to-workbook.md) |
| Review | [Excel review and deployment confirmation](references/steps/workbook-review.md) |
| 3 | [Workbook to combined ZIP](references/steps/workbook-to-zip.md) |
| 4 | [Rule-upload entry and ZIP validation](references/steps/rule-upload-entry.md) |
| 5 | [Create the SRC upload record](references/steps/upload-registration.md) |
| 6 | [Attachment and WCC upload](references/steps/attachment-upload.md) |
| 7 | [ESS submission and monitoring](references/steps/ess-submission.md) |
| 8 | [ESS outcome and delayed-job monitoring](references/steps/completion-verification.md) |

An existing combined ZIP enters at step 4 after context selection. A user-selected
[placeholder preview](references/steps/placeholder-preview.md) branches after
step 1 and completes only local packaging/planning. It does not authorize live
execution. The normal flow requires explicit authorization of the exact ZIP
deployment before Fusion mutations.
