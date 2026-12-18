---
skill_id: "erp.financials.general-ledger.manage-historical-rates"
name: "Manage Historical Rates Setup Task Guidance"
description: "Prepares Historical Rates FBDI loads through registered Data Loader routing, delegates access readiness to existing FSCR skills, and reports unsupported target-duplicate and saved-rate checks without UI or database fallbacks."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_HISTORICAL_RATES"
task_name: "Manage Historical Rates"
parent_skill_id: "erp.financials.general-ledger"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FBDI"
businessObject: "Manage Historical Rates"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "access_readiness_evidence"
  - "capability_gap_report"
  - "fbdi_package_receipt"
  - "import_readiness_record"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.audit-setup"
  - "common.security-console.bulk-user-role-provisioning"
  - "erp.financials.general-ledger.manage-data-access-sets"
  - "erp.financials.users-and-security.manage-data-access-for-users"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-historical-rates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-historical-rates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/financials/general-ledger/manage-historical-rates/"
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
  - "Delegates declared reference and access reads to existing FSCR services."
  - "Delegates separately authorized prerequisite setup to owning skills and approved FBDI submission to core.data-loader."
required_privileges:
  - "Read privileges required by selected reference, role-membership, Data Access Set and audit checks."
  - "Registered Manage Historical Rates Data Loader access and applicable UCM, Run Book and import privileges."
---

# Manage Historical Rates Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Historical Rates` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_HISTORICAL_RATES`
- task_name: `Manage Historical Rates`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FBDI`
- businessObject: `Manage Historical Rates`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Generation Scope and Source Mapping

Use the General Ledger parent under ERP / Financials for functional-area scope
and this nested task for Historical Rates. Its six task-local resource files own
validation, references, defaults, dependencies, design and diagnostics. Other
setup tasks remain with their existing owners. The active Run Book and selected
Core contracts supply execution bindings; do not invent payload schemas,
workflow blueprints or alternate execution tools.

| Source | Authority and supported rules | Limits |
|---|---|---|
| Current Financials documentation | [26D landing](https://docs.oracle.com/en/cloud/saas/financials/26d/index.html) establishes the release reviewed for this update | Recheck release compatibility before changing a contract |
| Native FBDI source | [Import Historical Rates](https://docs.oracle.com/en/cloud/saas/financials/26d/oefbf/importhistoricalrates-3095.html) and the inspected 26D workbook identified in ora_input_validation.md: physical columns, required fields, enums, structural defaults and END | FSM setup exports are not Historical Rates data files; do not mix their schemas |
| Product processing | [Historical Rates import processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-historical-rates-import-data-is-processed.html): preparation, conditional audit prerequisite, processing and rejected-row cleanup | Product UI instructions are documentation only; runtime remains API-only |
| Interface Enterprise Data Model | [GL_HISTORICAL_RATES_INT, 26A](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/glhistoricalratesint-11511.html): interface lengths, tracking-key meaning and loader-managed columns | Older schema corroboration: exact table page not located in the current 26D book; does not override the 26D file contract or prove deployed metadata |
| Saved-state Enterprise Data Model | [GL_HISTORICAL_RATES, 25D](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/glhistoricalrates-18028.html): ledger/account relationships, rate versus amount and usage dimension in saved identity | Older base-table documentation; not the audit-table variant, a read service, SQL authority or an import-column list |
| Repository contracts | Selected auth, access, audit, reference and Data Loader owners linked below: target identity, approved prerequisite repair, publication, capture and approval | Follow their current public contracts; retain failed or unavailable evidence |
| Captured candidate | The source CSV/ZIP or explicitly mapped named values: authority for requested values, order and source-row positions | Local authority only for candidate shape/content, never for Fusion existence, permissions or validity |

The 26D FBDI topic was intermittently inaccessible during this review; the
previously inspected workbook hash and accessible current processing guide are
retained. Use best-practices material only when supplied and reviewed; generic
structure examples do not establish Historical Rates requirements. EDM explains schema meaning only: it does not authorize SQL/database logic or
prove that a UI label is an accepted import code. Use named ledgers and CSV
YES/NO only where the native file contract explicitly allows them.

## First-Attempt Import Readiness

Before preview, return a private machine-readable import_readiness_record using
the evidence fields in ora_error_handling.md. Expand all 44 physical positions,
list required files and absent XML requirements explicitly, and attach a source
receipt to every derived/defaulted value. Apply ora_defaulting_rules.md before
package generation. Missing business decisions and missing technical lookup
contracts are distinct blockers; neither is a reason to probe a live import.

For creation intent, apply the existence gate in the design rules. Without a
qualified exact-key baseline, Historical Rates creation/absence verification is
unsupported and the dependent create-only request stops. An explicitly accepted
INSERT/upsert is a separate operation intent, not an idempotent create claim.
Report optional unavailable target-read coverage separately from unresolved
required import values. A validation-ready record retains live approval as
pending; only Core's later authoritative approval permits upload/initiation.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Historical Rates` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Historical Rates`
- Task code: `GL_MANAGE_HISTORICAL_RATES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FBDI`
- Business Object: `Manage Historical Rates`

## CSV Export, Import, and Validation Workflow

The catalog supports FSM CSV export/import, and those flags remain unchanged.
This skill explicitly selects FBDI for Historical Rates data loads. An FSM
setup export is a different artifact; never relabel or submit it as the FBDI ZIP.
Route a separately requested setup export to `shared.setup-export.task-level-export`.

Use the registered FBDI business object **Manage Historical Rates**. Both
`BusObjFileDiscriminator` and `BusObjTopDiscriminator` must equal
`Manage Historical Rates`. The filename prefix is `GlHistoricalRatesInterface`, UCM account is
`fin/generalLedger/import`, and selected application/interface are General
Ledger (101) / Historical Conversion Rate (164). Registration is evidence of
configuration, not publication to a particular environment. Data Loader must
resolve the exact live discriminator, account and adapter ID before execution;
do not substitute the registration BO ID or assume interface 164 is the API's
`LoadAdapterInterfaceId`. `Historical Conversion Rate` names the underlying
Oracle interface (164), not an alternate accepted BO identity. If the target
exposes only a legacy-named registration, or several registrations match the
prefix, report a catalog/metadata mismatch and delegate publication/reconciliation
to its owning workflow; do not fall back, rename it or submit through another BO.
A registration identity change requires fresh live route validation and a fresh
Data Loader preview/approval; prior routing or approval evidence does not qualify
the newly named registration. The manifest `businessObject` declares the expected
BO identity; Data Loader still resolves the deployed record, filename routing and
adapter from live metadata. The declaration does not establish publication.

1. Read all six task-local `ora-resource/ora_*.md` files and the compiled
   `ora_rule_registry.json`. Apply structural defaults to new named-value
   candidates first, then validate input and follow the graph. Supplied CSV/ZIP
   bytes are never repaired in place.
2. Accept natural-language named values, a CSV, or a ZIP as preparation input.
   For a newly constructed package, resolve the required read-only target
   references, technical defaults and explicit business decisions first, through
   the declared owners. Record the pre-package readiness result; an unresolved
   required value blocks generation. Existing immutable inputs may be inspected
   without modifying them. After this preparation gate, produce `GlHistoricalRatesInterface.zip` containing only the root member
   `GlHistoricalRatesInterface.csv`, following the exact 44-column contract.
   Store newly generated source CSV/ZIP files inside the active project's
   `project/{project_id}/exports/financials/general-ledger/manage-historical-rates/`
   directory, using a new run subdirectory to preserve the native filenames and
   existing bytes. Resolve the project from its active Run Book binding; never
   publish under another project, outside `exports/`, through a symlink, or over
   an existing package. A supplied immutable file remains an input: never move,
   overwrite or repair it in place.
   Complete the access and recovery prerequisites below before upload. A ledger
   LOV match or accessible Data Loader collection alone is not import readiness.
3. Route validation, package handoff, upload, initiation, monitoring and
   troubleshooting through `core/data-loader`, including its Task Hook and
   Run Book binding. Use shared setup/reference validators for artifact review
   when applicable; they do not replace this task's rules.
4. Retain exact ledger/period scopes. The registered adapter derives required
   arguments `LEDGER_NAME` and `PERIOD_NAME`, executes sequentially and stops on
   error. Do not submit ESS or ERP Integrations directly from this skill.
   The separately declared read-only diagnostic download in the reference rules
   does not authorize submission, reprocessing or purge operations.
5. Establish INSERT/upsert and explicit DELETE intent during input preparation.
   Retain operation details, counts, scopes, target, options and fingerprint in
   the session's bound internal evidence. Render Data Loader's approval Markdown
   verbatim, without adding these internal details or another approval question.
   Its single authoritative approval gate controls upload/initiation; validation
   success does not mean approval or import success. Before handoff, reopen each
   newly generated ZIP, reparse its root CSV and compare every field and row
   against the captured candidate order. Retain source-row positions, row/column
   counts, member name and independently calculated CSV/ZIP SHA-256 in a private
   project receipt. Use Core's public session `nativeSources` event to compare
   the captured CSV rows and fields with the candidate; also confirm the selected
   target and task. Stop on a mismatch or a missing required comparison. Core
   owns its captured-ZIP integrity and approval fingerprint internally; never
   import private helpers or extract/persist its private session state or hashes.
   These preparation checks do not replace Core validation or approval and do
   not authorize an upload.
6. Return Data Loader's accepted-initiation response immediately and do not poll.
   On a later explicit status request, use its status workflow and preserve its
   required presentation. Claim completed application success only from terminal
   process evidence and reconciled loaded/failed/pending counts. Preserve partial
   results and diagnostic gaps; do not resubmit uncertain or partial results.

`INSERT` can update an existing historical rate with the same ledger, segment
vector, accounting period and target currency. `DELETE` is supported only when
explicitly requested and bound to the session approved through Data Loader. Do not infer either
action, a numeric value, value type, target currency or roll-forward choice.

## Documentation and Readiness

The CSV contract was checked against Oracle's 26D template, including its header
comments and statically inspected validation/CSV-generation macros; macros were
not executed. See `ora-resource/ora_input_validation.md` for sources and hash.
Normal handling uses these local resources and `core.data-loader`; consult
current Oracle documentation when a required fact is missing or release
compatibility changes. Unknown registration or required reference evidence blocks
the affected operation rather than authorizing guessed calls. DFF validation is
conditional: check supplied DFF values and known target requirements. When all
six DFF fields are blank and no applicable required-field rule is known, record
DFF validation as not applicable; do not require a DFF setup export merely to
prove that no custom requirement exists. This does not certify all target DFF
configuration or waive a known required field.

Historical Rates audit readiness applies to updates/deletes when application
auditing is enabled. An INSERT with a current, exact-key absence baseline in the
same target is a new-record test; do not require Historical Rates auditing solely
for that proven-new row. An existing or unverified key remains a possible upsert
and retains the conditional audit check. Never label INSERT as create-only.

This assisted skill evaluates task rules and delegates execution. It introduces
no standalone transport or row-validator script. Apply the source rules to the
captured candidate; compiled registry readiness alone is not data validation.

## API-Only Prerequisites and Setup

Use Oracle REST APIs through the selected core services and the owning FSCR
skills below. Never navigate Fusion UI, automate a browser/DOM, use Excel/ADFdi,
connect through JDBC/SQL, or run database queries as an execution or verification
fallback. Core OAuth may require the user to complete interactive login or
consent outside agent automation; state that authentication intervention and
resume only through the auth skill. Do not collect credentials in task artifacts.

Resolve missing prerequisites before upload. Read and follow each selected
owner's current contract instead of copying its API, package or approval logic.

| Need | Owning skill | Required handoff/evidence |
|---|---|---|
| Authentication and importing identity | [Fusion OAuth Authentication](../../../../../core/auth/fusion-oauth-authentication/SKILL.md) | Preserve the selected environment/profile and evidence identifying the importing principal; never assume the browser user or a different environment's account is the importer. If the declared core route cannot establish the identity, report that gap. |
| User, role membership and active data grant | [Manage Data Access for Users](../../users-and-security/manage-data-access-for-users/SKILL.md) | Delegate declared user/role/membership lookups and finder-bound, fully paged assignment reads. Bind the importing user, eligible role, Data access set context and exact set value. Recommend existing eligible roles when selection is delegated; do not silently provision another role. |
| Ledger coverage and read/write scope | [Manage Data Access Sets](../manage-data-access-sets/SKILL.md) | Require current saved and effective access evidence for each resolved ledger, including normalized restrictions and write privilege. A same-named set, read-only grant or ledger LOV match is insufficient. Check all member ledgers to prevent scope expansion. |
| Missing job-role membership | [Bulk User Role Provisioning](../../../../common/security-console/bulk-user-role-provisioning/SKILL.md) | Only when authorized, delegate the exact role assignment through live User/UserRole metadata, Data Loader and the owner's required synchronization follow-up. An unreadable template is an explicit environment blocker, not permission for UI or an unqualified SCIM write. |
| Missing/narrower set or user grant | The DAS and MDA owners above | Delegate a separately scoped set creation and grant through their FSM/registered REST Data Loader workflows. Preserve their task contexts, method selection, membership checks and immutable approvals. Historical Rates preparation does not itself change security. |
| Conditional Historical Rates auditing | [Audit Setup](../../../../../core/fusion-api/audit-setup/SKILL.md) | Discover and check the exact target object through the owner. An authorized repair uses only its supported API contract and semantic state readback. HTTP 200, CLI exit 0, WARNING or an auditable-field inventory does not establish enabled auditing. |

If an API cannot enable/verify the required object, or the owner declares a
control or field-state inspection manual-only, name the gap and required
administrator intervention. Do not perform that UI step. Keep the original
failure and any explicit waiver visible; a waiver does not make a Fusion
prerequisite satisfied or guarantee server acceptance. Revalidate repaired
prerequisites before a fresh Data Loader preview. Unknown identity, membership,
access or required audit state blocks dependent execution unless handled by
core's explicit task-waiver contract; never record an unknown state as passed.

## Duplicate Coverage, Retry and Saved-Value Verification

Oracle's 26D [REST endpoint catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html)
and [Financials SOAP guide](https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/index.html)
do not document a saved General Ledger Historical Rates fetch operation.
The [Historical Rates guide](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/period-close-components.html)
documents spreadsheet viewing, which this skill does not execute. The registered
FBDI BO is an import route; registration does not create a query API.

Before preview, report the following coverage separately in the project evidence
and explain unsupported requested checks to the user. Do not add a second
approval question or change core Data Loader's preview Markdown.

| Check | Current capability | Consequence |
|---|---|---|
| Repeated keys in the captured file | Supported by task input rules | Reject duplicates/conflicting actions; retain every physical segment slot. |
| Matching pending rows in the target interface | Unsupported by this skill's qualified APIs | Report NOT CHECKED and the collision risk. Reconcile prior loads in the same ledger/period through core Data Loader; an interface load followed by a skipped/unknown product result is not safe evidence for a new upload. |
| Existing saved rate / exact-key absence | No documented native Historical Rates read service | Report UNSUPPORTED, not absent. Block a create-only test until attributed exact-key evidence or a separately qualified executable FSCR read route is available. An ordinary explicitly accepted INSERT/upsert can proceed with this limitation disclosed and applicable audit checks satisfied. |
| Exact saved rate after import | Same native readback gap; inserts may have no audit event | Report import result separately from saved-value verification. An empty audit report, successful job, source CSV or interface count is not stored-value readback. |

Bind keys to target environment, ledger, all 30 physical segment slots, period
and target currency; retain CCID and usage dimension when supplied by qualified
saved-state evidence. Compare rates as exact decimals, not rounded display text.
Do not substitute daily currency rates for Historical Rates. A custom report or
extract is only usable when an explicitly selected executable repository skill
and qualified Historical Rates read contract exist; generic reporting guidance
alone does not provide one. Otherwise request attributed user/backend evidence
and report verification as unavailable. No UI or JDBC fallback is authorized.

On a later explicit status/results request, reconcile source rows, terminal
parent/product statuses, processed/deleted/rejected report totals and unprocessed
ledger scopes. Delegate status to core Data Loader. If its selected diagnostic
route omits product output, the reference rules declare a supplementary read-only
core REST download for that exact returned product request; it does not authorize
another job. Preserve all core FBDI result sections unchanged and add the product
interpretation and any retrieval gap separately.

For a failed or skipped load, inspect logs/output before proposing another upload.
Two duplicate-key rejections do not establish that the submitted file had two
rows. Distinguish source duplicates, earlier pending data and an existing saved
record; label unproven provenance as an inference. Oracle documents rejected-row
removal, but a skipped ledger or uncertain/partial outcome does not establish
cleanup. Do not purge or delete interface records, replay a load automatically,
or treat a newly packaged ZIP as proof that target staging is empty. Outstanding
or conflicting ledger/period work blocks the retry until the owning supported
recovery route or attributed reconciliation evidence resolves it. Coordinate
overlapping imports; a local sequencing decision is not a tenant-wide lock.

For every unsupported or failed required check, persist and explain the exact
stage/check, target and key, capability/status, evidence, affected outcome,
responsible owner and required user action. Stop only the dependent work;
continue safe independent preparation. Keep import success, saved-value verified,
and creation-versus-update verified as separate conclusions.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `access_readiness_evidence`
- `capability_gap_report`
- `fbdi_package_receipt`
- `import_readiness_record`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
