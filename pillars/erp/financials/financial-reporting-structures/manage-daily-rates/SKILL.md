---
skill_id: "erp.financials.financial-reporting-structures.manage-daily-rates"
name: "Manage Daily Rates Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Daily Rates under the Financial Reporting Structures functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "GL_MANAGE_DAILY_RATES"
task_name: "Manage Daily Rates"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FBDI"
businessObject: "Manage Daily Rates"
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
  - "core.fusion-api.rest-api-client"
  - "core.runbook"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "shared.setup-export.task-level-export"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-daily-rates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-daily-rates/current/"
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
  - "Read currency definitions and stored rates; approved FBDI imports can change forward, inverse and calculated cross rates."
required_privileges:
  - "Read target currency/rate definitions and daily rates; submit and monitor the approved General Ledger FBDI load in the active Run Book."
---

# Manage Daily Rates Setup Task Guidance

## Purpose

Prepare, preview and reconcile native FBDI daily exchange-rate creates and updates for `Manage Daily Rates` under `Financial Reporting Structures`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_DAILY_RATES`
- task_name: `Manage Daily Rates`
- parent_skill_id: `erp.financials.financial-reporting-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Financial Reporting Structures`
- functional_area_code: `ORA_ASK_FIN_REPORTING_STRUCT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FBDI`
- businessObject: `Manage Daily Rates`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Execution

Use this skill for daily exchange rates between currencies. Route creation or modification of conversion **types** to the sibling Manage Conversion Rate Types skill. Start from the active project, selected environment and Run Book task. Apply the shipped [task registry](ora-resource/ora_rule_registry.json) and record the task, lookup receipts, source positions and dispositions in the project’s task workspace.

1. Collect explicit create or update intent, currencies, conversion type, date(s), forward rate and optional inverse. A single business date can populate both endpoints. For spreadsheet intake, use [template_rows.py](scripts/template_rows.py) or equivalent read-only cell inspection. Identify the user’s data range explicitly. Oracle’s workbook contains example rows and stray populated cells well below the examples. Never treat the whole used range as the request or execute workbook macros. Use the original input record/worksheet numbers in all user-facing reports.
2. Resolve the inputs and obtain a fresh, complete forward and reverse baseline as described in [target lookups](ora-resource/ora_reference_lookups.md). Apply [validation](ora-resource/ora_input_validation.md). A missing or ambiguous user selector excludes that input. Unavailable target evidence, a failed service call or incomplete pagination cannot establish absence.
3. For a changed existing rate, ask only for any optional DFF values the user wants to carry forward or apply. Show the exact attributes to be written to both directions and explain that blank FBDI columns clear any previous values on replacement. Include this in the review before Core approval.

   Run the [preparation helper](scripts/daily_rates.py) with resolved inputs in original order. Its baseline keys are (canonical from code, to code, user conversion type, ISO day). Each key must be explicitly present with either verified absence (None) or an existing rate record. Pass complete reviewed nonblank native attributes as flex when known; an empty mapping means verified empty, and an omitted flex key means unknown. Preserve the mapping between helper positions and input records, including rejected records. Show each day’s status and both directions’ before/after rates, attribute changes, rejected reasons, and possible recalculation of cross rates. Overlapping candidates compete across both directions. An input range can yield accepted and excluded days; show the actual subset before approval.
4. Build the source ZIP in the active project’s exports directory using the [package command](#build-the-fbdi-source-package). Pass the returned path to Core for capture. Zero accepted days finishes before handoff. Follow the [FBDI handoff and verification procedure](ora-resource/ora_error_handling.md). Deliver the core preview and request its normal approval. Changed inputs, evidence or package bytes require a fresh preview. A successful preview alone verifies preparation.
5. Record the parent and child outcomes and same-key read-back, including already-matching values and unresolved rows. Persist only approved project artifacts and the normal skill-run and token usage records.

## Build the FBDI source package

Run `python3.12 scripts/prepare_fbdi.py --project-id "$project_id" --output-zip GlDailyRatesInterface.zip` from this skill directory. Use the project ID from the active Run Book. A filename is placed in that project’s existing exports directory. A path must stay within it. Supply the resolved request as JSON on standard input. For another run, use a new output filename. The filename lookup uses the CSV member inside the archive.

- `inputs` is an ordered array of resolved records as described in step 3. For workbook inputs, retain the original worksheet row alongside each position through the preview.
- For every package, supply `references` with `currencies` and `rate_types` arrays from complete, current target lookups. Currency code or display name and conversion type ID or display name match after trimming whitespace and ignoring case. Emit the canonical code and user conversion type. Include EnabledFlag, CurrencyFlag, StartDateActive and EndDateActive for both currencies. Use null for a verified open date boundary. The builder checks both currencies on each requested day. Verify the remaining target controls in step 2. An unknown or ambiguous selector excludes its own row.
- `baseline` is an array of objects with `key` and `stored`. Each key is a four-element array in this order: from currency, to currency, user conversion type, ISO date. Supply both directions for each eligible date. Set `stored` to JSON null only for verified absence, or to an object containing the exact rate and any verified flexfield evidence. Construct this array from the target lookup results.
- For every directional baseline key that could be written, include a `controls` object next to `stored`. Bind the evidence to the selected pod, currency pair, conversion type and day. Resolve it through [target lookups](ora-resource/ora_reference_lookups.md). Both directions need a nonblank `evidence` receipt reference, the direction’s from-currency `derive_type` (explicit null for verified no derivation), `derive_effective` for EMU, boolean `enforce_inverse`, integer `max_significant_digits`, and `max_decimal_places` (null for verified unrestricted scale). Use the conversion rate definition or native column precision, never currency amount precision. For updates, include `rate_source` only when already verified in target evidence. Otherwise omit the key and continue to preview. Read the conversion type’s inverse and override flags. Rate source has no native CSV column. Fusion enforces overwrite eligibility separately for each direction. Missing optional source or DFF data permits a reviewed update. For emitted flexfields, include the complete normalized `validated_flex` mapping verified against the deployed context, segment types, sizes and value sets. Prior stored values alone do not establish current eligibility. Missing evidence holds only affected writes. Core owns the independent preview and approval.
- Read the JSON output for the row dispositions and `package.path`. A missing directional baseline excludes the affected pair/type/day. Skip identical existing days, reject conflicting creates and package eligible days in source order. A null package ends the run. A nonzero exit blocks handoff. Use a package path only from this invocation's successful result.
- The builder reopens the staged ZIP, verifies the single root member, and reparses every CSV field against the accepted rows before publishing the source file. It returns the row and column counts and SHA-256 of the CSV and ZIP. Retain the receipt in the current session. Give Core the same source ZIP and selected task context for its independent validation and approval.

## Native file

The reviewed DailyRatesImportTemplate.xlsm sheet GL_DAILY_RATES_INTERFACE has headers in A3:AG3 and data beginning on row 4. Six starred columns are required. Write headerless UTF-8 CSV inside a ZIP with member GlDailyRatesInterface.csv. In order, the 33 data columns are from currency, to currency, from date, to date, user conversion type, forward rate, optional inverse rate, context, 15 text attributes, five date attributes and five numeric attributes. Dates use YYYY/MM/DD. Use a CSV writer, preserve blank column positions and decimal precision. SQL Loader supplies MODE_FLAG=I and the audit columns. The import can replace existing records, including reverse records. Reject delete and unsupported clear requests. This route uses the registered FBDI object and native load process.

[Oracle FBDI contract](https://docs.oracle.com/en/cloud/saas/financials/26d/oefbf/importandcalculatedailyrates-3094.html) · [Oracle process and verification guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-daily-rate-import-data-is-processed.html)
