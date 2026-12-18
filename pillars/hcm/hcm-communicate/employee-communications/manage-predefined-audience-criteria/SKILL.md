---
skill_id: "hcm.hcm-communicate.employee-communications.manage-predefined-audience-criteria"
name: "Manage Predefined Audience Criteria"
description: "Creates HCM Communicate eligibility profiles from plain-language requests or workbooks, lists Employee Communications profiles, and runs validated, approved Plan Copy imports through shared services."
layer: "pillar"
pillar: "HCM"
offering: "HCM Communicate"
functional_area: "Employee Communications"
functional_area_code: "ORA_IRC_EMPLOYEE_CAMPAIGNS"
task_code: "ORA_IRC_EMP_CAMP_ELIGIBILITY_PROFILE"
task_name: "Manage Predefined Audience Criteria"
parent_skill_id: "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "benefitsPlanCopyImports"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM hcm communicate pillar team"
version: "1.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "communicate_setup_xlsx"
  - "plain_language_profile_request"
  - "fusion_environment_context"
  - "task_context"
  - "plan_copy_import_archive"
  - "approval_preview"
  - "user_selected_affected_tabs"
  - "exclusion_reason"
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
  - "affected_data_exclusion_proposal"
  - "approval_bound_scope_exclusions"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-predefined-audience-criteria/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-predefined-audience-criteria/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-predefined-audience-criteria/current/"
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
  - "Automated person evaluation is not supported by this Communicate route."
required_privileges:
  - "GET access to eligibilityProfilesLOV and the parent skill's declared target lookup resources."
  - "Parent skill Plan Copy write privileges for benefitPlanCopyParameters and its PackageContent and generateMappings operations."
  - "Parent skill ESS, Plan Copy status, mapping, and log read privileges."
  - "Parent skill personHeaders and formulaEvaluations privileges for separately approved evaluation."
---

# Manage Predefined Audience Criteria

## Purpose

Create and list HCM Communicate predefined-audience eligibility profiles. Validate
plain-language or workbook input, enforce PRTP/ORA_EMP_COMMUNICATION/APS, and
delegate approved Plan Copy imports and read-only recovery to shared services.

## Parent and scope

The behavioral parent is [Benefits Eligibility Profiles](../../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md),
`hcm.benefits-configuration.benefits-eligibility.eligibility-profiles`.
Read the parent for conversion contracts, reference resolution, design review,
import/recovery and reporting. Benefits files are read-only dependencies.
The task remains ORA_IRC_EMP_CAMP_ELIGIBILITY_PROFILE under Employee Communications in HCM Communicate.
Keep its own task context and active Run Book binding.

The FSM task calling-product parameter is `pCallingProduct=ORA_EMP_COMMUNICATION`.

## Execution routes and migration scope

Use the native Communicate adapter in `scripts/plan_copy_session.py` through the
`core.data-loader` live session. It shares Core's source capture, Task Hook,
preview, cancellation and expiry handling. Its local native approval handler
uses unchanged Task Hook approval APIs and does not modify Core files. The parent remains the owner
of XML templates, lookup contracts, packaging and Plan Copy execution.

| Operation | Route and current scope |
|---|---|
| List profiles | Shared REST client; all visible Communicate result pages |
| Plain-language profile creation | [Prompt intake](references/prompt-profile-workflow.md); agent-interpreted criteria captured in memory, then the same native Plan Copy session |
| Workbook validation and XML preparation | [Profile workflow](references/markdown-profile-workflow.md); Participant Eligibility with all Benefits-supported criteria and the eight supporting workbook tabs |
| Preview and approved import | [Import workflow](references/markdown-import-workflow.md); Core live session and native Plan Copy adapter |
| Monitor existing import | `scripts/monitor_import.py`; GET-only parent monitoring with matching retained target, task and import identity; no workbook or ZIP |
| Supporting-only workbooks or unknown criterion types | Unsupported; do not silently omit |
| Automated person evaluation | Unsupported; parent default usage filter is not a Communicate route |

No import payload, package, source snapshot, hash or approval file is persisted.
For prompt requests, do not require an XLSX upload or generate a workbook on disk.
For workbook requests, use the unchanged source workbook; explicit supporting-tab exclusion is captured
as session scope. The affected-data option removes dependent supporting objects
and profile criteria after explicit scope consent. A fresh session requires fresh approval. Local tests do not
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
  --query "q=BnftCagrPrtnCd='ORA_EMP_COMMUNICATION'" \
  --query 'fields=EligyPrflId,Name,Description,ProfileType,BnftCagrPrtnCd,StatCd,AsmtToUseCd' \
  --query onlyData=true --query orderBy=EligyPrflId \
  --query limit=200 --query offset=0 --token-cache .fusionaim_token.json
```

The shared client returns one page. Inspect each response and repeat with the
next offset (current offset plus the number of returned items) while `hasMore`
is true. Require an object response, an `items` array and boolean `hasMore`.
Require every requested field except nullable Description, unique nonblank
EligyPrflId values across pages, and usage ORA_EMP_COMMUNICATION. Stop on malformed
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

For plain-language requests, read [Prompt intake](references/prompt-profile-workflow.md)
and use its in-memory source route. Communicate creation fixes Profile Type to
Participant (PRTP), Profile Usage to Employee Communications (ORA_EMP_COMMUNICATION),
and Assignment to Use to Specific assignment (APS). Do not ask for these fields.
Reject explicit conflicting scope values rather than replacing them silently.
Prompt defaults and inferred criteria must be visible before import approval.

Use the supplied workbook unchanged. Offer the local
[template](references/Communicate_Eligibility_Setup.xlsx) when
needed; never import its examples automatically. The template includes supporting examples; never import them without user intent.
The supplied populated supporting tabs are included in validation and preview
unless explicitly excluded by the user. Referenced dependencies cannot be excluded
while retaining their criteria; the affected-data route removes both. Blank profile cells continue the
previous profile; conflicting values are errors. New profiles require
Participant, Employee Communications and Specific assignment (PRTP/ORA_EMP_COMMUNICATION/APS).
Do not substitute values, rename duplicates or discard data automatically.

### Exclude affected data and continue

For the confirmed HCM_LOOKUPS nested-response parser failure in supporting-object
conversion, the adapter returns an `exclusionProposal` with the failed lookup,
affected tab objects, dependent criteria, remaining object/criterion counts and
population impact. Offer **Fix and retry** or **Exclude affected data and continue**.
Show the proposal and obtain explicit consent to reduce scope before launching a
fresh session with `--exclude-affected-tab` and `--exclusion-reason`. Repeat the
tab option for each selected tab; retain prior choices on subsequent retries.
See [Profile workflow](references/markdown-profile-workflow.md#affected-data-exclusion).

This whole-tab route removes dependencies and their criteria together. It never
removes a whole profile or permits one with no remaining criteria. Removing
criteria can broaden the audience. The original workbook stays unchanged;
exclusions and the reason remain in memory, are bound into the execution record
and appear in the final approval preview. Revalidate all remaining data and run
the numbered design review. Scope consent is not import approval: Core's later
contextual affirmative still gates writes.

Do not automatically exclude on failure, change scope in a pending session,
reuse approval after a scope change, or retry writes. Unattributed criterion
failures, authentication, transport and other API failures remain blockers.
Do not change the shared Benefits resolver through this task-local option.

Apply the parent's numbered best-practice review using the captured records
returned by the session. Explain every design finding and missing business,
owner, consumer and test evidence before the final preview. The Communicate adapter adds
captured profile fields, effective date, criteria, supporting-object data and excluded supporting tabs
to the validation report before its single confirmation question. Render the
returned Markdown unchanged; do not reread the workbook for display. The later
contextual affirmative follows `core.data-loader`;
use the same retained process and pending preview ID. Do not create an additional
file-based approval or a second interactive confirmation.

## Preflight and error redaction

Before preparation or live execution, verify the selected environment and shared
OAuth session, declared lookup/import privileges, catalog task identity, active
Run Book and task-context binding, effective date, input shape, reference matches,
unique names and supporting-object dependencies. Before submission, require the
unchanged captured source, resolved XML and exact pending preview approval in the
same retained session. Invalid or ambiguous inputs fail before writes.

Load `ora-resource/ora_error_handling.md` before preview or execution. Preserve
the parent failure classification, stage and available recovery context. Redact
credentials, tokens, token caches, private keys, authorization headers, base64
package payloads and sensitive customer values from diagnostics and summaries.
Never persist the session source, XML, ZIP, preview, hash or approval material.
Do not retry live writes. A timeout stops polling with the retained target, task,
import identifiers and last status; use the declared GET-only monitoring route
when the user requests it.

## Persistence and maintenance

Retain existing project/Run Book binding and token-usage conventions. The load
session's memory-only policy is authoritative for sources, XML, packages,
previews, hashes, approvals and execution diagnostics; do not persist them.
On a partial failure, retain returned native recovery identifiers in the host
conversation, never retry a write, and use the [monitoring command](references/markdown-import-workflow.md#read-only-monitoring)
when the user requests monitoring. Do not promise recovery after a lost
host session without known identifiers.

Run child conversion tests, Core session tests and native Plan Copy session tests
for changes to this integration. Preserve parent conversion and importer source.

## Communicate consumer behavior and source

This task creates Employee Communications profiles with usage
ORA_EMP_COMMUNICATION; Global profiles are outside this specialized creation
route. Do not silently substitute usage. Oracle also permits Global profiles
in the UI, but this adapter deliberately keeps the task-specific usage boundary.
Existing Global profiles require separately scoped guidance.

Oracle's Communicate audience consumer applies employee/contingent-worker and
primary-assignment filters. Import success does not prove audience membership,
campaign delivery, or broaden the parent's EMP-only Person Type resolver.
Campaign Administrator access is required for the documented UI task; verify
the declared API privileges separately before live execution.

Source: [Create a Predefined Audience Using Eligibility Profiles](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/create-a-predefined-audience.html),
checked 2026-10-14. The unchanged Benefits parent supplies the maintained
Employee Communications to ORA_EMP_COMMUNICATION code mapping.
