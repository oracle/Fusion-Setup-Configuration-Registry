---
skill_id: "hcm.hcm-tool.questionnaire.questionnaires"
name: "Questionnaires Setup Task Guidance"
description: "Plan and generate evidence-bound local Questionnaire.dat candidates for HCM Questionnaires, including validated direct questions of all supported types, without performing a live Fusion write."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Questionnaire"
functional_area_code: "CUSTOM_QUESTIONNAIRE"
task_code: "HRT_MANAGE_QUESTIONNAIRES"
task_name: "Questionnaires"
parent_skill_id: "hcm.hcm-tool.questionnaire"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
version: "0.6.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "target_environment_context"
  - "requested_operation"
  - "approved_business_specification"
  - "owner_lookup_details"
  - "setup_data_artifacts"
  - "optional_fsm_baseline"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "hdl_dat_build_specification"
  - "evidence_bound_hdl_dat_candidates"
  - "hdl_dat_validation_receipt"
  - "immutable_data_loader_handoff"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.diagnostics.role-access-check"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/questionnaire/questionnaires/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/questionnaire/questionnaires/current/"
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
  - "Reads supplied source artifacts and current target HDL metadata and reference data through authorized read-only routes."
  - "Writes versioned local HDL build specifications, DAT artifacts, validation results, and immutable handoff metadata under project/{project_id}."
required_privileges:
  - "Read access to the target Data Loader metadata, templates, and required Questionnaires reference data when DAT generation is requested."
  - "Write access to the selected local project workspace."
---

# Questionnaires Setup Task Guidance

## Purpose

Plan Questionnaire setup and generate evidence-bound `Questionnaire.dat` candidates for questionnaire headers, sections, reusable-question placements, direct questions, direct choice answers, and answer overrides. This task skill creates local artifacts only and does not upload or initiate a data load; `core.data-loader` must prove the live target evidence before preview or upload.

## Setup Task Skill Contract

- task_code: `HRT_MANAGE_QUESTIONNAIRES`
- task_name: `Questionnaires`
- parent_skill_id: `hcm.hcm-tool.questionnaire`
- pillar: `HCM`
- offering: `HCM Tool`
- functional_area: `Questionnaire`
- functional_area_code: `CUSTOM_QUESTIONNAIRE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `HDL`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, generating HDL DAT files, or validating setup data for `Questionnaires` under `Questionnaire`.

## Setup Task Metadata

- Task name: `Questionnaires`
- Task code: `HRT_MANAGE_QUESTIONNAIRES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `catalog-supported; read-only baseline evidence in this skill`
- Data Loader import mode: `HDL`
- Business Object: ``

## FSM Evidence and HDL DAT Generation Workflow

`CSVExportImportSupportedFlag` is `Y`, so an Oracle-generated FSM export can provide discovery and read-only baseline evidence. It is not the selected mutation artifact. The pillar-selected route is `HDL`:

Questionnaires is independently executable. Resolve only the reusable Questions and supplied or route-required Templates actually referenced by the approved design. Each reference requires exact active same-subscriber target evidence and may predate or be outside this delivery; a local candidate never satisfies that requirement.

1. Read the parent [HDL DAT Generation Contract](../references/hdl-dat-generation.md).
2. For every applicable dependency, first use current approved target evidence in the project. When it is absent or stale, run the matching declared read-only live resolver through `core.fusion-api.rest-api-client`, using only the endpoint and match rule in `ora-resource/ora_reference_lookups.md`. Send `REST-Framework-Version: 9` on every declared `/hcmRestApi` or `/fscmRestApi` request, including pagination and returned-link traversal; do not silently omit or downgrade it. Persist sanitized match evidence. Mark the dependency `MISSING` or ambiguous only after that lookup completes; do not require the user to collect ordinary read-only reference data manually.
   When an eligible user-entered value has zero exact matches, follow the parent [approval-bound suggestion contract](../references/reference-value-suggestions.md), present only task-declared target candidates, and wait for explicit approval before exact revalidation and DAT preparation.
   Owner identity discovery is a separate exact-selection aid, not reference-value suggestion. A root Questionnaire or direct Question requires an owner only when `PrivacyFlag=Y` or the exact selected current target attribute metadata marks `OwnerPersonNumber` mandatory; ownership is optional for a public row when metadata leaves it optional. When ownership applies or lookup details are supplied, `OwnerPersonNumber` is absent, and the user supplies owner lookup details, run `discover_live_questionnaire_owner_candidates`. One unique deduplicated candidate may supply the person number only after the existing exact owner resolver passes; multiple candidates must all be shown for user selection. Never rank, recommend, or silently select an owner.
3. Confirm exact target readback for every reusable Question and supplied or route-required Template actually referenced by the design. A prior Question Library or Questionnaire Templates task is required only when the same delivery must first create that referenced target object.
4. Export setup task data with `shared.setup-export.task-level-export` only when a source baseline is needed.
5. Resolve the exact target `Questionnaire` business object, fresh UCM template, component/attribute metadata, user keys, mandatory indicators, and registered operations using [HDL Metadata Discovery](../references/hdl-metadata-discovery.md). Send the declared Questionnaire business-object filter through `core.fusion-api.rest-api-client`, follow every filtered page until `hasMore=false`, and then apply the exact registration match; do not scan only the first unfiltered 500 rows. Require unchanged `core.data-loader` validation of the same exact registration and complete contract. Do not block solely on the helper's internal product-area filter or ask the user for ProductAreaCode.
6. Resolve every target subscriber, category, owner, reusable question/version, answer, language, and supplied or route-required template exactly. Owner lookup details are discovery-only inputs and are never DAT attributes: when ownership applies or a value is supplied, the final root or direct-Question `OwnerPersonNumber` must pass the exact owner resolver and produce row-bound `reference_results` evidence. One fully paginated, case-exact, active accessible `publicWorkers` identity is sufficient reference validation; do not invent a second subscriber-specific owner-permission gate that the declared target contract cannot resolve. Fusion and Data Loader still enforce the authenticated principal's runtime authorization during execution. Bind every emitted target-constrained code or flag to `validation_evidence.field_value_catalogs`, and every identity, existence, compatibility, or uniqueness check to `validation_evidence.reference_results`, using the exact component, row key, attribute, resolver, and immutable evidence ID declared below. For an explicitly allowlisted HDL Yes/No field whose selected current attribute metadata declares `HRC_YES_NO` or `YES_NO`, use `resolve_questionnaire_hdl_yes_no_domain`: the attribute metadata itself proves the exact `Y`/`N` domain, and an empty generic lookup response is not a blocker. Route `Section.NewPage` through its dedicated `resolve_questionnaire_section_new_page_domain` resolver; it may use the closed same-target/release Questionnaire Template corroboration below only when the selected Questionnaire attribute is present for the operation and publishes a null LookupName. Do not call `commonLookupsLOV` for these Yes/No domains, infer the domain from a `Flag` suffix, or reuse either rule for another attribute. Bind every emitted `QuestionType`/`ResponseTypeName` pair to `validation_evidence.response_type_pairs` using the immutable exact reusable-question or live response-type evidence ID; never populate either catalog from an FSM `ResponseTypeCode`. `TemplateQstnrCode` is not a universal product requirement; require it only when supplied or when the selected target HDL operation/subscriber contract marks it mandatory.
7. Validate the approved business data and task-local rules with the shared validators and the FSCR V1.1 resources.
8. For update intent, resolve exactly one authoritative full questionnaire and hierarchy by its versioned key. Prove root and per-field/per-component mutability, current latest/in-use/seeded/locked/response state, and template-linkage behavior for the target release. Read back every emitted current root and affected child value and bind the approved changed-field set.
9. Classify every submitted Section, reusable or direct Question, and Answer row as `existing` or `new`. Existing rows must resolve by their complete live user keys; new rows must have zero key collisions. Root and existing-child keys are immutable. Omitted children are preserved and never interpreted as removal, movement, resequencing, or replacement.
10. Create an `hdl_dat_build_specification`, normalize supported `Questionnaire`, `Section`, `Question`, and `Answer` rows into `render_sections`, then invoke `../scripts/questionnaire_dat_serializer.py` with the exact current target template. The executable supports reusable placements and validated version-1 direct Questions of type `TEXT`, `1CHOICE`, `MULTCHOICE`, or `NONE`. Reject `QuestionnaireAttachment` and every other attachment component/content mutation; a registered scalar direct-Question `AttachmentAllowed` field may remain supported but never authorizes attachment content. Never construct pipe-delimited rows manually.
11. Generate `QuestionnaireTranslation.dat` only when the target registers its business object and operation. Resolve the complete ordinary-questionnaire identity and include `TemplateFlag=N` when the target contract requires it. Existing translation update remains unsupported without exact translation readback and update-specific registration.
12. Require the serializer's `hdl-dat-validation-receipt.json` with `status: passed`, exact metadata/value parity, round-trip success, and the same DAT SHA-256 used by the immutable handoff. This builder stops without a live write.
13. Only if a live import is separately requested, pass the unchanged handoff to `core.data-loader`, which owns final validation, preview, standalone approval, upload, and initiation.

Use the shared executable HDL generation contract in `../references/hdl-dat-generation.md` with `task: questionnaires`. Its safe scope is create or explicit update intent using a target-registered `MERGE`, with existing reusable-question placements (`mode: reference`) and direct questions (`mode: direct`) of type `TEXT`, `1CHOICE`, `MULTCHOICE`, or `NONE`. `mode: direct-text` is retained only as a compatibility alias for `TEXT`. Read [direct-text-question-serializer.md](../references/direct-text-question-serializer.md) when a direct question is supplied. Update requires one authoritative full questionnaire and hierarchy readback, proven root and per-field/per-component mutability, current latest/in-use/seeded/locked/response state, immutable root and child keys, explicit existing/new child intent, a non-empty aggregate changed-field set, and preservation of every unchanged emitted value and omitted child. Template linkage is preserved unless current target evidence explicitly proves the requested change safe. For an in-use or response-bearing questionnaire, partial lifecycle evidence blocks hierarchy, scoring, template-linkage, or lifecycle mutation. The contract blocks implicit create-to-update conversion, key changes, child removal/movement/resequencing, attachment components/content, destructive instructions, copied IDs, source references, existing translation update, and component contracts that differ from the documented portable keys. Evidence provenance and freshness remain required upstream live-metadata gates.

`QstnrQstnResponseTypeName` is an optional placement override; blank means inherit. Do not populate it with an FSM response code, a guessed English label, or the reusable-question field `ResponseTypeName`. Consumer linkage remains a separate downstream task and is never written into `Questionnaire.dat`.

When the selected target create contract requires reusable-question response context on a placement, emit the exactly resolved `QuestionType` and reusable-question `ResponseTypeName` together. They describe the referenced question and are not a `QstnrQstnResponseTypeName` placement override. The deterministic builder rejects a partial pair. For `mode: direct`, follow the direct-question normalization procedure and executable serializer only after the target component, category, response type, template capability, Answer-component applicability, and exact current metadata order have been proven.

## Current-Target Field Evidence Contract

Questionnaire authoring is current-strict. A syntactically valid value is not sufficient when Fusion constrains that value. Every populated field in the tables below must carry passed evidence for the exact component and row key before the shared validator or serializer may accept it. `field_value_catalogs` owns coded, enumerated, and boolean values; `reference_results` owns identity, existence, compatibility, and uniqueness. Evidence for another component, row, subscriber, release, or attribute is not reusable.

### HDL Yes/No domain routing

Use `resolve_questionnaire_hdl_yes_no_domain` only for a populated attribute in this task-local allowlist and only when that exact component attribute on the selected current Questionnaire registration declares `LookupName` exactly `HRC_YES_NO` or `YES_NO` for the selected operation:

| Component or row role | Allowlisted attributes |
|---|---|
| Questionnaire root | `UpdateAllowed` |
| Section | `Mandatory`, `AllowAdhoc` |
| Reusable-question placement | `Mandatory`, `AdhocQstn` |
| Direct Question | `Mandatory`, `AdhocQstn`, `ConditionDisplay`, `ScoredFlag` |
| Direct Answer | `CorrectFlag` |
| QuestionnaireTranslation | `TemplateFlag` |

The passed row-bound `field_value_catalogs` entry records allowed values `["Y", "N"]` and fingerprints the selected current attribute metadata; it is not evidence manufactured from a failed or empty REST lookup. Accept only exact uppercase `Y` or `N`. If the attribute is absent, belongs to a different component or operation, or declares another lookup/domain, this resolver does not apply and the field follows its declared task-specific resolver or blocks. Never infer eligibility because an attribute ends in `Flag`.

Questionnaire root `InUse` and `PrivacyFlag` are not generic Yes/No fields. Bind each to a row-specific catalog from `resolve_questionnaire_hdl_contract`: `InUse` must use the complete current `HRQ_IN_USE` domain, which may include `P`, and `PrivacyFlag` must use the complete current `HRQ_PRIVACY` domain. Do not hard-code either catalog, coerce `InUse` to binary, or reuse this route for another attribute. The conditional owner rule still applies independently when `PrivacyFlag=Y` or ownership is otherwise required.

`Section.NewPage` uses `resolve_questionnaire_section_new_page_domain`, not the generic allowlist route. Prefer its exact selected Questionnaire metadata when that attribute declares `HRC_YES_NO` or `YES_NO`. When—and only when—the selected Questionnaire registration publishes the exact `Section.NewPage` attribute for the selected operation with a null LookupName, require the same target and release's one exact current `QuestionnaireTemplate` registration to publish its semantically identical `Section.NewPage` attribute for that operation with `HRC_YES_NO` or `YES_NO`. Require the selected Questionnaire Section to corroborate the domain through both `Mandatory` and `AllowAdhoc` declaring `HRC_YES_NO` or `YES_NO`. Bind the Questionnaire attribute fingerprint and, for fallback, the Questionnaire Template attribute fingerprint in the row-specific catalog evidence. Accept only exact uppercase `Y` or `N`; do not default an omitted field. A non-null conflicting Questionnaire lookup name, absent or inapplicable attribute, absent/ambiguous/stale/cross-target Template corroboration, conflicting sibling metadata, or any other value blocks. This closed fallback cannot validate another null-LookupName field.

This routing does not weaken specialized contracts. Direct `Question.PrivacyFlag` continues through `resolve_live_questionnaire_direct_question_owner`, preserving the complete current metadata-declared privacy catalog and the conditional exact owner-identity rule. Direct `Question.AttachmentAllowed` remains bound to `resolve_questionnaire_direct_question_contract`, including its exact selected Y/N value evidence. `Questionnaire.Status`, order/presentation/layout fields, `CandidateCode`, `ClassificationCode`, `QstnResponseOrder`, calculation values, rating values, and every other coded field continue to require their complete declared live catalogs.

### Required field-value evidence

| Component and attribute | Resolver | Evidence binding |
|---|---|---|
| Questionnaire.InUse | resolve_questionnaire_hdl_contract | One exact value from the complete current root `HRQ_IN_USE` catalog in `field_value_catalogs`; this is not a binary Yes/No domain and may include `P` |
| Questionnaire.PrivacyFlag | resolve_questionnaire_hdl_contract | One exact value from the complete current root `HRQ_PRIVACY` catalog in `field_value_catalogs`, plus conditional owner evidence when applicable |
| Questionnaire.UpdateAllowed | resolve_questionnaire_hdl_yes_no_domain | One exact `Y` or `N` from current selected root metadata declaring `HRC_YES_NO` or `YES_NO` |
| Questionnaire.SectionOrder | resolve_live_questionnaire_section_order | One exact current-target value in `field_value_catalogs` |
| Questionnaire.SectionPresentation | resolve_live_questionnaire_section_presentation | One exact current-target value in `field_value_catalogs` |
| Questionnaire.LayoutOption | resolve_live_questionnaire_layout_option | One exact value supported for the resolved subscriber and transport in `field_value_catalogs` |
| Section.NewPage | resolve_questionnaire_section_new_page_domain | One exact `Y` or `N` in row-bound `field_value_catalogs`; direct selected-attribute metadata is preferred, and the closed null-LookupName route additionally requires same-target/release Questionnaire Template corroboration and both metadata fingerprints |
| Section.Mandatory and Section.AllowAdhoc | resolve_questionnaire_hdl_yes_no_domain | Separate row-bound catalogs, each containing exactly `Y` and `N` from its own current selected attribute metadata |
| Section.QuestionOrder | resolve_live_questionnaire_question_order | One exact current-target value in `field_value_catalogs`; never emit the English label `FIXED` unless the live catalog itself returns that exact stored value |
| Section.ResponseOrder | resolve_live_questionnaire_response_order | One exact current-target value in `field_value_catalogs`; never emit the English label `FIXED` unless the live catalog itself returns that exact stored value |
| Reusable or direct Question.Mandatory and Question.AdhocQstn | resolve_questionnaire_hdl_yes_no_domain | Separate catalogs bound to the complete placement/direct-Question row key, each containing exactly `Y` and `N` |
| Direct Question.ConditionDisplay and Question.ScoredFlag | resolve_questionnaire_hdl_yes_no_domain | Separate direct-row catalogs containing exactly `Y` and `N` when these fields are populated and current metadata declares the supported Yes/No lookup |
| Direct Answer.CorrectFlag | resolve_questionnaire_hdl_yes_no_domain | One exact `Y` or `N` catalog bound to the complete Answer row key when populated |
| QuestionnaireTranslation.TemplateFlag | resolve_questionnaire_hdl_yes_no_domain | One exact `Y` or `N` catalog bound to the complete translation row key when populated |
| Direct Question.Status | resolve_live_questionnaire_direct_question_status | One exact current-target Question status in `field_value_catalogs`; questionnaire status evidence is not interchangeable |
| Direct Question.PrivacyFlag | resolve_live_questionnaire_direct_question_owner | Exact current metadata-declared privacy catalog in `field_value_catalogs`, plus the unchanged conditional owner rule below |

### Required reference evidence

| Component and attribute | Resolver | Evidence binding |
|---|---|---|
| Questionnaire.OwnerPersonNumber | resolve_live_questionnaire_owner | One case-exact active accessible `publicWorkers` identity in `reference_results` whenever privacy is `Y`, an owner is supplied, or exact current target metadata marks the attribute mandatory; discovery evidence cannot satisfy this row |
| Direct Question.CategoryName | resolve_live_questionnaire_direct_question_category | One same-subscriber category with `ContainQuestions='Y'` in `reference_results`; a questionnaire-capable-only folder does not pass |
| Direct Question.OwnerPersonNumber | resolve_live_questionnaire_direct_question_owner | One case-exact active accessible `publicWorkers` identity bound to that direct Question row in `reference_results` whenever privacy is `Y`, an owner is supplied, or exact current target metadata marks the attribute mandatory; root or discovery evidence is not interchangeable |
| Direct Answer.AnswerCode | resolve_live_questionnaire_direct_answer_code_uniqueness | One target-wide exact availability result per submitted code in `reference_results`, after DAT-wide uniqueness passes |

### Owner identity discovery

`owner_lookup_details` is optional pre-DAT search context. Accept only documented `publicWorkers` finder details: `DisplayName` (including a natural-language owner name), `WorkEmail`, `AssignmentName`, `DepartmentName`, `JobName`, `LocationCountry`, `LocationName`, `LocationTownOrCity`, or `PositionName`. These values are never emitted to `Questionnaire.dat` and never replace `OwnerPersonNumber`.

- If `OwnerPersonNumber` is already supplied, skip discovery and run the exact resolver. When lookup details are also supplied, require them to agree with that exact worker.
- If the number is absent, run the declared fully paginated discovery and deduplicate returned workers by exact `PersonNumber`.
- For one candidate, retain the sanitized mapping and immediately run the applicable exact root or direct-Question owner resolver for that person number.
- For multiple candidates, show every sanitized `PersonNumber`, `DisplayName`, and `WorkEmail` candidate and stop until the user selects one exact person number. Do not rank or label a candidate probable.
- For zero candidates, incomplete pagination, or lookup failure, stop with `MISSING` or `FAILED` as applicable.
- Before DAT preview, rerun the fully paginated exact person-number lookup for each emitting row. The case-exact active accessible worker match is sufficient reference validation; discovery evidence alone never enters `validation_evidence.reference_results` as proof of the emitted owner. Runtime write authorization remains Fusion/Data Loader's responsibility.

### Provisional fields fail closed

The following fields remain conditional on the selected target publishing the exact Questionnaire component attribute, value source, and operation. They are not accepted from a sample, FSM label, older release, or guessed code. When supplied, bind the named evidence; when the attribute/value contract is unpublished or incomplete, stop with `MISSING` or `UNSUPPORTED` before DAT generation.

| Component and attribute | Resolver or proof |
|---|---|
| Questionnaire.PageLayout | resolve_live_questionnaire_page_layout in `field_value_catalogs` |
| Questionnaire.QstnsPerPage | Current Questionnaire attribute metadata plus a positive-integer and PageLayout applicability check |
| Direct Question.CandidateCode | resolve_live_questionnaire_direct_question_candidate_type in `field_value_catalogs` |
| Direct Question.ClassificationCode | resolve_live_questionnaire_direct_question_classification in `field_value_catalogs` |
| Direct Question.QstnResponseOrder | resolve_live_questionnaire_direct_question_response_order in `field_value_catalogs` |
| Direct Question.AttachmentAllowed | `resolve_questionnaire_direct_question_contract` current component metadata and exact selected `Y` or `N` evidence in `field_value_catalogs` |
| Direct Question.RatingModelCode | resolve_live_questionnaire_direct_question_rating_model in `reference_results` |
| Direct Question.ConditionQuestionCode, ConditionQstnVersionNum, ConditionAnswerCode | One complete controlling key from resolve_live_questionnaire_direct_controlling_question_answer in `reference_results` |
| Direct Answer.AddlQuestionnaireCode, AddlQstnrVersionNum | One complete allowed target from resolve_live_questionnaire_direct_additional_questionnaire in `reference_results` |

Resolve a supplied `TemplateQstnrCode` by its portable business identity. A `questionnaireTemplatesLOV` row is discovery evidence only: never reinterpret `QstnrTemplateId`, the backing `QuestionnaireId`, or another LOV ID as the full resource's `QuestionnaireTemplateId`. Resolve the authoritative active full template independently by the LOV-returned name and resolved subscriber, applying a version only when the selected live key supplies one, and retain/follow only links returned by that exact full-resource item.

Use this task metadata when invoking those skills:

- Offering: `HCM Tool`
- Functional area / Setup Object: `Questionnaire`
- Setup task name: `Questionnaires`
- Setup task code: `HRT_MANAGE_QUESTIONNAIRES`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `target_environment_context`
- `requested_operation`
- `approved_business_specification`
- `owner_lookup_details`, when a root or direct-Question `OwnerPersonNumber` is unknown; accepts only supported worker details for transient read-only discovery and is never emitted
- `setup_data_artifacts`
- `optional_fsm_baseline`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `hdl_dat_build_specification`
- `evidence_bound_hdl_dat_candidates`
- `immutable_data_loader_handoff`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.hcm-tool.questionnaire` for functional-area sequencing, source-of-truth precedence, deterministic serialization, and the immutable upload boundary. Track token usage for every generated project artifact or skill-run record using the manifest policy.

## FSCR V1.1 Resource Workflow

Read the task-local resources in this order before preparing an import:

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_reference_lookups.md`
3. `ora-resource/ora_dependency_readiness.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

Use the compiled task-local plan only when its readiness is `ready` and it does not conflict with a higher-precedence current target contract. The generated artifacts are `Questionnaire.dat` and, only when registered, `QuestionnaireTranslation.dat`. FSM exports remain read-only baseline evidence. These resources and the DAT builder authorize neither REST writes nor Data Loader submission. Any requested live import must cross the unchanged-hash preview and separate approval gates owned by `core.data-loader`.
