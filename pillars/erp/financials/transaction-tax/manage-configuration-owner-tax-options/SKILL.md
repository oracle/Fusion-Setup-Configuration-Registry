---
skill_id: "erp.financials.transaction-tax.manage-configuration-owner-tax-options"
name: "manage-configuration-owner-tax-options"
description: "Create or explicitly update Configuration Owner Tax Options for Business Units or Legal Entities through FSM task ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS; inspect prerequisites, exact owner/event identity, defaults, packages and reconciliation."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS"
task_name: "Manage Configuration Owner Tax Options"
parent_skill_id: "erp.financials.transaction-tax"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.3.13"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-configuration-owner-tax-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-configuration-owner-tax-options/current/"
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
  - "Task-owned helpers write local design, candidate, validation and reconciliation artifacts; they perform no network or Fusion writes."
  - "Delegates current reference reads and task export jobs/downloads to the selected shared/core workflow."
  - "Delegates an explicitly approved FSM setup import to the active Run Book and core.data-loader; each candidate requires its separate native preview approval."
  - "A missing PTP only produces a separately approved prerequisite handoff proposal; this task does not create or repair profiles."
required_privileges:
  - "Read access to the selected owner/PTP, application/event and requested reference evidence through the declared services."
  - "Selected environment FSM task CSV export privileges for current data/template evidence."
  - "Active project Run Book access and Data Loader upload/initiation privileges only when a candidate-specific import is approved."
---

# Manage Configuration Owner Tax Options Setup Task Guidance

Reviewer group: Transaction Tax Pillar Lead or SME, FSCR A-Team/core reviewer, and FSCR QA for functional behavior. Classification/content owners review restricted evidence before any wider distribution.

Read [verified scope and limitations](#verified-scope-and-limitations) before relying on historical results. No historical test result authorizes a new import.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Configuration Owner Tax Options` under `Transaction Tax`.

## Setup Task Skill Contract

- task_code: `ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS`
- task_name: `Manage Configuration Owner Tax Options`
- parent_skill_id: `erp.financials.transaction-tax`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Transaction Tax`
- functional_area_code: `FIN_APPLICABILITY_ZX`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Configuration Owner Tax Options` under `Transaction Tax`.

## Setup Task Metadata

- Task name: `Manage Configuration Owner Tax Options`
- Task code: `ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Transaction Tax`
- Setup task name: `Manage Configuration Owner Tax Options`
- Setup task code: `ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.transaction-tax` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Task-specific operating contract

Prepare and validate Configuration Owner Tax Options for an exact Business Unit or Legal Entity, application/entity/event class and effective period. Keep owner options distinct from Application Tax Options, event-class defaults, Party Tax Profiles and tax registrations. Use the existing Transaction Tax parent; do not modify sibling skills.

Read [native import and validation rules](references/native-source-rules.md) for the verified same-release service, entity and lookup behavior. Read [the complete field matrix](references/field-validation-matrix.md) and [machine field contract](references/field-contract.json) for every requested field. Load the six task-local ora-resource files in order: input validation, reference lookups, dependency readiness, defaults, design enforcement and error handling. Their compiled registry prepares results; it does not submit an import.

Use [native FSM validation](references/native-fsm-validation.md), the selected active Run Book and core.data-loader in FSM mode. Preserve businessObject as empty and archive task identity ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS. The CSV entity is ZX_CONFIGURATION_OWNER_TAX_OPTIONS and the node is /ApplicationEventClassTaxOptionsVO/ApplicationEventClassTaxOptionsVORow, sequence 1. Keep all 56 exact headers, type/length metadata and explicit trailing blanks. Do not substitute a UI page save, SQL, direct REST write or speculative BOSS endpoint.

For a missing prerequisite PTP, propose: “Using Manage Party Tax Profiles in the selected environment, create the missing Party Tax Profile for <exact BU or LE identity and owner type>, reusing any existing matching profile. Return fresh matching prerequisite evidence.” Present the resolved prompt before approval. A COTO create approval does not approve that prerequisite operation. After its successful handoff, repeat current owner/PTP and baseline checks; no automatic resume using stale evidence.

The create/update allowlists follow the reviewed service VO, EO and import hook, as recorded in [the create contract](references/native-create-contract.md). Do not infer additional update fields or missing defaults from package presence or a screenshot. Remaining live evidence boundaries are recorded in [evidence boundaries](references/evidence-boundaries.md). An unresolved field blocks the affected operation, not unrelated inspection or reporting. Reject or skip invalid requests, preserve original values and ask about material ambiguity. Never mark a failed API as an invalid reference, or replace a missing supported validation with an invented route.

## Source-Backed Task Behavior

- Configuration owner is a Business Unit or Legal Entity with an existing corresponding Party Tax Profile; missing PTP uses a separately approved existing-skill handoff (SRC-COTO-PROMPT).
- Resolve application, entity and event class together; distinguish display labels from exact import codes and the two ApplicationId attributes (SRC-FSM-TEMPLATE; SRC-COTO-PROMPT).
- Compare all eight template alternate-key fields, including EnabledFlag and nullable IndirectTaxOrWhtFlag. They are FSM matching evidence, not a database unique-key claim (SRC-FSM-TEMPLATE; SRC-EDM-26D).
- Preserve explicit dates, permit a blank End Date and never assume a current date or a sample date. Existence/period conflicts must not trigger an unapproved update (SRC-COTO-PROMPT; SRC-FSM-TEMPLATE).
- Resolve Regime Determination Set and rounding/default controls in current owner/event context. Event-class inheritance and displayed Header are not universal new-row defaults (SRC-HELP-26D; SRC-UI-PDF).
- Use same-release native WHT predicates with full INVOICE/PAYMENT/BOTH codes; the native EO confirms CalcVarianceFlag precision80. Do not replace these with older EDM I/P or length1 descriptions (SRC-ENTITY-XML; SRC-UI-VO).
- Report identical existing setup as no-op; show differing values and obtain explicit supported change intent before update or a new period. Do not fabricate a key to force duplicate creation (SRC-COTO-PROMPT).
- Submit only through the active Run Book/Data Loader approval flow, preserve process identity, inspect warnings/errors and verify requested persisted values plus baseline preservation through a fresh exact-task FSM export (SRC-FSCR).

## Create and update execution support

Create and explicit update are implemented in the task-owned adapter. A create that matches an existing setup is skipped; a conflicting create is blocked until the user explicitly requests an update. Updates require one existing row matched by the complete eight-field key and preserve all unspecified values and unrelated rows. Missing or ambiguous update targets are blocked rather than inserted. No delete or key-change operation is supported. A blank baseline EffectiveTo may be populated subject to native date/overlap rules. Once populated, it may not be changed or cleared; omitted or equivalent same-day input preserves it. This restriction also applies to rollback preparation.

Use scripts/fsm_task_adapter.py through e2e-adapter.json for manifest, normalize, build, validate, determinism and reconciliation. The runtime is offline: Fusion export, approval and import remain owned by the active Run Book and core.data-loader. Read references/native-create-contract.md for create mappings and references/native-update-contract.md for the 39 supported update fields, immutable keys, preserved values and before/after evidence. The task extension retains the full eight-field key, including an explicitly blank indirect-tax/WHT mode. It rejects ambiguity for a requested key and preserves unrelated baseline duplicate multiplicity during reconciliation. Never drop key components, deduplicate the baseline or invent an identifier to force creation.

The create contract is source-mapped and regression-tested; that does not establish target reference eligibility or native import success. Before preview, prove the exact current owner/PTP, application/event/mode and every requested reference code, use a fresh genuine same-target baseline/template pair, and validate the exact package. Mandatory controls without entity defaults require explicit user values or a confirmed proposed design. Do not copy another setup's controls. System-managed audit cells remain blank; framework-populated values require post-import verification.

The adapter copies native baseline metadata byte-for-byte and emits only requested create/update rows using all 56 template headers. Explicit trailing blanks are retained. Exclusive descriptor-relative output publication rejects existing files, links, redirected parents and input/output aliases; failed validation cannot overwrite inputs. Do not add direct HTTP, SQL, shell-selected helpers or authentication code to the task runtime.

E2E cleanup/retention decisions belong to the test campaign, not ordinary create/update semantics. Offline readiness is distinct from live campaign readiness. A case passes live only after approved import diagnostics and fresh-export verification. Repository contribution and merge approval remain separate.

## Verified scope and limitations

The adapter supports offline create/update normalization, package construction,
semantic validation, determinism and persisted-state reconciliation. Historical
native verification covers bounded BU/LE creates, selected STCC/regime-determination
and rounding updates, combined controls, WHT and EBS-mapped scenarios. The
[47-case inventory](references/test-cases.md) distinguishes live persisted,
read-only, offline/mocked and expected-rejection evidence. These are historical
results, not fresh verification of a new target or request.

- The full 39-field update set is source-supported, not wholly live certified.
  One 56-field AR scenario does not certify every application, optional
  reference, default, date, context/enabled or rounding boundary.
- Owner/PTP uniqueness, dependency aggregation and provider-scope gates have
  offline prevention evidence; this does not prove every native gate or fault.
  Require fresh exact-owner evidence and reject all-type PTP ambiguity.
- Failure/recovery, successful-but-skipped rows, copy mode and rollback lack
  comprehensive native fault execution. Native rollback remains unverified;
  no automatic retry, repair, deletion or key change is supported.
- Provider inheritance/global alternatives and external provider runtime
  connectivity are outside the verified exact-owner route. Preserve COTO-19's
  historical disposition. Prior accepted unresolved associations are not repaired
  by this skill, and a proposed native patch is not proof of target deployment.

Detailed historical summaries and receipt digests are retained as project/MR
review attachments rather than runtime resources. A digest identifies an original;
it is not a server attestation. The skill and synthetic offline tests do not depend
on those private attachments. For every new implementation, obtain fresh supported
references and genuine exact-task baseline/template evidence, complete dependency
and exact-candidate validation, obtain design confirmation where required and
separate native import approval, submit once, then reconcile fresh persisted state
and unrelated-data preservation. Historical approvals are never reusable.

Reproduce task checks from the repository root with
`python3 -B -m unittest discover -s pillars/erp/financials/transaction-tax/manage-configuration-owner-tax-options/tests -v`.
Core session checks, when affected, run from `core/data-loader` with
`python3 -B -m unittest discover -s tests -p test_load_session.py -v`.
Manifest, rule-registry and offline task-route checks complement these tests;
none substitutes for native import diagnostics or persisted-state verification.

## Offline request inspection

Use scripts/validate_request.py --request <normalized-request.json> [--baseline <fresh-export.csv>] for deterministic schema/date, registered native pure predicates and typed-key comparison. Request shape is taskCode, environment, optional operation (create by default for backwards-compatible inspection; update requires a baseline), and rows (objects using exact CSV field names, text values and no audit fields). It writes only JSON to stdout, never files or Fusion state. PASS_OFFLINE_CHECKS is not business/reference eligibility, baseline provenance, native validation or load approval. The helper always returns loadReady=false and submit=false because this inspection helper never authorizes an import. Refer to references/test-cases.md for the complete test inventory.

Native source validation is broader than the initial static draft: reject four-level rounding gaps, nonpositive amount tolerance, explicit-N override/tolerance conflicts, invalid WHT control combinations, mismatched application aliases and unsupported provider-calculation applications. The helper evaluates supplied values without silently applying defaults. Native importer first-match behavior and copy-mode prerequisite mutation are not adopted as safe skill behavior; prove unique matching existing PTPs before loading.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowExemptionsFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowManualLinRecalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowManualLinesFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowOffsetTaxCalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowOverrideFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ApplicationId, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::CtrlEffOvrdCalcLinesFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DefIntrcmpTrxBizCategory, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DefaultRoundingLevelCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DetFactorTemplCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EffectiveFrom, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EffectiveTo, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnabledFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnforceTaxFromAcctFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnforceTaxFromRefDocFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnterOvrdInclTaxLinesFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EntityCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EventClassCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ExmptnPtyBasisHier1Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ExmptnPtyBasisHier2Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::OffsetTaxBasisCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::PerfAddnlApplForImprtFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ProcessForApplicabilityFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RecordTypeCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier1Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier2Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier3Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier4Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxTolAmtRange, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxTolerance, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ApplicationShortName, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ApplicationId1, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::PartyName, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::PartyTypeCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowTaxParamExtnFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowUserApiExtnFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DefTaxPointBasis, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxVarianceCalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowRecCnsgnRcptFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::WhtCalcPointFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxAuthInvCreationPoint, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::WhtCashDiscountApplFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TrxTaxWhtApplicabilityFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::IndirectTaxOrWhtFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AcctRepTreatmentCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::InclusiveTreatmentCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::CalcVarianceFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnableInclTaxCalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::SrvcPrvdrName, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ServiceProviderName, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::UseRoundedAmtForConvFlag -->
<!-- fscr-update-fields: ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowExemptionsFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowManualLinRecalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowManualLinesFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowOffsetTaxCalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowOverrideFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::CtrlEffOvrdCalcLinesFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DefIntrcmpTrxBizCategory, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DefaultRoundingLevelCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DetFactorTemplCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EffectiveTo, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnforceTaxFromAcctFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnforceTaxFromRefDocFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnterOvrdInclTaxLinesFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ExmptnPtyBasisHier1Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ExmptnPtyBasisHier2Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::OffsetTaxBasisCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::PerfAddnlApplForImprtFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::ProcessForApplicabilityFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RecordTypeCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier1Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier2Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier3Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::RoundingLevelHier4Code, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxTolAmtRange, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxTolerance, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowTaxParamExtnFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowUserApiExtnFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::DefTaxPointBasis, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxVarianceCalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AllowRecCnsgnRcptFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::WhtCalcPointFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TaxAuthInvCreationPoint, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::WhtCashDiscountApplFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::TrxTaxWhtApplicabilityFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::AcctRepTreatmentCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::InclusiveTreatmentCode, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::CalcVarianceFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::EnableInclTaxCalcFlag, ZX_CONFIGURATION_OWNER_TAX_OPTIONS::UseRoundedAmtForConvFlag -->

## API/FSM-only reference validation

Validate user inputs only with supported read-only REST/BOSS APIs, fixed source-backed domains, and genuine FSM exports/import diagnostics. Do not open, inspect or display Fusion setup-page LOVs, dropdowns, search screens or validation screenshots. Historical UI evidence is provenance only and cannot satisfy a current reference check. Browser authentication remains permitted; it does not authorize UI reference validation. Never fall back to a page when an API is denied, incomplete or unavailable.

For WHT application/entity/event identity, follow [the API/FSM event contract](references/api-fsm-event-validation.md) and scripts/validate_event_reference.py. A general accounting-event API match alone does not establish WHT eligibility. Combine the exact REST finder result with the documented Payables WHT event domain and fresh exact-task FSM tax-mode corroboration. Missing or conflicting components block the affected candidate; no guessed BOSS path or implicit UI fallback. Native import remains separately approved and fresh-export reconciled.

## Mandatory native owner uniqueness check

Before package construction and the final Data Loader preview, follow [native owner uniqueness](references/native-owner-uniqueness.md) and run scripts/validate_owner_reference.py on fresh, complete, all-type target PartyId evidence. Independent BU/LE identity and the expected OU/FIRST_PARTY profile are still required. A type-filtered PTP lookup alone cannot prove uniqueness of the current native owner query. Cross-type or same-type ambiguity blocks the operation. No first-match choice, profile deletion, automatic retry, or owner-key repair is permitted. This check prevents an unsafe load; it does not repair existing Fusion rows or prove that a native product patch is deployed.

## Configuration owner identity mapping

`FirstPtyOrgId` is the resolved BU/LE `PartyTaxProfileId`, not the underlying BU ID, LE ID, or PartyId. A missing BU PTP handoff must create `PartyTypeCode=OU`; a missing LE PTP handoff must create `PartyTypeCode=FIRST_PARTY`. Reuse an existing matching profile, verify its stored type and profile ID after any creation, and repeat current owner/reference checks before resuming COTO. The native importer manages FirstPtyOrgId; retain the genuine 56-column CSV and do not add an identifier column or change an existing owner key.

## Baseline binding and renewed approval

Normalization binds the exact baseline archive SHA-256 into the blueprint and
design hash. Build, validation, determinism and reconciliation reject a different
baseline even when its schema and metadata match. Legacy blueprints are accepted
only when their explicit `resolvedScope.baselineSha256` matches; unbound inputs
must be normalized again. Conflicting or stale bindings cannot be silently rebased.

Before Data Loader preview, require a passing exact-package validation report and
retain its `approvalContextIssue` in the `ora_error_handling.md` Task Hook result's
`issues` array. This informational issue binds baseline, design and candidate
hashes into the central immutable preview without changing the native CSV/ZIP.
Missing or stale validation context blocks the handoff. When a selected baseline
changes, cancel the old pending session, refresh affected reference evidence,
normalize and validate again, then start a new session and obtain renewed
candidate-specific approval, even if the candidate bytes are unchanged.

The central session retains approved bytes and context in memory. It does not
reread edited disk files or independently query Fusion for concurrent changes.
Fresh target exports remain the workflow's responsibility; a disk edit must never
silently replace the captured approved input.

### Native package integrity (COTO-30)

Reject malformed CSV quoting with the strict CSV parser before reading field values. Designs must explicitly provide `resolvedScope.environment` from the selected target context. Normalize, build/validate and reconciliation compare the native package `ProcessEnv` with that selection (trimmed and case-insensitive; no alias inference). Missing selection or a different environment blocks processing. A self-consistent foreign template/baseline pair does not establish target identity.

Manifest generation applies the same environment check to native FSM CSV packages. This task's descriptor enables only `fsm-csv-zip`: use a genuine same-target Template Only ZIP with a fresh current-data export. CSV Template Reports remain source/reference evidence and are not accepted as executable template inputs by this task. `environment` retains the checked selected-context label; `nativeEnvironment` preserves the raw native value. A changed source, design or candidate requires revalidation and renewed preview/approval under the existing baseline-binding rule.

### Populated End Date is non-editable

For explicit updates, inspect the exact target in the bound baseline. If `EffectiveTo` is already populated, block any change or clear with `COTO_END_DATE_LOCKED`; an omitted or equivalent same-day value preserves the existing native value. A blank End Date may be populated under the existing date validations. Apply the same restriction to rollback preparation and do not offer an evidence override for this known restriction. Source: `SRC-USER-COTO-END-DATE-LOCK` (user-confirmed behavior; offline tests do not assert new live verification).

### Application aliases must match verified target mappings (COTO-34)

For any supplied nonblank `ApplicationShortName`, derive its mapping from the independently selected native target FSM baseline's populated `ApplicationId` / `ApplicationId1` / `ApplicationShortName` join. The baseline must match the selected environment and task/schema and remain hash-bound through validation/preview. Numeric ID spellings may be equivalent; short names must match exactly. Block disagreements (`COTO_APPLICATION_MAPPING_MISMATCH`), unknown mappings (`..._UNRESOLVED`), inconsistent/multiple mappings (`..._AMBIGUOUS`) or missing evidence (`..._REQUIRED`). A request-supplied mapping or assertion is not target evidence. Never infer a short name or hardcode test mappings.

For standalone inspection, pass the independently verified native export using `--application-baseline`; the inspection's row-list baseline alone does not prove mapping provenance. Package normalization/build/validation use their existing environment-checked bound baseline. Retain evidence receipts and refresh target evidence under the normal live workflow before approval; retained exports are appropriate for offline regression tests, not a new live verification. Update attempts to write joined aliases remain forbidden.

### Mandatory provider prerequisite gate

For every affected `ORA_PROVIDERCALCULATION` create/update, supply per-operation `resolvedScope.providerScopes` and `resolvedScope.providerEvidence` selections under [the provider evidence contract](references/provider-evidence-contract.md). The task-owned verifier checks current complete provider/owner evidence, active in-period scoped service evidence and exclusions. Normalize, build, validate and direct candidate preparation fail closed on missing, inactive, stale, changed, mismatched or out-of-scope proof. Ordinary prerequisite status labels and evidence overrides cannot bypass this gate. STCC and other unaffected operations retain their behavior.

Before load preview, execute `scripts/verify_coto_dependencies.py --baseline <current-native-COTO.zip> --blueprint <normalized-blueprint.json> --components <bound-other-dependency-results.json>`. Feed only this complete aggregate `ruleResult` to the exact planned dependency resource. The provider-only command emits a component result, never a whole-resource PASS. BLOCKED is non-overridable and means no preview/approval/import. For a passed candidate, also preserve the adapter’s complete `approvalContextIssue` unchanged. Its context now includes provider-evidence binding as well as baseline/design/candidate hashes. A changed source or selected context requires refreshed evidence, normalization, validation, cancellation of any old preview, and renewed approval. Never use the archived project-only COTO-40 checker as this production gate.

Receipt v1 verifies the selected **exact-owner service-evidence route**. It does not infer LE-to-BU inheritance, globally applicable service evidence, or require creation of a subscription merely to satisfy a test. Other applicability routes remain evidence-unresolved until an independently source-backed contract is provided. This is a verification boundary, not a statement that Oracle forbids those configurations. Native provider capability, overlap and import acceptance checks still apply; no fixture-derived provider-type allowlist is introduced. Source: `SRC-COTO-PROVIDER-SCOPE-GATE`.

### Mandatory existing-owner/PTP gate and dependency aggregation (COTO-44)

Every COTO create/update load requires per-operation `resolvedScope.ownerEvidence` under [the owner/dependency evidence contract](references/owner-evidence-contract.md). Draft normalization may identify missing evidence, but `ownerReadiness` is BLOCKED and no import candidate may pass build/final validation or direct preparation without fresh, context-bound proof of an already existing unique exact-type PTP. The gate reuses validate_owner_reference.py after independently binding exact owner name to BU ID or the LE’s underlying PartyId. firstPtyOrgId equals the verified PartyTaxProfileId, never a copied BU/LE/PartyId.

A missing PTP stops COTO. Propose the existing separately approved Party Tax Profile handoff, verify the resulting OU/FIRST_PARTY profile, refresh/revalidate COTO evidence and obtain a new COTO preview/approval. Do not dispatch PTP creation from this gate, infer permission from a COTO approval, enable copy mode as a workaround, or guess a server copy-mode parameter. Native copy-mode implementation is unchanged.

Only the complete `verify_coto_dependencies.py` aggregate may emit the dependency resource’s passed ruleResult. It computes owner and provider checks internally, requires every other declared dependency’s context/source-bound result, and preserves blockers. No caller component may override coded owner/provider checks. Pass the aggregate binding issue and final candidate approvalContextIssue unchanged to Task Hook. Changed selected sources/context invalidate old validation and require a new preview/approval. Old provider-only or unbound owner blueprints are not load-ready. Source: `SRC-COTO-OWNER-LOAD-BINDING`.

### Blank derived application aliases during reconciliation (COTO-28)

For COTO creates with explicit blank ApplicationShortName/ApplicationId1, keep the candidate cells blank. These are read-only joined references, so blank input does not request blank saved aliases. Reconciliation resolves both expected values exclusively from the bound pre-load target FSM baseline using the same schema/environment, consistent numeric ID and bidirectional unique short-name mapping rules as COTO-34. The fresh saved row cannot establish its own mapping; request-supplied dictionaries and generic status labels are not evidence. Missing, inconsistent or ambiguous target mapping and missing/wrong saved aliases fail.

Record raw requested/candidate/persisted values and COTO.DERIVED_APPLICATION_ALIAS.VERIFIED_TARGET proof with baseline hash and native environment for each accepted generated alias. Numeric alias spelling may be semantically equivalent; short names remain exact. Do not extend this rule to writable business blanks, nonblank alias requests, updates or tampered candidate values. Existing frozen blueprints/requirements remain usable for offline reconciliation without rewriting their original blank inputs. Source: SRC-COTO-BLANK-DERIVED-ALIASES.
