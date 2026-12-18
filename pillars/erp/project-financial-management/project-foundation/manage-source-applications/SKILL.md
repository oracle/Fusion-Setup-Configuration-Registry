---
skill_id: "erp.project-financial-management.project-foundation.manage-source-applications"
name: "Manage Source Applications Setup Task Guidance"
description: "Read and create Source Application codes, update their standard fields or DFF values, and update the Meaning and Description of the Source Applications lookup type through Apps Common Lookups REST."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_SOURCE_PRODUCTS"
task_name: "Manage Source Applications"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.11"
inputs:
  - "project_context"
  - "target_environment"
  - "operation"
  - "exact_lookup_code_for_read"
  - "records"
  - "lookup_type_text_for_lookup_type_update"
  - "complete_business_snapshot"
  - "active_task_context_for_live_setup"
  - "integration_mapping_agreement_when_applicable"
  - "deployed_dff_metadata_and_context_evidence_when_dff_requested"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "execution_result"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
uses_core:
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
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-source-applications/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-source-applications/current/"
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
  - "Delegates standard Source Application code creation to Apps Common Lookups under one approval per create batch."
  - "Delegates approved updates of standard fields on existing Source Application codes under PJF_PM_PRODUCT_CODE to Apps Common Lookups."
  - "With one explicit approval, creates new base codes through REST, independently verifies each, then applies the approved DFF changes through REST. Standalone updates to existing codes have their own REST approval."
  - "Delegates an approved PATCH of Meaning, Description, or both on the existing PJF_PM_PRODUCT_CODE lookup type to Apps Common Lookups."
required_privileges:
  - "Authorized standard lookup/DFF read access and task-specific setup maintenance privileges for PJF_PM_PRODUCT_CODE and requested deployed DFF values."
---

# Manage Source Applications Setup Task Guidance

## Purpose and scope

Read an existing source-application code under `PJF_PM_PRODUCT_CODE`, create
one or many absent customer-defined codes, validate a proposed batch, or return
exact existing-state no-ops. Explicitly requested deployed DFF values and an
existing enabled context can also be set through the selected REST phase.
The same task can update standard fields on existing codes and the lookup type's Meaning and Description.
This task identifies originating applications;
it does not configure integrations, credentials, transaction sources, projects,
tasks or `SourceProjectReference`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_SOURCE_PRODUCTS`
- task_name: `Manage Source Applications`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Selected route and read order

Choose the Apps Common operation from the normalized business intent:

| Requested intent | Route |
|---|---|
| Read an existing Source Application code | Read the exact code through Apps Common Standard Lookups |
| Create codes without DFF or context changes, any record count | One approval for Apps Common Standard Lookups REST creates for absent codes |
| Create with DFF or context values, any record count | One approval for REST base creates, independent save verification, then REST DFF updates |
| Explicit standard-field update on existing codes | Apps Common Standard Lookup code PATCH for existing codes under PJF_PM_PRODUCT_CODE after exact approval, or exact no-op |
| Explicit DFF or context update on existing codes | REST DFF updates after exact approval, or exact no-op |
| Explicit lookup type Meaning or Description update | Apps Common Standard Lookup type PATCH for PJF_PM_PRODUCT_CODE after exact approval, or exact no-op |
| New code contains spaces | Hold the request and ask for an underscore-separated replacement |

Use the original validated request to choose the operation. Resolve which
Description or Meaning the user intends if they do not identify the lookup type or a code. Keep DFF values
unchanged when that is the requested intent. Resolve unclear DFF fields before
preparation. A new code with spaces has no write route.

Select `core.fusion-api.apps-common.lookups` and its standard-lookup workflow
for the lookup REST phases; it uses `core.fusion-api.rest-api-client` for the
declared calls. The task supplies the exact PJF parent/code scope, resolved
metadata, preservation checks and approval previews for the selected route; the
owning Core workflow retains preflight, authentication, execution and retry
controls. The DFF route,
metadata evidence, supported field types, exact write contracts, approvals and
partial-success recovery are defined in [DFF routing](references/dff-routing.md).
Load it for any absent code or explicit DFF intent. `scripts/plan_request.py` validates
target-bound inputs and prints an offline proposal. The export/import flags
describe Fusion's catalog capabilities. Apps Common Lookups REST owns execution
for this skill.

### Read an existing Source Application code

Use `read_source_application_code_item` in [Reference lookups](ora-resource/ora_reference_lookups.md)
for a standalone read of a base lookup code. The resolver checks the complete
collection and can retry the item GET with the exact code encoded once when
Fusion's returned link double-encodes spaces or apostrophes and returns HTTP 404.
Return the independently verified standard fields for the exact code. Keep the
links and failure evidence in runtime memory for this request.

### Ordinary REST create

Read the exact extensible lookup parent and its complete code collection through
Apps Common Lookups. When any code is absent, pass the target-bound deployed
DFF metadata through `--dff-evidence` alongside the snapshot and request. Check
each new code using [DFF routing](references/dff-routing.md). Use the ordinary
create preview only when the validated request has no pending DFF changes.
Resolve all batch conflicts before preview. If every row matches, report
`ALREADY_CONFIGURED` without a write. For `validate`, report the proposal and stop.

Present `ordinary_create_preview` with the selected environment, project,
lookup type and the exact POST endpoint and body for every absent code.
Through Apps Common Lookups, obtain one explicit approval for the complete
batch immediately before execution. Retain the original preview and its
`ordinary_create_preview_sha256` in the active approval context. Explain that
completed saves can remain if later work stops.

Before each POST, refresh the parent and complete code collection. Confirm the
parent and protected baseline, account for earlier verified saves in the
approved batch, and check that the next code is absent and its Meaning is unique.
Rerun `operation=create` for the next approved record with the refreshed
snapshot and deployed DFF metadata. Check the retained preview fingerprint.
Require the same approved endpoint and body and an empty pending DFF list.
Continue under the original approval while the scope matches. Keep upsert
disabled. Submit once and independently verify the saved row and preserved
state before continuing.

Stop the batch if a conflict appears, the approval scope changes, or a save or
readback fails or remains uncertain. Report verified results per code and
reconcile through read-only checks before presenting any corrective proposal.

Load the task-node execution guide returned by the planner, this manifest, the
compiled registry and each reachable source anchor. `ora_input_validation.md`
owns request shape, `ora_defaulting_rules.md` defaults,
`ora_reference_lookups.md` all lookup mechanics,
`ora_dependency_readiness.md` dependencies, `ora_design_enforcement.md` policy
and `ora_error_handling.md` failures and preview terminals. A ready validation
plan supports preview preparation. Business completion requires saved-state verification.

### Lookup type Meaning and Description update

Use `update_lookup_type` for the top-level `PJF_PM_PRODUCT_CODE` lookup type.
Read that parent through Apps Common Lookups. Pass a fresh
`{environment, captured_at, parent}` snapshot through `--snapshot -` to the
offline planner. Include `LookupType`, `CustomizationLevel`, `Meaning`,
`Description`, `ModuleId` and `RestAccessSecured` in the parent read and
readback. The code collection and DFF metadata are unnecessary for this operation.

If the requested values already match, return `ALREADY_CONFIGURED` without
approval or a write. Otherwise show the selected environment, exact parent,
and current and proposed values. Apps Common Lookups owns preflight and obtains
one explicit approval of the exact endpoint and body before submission. Confirm
the parent still matches the preview baseline and request a fresh preview and
approval if it changed. Send one PATCH through the standard lookup type
workflow at
`/fscmRestApi/resources/11.13.18.05/standardLookups/PJF_PM_PRODUCT_CODE`.
Send only requested fields whose values differ. If Fusion returns a different
item link, use it only after Apps Common confirms it resolves to this lookup type
on the configured target and include the actual endpoint in the approval.

Independently GET the parent and compare the saved text with the preview.
Verify all other parent values read for the baseline, including any omitted
text and the Module, configuration level and REST Access Secured settings.
Report the observed values and the preservation result using the task's durable
evidence workflow. A failed or uncertain PATCH stops the operation. Reconcile it
through a fresh parent read before any newly approved correction.

### Standard-field updates on existing codes

Use `update_code` for one or more existing codes under
`PJF_PM_PRODUCT_CODE`. Read the parent and complete code collection through
Apps Common Lookups. Pass the fresh snapshot through `--snapshot -` and
supply the configured HTTPS origin with `--target-origin`. Match each
`LookupCode` exactly. The planner compares requested fields with saved values,
checks the resulting effective dates and emits one PATCH proposal per changed
code using the returned code self link.

Read each exact returned item through Apps Common Lookups before approval.
Confirm its code identity, current values and applicable maintenance privileges.
Stop if the item cannot be read.
Validate Enabled, Start Date and End Date against the standard field and
effective date rules. Fusion enforces field editability on the selected row
when processing the approved request. Show the exact endpoint, current values
and changed body per code.
Obtain explicit approval of the exact batch before submission. Recheck identity,
baseline values and Meaning uniqueness before each approved PATCH. A change in
scope or baseline requires reconciliation and a fresh preview and approval.

Submit at most one PATCH per changed code through the Standard Lookups code
workflow. Independently GET each saved item and verify the requested values,
omitted standard fields, parent controls and prior code collection against the
approved baseline. Report any already-matching code as a no-op. When every
requested value matches, return `ALREADY_CONFIGURED` without approval or a
write. Stop remaining writes on the first failed, uncertain or mismatched result.

## Business inputs

For a lookup type update, use
`{"operation":"update_lookup_type","lookup_type":{"Meaning":"Source Application"}}`.
The `lookup_type` object accepts one or both of `Meaning` and `Description`.
Values are nonblank text without control characters, limited to 80 and 240
characters respectively. The lookup type is fixed, and this operation accepts
no code records or other fields. An omitted field is preserved.
If a lookup type update includes Module or REST Access Secured, explain that
the skill currently supports only Meaning and Description for PJF_PM_PRODUCT_CODE.
Resolve the user's intended supported changes before proposing a write.

For code requests, require the selected project/target, `operation=create|validate|update_code|update_dff` and a
nonempty `records` list. For create/validate, require exact `LookupCode` and
`Meaning`; optional
fields are `Description`, `EnabledFlag`, `StartDateActive`, `EndDateActive`,
`DisplaySequence` and `Tag`. For create/validate, each row may additionally
contain a nonempty `dff` object with resolved writable segment API names, including
`__FLEX_Context` when requested. For `update_code`, require an existing
`LookupCode` and at least one of `Meaning`, `Description`, `EnabledFlag`
(Y or N), `StartDateActive`, `EndDateActive`, `DisplaySequence`, or `Tag`.
Use ISO dates, keep Meaning unique and preserve fields omitted by the user.
Example: `{"operation":"update_code","records":[{"LookupCode":"EXAMPLE_SRC","EnabledFlag":"N"}]}`.
For `update_dff`, require existing `LookupCode`
and nonempty `dff`; supplied standard fields are equality assertions only,
Meaning is optional, and omitted EnabledFlag is not defaulted. Tag is optional
nonblank text of at most 150 characters; preserve its exact value without trimming or interpreting it. For
integration use, obtain the originating system and owner agreement on the exact code mapping. No automatic identifier correction.

Preserve lookup-code case and exact characters. When a proposed new code
contains spaces, hold the whole request before any write and suggest an
underscore-separated replacement. Use the actual code in the prompt:

> Use `MY_SOURCE_APP` for the new Source Application code. Please confirm
> the revised code so I can continue. The Meaning can contain spaces.

Wait for the user's confirmed replacement and revalidate the whole request.
Legacy `approved_spaced_codes` entries grant no create or update permission.
Existing codes with spaces can be matched by exact identity. A standard update
requires a verified item read through Apps Common Lookups. A DFF change on an
existing spaced code blocks the entire request. See [DFF routing](references/dff-routing.md).

When a supplied Display Sequence is negative or fractional, ask the user for a
positive whole number, such as 10 or 20, and wait for the corrected input before
preparing a preview. Never round, take the absolute value, or invent a sequence.
Describe positive values as this skill's guidance: Oracle documents an integer
field, but not a nonnegative-only rule. Existing saved negative values remain
unchanged when not requested; zero handling and omission behavior are unchanged.
See the evidence and input rules in `ora-resource/ora_input_validation.md`.

Accept one operation for the whole batch. Reject duplicate request identities,
conflicting codes and duplicate exact meanings across the request and current
state. Existing codes matching every supplied/defaulted field are no-ops;
omitted optionals impose no change. Any conflicting or invalid row blocks the
whole request. Never reinterpret create as update. Code rename/delete, audit inputs, other lookup type changes,
translations and children other than the declared DFF route remain unsupported.
Under create, differing existing DFF values are conflicts too. Only an explicit
DFF-update intent may normalize to update_dff; this never permits standard-field
updates. Null/blank DFF clears, context definitions/deployment, and unsupported
DFF value-set/type contracts block before any write.

## Preflight

Require an active project Run Book and the exact task identity. Confirm the
selected environment, lookup scope, Apps Common read and maintenance
privileges, project paths and complete applicable business snapshot. Any
absent code or explicit DFF intent requires fresh deployed metadata and
applicable context options. For DFF writes also require exact saved state and
approved effects. Unknown or failed checks stop the affected step.

## Status, independent verification and recovery

When a REST create preview has pending DFF values, ask once for explicit
approval of the exact base creates and DFF values. Save and independently verify every new
base before planning or submitting any DFF PATCH. Continue under the original
approval only while the verified targets and changes match its scope. Send
standard fields in each base POST. Retain pending DFF intent and report
partial configuration until the DFF phase is verified.
For code results use independent item and complete collection GETs. Include
DFF child readback for DFF writes. Require every newly requested code exactly once,
all requested/defaulted fields (including supplied Tag) matching, unchanged
parent business controls and every pre-existing business row unchanged, except
exact approved standard changes for update_code or DFF changes for update_dff. Compare business values, not volatile
links/audit timestamps. Report actual omitted optional values and availability.
Do not claim end-to-end integration or project import success.

Timeout, response loss or persistence failure stops
writes. Classify uncertain results `UNKNOWN`, retain known identifiers and
reconcile the original request through supported reads/status. Never blindly
replay, assume rollback, delete fixtures or use another execution route.
Any corrective REST write needs a new exact preview and approval; never replay
the parent create after a DFF-only failure.

## Controlled acceptance gate

Before production rollout, verify single and bulk REST creates, supplied and
omitted fields including Tag, exact repeat no-op, changed-field conflicts, and
preservation using independent item and complete collection reads. Include
staged creates with DFF under one approval, and context-specific writes when in
scope. Use unique synthetic codes in an isolated sandbox with exact approval
and verify that a new spaced code is blocked before a write. Record actual
results and assess them against the supported scope.
For lookup type updates, verify a single-field change, a two-field change,
an exact repeat and independent readback of the protected parent values.
For standard code updates, verify an explicit Y/N change, an effective date
change, a multi-field payload, exact repeat and preservation of omitted values.

## Durable outputs and result

Use the manifest's project artifact locations for original input/mapping,
validation, diagnostics and run records. Register artifacts and update the relevant
project state through the declared project services. Track token usage.
Keep sensitive setup data untracked and authentication material outside
the repository.

Return JSON with task_code, environment, status, requested_values,
observed_values, original_input_ref, verification_status, preservation_status,
artifact_refs and next_action. For lookup type updates include LookupType and
prior parent values. For code requests include per_code_outcomes and availability.
Include selected_route and separate base_state, dff_state and pending_dff per
code; never mark the whole task complete from base creation alone.
Use CREATED / UPDATED_CODE / UPDATED_DFF / UPDATED_LOOKUP_TYPE / PARTIALLY_CONFIGURED / ALREADY_CONFIGURED / VALIDATED_FOR_PREVIEW / BLOCKED / FAILED /
UNKNOWN / VERIFICATION_PENDING as observed. Diagnostics carry stage,
failure_class, redacted message, known external IDs and errors array. Verify
business results through saved-state reads.

Owner/reviewers: PPM Pillar Lead/SME, FSCR core owner and QA/automation reviewer.

## Public product guidance

Use the latest available public
[Applications Common documentation](https://docs.oracle.com/en/cloud/saas/applications-common/).
Use the target's deployed metadata for DFF capabilities and independent saved-state checks.
