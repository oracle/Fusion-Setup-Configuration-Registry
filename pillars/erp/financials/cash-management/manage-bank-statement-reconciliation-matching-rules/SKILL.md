---
skill_id: "erp.financials.cash-management.manage-bank-statement-reconciliation-matching-rules"
name: "Manage Bank Statement Reconciliation Matching Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Statement Reconciliation Matching Rules under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_STATEMENT_RECONCILIATION_MATCHING_RULES"
task_name: "Manage Bank Statement Reconciliation Matching Rules"
parent_skill_id: "erp.financials.cash-management"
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
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-reconciliation-matching-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-reconciliation-matching-rules/current/"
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
    - "Source evidence 27A; exact-task runtime evidence 11.13.27.04.0; reconcile 26.10 before claiming compatibility"
side_effects: []
required_privileges: []
---

# Manage Bank Statement Reconciliation Matching Rules

## Purpose

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Bank Statement Reconciliation Matching Rules` under `Cash Management`. Match exact task code `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_MATCHING_RULES`; do not substitute bank statement transaction creation rules, tolerance rules or reconciliation rule sets.

## Scope and operations

Source-qualified operations are create and name-keyed update, including an explicit `ActiveFlag` status change. Match a rule by its exact `MatchingRuleName`; there is no BU, reference-data set, bank or account component in this task's portable identity. Create requires absence and update requires exactly one matching row in a fresh exact-task export. Do not silently turn duplicate create into update, missing update into create, or rename into a new identity.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_RECONCILIATION_RULE::ActiveFlag, CE_RECONCILIATION_RULE::AmountMatchFlag, CE_RECONCILIATION_RULE::ApSourceFlag, CE_RECONCILIATION_RULE::ArSourceFlag, CE_RECONCILIATION_RULE::CeSourceFlag, CE_RECONCILIATION_RULE::DateMatchFlag, CE_RECONCILIATION_RULE::Description, CE_RECONCILIATION_RULE::ExtSourceFlag, CE_RECONCILIATION_RULE::GlSourceFlag, CE_RECONCILIATION_RULE::MatchType, CE_RECONCILIATION_RULE::MatchingRuleName, CE_RECONCILIATION_RULE::PaySourceFlag, CE_RECONCILIATION_RULE::ReferenceIdMatchFlag, CE_RECONCILIATION_RULE::StmtGroupby, CE_RECONCILIATION_RULE::TrxGroupby, CE_RECONCILIATION_RULE::TypeMatchFlag -->
<!-- fscr-update-fields: CE_RECONCILIATION_RULE::ActiveFlag, CE_RECONCILIATION_RULE::AmountMatchFlag, CE_RECONCILIATION_RULE::ApSourceFlag, CE_RECONCILIATION_RULE::ArSourceFlag, CE_RECONCILIATION_RULE::DateMatchFlag, CE_RECONCILIATION_RULE::Description, CE_RECONCILIATION_RULE::ExtSourceFlag, CE_RECONCILIATION_RULE::GlSourceFlag, CE_RECONCILIATION_RULE::MatchType, CE_RECONCILIATION_RULE::PaySourceFlag, CE_RECONCILIATION_RULE::ReferenceIdMatchFlag, CE_RECONCILIATION_RULE::StmtGroupby, CE_RECONCILIATION_RULE::TrxGroupby, CE_RECONCILIATION_RULE::TypeMatchFlag -->

The package has one entity, `CE_RECONCILIATION_RULE`, at `/BankStmtReconMatchingRuleVO/BankStmtReconMatchingRuleVORow`. The service resolves the name alternate key before XML import. Preserve the genuine metadata and derive every CSV column/order/type from the exact template; do not hand-build a different business object. `dataloader_import_mode` is FSM and `businessObject` remains empty. Obtain the exact import ObjectShortName from the package metadata rather than assuming task codes are business-object identifiers.

## Source-Backed Task Behavior

- Identity and scope: exact MatchingRuleName is the portable alternate key of the single CE_RECONCILIATION_RULE entity. Do not infer a bank, account, BU or set key, rename, upsert, or child operation.
- Required inputs: create needs a name, matching type (explicit or reviewed default), and at least one selected business transaction source except Statement net zero amount (M:0). Update needs one exact existing name and an actual requested change.
- Defaults: only new rows receive ActiveFlag=Y, AmountMatchFlag=Y, MatchType=1:1 and ApSourceFlag, ArSourceFlag, CeSourceFlag, ExtSourceFlag, PaySourceFlag, GlSourceFlag, DateMatchFlag, TypeMatchFlag and ReferenceIdMatchFlag=N. Surface these defaults in the normalized design; do not default over existing values.
- Operations: source-qualified create and update are supported, including explicit ActiveFlag status changes. Live persistence and reversal qualification remain separate. Bulk and mixed requests use the same per-row contract and atomic preflight; no maximum product volume is asserted.
- Preservation: update only requested supported fields and disclosed M:0 derived changes; preserve other fields and unrelated rows. Refuse duplicate creates, missing or ambiguous update targets, no-op changes and conflicting operations before a candidate is built.
- Grouping prerequisites: M:1 and M:M require statement grouping; 1:M and M:M require system transaction grouping. Normalize each selected atom separately and require current environment/baseline-bound lookup evidence; preserve untouched legacy grouping values without inventing mappings.
- Date criteria: on grouped sides Date requires statement BOOKING_DATE or system TRX_DATE respectively. Transaction date and Reconciliation match date (RECON_MATCH_DATE) are distinct seeded choices; never alias them. CPTEEHGQY unsaved-form inspection supports this distinction after grouping focus leaves the list; it does not establish import behavior or 26.10 compatibility.
- Other criteria: grouped-side Transaction Type requires TRX_TYPE on statements or RECON_MATCH_TYPE on transactions; Reconciliation Reference requires RECON_REFERENCE on statements or RECON_MATCH_REFERENCE on transactions. Require selected-environment evidence for requested grouping codes.
- Statement net zero amount (M:0) clears ApSourceFlag, ArSourceFlag, ExtSourceFlag, PaySourceFlag and GlSourceFlag to N as a disclosed derived change. It is distinct from Zero Amount (0:M); clarify contradictory explicit source requests rather than silently overriding them.
- Journal prerequisites: enabling GlSourceFlag or selecting ORA_GL requires current selected-environment evidence that CE_GL_RECON_ENABLED is Y. Do not invent a profile value, lookup API, bank prerequisite or account combination.
- Service-owned and unresolved inputs: reject supplied WHO fields and transient ActiveFlagAsBoolean as ordinary business changes. CeSourceFlag is not the External source; only its source-backed create default is qualified. Advanced JoinCondition grammar and create support remain unresolved; only an exact UI-generated predicate with governed eligible-update and artifact-bound evidence may proceed through the stated conditional path.
- Application validation: offline checks do not replace Fusion's current cross-field, profile, SQL predicate, size-unit, security or release validation. Grouping and advanced-criteria evidence gaps block only affected requests. The exact SetupBusinessObject seed block was not located; metadata from the exact-task package remains package-shape authority.
- Unsupported operations and cleanup: physical deletion, rename, business end-date changes and unqualified advanced-criteria creates are unsupported. Do not synthesize a cleanup service call; restore an existing rule only through a separately approved reverse update with fresh evidence. A newly created rule has no qualified physical-deletion path.
- Release qualification: the contribution targets 26.10.main; reviewed implementation is 27A and CPTEEHGQY exports are 11.13.27.04.0. Reconcile the promised 26.10 same-task template before claiming 26.10 qualification. UI inspection is read-only evidence, not successful import or fresh-export reconciliation.

## Read order

1. [Input and field contracts](ora-resource/ora_input_validation.md).
2. [Prerequisites and evidence](ora-resource/ora_dependency_readiness.md).
3. [Lookup authority and mappings](ora-resource/ora_reference_lookups.md).
4. [Source-backed defaults](ora-resource/ora_defaulting_rules.md).
5. [Design and preservation checks](ora-resource/ora_design_enforcement.md).
6. [Failure and recovery rules](ora-resource/ora_error_handling.md).

Use the compiled [task registry](ora-resource/ora_rule_registry.json) through the native resource execution planner. Do not override incomplete readiness to make a request appear ready.

## Business input and clarification

Accept a natural-language request, spreadsheet, CSV, PDF/narrative or readable table. Read the complete supplied document, extract only this selected task, retain source row/page references, and show the normalized design. A document is an input format, not permission to invent missing business values. Preserve the original prompt and exact follow-up answers in project evidence. Ask bounded questions for only missing names, intended sources, grouped sides, profile applicability or typed criteria. No candidate while material input or scope is unresolved.

For new rules, obtain the name and intended transaction source or sources. EO defaults are One to One, active Y, amount matching Y, other ordinary match/source flags N; apply only the exact default rows in the defaulting resource. Those source defaults do not choose a business transaction source. A technical `CeSourceFlag=N` default is not External: external transactions map to `ExtSourceFlag`.

For updates, accept exact one-field or multiple-field changes. The complete per-field dispositions are in input validation; do not restrict updates to Description. Preserve every unrequested business value, metadata member and unrelated baseline row. Keep omitted fields distinct from explicit clearing. The UI model and service import model differ: a matching-type change does not imply the UI's grouping resets on the import path. Source-proven DML transformations for M:0 must appear in the complete normalized design before approval.

For grouped matching, obtain the grouping attributes on the applicable statement/transaction side and enforce criterion eligibility. The values are ordered comma-separated lookup codes, not arbitrary SQL or a scalar enum of whole combinations. Both `TRX_DATE` and `RECON_MATCH_DATE` are seeded; the UI date-criterion constant is `TRX_DATE`. Keep them separate and require selected-environment evidence for requested codes; persisted observations do not prove current UI selectability or a new create. Journal options require current target evidence for `CE_GL_RECON_ENABLED=Y`.

WHO fields are service-owned. `ActiveFlagAsBoolean` is transient and is not a second persisted status input. Do not accept business changes to these fields, even through an evidence override. No business end-date column exists; audit timestamps are not lifecycle dates. Physical deletion and rename are unqualified in this CSV contract; deactivation is not deletion.

## Evidence-unresolved changes

The grouping resolver contracts remain Partial until selected-environment evidence and task semantic checks resolve them. Do not invent an endpoint or declare customer-entered values to be an authoritative local master. The exact source-backed matching-type list validator is available through the supported FSM import route; absence of a public GET does not itself prohibit a normally approved import.

The complete `JoinCondition` grammar and business-owned `CeSourceFlag` override meaning remain unresolved. Preserve them when not requested. For requested advanced criteria, ask for exact task/environment UI-generated predicate evidence and resolved typed business intent; never synthesize SQL from a narrative. Explain the difference between unresolved product validation and unresolved business intent. An eligible unresolved update can use the active governed application-validation choice, bound to the exact operation and fields with the uncertainty shown, followed by normal Data Loader approval and fresh-export reconciliation. It cannot bypass known invalid values, key/audit controls, missing business intent or entity ownership. New advanced-criteria creates require a source-qualified create contract first.

## Governed workflow

1. Use the canonical implementation router and existing project/Run Book; select only this exact task. Apply the parent's executor/environment/effective-entitlement gate, including inherited access, before export or candidate handoff. An authorized account or successful export alone does not prove import privileges.
2. Export through `shared.setup-export.task-level-export`. Obtain a genuine same-task template and fresh current baseline. Check task, environment, release compatibility, ZIP safety, node/path/member/header/type contracts and unique names. Different task/area exports are not templates for this task.
3. Resolve and validate the whole business design atomically. Every bulk/mixed row must pass before a single candidate is created. Reject duplicate/conflicting operations on one identity, no-op updates and one-invalid-row requests without partial candidates. Do not invent a maximum volume from an internal batch threshold.
4. Route package preparation, immutable preview and candidate-specific approval through the active Run Book and `core.data-loader` contract. The task-owned offline adapter is not an import client or permission to bypass the loader. A changed design/baseline/file/hash invalidates prior candidate approval.
5. Submit an approved immutable candidate once. Follow the active loader's accepted-initiation/status workflow and retention boundary. No direct SOAP service, browser or alternate importer is authorized by this skill; deprecated service method stubs are not a supported write route.
6. Require terminal import success, zero failed rows and no unresolved warnings. Upload/initiation confirmation alone is insufficient. Obtain a fresh exact-task export, reconcile every requested/defaulted/derived value, and verify unrequested values and unrelated baseline rows. Allow only independently created unrelated rows; requested-row duplication or drift fails.
7. On failure/unknown outcome, retain attempt evidence and inspect fresh exported state before repair or any separately approved new attempt. Never reuse/resubmit a failed candidate. Reverse only supported, verified updates through the same governed route; do not claim deletion or restoration without evidence. Record actual completion, partial persistence and recovery separately from Run Book synchronization.

## Release and application-validation boundaries

Implementation evidence is from the supplied 27A source label and the exact-task export release 11.13.27.04.0. This contribution targets the requested release branch, but branch placement is not proof of 26.10 behavior. Reconcile the 26.10 template and release-visible lookup dependencies before claiming that qualification. Refresh evidence when the application release or implementation changes.

The exact setup-registration seed block remains unlocated; live exact-task metadata and the reviewed import AM/VO/EO chain are retained. EO precision declarations do not establish an unreviewed byte/character unit; do not truncate text or manufacture a size contract. Fusion remains authoritative for unevidenced conditional/environment validations. UI proof corroborates only the values and state actually visible; it does not prove hidden fields, import outcome or preservation of unrelated rows.

## Sources and ownership

- [Oracle Financials 26D reconciliation matching rules](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/reconciliation-matching-rules.html): business grouping/source/typed-criteria concepts; not import serialization authority.
- [26D matching-rule extraction store](https://docs.oracle.com/en/cloud/saas/financials/26d/oadsr/ReconMatchingRuleExtractPVO.html): extraction descriptions only, not write authority.
- Source identifiers in the six resources refer to the reviewed service AM/VO, shared EO/implementation, UI/binding and lookup seed at `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S`. The UI and service AMs are distinct; no different release is asserted identical.
- The generated manifest inherits the repository owner team. Product POC Dev/PM and repository-governance reviewers are assigned through the merge-request workflow; this skill does not appoint individuals or authorize merge.

## Project persistence

Use the manifest's declared project outputs and token-usage log. Keep business documents, exports, design decisions, immutable candidate evidence, process results and fresh-export verification in the project workspace under the active workflow's retention rules. Register/version artifacts and record the skill run. Keep credentials and token caches outside both repository and project; never embed environment credentials, personal paths or actual exported business records in this reusable skill.
