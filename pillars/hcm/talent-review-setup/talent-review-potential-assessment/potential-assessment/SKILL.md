---
skill_id: "hcm.talent-review-setup.talent-review-potential-assessment.potential-assessment"
name: "Potential Assessment Setup Task Guidance"
description: "Creates Potential Assessment questionnaires by routing a Talent Review-scoped request through the HCM Tool Questionnaires HDL workflow; template or meeting association is out of scope."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review Potential Assessment"
functional_area_code: "ORA_TALENT_REVIEW_POTENTIAL_ASSESSMENT"
task_code: "ORA_HRR_MANAGE_POTENTIAL_ASSESSMENT"
task_name: "Potential Assessment"
parent_skill_id: "hcm.talent-review-setup.talent-review-potential-assessment"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM talent review setup pillar team"
version: "0.5.9"
inputs:
  - "implementation_objective"
  - "project_context"
  - "potential_assessment_request"
  - "target_environment_context"
  - "requested_operation"
  - "approved_business_specification"
  - "optional_fsm_baseline"
outputs:
  - "questionnaire_handoff_specification"
  - "downstream_questionnaire_run_result"
  - "questionnaire_dat_candidate"
  - "immutable_data_loader_handoff"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "hcm.hcm-tool.questionnaire.questionnaires"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-potential-assessment/potential-assessment/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-potential-assessment/potential-assessment/current/"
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
  - "Reads target Questionnaire subscriber evidence and current HDL metadata through authorized read-only routes."
  - "Writes local questionnaire handoff specifications and the downstream Questionnaire skill's DAT candidates under the project workspace."
required_privileges:
  - "Read access to target Questionnaire subscriber and Data Loader metadata when a DAT candidate is requested."
oracle_supplied_guidance_files:
  - purpose: "Potential Assessment request validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Potential Assessment dependencies and handoff readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Target subscriber, template, and owner lookups"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Talent Review defaults"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Potential Assessment design gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Preflight, failure handling, disclosure, and refusal rules"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Task-local guidance for the Talent Review Potential Assessment handoff. The HCM Tool Questionnaires and core.data-loader skills own DAT generation and import execution."
---

# Potential Assessment Setup Task Guidance

## Purpose

Creates an active Potential Assessment questionnaire through the existing HCM Tool Questionnaires HDL workflow. This task owns Talent Review-specific intake, the fixed subscriber context, Potential Assessment prerequisites, and handoff. It does not associate an assessment with a Talent Review template or meeting.

## Preflight, Failure Handling, and Redaction

Before any target lookup or downstream handoff, load and follow all task-local guidance files declared in `oracle_supplied_guidance_files`, especially `ora_input_validation.md`, `ora_dependency_readiness.md`, `ora_design_enforcement.md`, and `ora_error_handling.md`. Run the preflight checks there before proceeding: confirm the configured target environment and authenticated identity, the user's explicit create or update intent, required portable business values, exact target lookups, rating-model prerequisites, and the supported no-association scope. Stop before handoff on any missing, ambiguous, unsupported, or unverified required condition. Review-point coverage is advisory and does not block creation or handoff.

Do not prompt the user to choose or supply a Fusion application release. Follow the task-specific [release-label policy](references/release-label-policy.md): use a verified release already in current context, or pass `release: null` and the policy-bound exception to the downstream Questionnaires workflow. Missing application-release labeling alone does not block this route or require another skip confirmation. All live technical and business validation remains required.

Classify and report failures using the task-local error guidance. Preserve the downstream Questionnaires validation result when the handoff is blocked; do not generate an alternate DAT or FSM package, switch to a direct REST or browser route, or claim success from a local handoff. The Questionnaires skill owns DAT generation and validation; `core.data-loader` owns import approval, execution, retry, and verification. Never retry an uncertain live import or other mutation without the owning workflow's explicit retry approval or idempotency control.

Redact credentials, client secrets, access or refresh tokens, authorization headers, cookies, token-cache contents, and sensitive worker or questionnaire payload values from chat, logs, and persisted diagnostics. Retain only sanitized failure summaries, safe endpoint paths, external process identifiers when available, and approved artifact references.

## Setup Task Skill Contract

- task_code: `ORA_HRR_MANAGE_POTENTIAL_ASSESSMENT`
- task_name: `Potential Assessment`
- parent_skill_id: `hcm.talent-review-setup.talent-review-potential-assessment`
- pillar: `HCM`
- offering: `Talent Review Setup`
- functional_area: `Talent Review Potential Assessment`
- functional_area_code: `ORA_TALENT_REVIEW_POTENTIAL_ASSESSMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when a user asks to create or update a Potential Assessment questionnaire. The user supplies business requirements in plain English or a structured questionnaire specification; the user never supplies a subscriber code or subscriber name.

## Setup Task Metadata

- Task name: `Potential Assessment`
- Task code: `ORA_HRR_MANAGE_POTENTIAL_ASSESSMENT`
- Available: `Y`
- Export/import supported: `Y` (catalog capability; not the selected questionnaire-creation route)
- CSV export/import supported: `Y` (baseline evidence only when needed)
- Creation routing: `HCM Tool Questionnaires` -> `Questionnaire.dat` -> `core.data-loader`
- Data Loader import mode: `HDL`
- Business Object: ``

## Potential Assessment Creation Workflow

1. Normalize the user's questionnaire requirements. Require a questionnaire name and create or explicit update intent. For a new assessment, derive a candidate questionnaire code from the name when omitted and default the questionnaire version to `1`. Sections, questions, response behavior, and answers are optional for a header-only creation and are required only when the user supplies questionnaire content.
2. Apply the internal Talent Review subscriber default: `SubscriberCode=TR`. Do not ask the user for a subscriber value and do not write `TR` into a DAT `SubscriberName` field. Stop if target identity, authentication, or this required lookup cannot be verified.
3. Resolve exactly one current target subscriber with `SubscriberCode=TR`; pass its canonical `SubscriberName` to `hcm.hcm-tool.questionnaire.questionnaires`.
4. Default the template name to `Potential Rating Questionnaire Template` and resolve its exact current `QstnrTemplateCode`. Complete the task-owned [seeded-template identity resolver](references/seeded-template-identity.md) by automatically attempting its declared `/hcmRestApi/resources/11.13.18.05/questionnaireTemplatesV2` lookup on the configured target, validating the returned collection self link, and collecting the current readback; do not ask the user for a collection URL before that lookup. Supply the normalized identity to Questionnaires. Require active status and Potential and Potential Assessment rating-model readiness. For the exact seeded Talent Review template, apply the scoped [seeded-template capability default](references/seeded-template-capability-default.md) after identity resolution and carry its provenance into the Questionnaires handoff. When questionnaire content is supplied, report known review-point coverage concerns as advisory. Missing ranges, unverified coverage, or insufficient coverage do not block creation or handoff and do not require additional questions or user confirmation. Do not claim that scoring coverage is verified when it is not. Association to a Talent Review template or meeting is explicitly out of scope.
5. When `OwnerPersonNumber` is omitted, resolve the authenticated user's username to exactly one current target `PersonNumber`; pass that value as `OwnerPersonNumber` in the downstream handoff for every new Potential Assessment, including non-private questionnaires. Follow the [owner handoff contract](references/owner-handoff.md); successful lookup alone is insufficient. Never use an OAuth client identity, source/export owner, username alone, or a guessed value. If it cannot resolve exactly, stop and ask for an explicit target `OwnerPersonNumber`.
6. For new direct choice questions, follow the [answer-code handoff contract](references/answer-code-handoff.md). Generate omitted answer codes from portable questionnaire/question identity and sequence using `scripts/answer_code_handoff.py`, with the current target AnswerCode length. Reject duplicates across new direct answers and preserve explicit user codes. Apply this during canonical normalization before rendering; do not restart bare A1/A2/A3 for each question.
7. Invoke `hcm.hcm-tool.questionnaire.questionnaires` in the same active workflow with the normalized questionnaire specification, resolved `SubscriberName`, resolved template code, and resolved or explicitly supplied `OwnerPersonNumber`. Do not merely refer the user to that skill. It owns live HDL metadata, DAT serialization, its immutable handoff, and any separately approved Data Loader import.

## Downstream Questionnaire Invocation

After the Potential Assessment task reaches `ROUTE_READY`, invoke the HCM Tool Questionnaires skill as the next workflow stage. Provide this handoff; retain the same target environment and project context:

| Questionnaire input | Potential Assessment handoff value |
|---|---|
| implementation_objective | Create or update a Potential Assessment questionnaire |
| project_context | The active project context |
| target_environment_context | The target environment validated by this task; application release may be unknown under the task-specific release-label policy |
| requested_operation | The user's explicit create or update intent |
| approved_business_specification | The normalized Potential Assessment questionnaire specification, including the canonical resolved SubscriberName, portable questionnaire identity, status, resolved template code, resolved or explicitly supplied OwnerPersonNumber, and any supplied sections, questions, response behavior, answers, comments choice, and prerequisite evidence, including current `template_reference_evidence` from the seeded V2 resolver, the scoped `template_capability_context` when applicable, and `release_label_context` plus the narrowly scoped missing-release exception when needed |
| setup_data_artifacts | Read-only baseline evidence only when available and required by the downstream workflow |

Supply the current normalized `template_reference_evidence`, its source-evidence references, target, and retrieval time through `approved_business_specification`. Questionnaires already accepts exact current target readback supplied in task context: consume this evidence through its existing local `resolve_questionnaire_template` check before selecting its live lookup. Do not repeat `questionnaireTemplates` merely because the source was V2; preserve any earlier zero-match diagnostic separately. An absent, stale, ambiguous, inactive, mismatched, or unapproved V2 result still blocks. This task-owned normalization does not modify the generic Questionnaires contract.

The seeded-template capability context is supplied through the existing `approved_business_specification` input; it is not an HDL attribute or an instruction to modify the Questionnaires skill. Preserve its product-default provenance separately from live reference evidence, and never mark an unavailable lookup as passed. The context covers only allowed response formats, not template identity, response-type resolution, scoring, lifecycle, or loader registration.

For create intent, bind the validated owner into the approved specification using `scripts/owner_handoff.py` before invoking Questionnaires. Preserve it in the root Questionnaire attributes and new direct Question attributes. After downstream normalization, rebuild `render_sections` from the owner-bound records through the existing Questionnaire procedure, then verify the returned DAT with `verify_candidate_owner` before making the immutable Data Loader handoff. If the owner is blank, dropped, or changed, stop and request downstream regeneration; never edit an already hashed DAT. Do not drop owner because `PrivacyFlag=N` or because generic metadata marks it optional. Updates preserve existing ownership unless an explicitly authorized owner change passes the downstream update contract.

For new direct answers, preserve the prepared codes in the existing canonical Answer attributes through downstream rendering and require `verify_candidate_answer_codes` to pass on the returned DAT before immutable Data Loader handoff. This is a Potential Assessment caller safeguard; it does not assert a broader Fusion uniqueness constraint. After a failed load, reconcile current target root/question identities and any existing hierarchy before another approved create attempt.

The downstream run must complete its live metadata and reference validation, render `Questionnaire.dat` through its deterministic serializer, and return its validation receipt plus immutable Data Loader handoff to this workflow. If the downstream run blocks, return that diagnostic to the user and do not prepare an alternative FSM artifact or substitute a subscriber value.

If the request includes a live import, send only the unchanged downstream immutable handoff to `core.data-loader`. The Data Loader workflow owns preview, approval immediately before upload/initiation, execution, and post-load verification. A request to create the questionnaire authorizes neither association with a Talent Review template nor an import without the Data Loader approval gate.

Do not generate an FSM ZIP for questionnaire creation and do not embed `Questionnaire.dat` in an FSM ZIP. An FSM export may be used only as read-only baseline evidence when the downstream Questionnaires workflow requires it.

## Plain-English Intake

Accept plain-English requests such as “Create a potential assessment …”. Derive the documented Talent Review subscriber context and a candidate questionnaire code from the questionnaire name when code is omitted. Ask only for missing business fields that cannot safely be defaulted. Section/question structure, question type, response behavior, answer choices, and comments behavior are needed only when the request includes questionnaire content; do not require them for a header-only creation. A category or folder remains required only when the target contract requires one.

Never infer question text, answer choices, reusable-question references, category, or a questionnaire-template business key from an authoring sample. Preserve a user-provided template reference for exact target validation; otherwise require the selected Potential Rating Questionnaire Template through the downstream Questionnaires dependency.

## Scope Boundary

This skill creates or updates the Potential Assessment questionnaire only. The later association of one active assessment with a Talent Review template or meeting belongs to the Talent Review Template workflow and is not performed, planned as an FSM package, or implied here.




## Inputs

- `implementation_objective`
- `project_context`
- `potential_assessment_request`
- `target_environment_context`
- `requested_operation`
- `approved_business_specification`
- `optional_fsm_baseline`

The user's plain-English or structured requirements are captured in
`potential_assessment_request` and normalized into
`approved_business_specification` for the downstream Questionnaire handoff.
`optional_fsm_baseline` is read-only evidence when required by that workflow;
it is not a required user input or the questionnaire-creation payload.

## Outputs

- `questionnaire_handoff_specification`
- `downstream_questionnaire_run_result`
- `questionnaire_dat_candidate`
- `immutable_data_loader_handoff`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

`questionnaire_handoff_specification` carries the validated Talent Review
context and portable business values to the HCM Tool Questionnaires skill.
`downstream_questionnaire_run_result` reports that skill's actual outcome,
including a blocked result. `questionnaire_dat_candidate` and
`immutable_data_loader_handoff` are returned only when the downstream workflow
successfully prepares them; this task does not generate them independently.
Neither a prepared candidate nor a handoff is proof of successful creation in
Fusion. Import approval, execution, and verification remain with
`core.data-loader`.

## Implementation Notes

Use the parent functional-area skill `hcm.talent-review-setup.talent-review-potential-assessment` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
