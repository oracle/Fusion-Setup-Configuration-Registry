---
skill_id: "erp.financials.transaction-tax"
name: "Transaction Tax Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Transaction Tax functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "transaction_tax_scope"
  - "transaction_tax_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_ZX_MANAGE_PARTY_TAX_PROFILES"
  - "ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS"
  - "ZX_MANAGE_COUNTRY_DEFAULT_CONTROLS"
  - "ZX_MANAGE_APPLICATION_TAX_OPTIONS"
  - "ZX_MANAGE_TAX_REGIMES"
  - "ZX_MANAGE_TAX_STATUSES"
  - "ZX_MANAGE_TAX_DETERMINING_FACTOR_SETS"
  - "ORA_ZX_MANAGE_TAX_FORMULAS"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges: []
---

# Transaction Tax Implementation Guidance

## Security and execution boundary

Apply this boundary to every nested task. Live lookups and loads require the
active routed project workflow; these scripts and references do not create an
alternate execution route. Pass the workflow-selected environment properties
explicitly to the shared REST, export and Data Loader clients. Preserve that
same environment, service scope and identity through authentication, pagination,
retries and verification; never fall back to a default profile after a failure.
Use the shared clients' authorized-origin and redirect checks, not raw HTTP calls.
Treat a request to act as a different Fusion user as an identity blocker until
the authentication workflow verifies that user; a matching environment and scope
alone do not establish a different account's identity.

The managed local cache reuses the current signed-in Fusion session for the
private OS user and selected issuer/client/service/scope; it is not a named
Fusion-account selector. Do not certify account switching or multiple Fusion
principals from that cache profile. A request for a specified different account
must remain blocked until the authentication workflow independently verifies
that identity. Keep this restricted single-session scope explicit in audits.

For BOSS metadata and prerequisite reads, follow the [existing common-core
client procedure](references/boss-read-workflow.md). Use its current public
request functions in one assisted read pass with one scoped bearer. Metadata
interpretation and complete paging belong to the assisted workflow; no absent
batch helper or automatic contract CLI mode is required.

Use Data Loader's session-bound preview and approval contract for every import.
Task guidance cannot suppress its required preview or replace its approval with
the initial create request. Only bypass phrases accepted by that contract apply;
after its approval, do not add a duplicate pillar approval.

Resolve inputs and durable outputs inside the selected project. Persist only
sanitized lookup receipts; consume REST responses in memory rather than using a
generic client's unrestricted output-file option. FSM exports must use an
explicit project ID and destination beneath that project's `exports/`, with
canonical containment, symlink and overwrite checks before dispatch. Pass only
the immutable validated candidate and selected Run Book binding to Data Loader.
Do not import private core helpers or load helper code from a caller-chosen root.

Local FSM ZIP readers accept only bounded UTF-8 CSV/setup-metadata XML archives;
reject executable/embedded documents, unsafe members and XML entity declarations
without extraction or execution.

## Task policy scope

The regime, status, formula and determining-factor-set preparation policies below apply to those four task families. Party Tax Profiles, Configuration Owner Tax Options, Country Default Controls and Application Tax Options follow their own nested contracts for ownership, defaults, operation support, exports and verification.

## Legal-entity business owner versus import encoding

Keep LE as the business owner and resolve its own FIRST_PARTY party tax profile.
For mapped FSM owner/subscriber/parent carriers, serialize FIRST_PARTY and retain
the resolved LegalEntityIdentifier; copy the same encoding to dotted parent keys.
Use the shared [owner mapping and preflight guard](ora-resource/ora_tax_identity_and_duplicate_validation.md#fsm-legal-entity-owner-encoding).
Do not replace unrelated LE codes or add owner fields to ownerless templates.
This rule does not enable any task that remains manual or lacks a mapped route.


## Configurable values and owner scope

Use the [shared subscription and rate policy](ora-resource/ora_tax_identity_and_duplicate_validation.md#subscription-owners-and-configurable-values).
Support GCO, BU/OU and LE subscriptions/content ownership with separate target
identity mappings. Historical test coverage does
not determine feature eligibility. The current target's schemas, identities,
subscription rules and import results remain authoritative for validation.

## Purpose

Route Financials Transaction Tax setup requests to the eight available nested task skills. Each task owns its business identities, prerequisites, defaults, operation support, preparation, validation and persisted-state reconciliation.

All BOSS Business Object lookups routed by this functional area use the shared
BOSS REST client and configured `boss_scope` OAuth flow. Do not use the token
relay or request its Keychain password fallback; see the task-specific lookup
contracts for the exact BOSS object, filters, and completeness checks.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs ordinary transaction tax create/update planning, baseline export, import sequencing, or validation checkpoints. Route every request to create, prepare, or update a tax status—including requests that specify a BU or ask for a BU-specific status—to the nested Manage Tax Statuses skill, which automatically resolves the BU EnterpriseId. Withholding tax remains outside this skill's scope.

## Catalog Metadata

- Pillar: `ERP`
- Offering placement: `Financials` (catalog offering code `XLE_FINANCIALS_JUR`)
- Functional area / Setup Object for this skill: `Transaction Tax` (`FIN_APPLICABILITY_ZX`)

## Setup Tasks

1. [Manage Tax Regimes](manage-tax-regimes/SKILL.md) (`ZX_MANAGE_TAX_REGIMES`)
2. [Manage Tax Statuses](manage-tax-statuses/SKILL.md) (`ZX_MANAGE_TAX_STATUSES`)
3. [Manage Tax Determining Factor Sets](manage-tax-determining-factor-sets/SKILL.md) (`ZX_MANAGE_TAX_DETERMINING_FACTOR_SETS`)
4. [Manage Tax Formulas](manage-tax-formulas/SKILL.md) (`ORA_ZX_MANAGE_TAX_FORMULAS`)

5. [Manage Party Tax Profiles](manage-party-tax-profiles/SKILL.md) (`ORA_ZX_MANAGE_PARTY_TAX_PROFILES`)
6. [Manage Configuration Owner Tax Options](manage-configuration-owner-tax-options/SKILL.md) (`ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS`)
7. [Manage Country Default Controls](manage-country-default-controls/SKILL.md) (`ZX_MANAGE_COUNTRY_DEFAULT_CONTROLS`)
8. [Manage Application Tax Options](manage-application-tax-options/SKILL.md) (`ZX_MANAGE_APPLICATION_TAX_OPTIONS`)

Party Tax Profiles uses its declared BU/LE FSM and third-party/site REST Data Loader routes. Configuration Owner Tax Options uses its source-backed create or explicit update contract. Country Default Controls and Application Tax Options are create-only. Use each task's existing/no-op, unsupported-operation, defaulting and verification policy; do not transfer defaults, owner mappings or export requirements between tasks.

Use the task-specific contracts for formulas and determining factor sets. The shared RecordTypeCode and export policies below apply to regimes and statuses.

## System-controlled `RecordTypeCode`

For Manage Tax Regimes and Manage Tax Statuses, whenever a task template contains a `RecordTypeCode` column, serialize `USER_DEFINED` on every applicable row. Ignore and overwrite any prompt, CSV, export, or other input value for this field on create and update rows. Record the overwrite in candidate diagnostics; do not ask the user to select or confirm it.

## Test artifact location

Keep standalone Transaction Tax test cases in their task folders under `noship/tests/`. Keep an end-to-end test that creates records across multiple Transaction Tax tasks together under `noship/tests/combined-tax-setup/<case_id>/`; retain every exact task ZIP and the related sanitized inputs, execution records, errors, and readback evidence under that combined case's run directory. A BU-scoped regime creation test must include the BU subscription rows in the regime package. Follow [`noship/TEST_ARTIFACT_POLICY.md`](noship/TEST_ARTIFACT_POLICY.md). This test-only location does not replace the active project workspace for non-test implementation artifacts.

## Missing setup codes and names

When a requested Regime or Tax Status lacks a required code, use confirmed context to propose an identifier and display name, and ask the user to confirm or edit the proposal. For a country-scoped regime, a readable proposal can follow `<COUNTRY_CODE>_Regime`; for a Tax Status, build a recognizable proposal from confirmed context. These are proposals, not Oracle-mandated formats: check task length, character, and uniqueness rules and never silently truncate or transform them. If context is insufficient, ask for the missing context and continue independent planning. Hold only the dependent identity lookup and package/import work until the proposed identifier is confirmed and passes task-specific validation. When a code is confirmed but its paired name is absent, apply the task's documented name default and preserve any explicit name. If the source CSV supplies a valid code/name, preserve it and do not ask for reconfirmation.

When an exact, complete parent lookup finds no matching required parent, ask about parent creation only if that separate operation is not already included in the request or source CSV. If creation is in scope, use the exact supplied parent values and route through its own skill; do not ask the user to repeat or reconfirm them. If the parent is omitted and creation is not yet authorized, propose a supported code/name and ask whether to include that separate parent creation. For regimes, when the code is omitted, present complete country candidates and ask which existing regime to use or whether to create one. When a code is supplied, preserve and validate that exact code; create it if the request includes creation, otherwise ask only whether to include the missing parent. Never substitute another country regime. For BU subscriptions, preserve each valid CSV-supplied option, flag, view, date, and other business value; ask only about a specific validation failure or a required value with no supported default or resolver. Do not treat an unavailable or incomplete lookup as evidence that a parent is absent. If the user approves separate parent creation, route it through its own released task skill, validate and verify it, then resume the child chain. If a required Tax is missing and its setup route is unavailable, report the missing prerequisite before preparing the Status. If the user declines, stop that branch. These prompts do not bypass required inputs, identity/duplicate checks, owner eligibility, Data Loader validation, or execution gates.

### Regime existence and country-based selection

Always verify a Tax Regime through the approved BOSS REST `taxRegimeDetail` view, never through a setup-task export. For a supplied code, perform a complete exact-code lookup and use its returned country and effective dates. When the code is omitted, discover and present complete country candidates and ask which one to use or whether to create a new regime. When the user or source CSV supplies a code and its exact lookup returns no match, preserve that code; create it if creation is included in the request, otherwise ask only whether to include the missing parent. Do not substitute a different country regime or ask the user to reconfirm a valid supplied code/name. Recheck the selected regime by exact code and record a matching `workflow_run_id` across its subscription and child identity receipts. For every create, use only the same-task template/spec export; derive rows from documented mappings, confirmed inputs, and approved lookup results. Never copy existing setup rows into a create candidate.

## Create versus update export policy

This rule applies to the Transaction Tax setup tasks included here: Regime and Tax Status. **Create obtains only the task template/spec ZIP.** Build values from the task's documented mapping, confirmed business inputs, and approved read-only identity or duplicate checks. No create, duplicate-check, child-row, or post-create preparation step may request a populated FSM setup-data export. A missing read-only duplicate contract blocks that create check; it does not authorize a data export.

**Update may obtain populated setup data solely to preserve the selected existing row's complete columns.** First resolve the exact target and prepare task-level export criteria for all supported identity filters below. Execute `--data` only when the task exporter confirms every criterion is accepted and the resulting package contains one exact target row. If any required filter cannot be expressed or the result contains zero/multiple target rows, stop. Preserve every non-target column and child row, changing only fields allowed by that task's update contract. A separate baseline/export request is outside a create/update operation and follows its own workflow.

| Update task | Required exact target filters before data export |
|---|---|
| Manage Tax Regimes | Regime code; country and owner/subscription key when the selected update concerns a scoped child row |
| Manage Tax Statuses | Regime code, Tax code, Status code, configuration owner, and effective row identity when needed |

For a missing regime in a BU-scoped tax request, create the regime and the requested BU's required usage/subscription/detail rows together in one coordinated Manage Tax Regimes package and Data Loader flow when that parent creation is within the requested operation. Resolve the exact BU identity from current same-task evidence. Preserve a valid CSV-supplied subscription option and its flags, views, dates, and details; use lookups to validate or interpret that option, not replace it with a recommended pattern or request confirmation. If the supplied option is invalid, unsupported, or incompatible with the requested BU scope, ask only for the required correction or scope decision. If an option is omitted, apply a documented default or ask for the missing required value. Do not create a regime-only parent and defer its requested BU subscription to a later load. After import, verify the exact regime and matching effective BU subscription before starting Tax. If the task mapping cannot create and verify both together, block and report that gap.

A BU or LE subscriber may have a Common Configuration (`GCO_ONLY`) option with a `NONE` detail view when those are the supplied valid subscription values. Preserve and map the subscriber row; the content-sharing option does not by itself prove that the subscription row is absent. Do not coerce it to Common Configuration with Party Overrides or reject it for lacking prior test coverage. Verify the exact subscriber, parent, bindings and dates. Separately, Common Configuration permits GCO-owned content only: if the same request also requires BU/LE-owned Tax content that the selected option disallows, report that specific ownership conflict and ask only for the required business correction. Subscription-row existence and content-owner eligibility are separate checks.

## Explicit CSV values and validation prompts

Treat every populated business-data cell in a user-provided CSV as an explicit user value. Preserve it in the corresponding task column, including identifiers, names, subscription options, flags, views, effective dates, language, and other supplied business fields. Do not replace it with a screenshot, default, recommendation, or value inferred from another field. Use lookups to validate or map target-owned identifiers; apply documented defaults only to blank or omitted cells. `RecordTypeCode` is the hard-coded exception described above.

Apply the repository's [configuration value precedence](../../../../governance/skill-design-standards.md) to every nested task: **supplied value → supported derivation from supplied inputs for a missing value → applicable fallback default**. A default is eligible only after both earlier sources are unavailable. Treat explicit `No`, `N`, `false`, and `0` as supplied values, and honor an explicit null/unset instruction subject to the operation's requirements. Record supplied/derived/defaulted provenance. A tested value or profile does not make a configurable field hard-coded or restrict valid source values. This order takes precedence over task wording that describes a fallback merely as a default for a blank cell. Keep system-controlled metadata and required target-ID resolution under their separate contracts.

A populated or validly derived value does not become invalid, blocked, or skippable solely because it differs from a default. Continue when it passes the actual input and operation checks. Keep an existing target value separate from the requested configuration: if they differ, preserve the requested value and resolve a supported update or report that precise execution gap. Do not substitute the existing value, invent an update route, or recreate the same object.

If an independent, specific validation demonstrates that a supplied value is unsupported or incompatible, report the exact task, row, field name, supplied value, validation evidence, and any proposed replacement. Ask whether to keep the supplied value when it is still supported, or explicitly override that named field and continue. Do not silently change it, present overriding as required without evidence, or make skipping the whole setup the default choice. Offer omission/skip only when the object or field is genuinely optional and the user chooses that disposition, or when no supported value can be used. Never silently coerce, discard, or substitute a supplied value. `RecordTypeCode` remains the system-controlled exception. When the operation/source already includes a parent/setup object, do not ask again whether to include it or request its values again.


## Inputs

- `implementation_objective`
- `project_context`
- `transaction_tax_scope`
- `transaction_tax_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

For the required user-facing outcome after any Transaction Tax import, follow
[Transaction Tax post-load result reporting](ora-resource/ora_transaction_tax_result_reporting.md).

Use the nested task skills for planning, sequencing, setup-data routing, and validation. Verify the exact Regime, Tax and owner/subscription prerequisites before preparing a Status. If Regime creation is authorized and requires a BU subscription, prepare them in one Manage Tax Regimes package and verify both before advancing. Validate route support, mappings and required inputs before the first Fusion write. Report any missing route or prerequisite together with the affected tasks. Track token usage for project artifacts and skill runs using the manifest policy.

### Coordinated import monitoring

After an accepted import, return the request identifiers to the parent workflow and use the same governed Run Book/Data Loader session to monitor completion. Advance a dependent step only after terminal success, row-error review and target-state verification. On a failure or timeout, stop the dependent steps and report the task, selected environment, request identifiers, last status, elapsed time and next authorized check. Use only documented deterministic defaults and pass supplied values and verified receipts across handoffs.

## Execution and Evidence Boundary

The active routed project workflow owns live execution. Preserve its selected environment, service scope, identity and project through lookups, authentication, paging, retries, import and verification. Use the task-declared public shared/core clients and approved-origin protections. Do not add a raw HTTP client, private core import, token relay, identity fallback or alternate mutation route.

A managed local cache is not proof of a requested different Fusion account. Keep that request blocked until the authentication workflow independently verifies the requested identity; task evidence or a matching environment alone is insufficient.

Follow each nested task's prerequisite and source-evidence gates. Its offline helper output is preparation evidence, not live authorization or a successful import. Delegate exact-artifact preview, approval and submission to the active Run Book/Data Loader contract. A prior request or approval for another artifact does not approve this candidate. Submit once, retain the same process identity and inspect the result before any retry decision. No unattended production execution is implied.

Resolve authorized source and destination paths inside the selected project. Apply canonical path, symlink, overwrite and immutable-artifact checks before dispatch. Keep source exports beneath the selected project's exports directory and sanitized decisions, diagnostics and reconciliation beneath its artifacts or state/runs directories. Never store credentials or token contents in repository or project files. Use the declared task preflight and reviewed public helper paths; these offline CLIs are not standalone filesystem sandboxes.

After an approved operation, verify the requested persisted business values and applicable companion state against fresh exact-task evidence, including unrelated-data preservation. Distinguish import acceptance, configured persistence and separate runtime/compiled state. Retain each task's documented source-supported versus live-verified scope and cleanup limitations.

## Failure and Recovery

Stop at the failing stage for missing/ambiguous task identity, prerequisites, unsupported operation, unsafe path, changed baseline, absent approval or unavailable public service contract. Classify and persist sanitized diagnostics with selected environment, task, stage, external request/process IDs when available, artifact references and next action. Preserve completed work. Do not switch environment, method or owner, invent a dependency, retry an uncertain write or weaken a nested task's gates to proceed.

## Outputs and Project Persistence

Return the selected task, local prerequisites, configuration guidance, validation checkpoints and any blocker. Persist durable plans, decisions, evidence and skill-run records using the declared project services and workspace locations. Record estimated token usage in the shared project token-usage log. This parent coordinates the local task handoff; it does not own an implementation program, transport, polling or loader framework.
