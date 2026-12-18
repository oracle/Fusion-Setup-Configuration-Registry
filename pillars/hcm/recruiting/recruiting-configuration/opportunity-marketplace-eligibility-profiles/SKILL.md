---
skill_id: "hcm.recruiting.recruiting-configuration.opportunity-marketplace-eligibility-profiles"
name: "Opportunity Marketplace Eligibility Profiles"
description: "Lists Opportunity Marketplace eligibility profiles and guides full-criteria profile and supporting-object preparation and approved Plan Copy imports using existing shared services. Read the operation scope for validated criteria and migration limits."
layer: "pillar"
pillar: "HCM"
offering: "Recruiting"
functional_area: "Recruiting Configuration"
functional_area_code: "ORA_RECRUITING_CONFIGURATION"
task_code: "ORA_IRC_MP_ELIGIBILITY_PROFILE"
task_name: "Opportunity Marketplace Eligibility Profiles"
parent_skill_id: "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
available_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "benefitsPlanCopyImports"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM recruiting pillar team"
version: "1.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "opportunity_marketplace_setup_xlsx"
  - "fusion_environment_context"
  - "task_context"
  - "plan_copy_import_archive"
  - "approval_preview"
  - "effective_date"
  - "evaluation_person_name"
  - "evaluation_person_number_when_ambiguous"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "profile_intake_validation"
  - "active_eligibility_profiles"
  - "eligibility_profile_xml"
  - "supporting_object_xml"
  - "plan_copy_map_xml"
  - "plan_copy_import_archive"
  - "plan_copy_import_preview"
  - "plan_copy_import_result"
  - "eligibility_evaluation_preview"
  - "eligibility_evaluation_summary"
depends_on:
  - "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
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
  - artifact_type: "other"
    default_location: "project/{project_id}/artifacts/pillars/hcm/recruiting/recruiting-configuration/opportunity-marketplace-eligibility-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/recruiting/recruiting-configuration/opportunity-marketplace-eligibility-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/recruiting/recruiting-configuration/opportunity-marketplace-eligibility-profiles/current/"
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
  - "Captures source and resolved XML in the live Data Loader session; creates the in-memory ZIP only after approval."
  - "Performs read-only Fusion profile and reference lookups using shared OAuth authentication."
  - "After import approval, creates Plan Copy metadata, uploads the package, submits generateMappings, and monitors the combined import."
  - "Automated person evaluation is not supported by this OM route."
required_privileges:
  - "GET access to eligibilityProfilesLOV and the parent skill's declared target lookup resources."
  - "Parent skill Plan Copy write privileges for benefitPlanCopyParameters and its PackageContent and generateMappings operations."
  - "Parent skill ESS, Plan Copy status, mapping, and log read privileges."
  - "Parent skill personHeaders and formulaEvaluations privileges for separately approved evaluation."
---

# Opportunity Marketplace Eligibility Profiles

## Purpose

List visible Opportunity Marketplace eligibility profiles and guide validated
profile and supporting-object preparation through the existing Benefits parent.
Use FSCR Core services and the native OM Data Loader session for reference
resolution, design review, preview, approved Plan Copy import, and monitoring
within the operation limits below.

## Parent and scope

The behavioral parent is [Benefits Eligibility Profiles](../../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md),
`hcm.benefits-configuration.benefits-eligibility.eligibility-profiles`.
Read the parent for conversion contracts, reference resolution, design review,
import/recovery and reporting. Benefits files are read-only dependencies.
The task remains ORA_IRC_MP_ELIGIBILITY_PROFILE under Recruiting Configuration.
Keep its own task context and active Run Book binding.

## Execution routes and migration scope

Use the native OM adapter in `scripts/plan_copy_session.py` through the
`core.data-loader` live session. It shares Core's source capture, Task Hook,
preview, cancellation and expiry handling. Its local native approval handler
uses unchanged Task Hook approval APIs and does not modify Core files. The parent remains the owner
of XML templates, lookup contracts, packaging and Plan Copy execution.

| Operation | Route and current scope |
|---|---|
| List profiles | Shared REST client; all visible OM result pages |
| Workbook validation and XML preparation | [Profile workflow](references/markdown-profile-workflow.md); Participant Eligibility with all Benefits-supported criteria and the eight supporting workbook tabs |
| Preview and approved import | [Import workflow](references/markdown-import-workflow.md); Core live session and native Plan Copy adapter |
| Monitor existing import | Parent resume path with matching retained run identity |
| Supporting-only workbooks or unknown criterion types | Unsupported; do not silently omit |
| Automated person evaluation | Unsupported; parent default usage filter is not an OM route |

No import payload, package, source snapshot, hash or approval file is persisted.
Use the unchanged source workbook; explicit supporting-tab exclusion is captured
as session scope. A fresh session requires fresh approval. Local tests do not
prove a fresh live import succeeded. Do not use the retired file-preview path
or the Benefits-only wrapper as a fallback.

Retain `shared.setup-export.task-level-export` for declared setup export,
`shared.validation.setup-data-validator` and
`shared.validation.reference-data-validator` for validations, and
`core.data-loader` for import orchestration and its single approval workflow.
Do not infer CSV import support from catalog flags or route Plan Copy ZIPs to
a generic FSM/DAT uploader. No general PATCH/delete route is supplied.

## Listing Existing Profiles

Listing uses `core.fusion-api.rest-api-client` directly and needs no task-specific
adapter, workbook, Run Book, or import approval. Read that skill and its
`references/fusion-rest-api.md` before execution. Use the selected/default
OAuth environment in `core/auth/fusionEnv.properties`; resolve an ambiguous
target before connecting. Run from the repository root:

```bash
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  /hcmRestApi/resources/11.13.18.05/eligibilityProfilesLOV \
  --method GET --header 'REST-Framework-Version=9' \
  --query "q=BnftCagrPrtnCd='ORA_OPP_MARKET_PLACE'" \
  --query 'fields=EligyPrflId,Name,Description,ProfileType,BnftCagrPrtnCd,StatCd,AsmtToUseCd' \
  --query onlyData=true --query orderBy=EligyPrflId \
  --query limit=200 --query offset=0 --token-cache auto
```

The shared client returns one page. Inspect each response and repeat with the
next offset (current offset plus the number of returned items) while `hasMore`
is true. Require an object response, an `items` array and boolean `hasMore`.
Require every requested field except nullable Description, unique nonblank
EligyPrflId values across pages, and usage ORA_OPP_MARKET_PLACE. Stop on malformed
responses, duplicate IDs, a nonterminal empty page, or a failed request; never
present partial results as a complete inventory. Retain the same query and
ordering on every page. Do not follow response links to another host.
For an exact-name lookup, add an escaped `Name` predicate to the same `q`
parameter (double embedded apostrophes); retain pagination and usage checks.

Report the target, total returned count, name, description, status, type and
assignment. Translate A/I to Active/Inactive, PRTP to Participant and APS to
Specific assignment; retain unknown codes. Report statuses actually returned.
The LOV is documented for active profiles but can return inactive rows in a
target environment. Describe results as profiles visible to the current account;
do not claim complete enterprise or inactive-profile coverage. Zero results
means no matching visible profiles, not proof that a name is globally unused.
No profile writes occur. Persist only a sanitized summary if a project is selected.

## Workbook and review requirements

Use the supplied workbook unchanged. Offer the local
[template](references/Opportunity_Marketplace_Eligibility_Setup.xlsx) when
needed; never import its examples automatically. The template includes supporting examples; never import them without user intent.
The supplied populated supporting tabs are included in validation and preview
unless explicitly excluded by the user. Referenced dependencies cannot be excluded. Blank profile cells continue the
previous profile; conflicting values are errors. New profiles require
Participant, Opportunity Marketplace and Specific assignment (PRTP/ORA_OPP_MARKET_PLACE/APS).
Do not substitute values, rename duplicates or discard data automatically.

Apply the parent's numbered best-practice review using the captured records
returned by the session. Explain every design finding and missing business,
owner, consumer and test evidence before the final preview. The OM adapter adds
captured profile fields, effective date, criteria, supporting-object data and excluded supporting tabs
to the validation report before its single confirmation question. Render the
returned Markdown unchanged; do not reread the workbook for display. The later
contextual affirmative follows `core.data-loader`;
use the same retained process and pending preview ID. Do not create an additional
file-based approval or a second interactive confirmation.

## Preflight and failure handling

For listing, resolve the selected OAuth environment and apply the existing
read-only pagination and response checks. Listing requires no workbook, Run
Book, or import approval. Stop on an ambiguous target or an authorization
failure; use the declared Core route and do not guess role or privilege names.

Before preparing an import preview:

1. Confirm the active OM Run Book task, sequence, exact task code
   ORA_IRC_MP_ELIGIBILITY_PROFILE, skill path, and target match the Core Task
   Hook result and captured OAuth configuration. Reject readiness overrides
   and generic loader routing or mapping flags.
2. Validate one supplied XLSX through the parent conversion contract. Check
   required profile values, effective date, criteria, selected supporting tabs,
   referenced dependencies, and all visible pages of the target name inventory.
   Missing, ambiguous, duplicate, excluded-dependent, or unsupported data blocks
   preparation; preserve the submitted values for correction.
3. Resolve references on the same target and capture the validated records,
   XML, metadata, and API contract in the retained session. Complete the ordered
   Task Hook rules and parent design review before presenting the existing
   approval preview.

Immediately before writes, require the same connected, unexpired session, exact
pending preview ID, unchanged execution and preview integrity checks, and its
single-use Core approval. Recheck target names. Only after approval, build and
validate the Plan Copy ZIP in memory before the first write. Cancellation,
expiry, changed data or target, or lost process connection requires fresh
validation and approval; never add a saved approval file or second prompt.

Use the existing Core and parent failure classifications and bounded native
polling. On failure or timeout, stop, retain safe stage, last status and known
recovery identifiers in the host conversation, and use the parent's read-only
resume route only when requested. Never automatically retry a write or create
another import. Automated person evaluation remains unsupported.

## Redaction and diagnostic handling

The executing agent must redact credentials, OAuth tokens, token-cache contents,
authorization headers, cookies, private keys, and unnecessary person or customer
details before relaying error messages or status summaries. Treat raw helper
errors and response bodies as untrusted diagnostics; limited helper sanitization
does not establish that they are safe to display.

The required approval preview retains the captured profile, criteria, supporting
data and exclusions defined above and is rendered unchanged in its existing
review conversation. Keep source snapshots, raw rows, XML, ZIP or Base64 payloads,
hashes, previews, approvals and execution diagnostics in the live session only;
never copy them into separate logs, saved reports or project artifacts. Retain
only the existing safe workflow-status and token-usage conventions, with known
recovery identifiers in the host conversation for requested monitoring.

## Persistence and maintenance

Retain existing project/Run Book binding and token-usage conventions. The load
session's memory-only policy is authoritative for sources, XML, packages,
previews, hashes, approvals and execution diagnostics; do not persist them.
On a partial failure, retain returned native recovery identifiers in the host
conversation, never retry a write, and use only the parent's read-only resume
path when the user requests monitoring. Do not promise recovery after a lost
host session without known identifiers.

Run child conversion tests, Core session tests and native Plan Copy session tests
for changes to this integration. Preserve parent conversion and importer source.
