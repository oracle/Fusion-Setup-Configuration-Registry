---
skill_id: "erp.project-financial-management.project-foundation.manage-job-mappings"
name: "Manage Job Mappings Setup Task Guidance"
description: "Create or edit single and bulk project job mappings in one native FSM import, guard existing keys and stale values, and verify complete saved state."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_JOB_MAPPINGS"
task_name: "Manage Job Mappings"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_environment"
  - "mapping_request"
  - "current_authoritative_job_and_mapping_evidence"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "mapping_proposal_or_consolidated_blockers"
  - "native_package_and_independent_verification"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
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
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-job-mappings/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-job-mappings/current/"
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
  - "Reads current job references through the declared REST client workflow."
  - "Prepares one native FSM package containing all validated changed rows locally; no submission is performed by task-local code."
  - "Delegates requested setup exports and approved imports to their owning workflows."
required_privileges:
  - "Read access to the selected target job references and their current active/effective state."
  - "Manage Job Mappings task access and applicable exact-task setup export/import privileges, verified by the owning workflows."
---

# Manage Job Mappings Setup Task Guidance

## Purpose

Associate a detailed From Job with a project To Job through an Intermediate
Job. Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Job Mappings` under `Project Foundation`.

Support one or more complete mappings in one request and one native import.
Validate the entire request before package creation. Verify existing exact
matches without resubmitting them; package only rows requiring the selected operation.
Explicit update supports single and bulk changes to Intermediate Job and To Job.
Either job may change alone while the other is explicitly retained.
Preserve the From Job and all three sets; require the expected current job pair.
Hold missing update targets, stale expected values, duplicate keys, incomplete rows, clearing
and date-based lifecycle actions. HCM job
definitions, reference-data-set maintenance and downstream project/rate setup
belong to their own tasks. This implementation does not expand scope when a
native backend happens to accept a broader operation.

## Read order

Read the generated [rule registry](ora-resource/ora_rule_registry.json), then
the reachable source tables in this order:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaulting](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Errors and recovery](ora-resource/ora_error_handling.md).

A successful Task Hook validation establishes the applicable task checks.
It does not represent approval, accepted initiation or saved-state completion.
Reviewers are the Project Foundation SME, ERP pillar lead and FSCR QA.

## Business inputs and identity

Collect the selected project/target and six business values: From Job Set,
Intermediate Job Set, To Job Set, From Job, Intermediate Job and To Job. Accept
exact codes or uniquely resolved names. Resolve technical identifiers from the
target. A CSV row always carries an explicit verified To Job, including when
the UI could derive it.

The mapping key is From Job plus all three job sets. Intermediate Job and To
Job are saved values under that key. Repeated source codes in different sets
are distinct job identities. Return ALREADY_MATCHES only when a complete
current read proves all six references match exactly once. An existing key
with different saved jobs is held for create. Update requires an existing key,
the expected current job pair and compatible persisted peer relationships.

For every write, the three sets must differ. The selected Intermediate Job must
agree with every established To Job under that set combination. A different
Intermediate Job Set gives the mapping a distinct key. For the same From Job
and To Job Set, allow that distinct key when those mappings agree on the To
Job. Hold a conflicting To Job across Intermediate Job Sets.

## Preflight and owning workflows

- Before the export owner's first request, invoke
  resolve_job_mapping_fscm_framework from the reference resource. Retain its
  selected-target/profile/phase evidence and qualified owner version policy.
  Missing or incompatible qualification holds the export and dependent checks.
- Acquire original exact-task template and complete populated setup exports with
  shared.setup-export.task-level-export. Keep completed exports in the selected
  project's exports directory and retain their target/release/acquisition context.
- Invoke core.fusion-api.rest-api-client using its standard Fusion REST workflow
  for the read-only job lookup in the reference resource. Apply
  shared.validation.reference-data-validator to reference outcomes.
- Apply shared.validation.setup-data-validator and the task's reachable Task
  Hook rules to the captured package.
- Hand an eligible prepared ZIP to core.data-loader in FSM mode with task code
  PJF_MANAGE_JOB_MAPPINGS. Follow its current documented workflow, exact artifact
  validation, task context, Run Book, preview, approval and continuation rules.
  The task helper supplies no Loader approval envelope.
- Preserve the Loader's complete user-facing report. Accepted initiation is its
  stopping point. When results are separately requested, invoke its documented
  status/results workflow for that original request, then obtain an independent
  complete after-export through the export owner. Qualify that new acquisition
  phase with resolve_job_mapping_fscm_framework before requesting the after-export.
  Recovery reads retain the original process/mode and require the applicable
  verified phase binding; qualification never authorizes another submission.

Before preview, resolve the exact matched task context through the Loader's
task-validation workflow so it selects this manifest and the current compiled
registry. A missing skill binding, incomplete graph or skipped/not-applicable
task-rule evaluation cannot establish validation for this generated skill;
hold with MJM.EXECUTION_UNSUPPORTED until the owning workflow resolves it.

Use the parent Project Foundation skill for cross-task sequencing. These
workflows retain ownership of authentication, trust, credentials, artifact
registration and project/run/token records.

## Local proposal and native preparation

[scripts/plan_mapping.py](scripts/plan_mapping.py) evaluates task business rules
from owner-acquired evidence. It has no network, authentication, approval,
upload or initiation capability.

The request is JSON with environment, operation=create or operation=update and
a nonempty records list using one operation throughout. Create records contain
from_job_set, intermediate_job_set, to_job_set, from_job, intermediate_job and
to_job. Update records contain the same four identity fields (From Job and
three sets), plus expected_current and changes. Both nested objects contain
exactly intermediate_job and to_job as nonblank codes or exact business names.
Explicitly supply both desired choices, including any retained choice obtained
from a fresh authoritative baseline. Blank or omitted native cells never mean
preserve or clear. Missing update targets never fall back to creation.

For a business request that changes only one job, acquire the existing mapping
through the baseline resolver and independently resolve its saved references.
Materialize both expected_current choices and the retained desired choice from
that evidence before calling the helper. Preserve any explicit requester-provided
expected values so stale intent is detected. Ask only when a required business
choice cannot be established from the request or authoritative saved state.

A request to replace From Job is a different operation from these immutable-key
updates. The declared native CSV carries From Job and three sets as its portable
identity; it does not carry an original-key or relationship-row identifier for
rekeying. Hold that business intent with MJM.EXECUTION_UNSUPPORTED and identify
the missing owner-supported identity mechanism. Do not serialize it as a new
mapping or claim that retaining the old mapping constitutes a replacement.
The helper's additional-field shape rejection remains a separate input check.

The snapshot records the same environment and task_code, verified
reference_status and mapping_status, target as_of_date, complete jobs and
mappings collections. Jobs retain the returned JobId, JobCode, JobName, SetId,
SetCode, SetName, ActiveStatus, EffectiveStartDate and EffectiveEndDate.
Mappings retain every native column from the complete populated export.

A field saying verified cannot authenticate a supplied JSON file. The calling
workflow must establish scope, completeness, freshness, acquisition authority and
target identity before materializing this local snapshot. Failed or partial
reads never establish absence.

For a proposal, run the task CLI with --request and --snapshot. It reports
VALIDATED_NEW_MAPPING for one record, VALIDATED_NEW_MAPPINGS for a batch with
new rows, VALIDATED_UPDATE_MAPPING or VALIDATED_UPDATE_MAPPINGS for edits,
ALREADY_MATCHES or BLOCKED, with NOT_SUBMITTED execution
state. Keep the proposal in the selected project through its artifact workflow.

For native preparation, also provide --template, --baseline and
--package-output pointing to a new ZIP under that project's exports directory,
and --project-root identifying the existing selected project.
The native_context supplies verified context, sys_effective_date and original
template_sha256/baseline_sha256 bindings established from the completed exports.
For a verified zero-row data export, retain the completed setupTaskCSVExports
acquisition evidence. Native preparation derives sys_effective_date from the
baseline metadata's single MigrationProcessCSVMetadataVORow ProcessDate timestamp
and requires ProcessType EXPORT in that record. It validates original hashes,
task, target, release, schema, unfiltered
scope and empty snapshot equality before using that date. A supplied date must
agree. The template timestamp and workstation date supply no fallback.
The helper checks originals, exact task/target/release, all 16 physical fields,
metadata types, the complete baseline and the source date context before
creating one archive containing every validated changed row in request order.
It preserves original metadata bytes, UTF-8 BOM presence and line ending.
An existing output is never replaced. All-match ALREADY_MATCHES creates no
package; mixed requests disclose omitted exact matches. Any invalid record
holds the entire package. Duplicate request identities, shared targets and
conflicting To Jobs across Intermediate Job Sets are checked against the baseline and all requested
records without depending on input order. Updates exclude only their own
existing key from saved-peer conflicts. Other requested update rows remain
persisted peers because native validation runs before applying the batch.
Even a final-state-consistent rewrite is held if persisted peers conflict.
From Job, sets and unchanged job-version dates must be preserved; incompatible
current versions hold with MJM.UPDATE_VERSION_HELD.

The native system date comes from populated baseline rows, or from the owning
FSM baseline ProcessDate when the complete verified data export has zero rows.
Missing, ambiguous or invalid owner date evidence holds preparation. This
technical date remains separate from business inputs and job eligibility.
Job version dates come from independently verified current active job references.
Mismatched source dates accepted by a native importer do not relax these checks.

## Completion, diagnostics and recovery

For later verification, invoke the task CLI with --reconcile pointing to the
prepared proposal JSON, --baseline pointing to the original complete export,
--after pointing to the independent complete after-export, and --environment
identifying the same selected target. This read-only command compares all
six references, key counts and original source job-date fields, ignoring only
the export's system-date representation. VERIFIED requires exactly all intended
added keys for create, or exactly the selected existing-row replacements for
update. Update keeps the same complete key set and count, verifies approved
preimages and full expected rows, and preserves every unselected row. Comparison rejects
duplicate keys before reporting per-key matches and missing/unexpected keys;
partial native successes remain visible. Never infer atomic rollback or replay
a whole batch. A request status alone
cannot establish this result. No-op completion requires a verified exact match
and no submission.

Acceptance requires terminal import results and VERIFIED reconciliation against
the independent complete after-export, including requested values, exact key/count
changes and preservation of unselected rows. This also applies to first creation
from zero rows.

Consolidate established independent blockers once, listing affected fields,
checks and owner/next action. Deduplicate one established shared cause; mark
dependent checks Not assessed. Technical lookup, export, eligibility-evidence
and execution-capability failures belong to the implementation owner. Ask for
business input only when an actual required choice is missing.

Local preparation is synchronous and is not automatically retried. For external
timeouts, partial failures or an uncertain initiation, retain the original
request identifiers and the owning workflow's last confirmed stage. Invoke
that owner's supported reconciliation path before considering a corrected
request. Native mixed imports can partially save valid rows despite failure
status; diagnostic identifier text is insufficient to classify every row.
Preserve actual native messages separately from the task's MJM error codes.

Persist proposal, checks, native archive hash, original acquisition references,
request/result references, independent comparison and consolidated diagnostics
in the selected project under the manifest's declared workspace locations.
Use the declared project services for registration, run state and token usage.
Redact credentials, tokens and unnecessary private configuration from reports.

## Product guidance

[Oracle Job Mapping](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/job-mapping.html)
describes the intermediate relationship and UI target reuse. This 26D topic is
the available task guidance; the corresponding 27A topic was unavailable during
authoring. Runtime support remains bound to the selected target's verified
native schema and owning workflows.
