---
skill_id: "erp.financials.general-ledger.manage-data-access-sets"
name: "Manage Data Access Sets Setup Task Guidance"
description: "Creates and verifies explicit data access sets and requested ledger implicit definitions through minimal FSM CSV packages."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_DATA_ACCESS_SETS"
task_name: "Manage Data Access Sets"
parent_skill_id: "erp.financials.general-ledger"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "1.4.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "das_requests"
  - "current_reference_evidence"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "import_row_selection"
  - "validated_fsm_delta_package"
  - "import_and_verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-data-access-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-data-access-sets/current/"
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
    - "26D public guidance; qualify the selected environment using current FSM templates and metadata"
side_effects:
  - "Reads selected Fusion REST resources and creates FSM export processes through shared services."
  - "Creates approved DAS definitions and explicit assignment rows through core.data-loader FSM import."
  - "Fusion may submit accounting setup processing to flatten explicit assignments."
  - "Persists project artifacts and may refresh the approved external OAuth access-token cache."
required_privileges:
  - "Access to Manage Data Access Sets and selected reference-data reads"
  - "FSM task CSV export/import and Data Loader privileges for the selected task"
  - "BOSS ledger read privilege for completion and linked assignment verification through core.fusion-api.rest-api-client"
---

# Manage Data Access Sets

## Purpose

Create explicit data access sets from user-selected ledgers, restrictions and privileges. Use the separate implicit-for-ledger branch only when the user explicitly requests an implicit definition for a PRIMARY or SECONDARY ledger. The task is `GL_MANAGE_DATA_ACCESS_SETS`, under Financials / General Ledger, with `dataloader_import_mode: FSM`.

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Data Access Sets` under `General Ledger`.

## CSV Export, Import, and Validation Workflow

The catalog marks this task available with export/import and CSV export/import supported (`Y`). Its nested task structure uses `dataloader_import_mode: FSM` and an empty `businessObject`.

| Activity | Owning skill |
|---|---|
| Acquire the branch-selected package once; reuse its headers and metadata | `shared.setup-export.task-level-export` |
| Validate the setup package | `shared.validation.setup-data-validator` |
| Validate referenced setup data | `shared.validation.reference-data-validator` |
| Submit the FSM package | `core.data-loader` |

Pass task code `GL_MANAGE_DATA_ACCESS_SETS`, offering `Financials`, functional area `General Ledger` (`ORA_FIN_GENERAL_LEDGER`), and the selected project context. Follow the resource rules and workflow below before submission. REST lookups supply validation and derived values for the FSM package.

## Supported Outcomes

| Request | Behavior |
|---|---|
| Explicit full ledger | Create a named set with one or more compatible ledgers/ledger sets and explicit R/B access per assignment |
| Explicit primary balancing | Support all values, a single value, or a verified parent hierarchy node |
| Explicit management segment | Same assignment shapes, conditional on target M support and verified GL_MANAGEMENT metadata |
| Implicit for a ledger | Create the requested fixed ledger-derived definition; verify the terminal FSM import log and return with linkage/effective access pending |
| Validate or rerun | Compare exact existing semantics; return no-op when identical and conflict when different |
| Change/remove existing assignments | Outside this create contract; do not reinterpret create as update or deletion |

Definition setup does not assign a DAS to a user or role. No user/role grant or other security-control change is part of this task.

## Resource Read Order

Read the repository [task-node execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md), this manifest, the compiled registry and a ready planner result. Then load the reachable source rules in order:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
3. [Reference lookups](ora-resource/ora_reference_lookups.md)
4. [Defaulting](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Execution gates and errors](ora-resource/ora_error_handling.md)

Read [the exact REST and export contracts](ora-resource/ora_reference_lookups.md#runtime-rest-contracts) before any request. Task execution, lookup and verification use FSCR REST/FSM services only. Never use Fusion task UI, browser inspection, SQL, a database connection or manually copied screen values. Core OAuth login remains the authentication handoff only.

Use the canonical CSV field table in `ora-resource/ora_defaulting_rules.md` when building or inspecting a package. Live facts must come from the selected target. Reviewer: General Ledger setup and FSCR platform maintainers.

## Workflow

1. Enter through the implementation router and reuse the selected project, environment and active workflow. Complete identity, privileges, exact catalog and project checks. Authentication uses core auth and its approved cache outside the repository. Apply the selected project's Run Book readiness decision; a local plan is not an active Run Book.
2. Normalize user input and evaluate the task graph. Resolve exact ledger/CoA/calendar identities through the shared REST client. Acquire the current evidence required by the selected branch. Do not impose implicit PRIMARY/SECONDARY filtering on an explicit DAS.
3. Select one GL_MANAGE_DATA_ACCESS_SETS package source through the [existing-framework export procedure](ora-resource/ora_reference_lookups.md#task-export-receipts): use the shared task export's create-only helper, then the existing core REST client for the exact result and download. An implicit-only create uses a template-only export, as in `erp_demo`; a request containing explicit sets uses one populated export for explicit comparison and package headers. Reuse a matching successful source already acquired in this run; do not create both exports. Save it under the project's exports directory and verify terminal status, metadata and package shape.
4. Apply the branch-specific comparison in `compare_existing_das`. Explicit sets require current existing-state comparison. A fresh implicit create follows the Implicit Creation Contract below: null linkage and empty secured lookups are not blockers and are not claimed as global absence proof. Reconcile any accepted prior import before another submission; honor known matching or conflicting definitions.
5. Apply the New-Row-Only Import Contract below. Preserve exact headers/metadata, remove all source data rows locally and include only selected explicit-new groups or requested implicit definition rows. If all requests are verified existing matches, return NO_CHANGE without a ZIP or import. The packager performs no live lookup or approval.
6. Validate setup and reference data through the selected shared validators and run verify_new_das_rows_only against the final package. Record import_row_selection with included new groups, excluded identical groups, blockers and per-file row counts. Show the business scope, especially privileges/default ledger/restrictions, and resolve every blocker before capturing the final ZIP. Run the current task planner without a readiness override.
7. Hand the final immutable package and generated project task context to `core.data-loader`. Use the Task Hook, immutable-artifact preview and approval protocol declared by core.data-loader on this branch. The loader owns approval; do not add another confirmation for the same load. Rules evaluate captured content and cannot rewrite a captured FSM ZIP. Cancel and rebuild if any value changes.
8. A normal create request selects completion monitoring and verification through the core Data Loader status workflow, including dataset errors and FSM ProcessLog. Follow the accepted request through its terminal result with bounded waits. Only an explicitly initiation-only user request omits this follow-through. Never replay an uncertain import.
9. Apply `verify_das_result`. Explicit sets require saved header/child and effective-access evidence. Implicit creation uses `verify_implicit_import_log`: terminal successful business/detail objects, exact submitted definition count and zero failures/warnings. Persist `import_and_verification_result`, evidence and token usage. Implicit definition verification does not require a BOSS definition read or future ledger linkage.

## New-Row-Only Import Contract

Every create import contains **only the new rows being added**. For explicit creation, a populated export supplies comparison evidence; never
import its existing data along with new rows. Implicit-only creation uses a
header-only template package. Keep either source unchanged and prepare a
separate minimal import ZIP. Do not obtain another export solely for headers.

| Import member | Rows permitted |
|---|---|
| `GL_ACCESS_SET_DEF.csv` | One parent per explicit set verified new, or per requested eligible implicit target selected by the Implicit Creation Contract. Exclude unrelated and verified-identical existing parents. |
| `ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv` | Only the requested new assignments belonging to included new explicit parents, with exact parent-name linkage. Never carry over existing assignments or append children to an existing parent through this create workflow. |
| `ASM_SETUP_CSV_METADATA.xml` | Original metadata bytes from the selected populated export; preserve task, hierarchy, types and service contract. |

Keep both CSV members and their exact ordered headers even when one has no
data rows. A new implicit definition has a parent row and no manually authored
assignment rows; an implicit-only package therefore has a header-only child
CSV. New explicit assignments use the documented create status, and WHO and
unrequested DFF values remain empty.

Before capture, `verify_new_das_rows_only` compares the complete parent/child
row sets with the approved selection. Reject extra, duplicate, missing or
orphan rows, existing parent groups, and any attempted existing-definition
update. For mixed existing/new requests, omit only verified-identical groups
and import the complete new groups. A differing existing object remains a
conflict, not a row to silently discard. For explicit sets, unknown visibility
blocks creation. Implicit requests use the separate creation contract below;
their selection records requested creation, not a global absence assertion.

The Data Loader Task Hook repeats this check against its captured content.
If that content contains old or unintended rows, restart validation, regenerate
the new-row-only package from the preserved source export, and obtain a fresh preview through the loader.
Never edit a package after it has been captured for approval.

## Implicit Boundary

An implicit header import proves the definition load, not ledger linkage or effective assignments. Report `DEFINITION_CREATED_PENDING_ACCOUNTING_CONFIGURATION` when those remain pending. This task ends at DAS verification; ledger re-import and accounting-configuration submission are separate operations.

## Implicit Creation Contract

Follow the ledger-derived definition creation from `origin/erp_demo`. Resolve
each exact PRIMARY or SECONDARY ledger and its CoA/calendar fields, then build
one fixed F/Y/automatic parent row using the ledger name and default ledger.
Keep the assignment CSV header-only. A fresh implicit create does not require
proof of global name absence, a nonnull implicit link, completeFlag=true, or an
unlinked-definition lookup. These would block the setup this branch creates.

Record the selection as `implicit_create_requested`. Current positive evidence
of an identical definition is a no-op; a known conflicting definition blocks.
An accepted or uncertain earlier import must be reconciled by its same request
ID before creating another package. Never treat a missing receipt from the
first attempt as an accepted import, or an empty secured collection as proof
of absence. Explicit-create availability checks remain unchanged.

After the approved header-only import, `verify_implicit_import_log` requires
the terminal General Ledger Data Access Set business object and DataAccessSet
detail object to complete successfully, processed definitions to equal the
captured parent-row count, and failures/warnings to be zero. This import evidence
is sufficient for the definition result; save `verification_basis: fsm_import_log`
in `import_and_verification_result`, with exact ledger identities, the captured
package fingerprint, accepted request/process IDs, counts and log references.
It proves the requested definition load, not ledger linkage or effective access.

For an existing implicit definition, compare the fixed header identity,
CoA/calendar/type, F/Y/automatic flags and default ledger. System-generated
normalized/effective child assignments do not conflict with a header-only
creation request. Do not require an empty existing child set or CompleteFlag Y
merely to establish the definition prerequisite. A differing definition or
unresolved prior import still blocks. Record linkage/effective access separately.

The optional definition reads may corroborate an existing match. They are not
prerequisites for fresh implicit creation or the successful import-log return.
Do not stop the create path because a ledger link or secured collection is empty.

## Local Package Preparation

`scripts/build_das_package.py --source-export` takes the current branch-selected DAS package (template-only for implicit-only creation; populated for explicit comparison), a resolved JSON plan and a project output path. It discards original data rows, preserves headers/metadata, validates parent/child shape and writes only the requested delta. It performs no live operation or approval.

Read the normalized plan example below. Use `--dry-run` before writing. Never import a populated source unchanged or edit an approval-bound loader artifact. `--template` is an alias for the selected source package, not authorization for another export.

Package publication supports native Windows and POSIX hosts (including macOS).
POSIX pins directories with no-follow descriptors and creates mode-0600 files.
It verifies the created file's identity before reporting success. On a write or
identity-check failure it preserves any partial or complete file and returns
failure; it never unlinks an output pathname that another process could have
replaced. Inspect and identify the failed run's owned artifacts during controlled
recovery before removing them; preserve unrelated replacement files. A failed
publication is never ready for Data Loader capture or submission.
Windows opens and pins the initialized project and output directories with
non-reparse handles, without requesting directory-list access to unrelated
ancestors such as the user-profile directory. It verifies the final handle
paths before creation, before writing content and after writing. Junctions,
symbolic links, reserved/device/stream paths and overwrite races are rejected;
failed Windows writes are removed through the owned file handle.

Select an appropriately restricted project artifacts/exports parent that
already permits the preparation and intended Data Loader execution identities.
New Windows output directories and ZIPs inherit that approved parent's access;
the helper does not install a creator-only DACL, change existing ACLs or grant
additional readers. Do not place a Windows cross-context handoff beneath a
Python `TemporaryDirectory`/`mkdtemp` folder with creator-only permissions.
On POSIX, keep preparation and loader execution under the same authorized
user so the existing directory-0700/file-0600 policy remains usable.

Hand the exact returned output path to Core's normal capture/preflight. Its
readability check must succeed in the loader's process context before preview
and approval. A local read failure blocks handoff: correct the approved output
parent or run preparation in the intended loader context, then start fresh
validation. Never broaden ACLs, copy or alter an approval-bound package, or
change Core to work around permissions. The pillar helper's successful write
does not itself prove a different execution identity can read the result.
No additional Python package is required. UNC/device namespace outputs remain
unsupported. Offline tests include inherited Windows reader access, a separate
reader process, path swaps, exclusive creation and failure cleanup. macOS uses
the descriptor-based POSIX publisher; run the same test command on a Mac when
available. The portable cleanup-race regression also runs on Windows with real
fixture files and a POSIX directory-descriptor syscall shim. That shim checks
the production function's operation ordering and is not native POSIX evidence.

### Normalized package plan

The local packager accepts already resolved CSV values after the task rules have evaluated current evidence. It does not resolve names, verify privileges, inspect a database or approve an import. Preserve all business identifiers as strings. Omitted optional CSV columns become empty; required derived fields must be populated before the plan is captured.

`environment` is the physical Fusion environment in the source XML's
`ProcessEnv`, which can differ from the local authentication profile label.
Before using it, verify the completed export's saved process binding: its origin
must match the active project's Run Book server and selected REST base URL, and
its task, process ID and populated-data mode must match the requested export.
Record the profile label, origin, exact `ProcessEnv`, process ID and source ZIP
checksum as identity evidence. Then put that exact `ProcessEnv` in the package
plan. Do not infer it by stripping a profile suffix, change the XML, or relax the
packager's environment equality check. A different profile label alone is not a
different target; an unverified or inconsistent source binding blocks packaging.

Populate `sets` only with selected explicit-new groups or requested implicit
headers. Explicit creation first compares complete current setup evidence.
Implicit creation uses `implicit_create_requested` under the manifest contract;
it does not require a global absence proof or an existing ledger link. Reconcile
accepted prior imports and block known conflicts. Exclude verified-identical
sets entirely. Pass the branch-selected source as `--source-export`: template-only
for implicit-only creation, populated for explicit comparison. Preserve its
metadata and headers and never carry existing data rows into the import.

```json
{
  "environment": "example-test",
  "sets": [{
    "mode": "explicit",
    "header": {
      "Name": "Example Read Only",
      "SecuritySegmentCode": "F",
      "EnabledFlag": "Y",
      "PeriodSetName": "EXAMPLE_CAL",
      "AutomaticallyCreatedFlag": "N",
      "Description": "Example full-ledger read access",
      "DefaultLedgerName": "",
      "Name1": "",
      "StructureInstanceNumber": "12345",
      "StructureInstanceCode": "EXAMPLE_COA",
      "KeyFlexfieldCode": "GL#",
      "ApplicationShortName": "GL",
      "UserPeriodSetName": "Example Monthly Calendar"
    },
    "assignments": [{
      "GL_ACCESS_SET_DEF.Name": "Example Read Only",
      "Name": "Example Ledger",
      "AllSegmentValueFlag": "Y",
      "AccessPrivilegeCode": "R",
      "StatusCode": "I",
      "SegmentValueTypeCode": "S",
      "ChartOfAccountStructIdTrans": "12345",
      "PeriodSetNameTrans": "EXAMPLE_CAL",
      "AccountedPeriodTypeTrans": "EXAMPLE_MONTH",
      "BooleanAllSegmentValueTrans": "true"
    }]
  }]
}
```

All values above are synthetic examples. For B/M populate the verified SecuredSegValueSetCode; restricted rows use AllSegmentValueFlag N / BooleanAllSegmentValueTrans false, exact SegmentValue, and S for single or C plus matching TreeCode/TreeCode1/TreeVersionName for parent. For implicit-for-ledger use the exact resolved ledger name in Name, Name1 and DefaultLedgerName, AutomaticallyCreatedFlag Y, SecuritySegmentCode F, EnabledFlag Y and an empty assignments array. Do not default a user privilege to B for an explicit set.

Run from the repository root, using paths in the selected project:

```sh
python3 pillars/erp/financials/general-ledger/manage-data-access-sets/scripts/build_das_package.py \
  --source-export project/PROJECT/exports/das-current-data.zip \
  --plan project/PROJECT/artifacts/das-resolved-plan.json \
  --project-root project/PROJECT --dry-run
```

Then use the same inputs with `--output project/PROJECT/artifacts/das-create.zip` and without `--dry-run`. Existing files are never overwritten. Review the actual output ZIP, then pass it through the declared Data Loader workflow. The printed SHA-256 fingerprints the built bytes; a separate invocation can have different ZIP timestamps, so approval must use the final saved/captured artifact.

## Failure and Recovery Contract

Preflight checks cover exact input scope, environment, identity/privileges, current catalog, evidence completeness, template/hierarchy, destination, active task context and selected approval flow. Classify failures using the task error resource. Retry eligible cached-token GET failures once through core auth; use bounded retries only for known recoverable reads. Never automatically retry a live POST, upload, import or ESS operation. Default monitoring is 300 seconds at 15-second intervals; timeout output includes environment, task, request/process ID, last status, elapsed time and a safe next-check path.

Persist sanitized diagnostics and partial successes; leave secrets and tokens outside project/repository files. There is no automatic rollback or removal of a DAS. Reconcile the same request and current target state before a new preview. Artifact write failures stop the next side effect. The pre-import graph's success terminal means ready/no-change, not completed Fusion setup.
