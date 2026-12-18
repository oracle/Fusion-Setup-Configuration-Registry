---
skill_id: "erp.financials.transaction-tax.manage-party-tax-profiles"
name: "Manage Party Tax Profiles Setup Task Guidance"
description: "Create and verify Business Unit and Legal Entity Party Tax Profiles through FSM and THIRD_PARTY/THIRD_PARTY_SITE profiles through REST Data Loader, with exact owner checks and creation verification."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ORA_ZX_MANAGE_PARTY_TAX_PROFILES"
task_name: "Manage Party Tax Profiles"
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
version: "0.5.36"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "delegation_preflight_receipt"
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
  - "core.data-loader.task-hook"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-party-tax-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-party-tax-profiles/current/"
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
  - "Offline helpers create private task artifacts in a new selected project run location; existing evidence is never overwritten."
  - "An approved live workflow delegates FSM or REST profile creation to core.data-loader and reads fresh verification evidence through the declared central services."
required_privileges:
  - "No Fusion privilege is required for offline preparation with supplied synthetic or authorized artifacts."
  - "Live export, lookup and import require the selected central workflow's Fusion task, data-access and API privileges; verify them before execution."
---

# Manage Party Tax Profiles Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Party Tax Profiles` under `Transaction Tax`.

## Setup Task Skill Contract

- task_code: `ORA_ZX_MANAGE_PARTY_TAX_PROFILES`
- task_name: `Manage Party Tax Profiles`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Party Tax Profiles` under `Transaction Tax`.

## Setup Task Metadata

- Task name: `Manage Party Tax Profiles`
- Task code: `ORA_ZX_MANAGE_PARTY_TAX_PROFILES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Party type and method selection

| Requested profile | Method | Required business identity |
|---|---|---|
| Business Unit / BU (OU discriminator) | FSM through core.data-loader | BuName and EnterpriseId |
| Legal Entity / LE (FIRST_PARTY discriminator) | FSM through core.data-loader | LegalEntityIdentifier |
| THIRD_PARTY | REST through core.data-loader | PartyNumber for an existing customer/supplier party |
| THIRD_PARTY_SITE | REST through core.data-loader | Exact TCA PartySiteNumber; independently verify its parent party |

For the two REST types, read [the third-party procedure](references/third-party-rest.md)
and [the machine-readable create contract](third-party-rest-contract.json). Use
`scripts/third_party_profile.py` for offline intake, supplied-evidence assessment,
exact loader-archive validation and readback reconciliation. Missing identity is
an intake question; EBS source-ID-only rows follow the mandatory request
below before mapping reuse. Otherwise reuse one verified mapping before asking. Names identify a
party only after unique resolution. Use [third-party name and role validation](references/third-party-name-validation.md) for customerAccountSitesLOV, suppliers and organization identity reads. Use the requested/verified customer or supplier role; if role is needed and unknown, ask whether the party is a customer, supplier or both. Automatically use one distinct exact party; ask the user to select among multiple parties. Canonical PartyNumber must be resolved before passing name-only input to the offline helper. A supplier site ID, account site ID, address,
LE identifier or parent PTP cannot substitute for a TCA party-site number.

Validate supplied third-party rounding, invoice-inclusive and Tax Classification Code inputs through [the third-party lookup contract](references/third-party-lookup-validation.md), including all three classification lookup types. Resolve canonical codes before offline helper intake; keep lookup validity separate from boolean/DAT formatting. Omitted settings remain unspecified.

For THIRD_PARTY_SITE PartyName and PartySiteName, apply [parent-scoped site REST validation](references/third-party-site-name-validation.md). Validate the parent first, resolve/check its exact named site through the organization Address child route when applicable, and retain canonical TCA PartySiteNumber before helper assessment. One exact parent-linked site is automatic; multiple require selection. Site names are validation context, not create keys.

For EBS THIRD_PARTY/SITE migrations, apply the REST reference's
**EBS limited migration policy** and the machine-readable contract's
`ebsMigrationPolicy`: preserve mapped source values, apply the standing eight
approved omissions without another omission prompt, derive role/site flags
through the service, and verify the actual loader flag encoding. Keep each
omission in the field-disposition report and exact-artifact preview. This
policy does not apply to BU/LE FSM settings or authorize submission.

The catalog's FSM default and blank businessObject remain unchanged. They do
not override this explicit per-type policy. `partyTaxProfiles` is a candidate
REST loader discriminator, not a claim of registration in every target. Require
current Data Loader registration, template, attributes and supported create
mapping before an executable load. The old FSM adapter and export-pair helper
remain BU/LE-only; do not add third-party registration CSVs to their package.
Mixed methods require separate artifacts and method-bound validation/approval.

## Identity intake and create-if-missing outcomes

### EBS source-ID-only migration intake

If an EBS migration row identifies its owner only by internal source IDs,
always ask the user for the corresponding business identifiers before
candidate preparation, even if an ID crosswalk or source lookup could
resolve it. Request a supplemental extract or explicit identifiers:

- THIRD_PARTY: party name and/or number; obtain the canonical target
  PartyNumber before REST creation.
- THIRD_PARTY_SITE: exact TCA PartySiteNumber plus parent party name
  and/or number; site name is optional supporting context. Verify the
  target site number and parent relationship before REST creation.
- BU: source BU name; retain BusinessGroupId for the existing enterprise
  crosswalk procedure.
- LE: LegalEntityIdentifier; a name alone follows unique-resolution intake.

Mark affected rows awaiting_input and retain their settings and source
IDs for traceability. Do not silently enrich an ID-only row into a ready
candidate, omit it, or treat source IDs as target IDs. An existing
crosswalk does not waive this initial request. After business identifiers
are supplied, reuse verified mappings normally and resolve any remaining
target ambiguity. This overrides only ID-only intake; it does not require
reconfirmation of unchanged EnterpriseId mappings or alter method routing.

The BU intake helper enforces this prerequisite: without `NAME`, `BU_NAME`,
or a unique source `NAME` in a user-supplied supplemental organization extract,
return `AWAITING_INPUT` and retain the source settings and IDs for review.
A target BU name or ID crosswalk alone cannot satisfy it. If any row still
needs its source BU name, emit no executable batch `design`; request the
missing identity and rerun intake after it is supplied.

Resolve required identity before starting a broad export or calling the adapter.
If only an LE name is supplied, reuse an applicable verified name-to-identifier
match when available; otherwise apply **Legal Entity REST preflight** to resolve it.
Use one exact match automatically; ask the user to select when multiple LEs match.
Ask for corrected identity/evidence only if resolution remains missing or conflicting. Missing user input is `awaiting_input`, not
a Fusion execution failure. Retain the request and resume after the answer.
When the user supplies an explicit identifier, preserve it literally and do not
ask for it again or require an additional name merely for adapter preflight.
A supplied identifier is an input; it is not proof that its owning LE exists.

Distinguish the owning Legal Entity from its Party Tax Profile:

- Owning LE exists and PTP exists: report already exists and skip without changes.
- Owning LE exists and PTP is verified absent: prepare the create-only package,
  validate it and proceed to Data Loader's exact-artifact approval. A missing
  PTP is the expected create case, not a missing prerequisite or an error.
- Owning LE is not found: ask the user to correct/select the LE identity; never
  create the owning party as part of this request.
- Existence cannot be determined: diagnose the failed/incomplete check and say
  what evidence is missing. Do not misreport this as a missing identifier,
  missing owning LE, or a verified absence of PTP.

A verified zero-row identifier-scoped FSM result is the expected create-if-missing
case. Follow **Verified zero-row LE creation** below when the server omits the
empty LE CSV. `TaxQuickSetupFlag` is a seeded task/UI mode parameter; its presence
alone is not an additional PTP row filter and must not block creation.

For BU settings, apply the [nullable Y/N flag rules](ora-resource/ora_input_validation.md#business-unit-nullable-flags) for legal entity tax subscription and legal entity withholding tax subscription. Omitted, JSON null, empty or whitespace-only BU subscription input remains NULL, represented by an empty CSV cell (and an empty string in the adapter blueprint). Preserve explicit Y/N. Never write literal NULL/None or substitute N. This is a package default; verify the persisted value because Fusion may apply its own defaults. Include the NULL defaults in the proposed design before create-support validation.

For BU and LE profiles, ignore the later-added gross-amount input (`TaxGrossNetFlag` / `TAX_GROSS_NET_FLAG`). Do not validate its value, default it, require create-support evidence for it or populate it in new import rows. Keep the original supplied value and this standing user omission policy in evidence. Preserve genuine FSM headers/metadata and existing target records; a genuine gross-amount column remains blank in newly prepared create rows. This rule does not change the third-party/site REST `TaxGrossNetFlagCode` contract. USER-BU-LE-IGNORE-GROSS-20261115.

## Business Unit REST preflight

Before preparing a missing BU profile, validate the owning BU through the read-only `finBusinessUnitsLOV` route in [business-unit-rest-validation.md](references/business-unit-rest-validation.md), using `core.fusion-api.rest-api-client` and the selected target. Match the requested `BuName` exactly to `BusinessUnitName` and retrieve all filtered pages. If exactly one distinct BU matches, automatically use that BU and its verified associated `EnterpriseId`, without asking for confirmation or manual enterprise entry. If multiple distinct BUs match, present their distinguishing identity/context details and ask the user to confirm the intended BU before preparing its candidate; then use that selected BU’s verified enterprise association. Retain the resolved `BusinessUnitId` as reference evidence only. Report activity/date observations; apply additional eligibility restrictions only when requested or source-backed. An existing profile already verified under the task's skip contract does not require a new create dependency check.

The REST response does not establish `EnterpriseId` or PTP existence. Independently verify the target enterprise against current same-target evidence or an applicable reviewed mapping; reuse unchanged verified mappings before asking. Never substitute `BusinessUnitId`, `LegalEntityId` or `PrimaryLedgerId` for `EnterpriseId`, infer profile absence from the BU response, or populate import-managed `PartyId`. Keep `BuName + EnterpriseId` and source-backed FSM owner resolution. Failed/forbidden/incomplete or ambiguous REST evidence blocks missing-profile preparation; do not bypass it with UI, an unreviewed API or an old export relabeled as fresh.

This v0.5.3 update selects a documented read-only preflight; target access/shape and exact BU results still need runtime verification. No live validation or Fusion change was performed by this skill edit. BU/LE creation and final verification continue through FSM export/import and core Data Loader.

For Receivables third-party registration assignment (LE), apply the [Y/N/NULL validation and N default](ora-resource/ora_input_validation.md#receivables-assignment-flag). Preserve explicit Y/N; default omitted, null or blank inputs to N before validation/package preparation.

For LE Rounding Rule, Rounding Level and Set Invoice Values as Tax Inclusive, validate input through [the LE lookup contract](references/legal-entity-lookup-validation.md): ZX_ROUNDING_RULE, ZX_ROUNDING_LEVEL and ZX_INCLUSIVE_TAX respectively. Resolve to canonical lookup codes and validate enabled/date/context applicability before candidate readiness.

Accept `EnterpriseId`/`enterpriseId` or `business_group_id`/`BUSINESS_GROUP_ID`/`BusinessGroupId` from verified **target Fusion BU evidence** as the enterprise value, normalizing the field name to FSM `EnterpriseId`. If both aliases are populated they must agree; otherwise block the conflicting identity. Preserve the value and target-BU/environment provenance. This alias rule does not turn an EBS source BusinessGroupId into a verified target enterprise; retain the source-to-target crosswalk requirement. No alias adds EnterpriseId to the finBusinessUnitsLOV response or resolves a value that was not supplied/retrieved.

## Legal Entity REST preflight

Before preparing a missing LE profile, validate the owner through `legalEntitiesLOV` as described in [legal-entity-rest-validation.md](references/legal-entity-rest-validation.md). Search by supplied LegalEntityIdentifier or exact Name, verify all supplied identity constraints and retrieve every filtered page. Automatically use a unique exact LE and its returned LegalEntityIdentifier; ask the user to select among multiple exact matches. Retain LegalEntityId, PartyId and effective dates as reference evidence. Keep FSM export-based PTP existence checks and LegalEntityIdentifier-based import resolution. Failed, forbidden, conflicting or incomplete reads block preparation. No live target verification is implied by this instruction update.

## Required execution route: FSM CSV export/import only

Use this route for Business Unit and Legal Entity creates, including single profiles and bulk migrations. THIRD_PARTY and THIRD_PARTY_SITE use the REST procedure above. Task code: `ORA_ZX_MANAGE_PARTY_TAX_PROFILES`; offering: Financials; functional area: Transaction Tax; catalog `dataloader_import_mode: FSM`.

1. Complete identity intake above, then begin with the active implementation workflow. Use applicable supplied exports through **Supplied data and template-report ZIPs** below, or obtain fresh current-data and template-only task CSV ZIP exports through `shared.setup-export.task-level-export`. Verify target environment, task identity, release, metadata, members, exact headers and export scope. UI search results are not an existence baseline.
2. Accept only Business Unit (`BU`) and Legal Entity (`LE`) creates. For BU, apply **Business Unit REST preflight**, then independently verify its `EnterpriseId`; identify the owning party using `BuName` plus `EnterpriseId`. For LE, apply **Legal Entity REST preflight** and use the resolved `LegalEntityIdentifier`. Compare the matching party identity against the current task export and any positive target evidence described below. Explicitly report existing profiles as **Already exists — skipped**, without changing them, and exclude them from the candidate. If current existence cannot be established, block creation.
3. If a party name has no match or multiple matches, block the affected row, present the available matches and action options, and ask the user to correct or select the exact owning-party identity, skip the row, or stop. Never choose an identifier automatically, create the prerequisite, or redirect to UI creation. Revalidate a corrected identity before preparing the row.
4. Read the task-local `ora-resource` rules. Normalize only supported inputs and build a create-only FSM CSV ZIP with `scripts/fsm_task_adapter.py`, using the matched schema and baseline. For a supplied data/report pair, pass its prepared runtime contract to every adapter and Task Hook check. Preserve exact headers and metadata; do not invent PartyId, audit values, subscription flags or unsupported settings. Validate the exact package through the shared setup/reference validators and `core.data-loader` Task Hook.
5. Use `core.data-loader` in FSM mode for the immutable preview, candidate-specific approval, upload and initiation. Recheck that requested profiles remain absent before submission; a changed candidate or relevant baseline requires revalidation and approval under that workflow. If all requested profiles already exist, report skips without a load. No task-local direct write endpoint is authorized.
6. Explicitly notify the user after verified upload success, distinguishing upload from import initiation and completion. Follow Data Loader's result-monitoring contract. When checking completion, inspect process and row warnings/errors and obtain a fresh same-task export for adapter reconciliation. Do not claim profile creation from upload, initiation, process completion or a UI row alone; verify requested profiles and preservation of the baseline from exported data.

Browser use, when selected by the active workflow, is limited to authentication, read-only inspection and FSM export/import controls. Never use the Party Tax Profiles application's Create, Edit, Save, Save and Close, or Save and Create Another actions to persist setup. Entering the application through Setup and Maintenance does not make an application save an FSM import.

For this BU/LE route, if required scoped export evidence, template validation, identity resolution, package preparation, approval, submission or reconciliation is unavailable or fails, stop at that stage and report the blocker and recovery action. Apply Scoped export readiness below when unrelated exported objects fail. There is no UI, alternate-loader, direct business-object REST or database-write fallback. Preserve partial results and do not retry a live import automatically.

## Supplied data and template-report ZIPs

When the user supplies a task data export and `CSVTemplateReport.zip`, use
`scripts/prepare_export_pair.py` and the [supplied-pair validation procedure](ora-resource/ora_input_validation.md#supplied-data-and-template-report-zips).
The report's `.xls` files are HTML column specifications, not import CSVs.
The helper checks them against genuine export headers and metadata, binds
previously unknown primitive types into a run-specific contract, and preserves
the original metadata bytes. It prepares a scoped baseline and a derived
header-only schema; neither source ZIP is edited. It does not determine absence
or widen supported create fields. Check scope and target existence before the
ordinary create-only adapter workflow. Keep tenant exports out of reusable skill
resources. Existing zero-row and partial-export paths below remain applicable.

## Verified zero-row LE creation

For a request to create an LE PTP if absent, accept an exact-identifier scoped
export/log that confirms zero LE profile rows as absence evidence, including
`COMPLETED_WARNINGS` when the LE object's only warning is:
`Column information was not available to generate the file ZX_LEGAL_ENTITY_TAX_PROFILE.csv.`
This is an empty-result packaging condition, not a missing PTP prerequisite.
Do not require an existing PTP row, an additional LE name, or a populated LE CSV
to create the first profile. Ask for an unresolved identifier before execution.

Use the offline task helper `scripts/prepare_le_create.py` with `--template`,
`--current`, `--process-log`, `--legal-entity-identifier`, `--environment` (the
actual ProcessEnv code), a new `--work-dir` and `--output` ZIP path. It verifies
matching task/environment/release, the returned exact identifier scope, matching
ESS request/log, zero processed/failed/warning detail rows, no failed objects,
and only the known empty-result warning for the LE object. Reject conflicting
positive profile evidence, unreviewed additional LE criteria, failed exports,
nonzero/contradictory counts and unrelated warnings on the required LE object.
Keep the raw export and log unchanged. The helper binds their hashes and the
identifier into its absence evidence and normalized blueprint.

The matched template supplies exact headers and unchanged import metadata; it
is schema evidence, never invented current data. The helper projects only the
task-owned BU/LE members and metadata into a schema package, represents the
verified empty logical baseline, then runs the task adapter's normalize/build/
validate pipeline. Its candidate has exactly one LE identifier row, zero BU
rows, blank system-managed fields, and no existing-row updates. Review and
retain the absence evidence with the candidate. Do not relabel a failed or
unscoped export as empty to use this path.

The source-backed FSM import resolver validates the owning LE identifier. If
it cannot resolve the owning LE, retain its row-level skip warning; do not
create the LE or retry automatically. Record this as deferred-to-import
reference validation, not as a backend existence check already performed.
Continue through Data Loader validation, Task Hook, immutable preview and its
candidate-specific approval. Do not ask the user to waive this normal zero-row
case. Recheck the same scoped absence before submission, and reconcile a fresh
same-task scoped export before claiming the PTP was created.

## Scoped export readiness

Require only the relevant profile data as the existence baseline; unrelated
objects in the task package are not create inputs. For an LE, pass
`--required-member ZX_LEGAL_ENTITY_TAX_PROFILE.csv` to the task exporter and
result-check helper; for a BU use `ZX_BUSINESS_UNIT_TAX_PROFILE.csv`. Require
both for mixed requests. Template, identity, exact headers/metadata and adapter
validation remain mandatory.

Use the shared export engine's automatic ProcessLog diagnosis when completion
has an unknown result status. Read the failed business objects and messages in
`ExportDiagnostics`; completion, ZIP download and detail-row processing counts
do not prove success. Compare the failed objects and member inventory with the
requested scope. A Legal Entity Tax Profile failure blocks LE creation. A missing LE member
requires the verified zero-row path above; it must not block a valid empty-result
create or be interpreted as empty without that evidence. Retain
the partial ZIP and log and request the nested Fusion validation details for
JBO-27023 or the reported error. A successful template supplies the schema; scoped export/log evidence establishes the empty baseline.

As in the existing BU migration rule, an unrelated LE failure need not invalidate
an independently complete BU member whose task identity, metadata, headers,
row counts and business-object completion are verified. Preserve the overall
export failure and the scoped validation evidence separately; this is not a
waiver of baseline or import validation. Unresolved scope, inconsistent counts
or a failure in the required object blocks candidate construction. The positive
existing-profile evidence rule below still permits a verified non-mutating skip.
Do not resubmit an export/import automatically or fall back to UI saves.

## Existing-profile evidence and reporting

For a create-if-missing request, distinguish existence of the owning party/site from existence of its Party Tax Profile. Resolve the target identity, then check for an associated target profile before including a row in any candidate. For an LE, match `LegalEntityIdentifier` to `XLE_ENTITY_PROFILES.LEGAL_ENTITY_IDENTIFIER`, resolve its target `PARTY_ID`, and match that ID to `ZX_PARTY_TAX_PROFILE.PARTY_ID`; an LE profile has `PARTY_TYPE_CODE=FIRST_PARTY`. Use the Fusion target IDs, never EBS IDs, for this comparison. A name can resolve an identifier only through one verified target match. For THIRD_PARTY/SITE use the declared complete REST GET with the exact type, party and site criteria. A site PTP's PartyId represents the TCA party-site ID; never compare it to the parent party ID. Do not require or create an unrequested parent PTP.

Use the current same-task FSM export for BU/LE and the declared REST lookup for THIRD_PARTY/SITE. Also evaluate supplied backend query results or other identity-matched evidence from a workflow-authorized read-only source. Confirm target environment, identity, party type and evidence currency; if environment or identity is unresolved, report the uncertainty and block creation. This evidence rule does not introduce a live database route. A positive matching target record establishes that the profile exists and can justify a non-mutating skip even when an unrelated or whole-object FSM export fails. A failed export, a missing CSV member alone, an empty UI search, or a creation-date-only listing cannot establish absence. A missing empty LE member accompanied by the verified zero-row evidence above is a supported create case. Conflicting or multiple profile matches require review before any write. Do not let a test exception accepting negative UI evidence erase positive backend evidence.

For every requested row, report its outcome explicitly. For an existing profile, say **Party Tax Profile already exists — skipped; no import or update required** and include the verified target name, LE identifier or BU identity, target party ID, profile ID, party type, creation date, last-update date, and evidence source/environment when available. Mark unavailable fields as unverified rather than inventing them; preserve displayed date/time-zone context. Return per-row results for a mixed batch. If every profile already exists, stop without constructing or submitting a load. Never submit an existing profile merely because its requested settings differ: that is an update outside this create-only request.

When inspecting an earlier load, distinguish processing success from persistence and row action. A processed count is not an inserted count. An older creation date with a last-update date in the import window is consistent with an existing-row update, not proof of a new create or of which fields changed. If a profile is found after submission but pre-import existence was unverified, report **Existing profile found; create not established**, retain the evidence, and do not automatically retry, restore or update it. Claim **Created and verified** only after establishing pre-import absence and verifying the persisted profile through the declared reconciliation route. When persistence cannot be verified, report **Creation unverified**.

## Creation outcome notifications

Treat an explicit request to notify if a requested PTP is not created, including
a recorded skill notification preference, as completion/error monitoring for
that task. Retain it with the requested party
identities, target environment and accepted Data Loader receipt. After the one
approved submission, use Data Loader's read-only monitoring contract without
another confirmation: at most 120 seconds by default, with waits no longer than
30 seconds. On terminal status, inspect the selected loader's row actions and warnings;
for FSM retain ProcessLog, and for REST retain the full Data Loader diagnostics
even when the package says Succeeded and reports zero failed objects. Package
processed/loaded counts are not inserted-profile counts.

Notify in the current chat as soon as a requested row is conclusively skipped
or rejected; do not delay that notification behind another export. Return a
per-profile outcome for mixed batches, including successful and unverified
rows. Use these evidence-based outcomes:

| Outcome | Required evidence |
|---|---|
| **Created and verified** | Pre-import absence, successful processing and matching persisted profile/settings in a fresh same-task FSM export or declared REST GET for the selected method. |
| **Already exists — skipped** | Verified existing target PTP; follow Existing-profile evidence and reporting. |
| **Not created — skipped** | A row-level skip, including an unresolved owning LE/BU dependency warning. |
| **Not created — failed** | A row-level rejection that establishes the requested row was not created. |
| **Not created — absent after import** | Terminal import plus valid fresh scoped export/REST readback confirming the requested PTP is absent. |
| **Creation unverified** | Submission accepted, but missing logs, inconclusive readback, pending status or a deadline prevents a verified outcome; state the actual import status separately. |

Report a pre-submission blocker as **Not submitted — blocked**, with its stage
and correction. For every noncreation/unverified outcome, name the requested
LE identifier, BU/enterprise or third-party/site number and target environment, explain the reason in
plain language, link the applicable diagnostic log and give the next action.
Include the request ID when useful to resume the same check. An unresolved LE
warning means Fusion could not resolve that identifier in this environment;
ask for a verified identifier/environment or prerequisite correction, without
claiming that the LE is absent from every environment. A generic warning alone
does not prove a skipped row: verify its action or report persistence unverified.

If supplied, current evidence from the same target database proves the owning
LE/BU exists while FSM emits its missing-prerequisite warning, classify the
outcome as **Not created — skipped; FSM owning-party resolver discrepancy**.
Retain the verified identifier, name and available target IDs; do not ask for a
different identifier or recommend importing the owning party solely because of
that warning. Compare the exact submitted identity with the source row and
confirm the party existed before the import. Investigate the deployed resolver,
alternate-key mapping and import-session visibility/context. The warning proves
a lookup returned no row, not that the base-table record is absent. Keep the
cause unconfirmed until supported by diagnostics; retain both evidence sources
and never retry automatically. Supplied SQL evidence does not add a live DB route.

For BU/LE verification, use a fresh same-task scoped export with a
300-second window and 10-second polling interval, preserving progress updates.
For THIRD_PARTY/SITE use the exact declared REST readback and compare every
requested setting, owner/site linkage and server-derived role/site flags.
If a deadline expires, notify the pending/unverified outcome and how to resume
checking the same request; never silently conclude success. Monitoring does not
authorize resubmission, prerequisite creation, a different target or a scheduled
background task. A changed candidate requires the normal validation/approval.

## EBS BU migration: source data and settings

The supplied EBS CSV is the authoritative source for requested profile settings. The target FSM export is an existence baseline and package contract, not a replacement for source data. Prepare a separate FSM import package from the EBS data; never ask the user to fill the exported baseline with the source row or silently reduce a migration to identity-only creation.

1. Read every source row and validate each supplied business setting independently of create support. Retain valid supplied values unchanged, including explicit `N` flags and `MIGRATED` record type; do not replace them with blanks or defaults. Retain invalid values in evidence with the exact validation finding, and block the affected design. Accept `PARTY_TYPE_CODE=OU` for the BU entity. Do not import EBS profile/party IDs, source audit values or version numbers. Nonblank program IDs or merge references require explicit reference/lifecycle review rather than silent exclusion.
2. For a source-ID-only row, first complete the mandatory business-identity request above; an organization map alone must not bypass it. After the user supplies business identifiers, resolve the EBS row using a supplied or available EBS organization mapping (`PARTY_ID` to `ORGANIZATION_ID`, then `NAME`), then verify one target `BuName` and `EnterpriseId`. A target mapping may select a different name only with recorded user direction. Never reuse an EBS business-group or party ID as a Fusion enterprise/party ID. No match or multiple matches requires user correction/selection, skip or stop.
3. Run the offline [EBS BU intake helper](scripts/ebs_bu_intake.py) with the source CSV, exact task template ZIP, reviewed target identity map and optional EBS organization map. It maps uppercase snake-case EBS names to unique normalized target template headers, accounts for every source column and retains all populated business settings in its staging report. Blank source values are omitted, not treated as requests to clear values. A mapping is structural evidence only; CSV header presence does not establish create support. The report separates `valueValidation` from `createSupport`: a valid input code is not proof of BU applicability, lookup membership or native import acceptance. Specific reviewed value domains take precedence over the generic BU flag input-code check; unresolved value validation remains deferred to task validation.
4. For the listed BU/LE flags, use the current default/omission contract and applicable value checks; source VO/EO review is developer diagnosis, not a prerequisite for each FSM load. For other populated settings, complete the documented create-support, applicability, dependency and reference checks. Report unresolved support separately from invalid values and retain source/release provenance. Do not change EBS data to hide an evidence gap.
5. When evidence confirms a setting, update the task's `createFields`, value/constraint contract and `fscr-create-fields` declarations consistently; update authoring source evidence to preserve it across regeneration. Re-run intake and the task adapter. Do not widen a create-field allowlist merely because the source/header contains the field. Without an explicit documented create-support basis, a valid value with read-only or unverified create support stays in the staged requested design and blocks an executable design; present the exact setting/value and missing evidence. Resolve support rather than omitting the value to pass validation. A matching source-defined default does not prove that Fusion will persist the value. Earlier package-specific omission approvals are historical and do not authorize omissions for a later retention request. Any subsequently requested scope change or task waiver must be explicit, recorded and processed through Data Loader.
6. After the helper is ready, compare the resolved target against a valid current scoped FSM baseline and skip an existing profile without changes. If log row counts contradict CSV contents, record an export-generation blocker; never populate the baseline from EBS or assume absence. An unrelated LE export error does not by itself invalidate an independently complete and validated BU member. Obtain BU evidence through the declared FSM route, with no application-page creation fallback.
7. For missing profiles, pass the source-derived design to `fsm_task_adapter.py normalize/build/validate`, preserving all reviewed settings. Keep only requested BU records in the import ZIP; no LE import is implied by a BU migration. Complete Data Loader Task Hook validation and exact-artifact approval before upload. Reconcile requested settings from fresh evidence, applying only the declared flag omission policy. Report accepted native blanks separately, keep both BU subscriptions strict and reject wrong nonblank values. Accepted omission does not prove full-value retention. Keep FSM artifact defects separate from independently supplied persisted-value evidence, and preserve the existing-profile skip boundary.

Helper usage (offline; no upload or Fusion mutation):

```text
python3 scripts/ebs_bu_intake.py --source <ebs.csv> --template <task-template.zip> --target-map <reviewed-target-map.json> --org-map <ebs-organizations.csv> --enterprise-map <reviewed-enterprise-map.json> --output <staging-report.json>
```

The target map is an object keyed by the source `PARTY_ID`; each value is a list of verified target matches with `BuName`, `EnterpriseId` (string) and `evidence`; EnterpriseId may be supplied by the reviewed enterprise crosswalk below. Exactly one complete resolved match is required per row. `--org-map` is optional when the source already names the BU or an explicit target mapping is supplied. `READY_FOR_TASK_VALIDATION` means the staged source is eligible for the remaining task validations, not that the profile is absent or a load is approved. `BLOCKED` reports contain retained source values and no executable design.

## Post-Create CSV Artifact

After an approved Party Tax Profile creation has completed and its persisted
state has been verified, generate one validated CSV artifact for that newly
created profile. This artifact is an implementation record; generating it does
not submit, import, or otherwise change Fusion data.

- For a Business Unit profile, use the exact `ZX_BUSINESS_UNIT_TAX_PROFILE.csv`
  member and header contract from the matched current/template FSM package.
- For a Legal Entity profile, use the exact
  `ZX_LEGAL_ENTITY_TAX_PROFILE.csv` member and header contract from the matched
  current/template FSM package.
- For a THIRD_PARTY/SITE profile, generate an implementation-record CSV from
  verified REST readback with explicit profile/type/party/site and requested
  setting columns. Label it a REST verification record, not an FSM import CSV.
- Serialize only the verified new profile record. For FSM preserve exact header order,
  field count, quoting, and explicit trailing blank fields. Do not manually
  retype headers or invent unspecified values.
- Run the selected method's record/header and party-type validations against the CSV
  before publishing it. If validation cannot be completed, retain the CSV as
  blocked and disclose the failed rule; do not describe it as import-ready.
- Write the artifact to the active workspace output directory and report its
  absolute file path. Do not create a ZIP unless separately requested and
  separately validated against the exact FSM package contract.

The profile boundary includes BU, LE, THIRD_PARTY and THIRD_PARTY_SITE.
Creation uses the selected approved FSM or REST Data Loader route above. CSV
artifact generation is not an alternative creation route; application UI saves
are prohibited. A validated pre-import archive remains mandatory, while a post-create
per-profile CSV is a separate implementation record.




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `validated_party_tax_profile_csv`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.transaction-tax` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_BUSINESS_UNIT_TAX_PROFILE::BuName, ZX_BUSINESS_UNIT_TAX_PROFILE::EnterpriseId, ZX_BUSINESS_UNIT_TAX_PROFILE::UseLeAsSubscriberFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::LegalEstablishmentFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::FirstPartyLeFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::RecordTypeCode, ZX_BUSINESS_UNIT_TAX_PROFILE::PartyTypeCode, ZX_BUSINESS_UNIT_TAX_PROFILE::WhtUseLeAsSubscriberFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SupplierFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::CustomerFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SiteFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::ProcessForApplicabilityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::InclusiveTaxFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::ReportingAuthorityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::CollectingAuthorityFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::SelfAssessFlag, ZX_BUSINESS_UNIT_TAX_PROFILE::AllowOffsetTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::LegalEntityIdentifier, ZX_LEGAL_ENTITY_TAX_PROFILE::CustomerTrnDefaultFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::PartyTypeCode, ZX_LEGAL_ENTITY_TAX_PROFILE::RoundingLevelCode, ZX_LEGAL_ENTITY_TAX_PROFILE::RoundingRuleCode, ZX_LEGAL_ENTITY_TAX_PROFILE::InclusiveTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::CollectingAuthorityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::CustomerFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::FirstPartyLeFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::LegalEstablishmentFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::ProcessForApplicabilityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::ReportingAuthorityFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SiteFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SupplierFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::SelfAssessFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::AllowOffsetTaxFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::UseLeAsSubscriberFlag, ZX_LEGAL_ENTITY_TAX_PROFILE::WhtUseLeAsSubscriberFlag -->

This task supports creation of BU/LE profiles through FSM and THIRD_PARTY/THIRD_PARTY_SITE profiles through REST Data Loader. It rejects other types and update, upsert, end-date or delete operations. All mutations remain in core.data-loader; no task-local direct Fusion or database executor is introduced. The fscr-create-fields annotations and e2e-adapter.json describe only the FSM members; the REST branch uses third-party-rest-contract.json.

- For `ZX_BUSINESS_UNIT_TAX_PROFILE`, the FSM import hook resolves `BuName` plus `EnterpriseId` through `BusinessUnitP.BuAltKeyByName` and writes the resolved `PartyId`.
- For `ZX_LEGAL_ENTITY_TAX_PROFILE`, the FSM import hook resolves `LegalEntityIdentifier` through `LegalEntityVO` alternate key and writes the resolved `PartyId`.
- An unresolved Business Unit or Legal Entity is a row-level skip: no Party Tax Profile is created, and the surfaced `MigratorRowStatus` warning is retained. Do not retry automatically or create the prerequisite.
- Route package construction, immutable preview, approval, and import through `core.data-loader`; this skill does not own a write endpoint.
- The reviewed REST create hook resolves THIRD_PARTY by PartyNumber and THIRD_PARTY_SITE by PartySiteNumber, rejects duplicates, and derives PartyId, CustomerFlag, SupplierFlag and SiteFlag. Require exact parent/site evidence and omit those derived values from input. See the REST reference for source versions and runtime metadata gates.

Sources: `SRC-CODE-BU-AMIMPL`, `SRC-CODE-LE-AMIMPL`, `SRC-CODE-BU-AMXML`, `SRC-CODE-LE-AMXML`, `SRC-CODE-BU-EO`, `SRC-CODE-LE-EO`, `SRC-FSM-PACKAGE`, plus the REST source IDs in [the third-party procedure](references/third-party-rest.md#evidence-and-release-boundary).

- USER-BU-LE-FLAG-DEFAULTS-OMISSIONS-20261117 defines the current BU/LE omitted-value defaults and accepted native flag blanks; supplied valid values remain in the candidate, and both BU subscription fields retain exact verification. See references/bu-le-fixed-create-flags.md.
- TASK-SEMANTIC-EXTENSION-V1 keeps the standard descriptor schema intact while the registered offline extension supplies nullable/default, lookup, create-context and omission semantics. Prepared runtime contracts retain their effective rules and source-extension digest; loading them does not apply newer policies.

## Map EBS BusinessGroupId to Fusion EnterpriseId

Perform this mapping automatically before requesting an EnterpriseId from the user. For a supplied target EnterpriseId, validate the value and its association with the resolved target BU; when both are verified and unambiguous, use it directly without another confirmation. Ask only when association evidence is missing, conflicting or ambiguous; existence of the enterprise alone does not validate the BU association. Read the source `BusinessGroupId` / `BUSINESS_GROUP_ID`, then reuse the reviewed crosswalk for the same source-system context and target environment at `project/{project_id}/decisions/ebs-enterprise-crosswalks/{environment}.json`. Pass its group-to-enterprise entries to `ebs_bu_intake.py --enterprise-map`. A single verified match fills FSM `EnterpriseId`; do not ask the user to reconfirm an unchanged, applicable mapping on every BU row. If no saved mapping exists, derive it from verified target BU enterprise evidence. Ask only when the mapping cannot be resolved or conflicts with current evidence.

Persist each newly verified mapping with source context, target environment, target EnterpriseId, provenance and verification date. Keep mappings for different source systems or target environments separate. The filename is not sufficient evidence: check the context recorded on each match before reuse. A previously confirmed 202-to-202 mapping is a reviewed crosswalk, not a general rule that all EBS and Fusion IDs are equal.

Resolve this cross-system identity before preparing a missing BU profile. EBS `BUSINESS_GROUP_ID`/`BusinessGroupId` identifies the source business group; the FSM BU profile uses the target `EnterpriseId`. Mapping a source ID to a target ID is not permission to copy the numeric value unchanged.

1. Read BusinessGroupId from the PTP source row when present. For a nameless/source-ID-only file, join `PARTY_ID` to the available EBS organization's `ORGANIZATION_ID`, and read its `NAME` and `BUSINESS_GROUP_ID`. A row/group disagreement or multiple group values blocks that row. Do not infer BusinessGroupId from PARTY_ID simply because sample values happen to coincide.
2. Verify the target BU by canonical name or a recorded user-approved rename, and obtain its target enterprise identity through the selected workflow's supported read-only evidence. In the reviewed Fusion BU VO, EnterpriseId represents `BUSINESS_GROUP_ID` in `FUN_ALL_BUSINESS_UNITS_V`. If a verified target BU mapping already has EnterpriseId, derive and retain the EBS-group-to-Fusion-enterprise crosswalk from that evidence.
3. Otherwise use `--enterprise-map` with a reviewed JSON object keyed by source BusinessGroupId. Each entry is a list of candidate matches containing target `EnterpriseId` (string) and `evidence`. Exactly one verified match may fill a missing target EnterpriseId. For example, synthetic `{"7":[{"EnterpriseId":"900","evidence":"verified target BU enterprise"}]}` maps source group7 to target enterprise900; it does not copy7. The BU target map must still independently identify the target BU and its evidence.
4. Require agreement between any already-resolved target BU EnterpriseId and the crosswalk. Missing/zero matches, multiple matches, conflicting BU enterprise or one source group mapping to different target enterprises blocks candidate construction. Show the available candidates and ask the user to select/correct a verified mapping, skip the row or stop. Never select the first match.
5. Record `sourceBusinessGroupId`, `targetEnterpriseId`, evidence and mapping method in the staging report. Serialize only the resolved target EnterpriseId into the FSM BU CSV. Use the resolved BU name/enterprise pair for the prerequisite and profile-existence checks; preserve source-group IDs in mapping evidence only. A crosswalk does not prove the BU/profile exists or waive settings validation, FSM baseline, Task Hook or import approval.

## BU party-type discriminator

Preserve EBS `PARTY_TYPE_CODE=OU` as FSM `PartyTypeCode=OU`. It is the fixed Business Unit discriminator, not a mutable setting. Serialize it explicitly: a blank FSM CSV value can suppress the EO default and fail target validation (observed import request176291). Require exactly OU for BU creates; reject blank or other party types before submission. For non-EBS BU creates, the adapter applies the source-backed OU create default. Do not apply OU to Legal Entity rows. Evidence: SRC-CODE-BU-EO (default OU), SRC-CODE-BU-VO, SRC-CODE-PTP-BASE-EO and live FSM import diagnostics.

## Developer QA evidence and delivery packaging

For developer tests, retain local results under noship/test-results/<run-id>/, supporting evidence under noship/evidence/<run-id>/, diagnostics under noship/diagnostics/<run-id>/ and exploratory work under noship/experiments/. These are local, non-shipping development artifacts. Create these folders as needed; noship/ is ignored by Git and excluded explicitly by .skill-package.json. Keep reusable tests, synthetic fixtures, scripts, catalogs and runtime validation contracts outside noship/ and versioned. Skill execution must not depend on a noship file. This does not require a development campaign during an ordinary implementation request.

Each test report records run/case IDs, actual environment or OFFLINE, skill version, source revision plus dirty/source-fingerprint evidence, input/candidate digests where applicable, actual versus expected outcomes, evidence links, diagnostics/process IDs when present, and follow-up. Assign PASS/FAIL/BLOCKED from actual evidence and identify SKIPPED/NOT_RUN separately. Offline tests, live lookups, submission, processing completion and persisted-state reconciliation are distinct results. Preserve unresolved issues; historical evidence is not a fresh pass. Keep credentials and token caches separate; use synthetic/redacted repository fixtures and retain protected source data only in its permitted local location.

Governed implementation artifacts, approvals and receipts remain in the selected project workspace under the existing workflow. Do not move or relabel them as development test results. Preserve the task's existing method selection, create-only/no-op behavior, exact-artifact approval and verification rules. Never run a live import solely to create QA evidence.

When the selected checkout provides the separately reviewed developer packaging
tool, run it from the transaction-tax directory:

```bash
python scripts/package_tax_skill.py --skill manage-party-tax-profiles --output /path/outside-the-skill/manage-party-tax-profiles.zip
```

Replace manage-party-tax-profiles with this skill's directory name. The tool reads .skill-package.json, includes only declared reusable root entries, and excludes noship, local results, generated reports, Mac/cache files, raw exports and credential files independently of .gitignore. It does not follow symlinks. Inspect the ZIP's generated package-contents.json and the packaging report, including file hashes, before delivery. The parent packaging tool is developer tooling, not a runtime dependency of the standalone skill. Preserve prior delivery archives under local noship/evidence/ before an intentional replacement. If the tool is unavailable, keep delivery as the reviewed repository contribution and defer ZIP packaging; do not silently include local evidence or introduce an unreviewed packaging implementation.

## BU withholding subscription create support

`WhtUseLeAsSubscriberFlag` is a source-backed BU create field. Apply the Y/N/NULL input policy with NULL for omitted/null/blank input; materialize NULL as an empty CSV cell, preserve explicit Y/N and compare fresh FSM readback. See [reviewed VO/entity/import evidence](references/bu-withholding-create-support.md). This does not permit any other withholding fields or direct REST BU creation. Source support is not a live-target acceptance result.

## LE Receivables assignment create support

`CustomerTrnDefaultFlag` is a source-backed LE create input; see [VO/entity/import evidence](references/le-receivables-assignment-create-support.md). Preserve explicit Y/N and apply the standing N default for omitted/null/blank input. The verified-zero-row LE helper accepts `--customer-trn-default-flag Y|N` and defaults to N. Keep the requested value in the final CSV and fresh readback; do not use a key-only helper that drops it. No BU or third-party field is enabled by this LE support.

## LE fixed discriminator create context

For LE creates, serialize `PartyTypeCode=FIRST_PARTY` explicitly under the [reviewed discriminator definitions and import path](references/le-discriminator-create-context.md). The specialized EO/VO mark it read-only: this is fixed create context, not a general editable field. The adapter supplies the value when omitted and rejects blank, NULL, OU and other codes. Do not repair an invalid explicit value silently or extend this exception to other read-only fields. Keep `CustomerTrnDefaultFlag` Y/N handling and its N default unchanged. Require native import diagnostics and fresh verification before claiming target acceptance.

For the verified-zero-row LE helper, use its saved `runtime-contract.json` for later adapter and Task Hook archive checks. The helper binds previously unknown primitive types from the genuine matched template, checks current/template metadata compatibility, preserves source bytes and recomputes the runtime schema fingerprint. It rejects known type/path/sequence drift rather than changing metadata or the canonical type declarations.

For persisted LE export reconciliation only, a wholly omitted `XmlAttributeTypeList` may be interpreted using the matched baseline schema. Record this omission and the reference digest, and keep raw metadata unchanged. Environment/release, headers, node path/sequence and attribute sets must match; provided or partial types must match exactly. BU type omissions and upload/candidate/baseline omissions retain strict validation. This readback exception does not authorize a schema edit or an import.


## LE rounding and invoice-inclusive create inputs

The reviewed [LE field bindings and setters](references/le-rounding-inclusive-create-support.md) permit RoundingLevelCode, RoundingRuleCode and InclusiveTaxFlag on LE creates. Preserve supplied canonical codes, materialize source-backed HEADER/NEAREST rounding defaults, and keep InclusiveTaxFlag unspecified when omitted/null/blank. Validate effective rounding values and any supplied inclusive code through the existing LE lookup contract before readiness. The zero-row helper accepts `--rounding-level-code`, `--rounding-rule-code`, and `--inclusive-tax-flag`; pass validated codes explicitly and use its saved runtime contract for later checks. Local preparation is not live lookup or import acceptance. Verify requested/defaulted values under the scoped flag omission policy; rounding remains strict.

## BU supplied-flag create support

Apply the [BU/LE flag default and omission policy](references/bu-le-fixed-create-flags.md) before every create. Use the table's BU N/Y/NULL defaults and NULL for all listed LE flags only when omitted/null/blank; preserve valid supplied values. NULL is an empty CSV cell, never literal NULL/None. FSM may omit the listed flags under the standing policy except BU UseLeAsSubscriberFlag and WhtUseLeAsSubscriberFlag, which remain exact-retention checks. Record accepted native blanks separately without claiming retention; wrong nonblank values, missing rows and broken evidence still fail. Keep unlisted LegalEstablishmentFlag/FirstPartyLeFlag fixed context, LE lookups/defaults, existing-profile skips, Task Hook, exact-package approval and THIRD_PARTY/SITE behavior unchanged.

## ADF insert-only field diagnosis

For BU/LE create-support questions or missing saved flags, apply [ADF insert-only attributes and retention diagnosis](references/bu-source-flags-create-support.md#adf-insert-only-attributes-and-retention-diagnosis). Distinguish read-only false, While New / while_insert and Always / true; an INSERT alone does not bypass ADF assignment restrictions. Review EO and VO together and trace CSV-to-XML-to-entity persistence before attributing the failure. While New or explicit fixed-flag initialization are proposed Fusion product changes, not changes made by this skill. Keep the existing create contract and approval boundaries.


## Registered task semantic extension

The generic e2e-adapter.json descriptor retains the standard FSM adapter schema.
Task-specific nullable defaults, source/create metadata, LE lookup constraints
and accepted FSM blank rules are in references/task-semantic-extension.json,
registered through semanticModel.extension. All standard adapter commands and
EBS/LE/export-pair helpers load the effective contract through
fsm_task_adapter._load_contract. Run the offline extension-check command to
inspect those effective rules; do not treat the generic JSON alone as the full
task rule set.

Run-specific runtime-contract.json files retain the effective rules and the
source-extension SHA-256. Reloading them does not apply newer source policies
or require a source-side file beside the immutable runtime snapshot. Genuine
headers/types and exact-package approval/verification boundaries are unchanged.

## Offline artifact preservation

Before preparation, validate all output paths against source inputs, prior
evidence and other outputs. Reject existing outputs and symlink aliases; never
overwrite a design, baseline ZIP, CSV source or previously approved artifact.
Use a new run directory for a revised candidate. The task helpers enforce
exclusive private output creation and bounded archive inspection; unsupported
safe-I/O platforms fail closed. Malformed nested inputs return controlled
validation failures. These offline protections do not authorize Fusion writes.

## Selected project and task-owned output controls

Select one existing implementation project through the active project workflow.
Pass its exact root as `--workspace-root` to this task's adapter, EBS intake,
export-pair and LE preparation helpers. Their existing task-owned output boundary,
exclusive creation, source preservation and symlink checks remain required.
Read external data only from explicitly supplied or selected source files.
Keep derived task artifacts and redirected stdout under the selected project;
never overwrite source data or earlier evidence.

Before a declared central handoff, run the offline [PTP delegation preflight](references/delegation-preflight.md) for its operation, selected sources, output destinations and reviewed public helper hash. A local pass is a preparation receipt only; it does not close provider, authentication or import-approval checks.

Exports, REST requests, Task Hook, Data Loader and authentication continue through
their declared central skills. Use the arguments actually supported by those
skills in the selected checkout; this contribution does not add arguments to
their CLIs. Verify declared project/output destinations before invoking them.
Do not claim that the task's local output checks confine files written by a
delegated service. When a selected workflow requires a central output-boundary
guarantee that its current interface cannot provide, block that operation and
refer the gap to the framework owners. Do not substitute a less constrained route.

## Central runtime and authentication contracts

Use a host-approved Python interpreter and reviewed repository checkout. Invoke
central services according to their own published runtime and authentication
contracts. Do not execute code from source CSVs, prepared runtime contracts,
Downloads, arbitrary repository roots, caller Python paths or user plugins.
Do not replace a required central launcher with a direct invocation.

Delegate login, identity verification, credential storage, cache selection and
cache refresh entirely to `core.auth.fusion-oauth-authentication`. This pillar
does not inspect tokens, implement OAuth, change real environment properties or
assert identity-pinned cache behavior on behalf of the central service. If the
requested workflow requires selected-principal proof that the available central
contract cannot establish, stop that operation and obtain framework-owner
guidance. A subject mismatch is never permission to switch accounts silently.

See [framework integration prerequisites](references/framework-integration-prerequisites.md)
for the central changes separated from MR 3190. Those proposals are not shipped
by this ERP-only contribution, copied into the pillar, or treated as already
available. Stronger runtime, identity and delegated workspace guarantees still
require central-team review and integration before they can be claimed or used.
The ordinary task semantics, local offline preparation, shared/core ownership,
exact-package approval and fresh-result verification remain unchanged.
