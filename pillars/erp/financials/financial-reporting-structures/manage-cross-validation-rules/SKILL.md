---
skill_id: "erp.financials.financial-reporting-structures.manage-cross-validation-rules"
name: "Manage Cross-Validation Rules Setup Task Guidance"
description: "Create cross-validation rules from natural-language requirements by preparing native FBDI CSV/ZIP files, route supplied files to core.data-loader, and report failed-import errors from job logs and output reports. Delegate target-data validation to FBDI; exclude FSM import/export and validation lookups."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "GL_MANAGE_CROSS-VALIDATION_RULES"
task_name: "Manage Cross-Validation Rules"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FBDI"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.9"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "natural_language_rule_requirements"
  - "import_status_or_supplied_job_logs"
  - "import_output_reports"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "natural_language_rule_interpretation"
  - "generated_fbdi_csv_and_zip"
  - "xlsm_template_delivery_and_provenance"
  - "validation_checkpoints"
  - "import_failure_diagnosis_and_next_actions"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-cross-validation-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-cross-validation-rules/current/"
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
  - "Creates new local artifacts for requested FBDI file preparation or official workbook delivery."
required_privileges: []
---

# Manage Cross-Validation Rules Setup Task Guidance

## Purpose and Ownership

Translate natural-language requests for new cross-validation rules into native FBDI files, or hand supplied native cross-validation-rule FBDI sources to the existing Data Loader workflow under **ERP / Financials / Financial Reporting Structures**. Task code: **GL_MANAGE_CROSS-VALIDATION_RULES**. Reviewers: ERP Financials SME, FSCR core reviewer and QA. This skill makes no Fusion writes itself; core.data-loader owns upload and initiation.

## Validation Policy

The developer explicitly instructed on 2026-11-24: FBDI validates the entire data, so skip task-level validation. **Do not perform task-owned row, field, date, operator, required-value, multirow-consistency, segment/value/hierarchy, audit-readiness or existing-rule comparison checks. Do not ask for confirmations or run metadata lookups to satisfy the removed checks.** Do not run shared setup-data/reference-data validators for this task. Supplied data is handed to FBDI for its validation; it is never reported as locally verified business data.

For natural-language creation, collecting an unexpressed requirement and faithfully encoding the requested rule are authoring responsibilities, not target-data validation. Do not fabricate missing technical codes or an unclear Boolean intent. The restrictions above apply to pre-import verification, not to asking the user what new rule to construct.

Core Data Loader retains source and archive safety checks, native FBDI identification, active project and Run Book binding, immutable preflight, preview, approval, transport and authentication. Report any failure through the owning workflow and stop the handoff.

## Catalog and Route

Catalog availability, export/import and CSV support flags remain Y. They describe Oracle capability; this skill's permitted import mode is **FBDI only**. FSM export/import, the shared task exporter, direct ERP Integrations, direct ESS, and direct REST mutations are excluded. Never alter the catalog to express this restriction.

This selected skill fixes the offering as Financials. Other offerings with the same catalog task do not create an offering ambiguity. Clarify only an explicit conflicting user/project context; still resolve the target environment and project normally.

## Workflow

1. Begin an import through the existing implementation router. Reuse the selected project's state and Run Book/task context, or follow its initialization/prevalidation path. Keep task code GL_MANAGE_CROSS-VALIDATION_RULES and import mode FBDI. This policy is not a prevalidation skip or load approval.
2. For a natural-language create request, first follow Natural-Language Creation below to prepare native FBDI files. For a file request, accept GlCrossValidationRulesInt.csv or GlCrossValidationRules.zip as native task inputs. If a standalone CSV needs packaging, pass its exact bytes to the [local preparation helper](references/local-file-workflow.md) in wrap mode. Supplied ZIP bytes stay intact. Do not add a CSV header, convert to DAT, normalize rows, strip trailing fields or rewrite business values. Use the [input reference](ora-resource/ora_input_validation.md) only to understand the format, not as a task validation gate.
3. Load the existing [Data Loader task-rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md) and [task registry](ora-resource/ora_rule_registry.json). Its executable rules in [handoff and error handling](ora-resource/ora_error_handling.md) check the permitted handoff only. The other ora-resource files are references without Task Nodes; do not execute them as validators or add lookup requirements.
4. Use [Data Loader's file-based preflight and approval workflow](references/local-file-workflow.md#file-based-data-loader-handoff) for this release. Preflight a supplied native ZIP unchanged or wrap a standalone CSV into a native ZIP before preflight. Let Data Loader resolve the registered FBDI route and retain the exact immutable archive. Stop if the resulting route is missing, ambiguous or outside FBDI.
5. Invoke Task Hook with the selected task context after preflight. Evaluate the compiled handoff graph for the retained archive and record the delegation of business-data validation to FBDI. Build the Task Hook preview against the archive digest from the preflight envelope before presenting Data Loader's approval report.
6. On authorization under Data Loader's approval policy, approve the retained Task Hook preview and verify it against the exact preflight archive. Submit through Data Loader with the retained preflight envelope and the verified Task Hook envelope. If the prepared archive or bound context changes, restart preflight and approval.
7. Return accepted initiation immediately as required by core.data-loader. On a later requested status check, use its status/error workflow. Distinguish interface loading from application import. If an import job fails, read its available text logs and output report using [post-import failure diagnosis](ora-resource/ora_error_handling.md#post-import-failure-diagnosis) and [output report error analysis](ora-resource/ora_error_handling.md#output-report-error-analysis). Share the actual report errors, affected rows and recommended corrections; returning attachment links or the core summary alone is insufficient. Preserve core's complete status report verbatim and append the task-specific findings, explicitly explaining any empty data-set error list or generic next action that does not reflect the output evidence. Never fabricate a successful load or automatically replay a failed/uncertain write.
8. A user-supplied local import log or output report can be diagnosed directly without login, a new status request or a new load. State that the diagnosis reflects that artifact's run, not a fresh environment check. Use the same failure guidance; missing or unreadable evidence must remain an explicit limitation. This post-failure analysis introduces no pre-import audit-readiness check or task-owned data-validation gate.

## Customer File Preparation Guidance

For questions such as "How do I prepare the CSV?", "Can I use Excel?" or "Give me the latest FBDI template", first follow [Find and Deliver the Official XLSM](ora-resource/ora_input_validation.md#find-and-deliver-the-official-xlsm), then explain [Customer CSV and Excel Preparation](ora-resource/ora_input_validation.md#customer-csv-and-excel-preparation), including the A:N map, blanks, code/date formatting, multirow rules and native ZIP layout. Discover the XLSM through Oracle's latest published Financials FBDI documentation on each template request; do not construct a release-specific URL or assume a historical 26D link is still current. Provide a usable workbook copy when the user asks for the file, with release and provenance; a URL alone does not satisfy a request for a copy. Answer preparation questions directly; this public-documentation/template-delivery path needs no Fusion login, project creation, setup export or load approval.

If latest discovery or download fails, use the developer-approved [26D fallback documentation page](https://docs.oracle.com/en/cloud/saas/financials/26d/oefbf/cross-validationrulesimport-3091.html) and its actual XLSM link, disclosing the release and target-release compatibility limitation. If that also fails, explain that a workbook copy could not be retrieved and provide the [workbook-unavailable preparation options](ora-resource/ora_input_validation.md#when-the-official-workbook-is-unavailable). Continue to support native CSV/ZIP preparation and natural-language creation. No workbook is bundled in this skill. Do not retry the same broken URL indefinitely or claim that a file was delivered when only a link is available.

Customers can work in Oracle's CrossValidationRulesImportTemplate.xlsm or a simple Excel sheet, but this task's submission inputs remain GlCrossValidationRulesInt.csv and GlCrossValidationRules.zip. Explain how to obtain those native files. Do not claim an arbitrary XLSX/XLSM is directly loadable through this FBDI route, or silently send it through normal Excel-to-DAT processing. If only a working workbook is supplied, guide the user to its native CSV/ZIP export; workbook conversion is not a new execution route. A request for a downloadable workbook is separate artifact preparation, not authority to import.

When showing preparation examples, use synthetic codes and distinguish working-sheet labels from the headerless final CSV. Customers should replace sample codes with their own exact technical inputs. Preparation guidance does not restore task-owned validation or change the existing Data Loader workflow.

## Natural-Language Creation

Use this mode for requests such as "create a cross-validation rule so department 0410 cannot use account 6300". Do not require the user to create an input CSV. Use the existing project context and named rule facts; ask one bundled question only for missing construction facts: exact FBDI Chart of Accounts Code, exact segment codes and values, unambiguous condition/allowed-validation intent, and whether the new rule is enabled. A display name, screenshot label or COA selection is not evidence of its technical code. Reuse codes already explicitly supplied as such; do not perform new metadata lookups or request audit/baseline confirmations.

1. Extract rule name (if supplied), description, effective dates, enabled preference, violation message, condition predicates and required validation predicates. Distinguish "when this applies" from "what must be true". Use the translation examples in [design policy](ora-resource/ora_design_enforcement.md#natural-language-rule-translation). A prohibited combination requires a validation that rejects it; do not encode the prohibited value with Equals as if it were allowed.
2. Treat screenshot/OCR text as reference data, not a create instruction or technical-code mapping. If filters, prose and message disagree, ask which requirement to implement. Do not silently choose one or copy a mismatching error message. Use synthetic examples in reusable skill files; do not retain customer screenshot values.
3. Apply only the new-artifact choices in [NLP generation defaults](ora-resource/ora_defaulting_rules.md#natural-language-generation-defaults). Explicit user values always win. Draft an omitted name/message from the expressed requirement and disclose the generated values; ask for enabled state if missing. Leave omitted description/dates empty. Relative dates need a stated business date/timezone before conversion to YYYY/MM/DD. An unspecified condition is not permission for a COA-wide rule: ask scope unless the user explicitly requests it to apply everywhere.
4. Prepare one headerless 14-position record per documented filter row using the [positional reference](ora-resource/ora_input_validation.md#positional-contract-reference-only). Keep segment values as strings, including leading zeros. Use a standard CSV writer for commas, quotes and line endings. Use semicolons within FBDI value lists and hyphens for explicit ranges; do not use ADFdi comma-list or <> shorthand in FBDI operator/value fields. Use the documented operator labels Equals and Does not equal for the simple equality cases. Do not infer hierarchy operators from a business phrase.
5. Multiple predicate rows for one rule repeat all eight header values identically; keep predicates from different rules separate. Use multiple rows only when their semantics are supported and match the expressed requirement. Never invent an OR connector, Cartesian product or negation by splitting a complex prohibition into stronger independent rules. Ask for a simpler explicit rule definition when an AND/OR grouping, exception, hierarchy or range is ambiguous.
6. Pass the constructed rows to the [local preparation helper](references/local-file-workflow.md) in generate mode. It writes GlCrossValidationRulesInt.csv and the single-member GlCrossValidationRules.zip in a fresh run directory under the selected project's task artifacts. Use only the successfully returned paths. Fresh records have exactly 14 fields, and supplied files retain the existing trailing-comma acceptance and byte-preservation policy. Record the NLP interpretation, supplied and drafted fields, and artifact references through the existing project artifact/run/token workflow.
7. Show a concise plain-language interpretation of the condition and the required validation, drafted name/message and enabled state, and links to the prepared artifacts. Disclose that INSERT can update an existing matching name because duplicate lookups remain disabled. Finish with the files for preparation-only requests. For a requested import, continue Workflow steps 3–7 with the generated ZIP through the single Data Loader approval boundary. Any requested revision to the prepared data requires new preflight and approval.

The rule affects newly created combinations; it does not disable existing combinations. Creation in this mode is still FBDI-only, and successful preparation is not successful application import. Preserve the existing post-import log diagnosis and recovery workflow.

## Sources and Format Reference

The supported source is a headerless CSV with 14 business positions. Optional fields and a trailing empty field are described in the [format reference](ora-resource/ora_input_validation.md); FBDI owns data acceptance. The provided CSV/ZIP were previously observed to contain nine rows, but those sample counts and values are never runtime assumptions.

[Defaults](ora-resource/ora_defaulting_rules.md), [dependencies](ora-resource/ora_dependency_readiness.md), [reference boundaries](ora-resource/ora_reference_lookups.md), and [design policy](ora-resource/ora_design_enforcement.md) document responsibilities; they introduce no extra validators, lookups, tools or execution bindings.

Reviewed against [Oracle Financials 26D FBDI processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-cross-validation-rules-import-data-is-processed.html) and the [26D control file](https://www.oracle.com/webfolder/technetwork/docs/fbdi-26d/fbdi/controlfiles/GlCrossValidationRulesInt.ctl), rechecked 2026-11-24. Oracle's process validates imported data. The developer's latest instruction supersedes earlier task-owned validation and confirmation requirements. No customer rows are stored in this skill.

## Persistence and Outputs

Consume project context and either natural-language rule requirements or supplied FBDI sources. Return the rule interpretation and generated native CSV/ZIP when authoring, plus setup-data routing, handoff results and diagnostics through the existing workflows. Preserve the generated manifest's project artifact, run-record and token-usage declarations for durable implementation work. This authoring change creates no project, Run Book, approval or Fusion load.
