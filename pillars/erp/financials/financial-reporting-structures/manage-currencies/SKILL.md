---
skill_id: "erp.financials.financial-reporting-structures.manage-currencies"
name: "Manage Currencies Setup Task Guidance"
description: "Prepare Currency-type FSM setup with required code, name, territory and precision; default Enabled and ISO to Y while preserving explicit overrides."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "FND_MANAGE_CURRENCIES"
task_name: "Manage Currencies"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.1.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "currency_requests"
  - "active_project_runbook_binding"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "fsm_preparation_result"
  - "currency_verification_result"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-currencies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-currencies/current/"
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
  - "Reads territoriesLOV and currenciesLOV and exports the Manage Currencies FSM template/spec through the routed workflow."
  - "Prepares project artifacts; a later approved core.data-loader operation imports the retained immutable FSM artifact only after all readiness gates pass."
required_privileges:
  - "Manage Currencies task access and FSM CSV export/import privileges for the requested operation."
  - "Read territoriesLOV and currenciesLOV; FSM template export privileges, plus data export privileges only when current setup values are needed."
  - "Data Loader upload, initiation and status privileges with an active project Run Book when importing."
---

# Manage Currencies Setup Task Guidance

## Purpose and Scope

Prepare new monetary currencies for the Manage Currencies setup task under
Financial Reporting Structures. Use the parent
`erp.financials.financial-reporting-structures` for sequencing and scope decisions.
Reviewers: ERP Financials pillar lead, FSCR core reviewer and QA.

Support Type=Currency only. Currency Code, Currency Name, Issuing Territory
(name or code) and Precision are mandatory; all other base business inputs are
optional. The owning [default rules](ora-resource/ora_defaulting_rules.md) supply
CurrencyFlag=Y, EnabledFlag=Y, IsoFlag=Y and omitted ExtendedPrecision=5, preserving
supported explicit overrides and optional blanks. No additional confirmation
of these declared preparation defaults is needed.

Statistical Unit, Regional Information, Argentina/Russia contexts, flexfields,
exchange rates, ledger/reporting-currency setup, deletion and currency-code
renaming are out of scope. Report unsupported inputs rather than discarding
them. Never silently update existing records. Explicit updates remain blocked
until preservation, omission and explicit blank-clearing behavior are established.

## Rule Ownership and Read Order

The following resources are the executable task-rule authorities. This skill
owns routing and the CSV contract; the preparation reference owns artifact
handling. Do not evaluate descriptive mappings or examples as a second rule set.

1. [Input validation](ora-resource/ora_input_validation.md): required fields,
   accepted values, types, lengths and CSV shape.
2. [Defaults](ora-resource/ora_defaulting_rules.md): omitted versus explicit
   values, flags, Extended Precision and optional/audit blanks.
3. [Reference lookups](ora-resource/ora_reference_lookups.md): resolver inputs,
   exact requests, paging, matches and output mappings.
4. [Dependencies](ora-resource/ora_dependency_readiness.md): readiness evidence
   for territory, identity and the prepared package.
5. [Design enforcement](ora-resource/ora_design_enforcement.md): cross-field
   consistency, duplicate/no-op policy and operation-specific blockers.
6. [Error handling](ora-resource/ora_error_handling.md): diagnostics, disclosure
   and stop-before-retry behavior.

Follow the compiled [registry](ora-resource/ora_rule_registry.json), its start
node, prerequisites and outcome transitions. Structural readiness is not proof
of all-language absence or live import success.

## CSV and type contract

Retain this header and order, with standard CSV quoting (the exports quote every
header). This is a headered FSM format, not headerless positional FBDI:

```csv
CurrencyCode,Name,Description,EnabledFlag,StartDateActive,EndDateActive,IssuingTerritoryCode,Symbol,Precision,ExtendedPrecision,MinimumAccountableUnit,CurrencyFlag,IsoFlag,DeriveEffective,DeriveType,DeriveFactor,DigitalCurrencyCode,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin
```

The XML XmlAttributeTypeList is:

```text
string,string,string,string,date,date,string,string,int,int,decimal,string,string,date,string,decimal,int,string,dateTime,string,dateTime,string
```

Use the same-task metadata/template as the preparation authority. At runtime
validate target/task/release and header/type shape before preparing a scoped
package. Preserve the chosen original metadata bytes and member names through
the existing FSM preparation mechanism. A mismatch blocks rather than silently
adapting types. The FSM object short name does not populate the generator's REST
businessObject; that generated field intentionally remains empty.

## CSV Field Mapping

The full 22-column shape above remains mandatory even when a value is optional
or system-managed. This table maps business concepts to exported columns;
requiredness, validation, defaults and cross-field checks are owned by the
resources listed above.

| Business concept | CSV column(s) | Mapping/evidence boundary |
|---|---|---|
| Currency Code | CurrencyCode | User-supplied identity; no synthesized code |
| Currency Name | Name | User-supplied name in the applicable language context |
| Description | Description | Separate optional text, not an automatic copy of Name |
| Enabled | EnabledFlag | Enabled/disabled choice resolved by the default rules |
| Active dates | StartDateActive, EndDateActive | Date columns, not audit timestamps |
| Issuing Territory | IssuingTerritoryCode | Resolver's TerritoryCode, not its display name |
| Symbol | Symbol | Exact supplied Unicode text, not another currency's symbol |
| Precision and Extended Precision | Precision, ExtendedPrecision | Integer columns; zero, omitted and explicit blank remain distinct |
| Minimum Accountable Unit | MinimumAccountableUnit | Exact decimal denomination, not an inferred power of ten |
| Type and ISO Currency | CurrencyFlag, IsoFlag | Independent flags; supported type is Currency only |
| Euro derivation | DeriveEffective, DeriveType, DeriveFactor | DeriveEffective is a date; EMU/Euro derived and EURO/Euro currency are distinct choices; populated relationships require applicable target evidence |
| Numeric Currency Code | DigitalCurrencyCode | Integer numeric currency identifier, not a digital-asset flag; no forced text zero-padding |
| Audit history | CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin | System-managed columns; new-row input follows the blank-audit policy |

Reviewed table numeric precisions (Precision 1, ExtendedPrecision 2,
DigitalCurrencyCode 3) are database schema evidence, not UI widths or verified
target import ranges. Do not invent FSM numeric bounds from display width,
generate SQL, or add database-required fields outside the CSV as user inputs.

## Routed Preparation and Execution

1. Enter implementation requests through `router/implementation-router/SKILL.md`.
   Select project, environment, identity, effective task and canonical sequence.
   Use core authentication and REST services only at declared workflow steps.
2. Acquire or reuse a compatible same-target, same-release template/spec baseline
   through `shared.setup-export.task-level-export`, without `--data`.
   Follow [FSM package preparation](references/fsm-preparation-and-checks.md)
   for acquisition, compatibility and artifact handling. A full populated task
   export is unnecessary for ordinary creation. Request `--data` only when
   existing values are explicitly needed for fields absent from LOV or verification.
   Store exports under the selected project's `exports/` with their provenance.
3. Collect the mandatory inputs, preserve supplied/omitted/blank/zero intent,
   resolve territory and apply the owning default rules without reconfirming
   defaults. Use the existing shared validators and Data Loader Task Hook;
   read `core/data-loader/references/task-rule-registry-execution.md`.
   Require registry readiness `ready`; never auto-enable a readiness override.
4. Execute `check_currency_identity_conflicts` and the owning design rules.
   Check code and name independently through currenciesLOV using the documented
   all-rows resolver and complete paging; check batch duplicates too. Existing
   conflicts block create, and a no-op requires corroborated supplied-field
   equivalence before create defaults. Keep the target, language, finder and
   page evidence; never infer absence from an ordinary active/preferred LOV.
5. A draft CSV may precede target checks only while marked verification pending.
   After duplicate checks pass, prepare a separate requested-only native FSM ZIP
   from the compatible template and run `verify_currency_fsm_contract` against
   the actual prepared artifact. This is local package inspection, not a missing
   Fusion metadata API. Apply declared optional/audit blanks; ordinary creation
   requires no trial import or separate audit-contract service. Do not submit
   an unchecked draft or claim live acceptance from preparation.
6. Report mandatory and supplied choices, derived values/sources, defaults/sources,
   intentional blanks, conditional checks, conflict/coverage evidence, audit
   handling and remaining business/technical blockers in the preparation result.
   Register artifacts and runs through the declared project services.
7. Import only through `core.data-loader` in FSM mode. The calling workflow
   validates project/task/sequence context and the active Run Book binding.
   Follow the loader's persisted-preflight workflow: retain its final immutable
   upload artifact and preflight envelope, then complete Task Hook validation
   against that artifact before displaying the prescribed approval report.
   After approval, use the loader's approved-preflight route with the unchanged
   verified Task Hook envelope and exact retained artifact. Recheck artifact
   integrity, processing limits, environment and Run Book context; do not reopen
   original sources, regenerate the package or repeat business lookups. Changed
   artifact or target requires fresh validation and approval. Use the loader's
   approval protocol once; no alternative executor is selected by this skill.
8. Return accepted initiation immediately, separately from completion. Query status
   only when requested through the loader's status workflow. Authorized bounded
   verification uses 15-second intervals for at most 300 seconds. On timeout
   preserve the same request and next-check path; never resubmit. Retrieve
   ProcessLog/status diagnostics for failed jobs.
9. After confirmed success and authorized verification, obtain fresh same-task
   evidence through the routed export/read workflow. Compare every requested
   business field, including blanks, zeros, Unicode, flags, dates and derivation,
   within each source's field coverage. Verify unspecified records remain
   unchanged. Job success alone is not matching UI proof; disclose missing UI
   corroboration. Persist per-record created/no-op/failed/verification-pending
   results, evidence and errors, and log token usage under the manifest policy.

## Failure and Recovery

Preflight identity, privileges, catalog flags, source/destination paths, archive
safety, task contract and approval requirements. Reject traversal, symlink
escapes, unsafe members and overwrite conflicts. Follow
`governance/error-handling-guidelines.md` and the owning task error resource.

Only core authentication may refresh a rejected cached token once for safe
reads. Never automatically retry upload, import, POST/PATCH/DELETE or ESS.
No automatic rollback, deletion or endpoint/UI/SQL fallback is available.
Preserve partial success and an errors array; redact authentication material
and sensitive data.

The calling pillar workflow owns preparation/verification evidence under its
declared project paths and `state/runs/`. Data Loader retains its own output
contract and supported deliverables. Record status, stage, failure class,
environment, safe message, action, artifact references and external IDs.
Timeout diagnostics include operation, task, ProcessId/requestId, last status,
elapsed wait and the same-request next-check path. Reconcile before retry.

## Oracle Sources and Evidence Limits

These references retain the documentation evidence from the 2026-12-02 authoring
review; reorganizing them does not constitute a new release verification.
The original reference review verified the versions below where newer topic
equivalents were inaccessible or unverified. None alone establishes parity
with export release 11.13.27.04.0 or proves live currency import behavior.
Historical export observations and authoring provenance are development records;
they are not runtime target-state evidence.

| Source | Purpose | Limit |
|---|---|---|
| [Currency business object, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreCurrencySetup_Currency.html) | Field meanings, monetary/statistical flag, ISO choice and precision relationship | Extract view; no writable endpoint or complete existence guarantee |
| [Precision and denomination, 26C](https://docs.oracle.com/en/cloud/saas/financials/26c/fafcf/what-s-the-difference-between-precision-extended-precision-and.html) | Decimal places, extended precision relationship, denomination semantics | Not proof of FSM default/blank handling; newer counterpart unverified |
| [Considerations, 26C](https://docs.oracle.com/en/cloud/saas/financials/26c/fafcf/considerations-for-defining-currencies.html) | Identity, optional date boundaries and symbols | Not an FSM write contract; newer counterpart unverified |
| [Euro Currency Derivation, 26C](https://docs.oracle.com/en/cloud/saas/financials/26c/fafcf/euro-currency-derivation.html) | Euro versus national Euro-derived relationship, factor and starting date | Exact current task conditional requiredness remains unresolved; newer counterpart unverified |
| [Territories REST, unversioned documentation](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-territorieslov-get.html) | TerritoryCode/TerritoryShortName queryability, status fields and paging | Resource version 11.13.18.05; task-specific status eligibility and target availability require evidence |
| [FND_CURRENCIES_B, 26C](https://docs.oracle.com/en/cloud/saas/applications-common/26c/oedma/fndcurrenciesb-9793.html) | Types, lengths, non-null flags and numeric-code meaning | Corroboration only; newer release not verified; no SQL or extra CSV/user-input columns |
| [FND_CURRENCIES_TL, 26A](https://docs.oracle.com/en/cloud/saas/applications-common/26a/oedma/fndcurrenciestl-25457.html) | Name/description limits and language-aware name uniqueness context | Newer equivalent not verified; no proof of target language coverage |
| [currenciesLOV, 26D](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/fasrp/op-currencieslov-get.html) | CurrencyCodeAllRowsFinder, CurrencyCode/Name queries, paging and ordinary ActiveDate default | 27A equivalent inaccessible in the recorded check; current-language scope only; no writable endpoint |
| [FSM CSV packages, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html) | Template export, CSV/member preservation, seeded-data exclusion and result review | 27A equivalent inaccessible in the recorded check; generic guidance does not prove currency-specific audit assignment |

Export observations, reported UI behavior, public semantics and verified import
behavior remain distinct. A custom-currency positive lookup does not by itself
prove all-state or all-language coverage; require the declared all-rows paging
evidence at execution. Updates/explicit clearing, special EMU/EURO relationships,
disabled/obsolete territory eligibility, missing languages and release/UI parity
require evidence when applicable. These conditional limits do not make a full
FSM data export mandatory for basic new Currency creation.
