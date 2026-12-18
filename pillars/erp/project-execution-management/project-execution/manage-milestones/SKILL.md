---
skill_id: "erp.project-execution-management.project-execution.manage-milestones"
name: "Manage Milestones"
description: "Creates, updates, and verifies requirement milestone codes through the native FSM workflow and separately approved DFF item updates."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJT_MANAGE_MILESTONES"
task_name: "Manage Milestones"
parent_skill_id: "erp.project-execution-management.project-execution"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.4.0"
inputs:
  - "project_context"
  - "milestone_request"
  - "lookup_snapshot"
  - "native_template_and_receipt"
  - "deployed_lookup_metadata_for_type_or_dff_updates"
outputs:
  - "milestone_preview"
  - "candidate_package"
  - "lookup_update_proposal"
  - "saved_state_comparison"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
  - "core.runbook"
uses_core:
  - "core.fusion-api.apps-common.lookups"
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
  - "exports"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/project-execution-management/project-execution/manage-milestones/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-milestones/current/"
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
    - "Oracle Fusion Cloud 27B with the verified Manage Milestones template layout"
side_effects:
  - "Prepares a local candidate ZIP and validation evidence in the selected project."
  - "Delegates explicitly requested lookup reads and template exports to the owning workflows."
  - "Routes approved create and update packages through Data Loader after its immutable artifact approval."
  - "Delegates separately approved DFF item updates to Apps Common Lookups after rechecking saved state."
  - "Previews changes to Lookup Type Meaning and Lookup Type Description."
required_privileges:
  - "Read access to the Application Standard Lookup parent and all its milestone codes."
  - "Export Import Functional Setups User and Manage Milestones task access for a native template export."
  - "Read access to deployed lookup metadata and saved DFF values. Live DFF updates require write access to the selected item."
---

# Manage Milestones

## Purpose

Use this skill when planning, sequencing, exporting, or validating setup data
for Manage Milestones under Project Execution. The setup task
(`PJT_MANAGE_MILESTONES`) maintains the choices available to project
requirements under the delivered standard lookup `PJT_REQMT_MILESTONE`.
Project plan milestones, financial milestones, and assigning a milestone to
a requirement belong to their transaction workflows.

For a live create or update of ordinary code fields, delegate the exact native task ZIP to the
[Data Loader workflow](../../../../../core/data-loader/SKILL.md) after the active
[Run Book](../../../../../core/runbook/SKILL.md) binds the selected project,
task and target. The selected target must provide the verified native template
and a complete lookup read.

## Supported requests

- Create one code with its Code Meaning. Enabled defaults to Yes. A request can
  explicitly set Enabled, Code Description, Start Date, End Date, Display Sequence
  and Tag.
- Create multiple codes under the delivered lookup in one native FSM package.
  The package carries one parent and the new child rows in request order.
- Use an exact saved code to update the same fields, enable or disable the
  code, adjust its effective dates, or clear optional code fields using the
  [defaulting rules](ora-resource/ora_defaulting_rules.md). Resolve identity
  across active, inactive and future-dated rows.
- Plan or execute a separately approved staged DFF change for a single create,
  bulk create, or update. A DFF-only update uses the existing saved item.
  Context replacement and clearing depend on saved fields and deployed metadata.
- Preview a change to the Lookup Type Meaning or Lookup Type Description using
  an explicit `update_lookup_type` request.
- Check a same-target template during preparation or compare independently
  read saved state.

Use the [field mapping and default rules](ora-resource/ora_defaulting_rules.md)
for native columns and DFF fields. Named-language translations have
read-only support.

## Required values

An exact Lookup Code is required to prepare an archive. Capture Code Meaning
in the create intake and preview. If the request omits Code Meaning, the create
archive carries an empty cell and FSM reports the required-field error at import.
Preserve FSM diagnostics for required values, lengths,
uniqueness, date order and other business rules.

## Workflow

1. Resolve the project, Fusion profile and exact task from the
   [Project Execution index](../SKILL.md). Follow the
   [compiled rule plan](ora-resource/ora_rule_registry.json) and the linked
   [input rules](ora-resource/ora_input_validation.md) and
   [design gates](ora-resource/ora_design_enforcement.md). Before taking a
   baseline for a live code or DFF write, establish the task owner's
   [reserved write window](ora-resource/ora_dependency_readiness.md#recorded-write-window).
2. Use [Apps Common Lookups](../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
   for the [read-only baseline](ora-resource/ora_reference_lookups.md).
   Resolve one exact User-level parent and follow its child link. Keep the
   unfiltered code pages through `hasMore=false`. An inaccessible or partial
   read leaves code eligibility unassessed.
   For `update_lookup_type` or any `dff` intent, use
   [extension planning](#lookup-type-and-dff-planning). Lookup type changes
   end at preview. An accepted [staged DFF request](#staged-dff-execution) may
   produce a native-only request for the archive steps below.
3. For package preparation, use the same target's completed header-only
   [Task Level Export](../../../../../shared/setup-export/task-level-export/SKILL.md)
   receipt and ZIP. Confirm task, build, target, same profile, terminal status,
   and SHA-256 before using the file. Keep the original metadata bytes, verified
   parent values, and only the planned code rows. Use
   [dependency checks](ora-resource/ora_dependency_readiness.md) and
   [defaulting rules](ora-resource/ora_defaulting_rules.md).
4. Show the operation, code, changed fields and preserved fields from the local
   preview. A matching request returns `ALREADY_MATCHES` and writes no ZIP.
   A create request with an existing Lookup Code and different intended values
   returns `MILESTONE_CODE_CONFLICT` before packaging. For a new code, preserve
   the supplied Meaning even when another code uses it. FSM evaluates the
   native field values at import. For bulk creation, show requested,
   already-matching and planned codes. A repeated code in the request or
   a conflicting saved code blocks the batch before packaging. Follow the
   [error handling guidance](ora-resource/ora_error_handling.md) for the
   applicable conflict. Exclude already-matching codes from the archive.
   Treat a candidate as `PREPARED`.
5. For a requested live change, supply that native ZIP to the task-routed
   Data Loader preflight. In its Task Hook, run `check` using the Loader's
   final immutable archive, its SHA-256, and the same request, baseline and
   template. The returned `CHECKED` result binds the approved task values to
   those bytes. The owning workflow controls preview approval, submission,
   status and uncertain-outcome reconciliation. For create, bulk create and update, use
   separate preflight and approved submission stages. Complete the milestone
   [submission recheck](#native-write-submission-recheck) between them,
   including when the request supplies same-prompt approval. Submit the checked
   bulk ZIP once. Reconcile each requested code against fresh saved
   state if the result is partial or uncertain before planning and approving
   any corrective import.
6. When independently captured post-operation evidence is supplied, compare the
   planned rows, the delivered parent and all other rows, including codes that
   already matched the bulk request. Each explicit
   clear requires the saved field to be present with JSON null. A `MATCHED`
   comparison together with the owning process's terminal success verifies
   the setup change. Use the saved flag and dates to explain whether the
   milestone is effective. Keep native errors and unknown outcomes visible.

### Native write submission recheck

1. Complete Data Loader preflight, Task Hook approval and approved archive
   verification through their documented workflows. Apply the same sequence
   for same-prompt approval and later contextual approval. Retain the approved
   request, baseline and its acquisition record, template and digest, selected
   profile, write-window confirmation, and immutable archive and its approved
   digest with the project's run. If the route cannot pause before upload for
   the milestone recheck, return `MILESTONE_SUBMISSION_HELD`.
2. After Data Loader approval, revalidate the write window. Through Apps Common
   Lookups, acquire a fresh complete [submission snapshot](ora-resource/ora_reference_lookups.md#lookup-execution-rules)
   in the same target and approved profile. Retain its separate acquisition
   record and use a separate project file for the snapshot.
3. Run the registry's `submission_recheck` branch and the local
   `recheck-submission` command with both snapshots. Require `RECHECKED`
   with the approved digest. The parent fields carried in the ZIP must match
   the baseline. Every planned create key must still be absent. An already-matching
   bulk row omitted from the ZIP must still match its intended values. A saved
   update row must match its baseline, including fields the user asked to change.
   On `MILESTONE_BASELINE_CHANGED`, hold the entire submission, retire the approval
   and restart from current evidence if the change is still needed. Hold when
   the read, approval or write window is unusable.
4. Only after the milestone gate passes, enter the owning Data Loader
   approved-submission stage with the same target, profile, immutable archive,
   and retained preflight and Task Hook envelopes. The milestone result stays
   with the project run evidence. Apply the
   [write-window continuation rules](ora-resource/ora_dependency_readiness.md#recorded-write-window)
   before resuming an interrupted handoff. Keep the reservation until the import
   stops writing. Hold requests that require an atomic insert-only or conditional
   update guarantee. The reserved window is an operational control over competing
   writes during asynchronous import.

### Lookup type and DFF planning

Keep the active project, exact task, and verified profile for the complete
request. Use Apps Common Lookups to read the
[deployed metadata and saved-item evidence](ora-resource/ora_reference_lookups.md#lookup-execution-rules).
Keep the request, lookup baseline, and REST evidence in separate project-local
files. Use the [task-local planner](scripts/milestone_rest_plan.py) for an
offline proposal.

```text
python3 scripts/milestone_rest_plan.py --project-root <project> --environment <target> --origin <https-origin> --request <request.json> --baseline <before.json> --evidence <rest-evidence.json>
```

1. For bulk create with DFF intent, check the original rows for repeated codes
   before collecting per-code DFF evidence. Use one complete baseline and pass
   the original ordered request to the planner. Key the saved DFF evidence by
   exact code as described in the [lookup rules](ora-resource/ora_reference_lookups.md#lookup-execution-rules).
   A saved code matches a create only when its submitted native and DFF values
   agree. A DFF difference on a saved code requires an explicit update. For a
   new code, the planner validates DFF intent against the deployed metadata
   and returns it as pending until the code is saved.
2. Present the returned `rows` in request order. Batch-level `ALREADY_MATCHES`
   means every row matches its full requested state. A conflicting or
   unresolved row blocks the whole preview.
3. Present the current and proposed values, native request and pending DFF
   intent. A preview ends here. Before offering a live stage, establish that the
   operator accepts separate commits and the visible intermediate state. A new
   code uses the requested Enabled value or its native default while DFF values
   are pending. An existing mixed edit can expose its new standard fields with
   its old DFF values. Apply the staged design gate to the entire request.
4. If a context change would hide populated fields, follow the
   [populated-context guidance](ora-resource/ora_error_handling.md). A permitted
   explicit clear is a separate field-only request. A later context request
   requires fresh saved evidence showing the relevant fields are empty.

### Staged DFF execution

1. Keep the original request, initial snapshot, deployed evidence, planner
   result and active write-window confirmation together in the project run.
   If `base_request` is present, pass that exact native-only request to Data
   Loader through the native workflow above. For bulk, use the top-level
   `base_request` so matched rows stay in the recheck scope. Immediately before
   upload, also rerun extension planning on fresh native and DFF evidence
   under the confirmed window. Hold if the proposed phases or saved DFF
   values differ from the retained plan. The archive approval covers the native
   phase only.
2. For a native phase, require the owning Loader's terminal success and the
   native `verify` result `MATCHED` against the verified original plan. Record
   the archive digest and process identifier before proceeding. For a DFF-only
   plan, proceed from the retained verified baseline. Use the rule-plan
   `dff_continuation` branch and Apps Common Lookups to acquire independently
   saved native and DFF evidence. Supply the original inputs and both fresh
   files to the task-local planner.

   ```text
   python3 scripts/milestone_rest_plan.py --project-root <project> --environment <target> --origin <https-origin> --request <request.json> --baseline <before.json> --evidence <before-dff.json> --saved <saved.json> --saved-evidence <saved-dff.json>
   ```

3. `DFF_PENDING` lists exact saved item links, minimal bodies, before values and
   expected results. Present the exact target, code and payload for separate
   approval immediately before the Apps Common Lookups item update. Re-read the
   saved native and DFF evidence after approval, rerun the command with
   `--approved <approved-dff-plan.json>`, and delegate just the approved,
   rechecked items to that workflow as item `PATCH` operations. For each
   subsequent item repeat the recheck using current evidence. Retain the exact
   approval object, digest and attempted item results with the run. Hold if an
   item, value or approved payload differs.
4. Use independent saved-state evidence and the same approved-plan recheck to
   verify each applied item and the preserved native state. `ALREADY_MATCHES`
   means the requested state is verified without another write. Report a
   native save with outstanding DFF work as partial and identify the saved and
   pending phases. For an interrupted or uncertain write, reconcile the
   retained intent, approved plan and fresh evidence before another handoff.
   Reuse a verified native result and continue only eligible pending DFF items.

## Local commands

Use the [task-local helper](scripts/milestone_package.py) from this skill's
directory. Pass the canonical project root and use regular files under that
root through directories without symbolic links. The helpers require a runtime
with directory-relative file operations. Put candidate ZIPs under the manifest's
exports directory and use a new filename in an existing directory for each candidate.

Example create request:

```json
{"operation":"create","code":"DESIGN_REVIEW","meaning":"Design Review"}
```

Example bulk create request:

```json
{"operation":"bulk_create","rows":[{"code":"DESIGN_REVIEW","meaning":"Design Review"},{"code":"GATE_CLOSED","meaning":"Closed Gate","enabled":false}]}
```

Use one request-level `operation`. FSM validates the native field values.
The code CSV must stay within 10 MB.

Example exact-code edit with an explicit Code Description clear:

```json
{"operation":"update","code":"DESIGN_REVIEW","meaning":"Design Readiness Review","description":null,"end_date":"2036-03-31","display_sequence":120}
```

Preview-only examples for lookup-type text, individual DFF requests, and bulk
create with DFF intent:

```json
{"operation":"update_lookup_type","meaning":"Requirement Milestone Choices","description":"Milestones for requirements"}
```

```json
{"operation":"create","code":"DESIGN_REVIEW","meaning":"Design Review","dff":{"Lookup_DFF":"DESIGN"}}
```

```json
{"operation":"update","code":"DESIGN_REVIEW","dff":{"Lookup_DFF":"READY"}}
```

```json
{"operation":"bulk_create","rows":[{"code":"DESIGN_REVIEW","meaning":"Design Review","dff":{"Lookup_DFF":"DESIGN"}},{"code":"GATE_CLOSED","meaning":"Closed Gate","enabled":false}]}
```

Write an evidence envelope with `environment` set to the selected environment
name, `parent` containing the raw filtered lookup response, and `pages`
containing the raw code collection responses in retrieval order. Use the same
shape for a separate readback. Bind each envelope to the authorized profile
and acquisition record before using it. Pass the selected environment with
`--environment`, the reviewed request with `--request` and the before
snapshot with `--baseline`.

```text
python3 scripts/milestone_package.py --project-root <project> --environment <target> preview --request <request.json> --baseline <before.json>
python3 scripts/milestone_package.py --project-root <project> --environment <target> prepare --request <request.json> --baseline <before.json> --template <template.zip> --template-sha256 <export-digest> --output <candidate.zip>
python3 scripts/milestone_package.py --project-root <project> --environment <target> check --request <request.json> --baseline <before.json> --template <template.zip> --template-sha256 <export-digest> --archive <final-zip> --archive-sha256 <loader-digest>
python3 scripts/milestone_package.py --project-root <project> --environment <target> recheck-submission --request <request.json> --baseline <before.json> --fresh <fresh.json> --template <template.zip> --template-sha256 <export-digest> --archive <final-zip> --archive-sha256 <loader-digest>
python3 scripts/milestone_package.py --project-root <project> --environment <target> verify --request <request.json> --baseline <before.json> --after <after.json>
```

## Evidence

Retain the exact task, target, intent, rule result, artifact references and
digests, process evidence when available, and the independent comparison.
Record applicable outputs via the project artifact registry and state workflows
and track token usage under the manifest policy. Keep lookup data, credentials
and profile details out of user-facing diagnostics.

## Product references

- [Standard Lookups and child lookup-code APIs](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf.html)
- [Lookup values DFF API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf-lookups-dff.html)
- [Functional Setup Manager CSV packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
