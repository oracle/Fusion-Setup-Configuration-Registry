---
skill_id: "erp.financials.customer-billing.manage-standard-memo-lines"
name: "Manage Standard Memo Lines Setup Task Guidance"
description: "Creates Receivables standard memo lines from business inputs using set-aware duplicate checks, a target FSM template and the Data Loader approval workflow."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Billing"
functional_area_code: "ORA_FIN_CUST_BILL"
task_code: "AR_MANAGE_STANDARD_MEMO_LINES"
task_name: "Manage Standard Memo Lines"
parent_skill_id: "erp.financials.customer-billing"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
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
  - "project_id"
  - "fusion_environment_context"
  - "memo_lines"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "normalized_memo_line_design"
  - "fsm_create_candidate"
  - "duplicate_and_reference_evidence"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-billing/manage-standard-memo-lines/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-billing/manage-standard-memo-lines/current/"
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
  - "Reads target setup, delegates FSM exports and writes versioned project artifacts."
  - "Delegates approved memo line creation to core.data-loader in FSM mode."
required_privileges:
  - "Access to Manage Standard Memo Lines and the selected reference sets and business units."
  - "Functional setup export/import and delegated Data Loader privileges for the selected environment."
---

# Manage Standard Memo Lines

## Purpose

Use this skill for new Receivables standard memo lines, individually or in a batch.
The ERP Financials pillar team owns this task. The pillar lead or Receivables
SME and an FSCR A-Team/core reviewer review changes. The business identity is the memo line name within its reference
data set. A different effective date or type does not create a new identity.

## Intake and resume

1. Enter through the implementation router. Resolve the explicitly selected project
   or unambiguous persisted project context, target and Run Book task. Discover
   ignored workspaces via `project/*/state/project-state.json`. If multiple projects
   fit, ask once. For a new project follow the router’s readiness and initialization
   gates. For an active Run Book reuse the applicable readiness decision.
2. Ask together for the **Memo Line Set, Name and Description** of each new line.
   Show the default type and From Date. Offer the optional price, unit, tax,
   invoicing and revenue scheduling fields, revenue account by BU and ledger,
   language variants, and enabled flexfields. Ask about optional groups only
   when relevant. Collect business labels and segmented account values.
3. Preserve supplied answers, missing choices, applied defaults and their
   sources with the selected project. Resume at the first unresolved step.
   Resolve relative dates in the target application context. Do not ask the
   user for IDs, audit columns, exported rows or a prebuilt import ZIP.
4. Apply [input rules](ora-resource/ora_input_validation.md) and
   [defaults](ora-resource/ora_defaulting_rules.md). Validate the whole batch
   before any import. Surface unsupported or ambiguous user choices.

## Duplicate checks and source selection

Follow the [lookup contract](ora-resource/ora_reference_lookups.md) and
[dependency rules](ora-resource/ora_dependency_readiness.md). Record the
selected source and a decision for every requested identity. Check the
registered BOSS memo lines view first, or the set-aware RODS extract when
the GET is unavailable. Use the public ADF finder if neither route is feasible.
When the selected primary read fails or cannot prove absence, automatically
request a current **data** export through the shared task-level export skill.
An exact match stops CREATE. If both sources are inconclusive, return unknown.
Template retrieval for packaging is separate from duplicate checking.

## Build the FSM candidate

Obtain a fresh, header-only task template through
`shared.setup-export.task-level-export`. Bind its process, task, target,
build, and digest to the project. Write the confirmed design as a JSON array.
Use the resolved CSV field names and string values. Dates in the normalized
design use YYYY-MM-DD. For example, a minimal line after set and date resolution
has this shape (all values are synthetic):

```json
[{"SetCode":"TRAINING","Name":"Document copy","Description":"Copy of a billing document","EffectiveStartDate":"2026-01-15"}]
```

| User choice | Normalized design | Candidate behavior |
|---|---|---|
| Type and dates | LineType, EffectiveStartDate, EffectiveEndDate | Emit type code and YYYY/MM/DD calendar dates. Omit an open end from the design |
| Tax, price and unit | TaxCode, TaxProductCategory, UnitStdPrice, UomCode | Use resolved codes and decimal text |
| Invoicing and revenue scheduling | InvoicingRuleId, AccountingRuleName, AccountingRuleSetCode | Resolve invoicing ID separately from scheduling rule name and applicable set |
| Reference Accounts | accounts array with BuName, LedgerName, RevSegments | Derive parent links, Name and SourceRefTable for each requested revenue assignment |
| Language variants | translations array with Language, SourceLang, Name, Description | Derive parent links separately from translated text. Verify source language, installed languages and base-language consistency |
| Context and regional fields | AttributeCategory and deployed Attribute1…15, GlobalAttributeCategory and deployed GlobalAttribute1…20 | Map named segments using current target deployment evidence. Never infer a segment meaning from a populated sample |
| Exclude from Revenue Management Processing | UI allows blank, Yes or No | The reviewed package has no writable mapping for this field. Block any explicit choice until the target contract and serializer support it |

From the task skill folder, invoke the [offline package builder](scripts/build_memo_line_package.py)
using project-owned paths:

```text
python3 scripts/build_memo_line_package.py --project-root <selected-project> <current-target-template.zip> <resolved-design.json> <new-candidate.zip>
```

The builder accepts a header-only template, checks the task and object hierarchy,
retains ASM metadata and template column order, and omits the five session-managed
WHO columns. It writes only requested parent, translation and reference-account
rows. Header-only child CSVs preserve the package shape for a minimal create.
It publishes to a new path and returns record counts. Compare the candidate
and intended business values, including supplied zeros and child counts. The
builder is a local serializer. Target identity, reference validity, absence and
authorization are established through the routed workflow.

## Validate, approve and reconcile

1. Apply the [design gates](ora-resource/ora_design_enforcement.md). Delegate
   setup and reference validation to the shared validators. Hand the exact task,
   target, source receipts, normalized design and immutable ZIP to
   `core.data-loader` in FSM mode.
2. Data Loader’s Task Hook resolves the [compiled rules](ora-resource/ora_rule_registry.json)
   and evaluates the reached source nodes using its
   [execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md).
   Report per-resource results and the exact candidate in its preview. Data Loader
   owns approval, upload and initiation. A changed artifact, environment, key or
   stale duplicate decision requires revalidation. A read followed by import is
   not atomic. Stop on a concurrent create and reconcile before resubmission.
3. Return initiation as in progress. In the routed status or verification step,
   use the recorded process ID and retrieve terminal status and ProcessLog.
   Verify the base row, dates, type, optional values, intended translations and
   per-BU revenue accounts against a fresh target read. Report discrepancies
   per key. A successful job alone does not verify all business values.
4. Persist fresh exports beneath
   `project/{project_id}/exports/financials/customer-billing/manage-standard-memo-lines/`.
   Register versioned design, digest, evidence and validation artifacts under
   this manifest's workspace destinations, record the run and token usage, and
   preserve diagnostics following the [error rules](ora-resource/ora_error_handling.md).

## Evidence and release scope

The create form accepted one header for each of its six types with equal From
and To dates and empty optional fields. The authoring export contained three
related CSVs and ASM metadata. These observations establish a minimal UI case
and a package layout. Optional combinations and target-specific fields still
require current contract and reference checks. SQL tables describe storage.
All runtime writes use the Data Loader FSM route.

- [Base setup fields and lengths](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/armemolinesallb-12606.html)
- [Translated fields and language keys](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/armemolinesalltl-12613.html)
- [Reference account keys and revenue combination](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arrefaccountsall-12516.html)
