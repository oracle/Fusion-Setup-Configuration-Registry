# Native preparation and original-source handoff

For a missing required owning default or stale expected-current guard, surface the producer's `recommended_action` verbatim. Do not automatically alter the default or guard, infer renewed intent, or perform a write; the workflow acquires fresh evidence for a new request. This guidance is not approval or authorization for the owning task.

This is the task's supported business-to-native producer. It performs local
validation and transformation only. Fusion reads, the active project/Run Book,
privileges and authenticated source acquisition remain owned by the declared
core/shared services. It never obtains tokens, performs a Fusion write or grants
approval. A positive end-user request authorizes the task's required current
setup-data reads; do not make a consultant invent exports or resolved IDs.

## Acquire authoritative original evidence

Before any source acquisition, invoke the task-owned local bootstrap:

```bash
python3 pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/scripts/begin_request.py \
  --project-root project/<project_id>
```

It checks the initialized project, locally recorded active Run Book, selected
task and configured HTTPS target, then creates a private context and fresh export
role directories. Use its returned `run_id`, timezone-aware `run_started_at`,
`as_of`, `evidence_mode`, target and nonsecret `identity` unchanged in the bundle
and receipts; do not assign a later start to previously acquired evidence. The
identity is a caller-owned correlation tag, not proof of authentication or the
user's identity. The declared services separately establish the authenticated
context. The bootstrap makes no network call and does not access token caches.

Load the manifest, current registry and every reached node's owning resource.
Use the current business date for live validation. Obtain populated task exports
through `shared.setup-export.task-level-export` for this task, Project Unit
Organizations, and the owning options when a change is prepared. For a change
also obtain this task's current template. Keep original ZIPs and original
ProcessLogs under the project's exports directory. Complete flag/FileContent
alone does not establish success: bind terminal successful log evidence to the
same process/request and hash the actual original bytes. Never reuse an old
artifact merely by writing a new receipt or run identifier.

Through `core.fusion-api.rest-api-client`, acquire both declared assignment GETs
and the complete set LOV when supplied/defaulted codes require membership. Use
the declared finder, exact resolved determinant/group and full pagination. Save
only permitted independent readback evidence, with exact request provenance and
successful response receipt. An empty unrelated or failed response cannot prove
a missing assignment. A missing row must agree between two successful declared
sources: the selected-unit/group export rows and complete matching assignment GET.

For assignment GETs, select the core client's supported header
`REST-Framework-Version: 9` (`--header 'REST-Framework-Version=9'`). The producer
validates the returned item self link in the version-9 `@context.links` form.
Do not omit this header, rewrite a response into that form, or construct native
item keys. If an earlier read used a different framework version, retain it as
an unsuccessful preparation input and obtain a new actual version-9 response
with its own capture timestamp and hash before validation.

## Bundle and producer invocation

The original workflow input is JSON with `request`, `evidence`, `as_of`, `run_id`,
`run_started_at`, and `evidence_mode`. Public business intake maps to `request`
fields `operation`, at least one exact `project_unit_code` or `project_unit_name`, partial
`assignments`, and optional `expected_current`. The host adds the configured
`target` and authentication-context `identity`; it does not supply hidden unit IDs
or copy resolved native answers from a manual counterpart. The two known group
keys come from the task contract, not a customer-supplied internal identifier.
An exact name-only match resolves the actual stored OrgInformation1 code and
OrganizationId from the same three-source active/effective join. It is not a
heuristic conversion of a label into a code. Multiple matches, invalid explicitly
supplied codes and contradictory code/name pairs block rather than select a row.
Keep the original customer identity choice in `request`: for a name-only request,
omit `project_unit_code` even if the host needed to inspect organization evidence
to issue its declared GETs. That independent lookup belongs in evidence/provenance;
the producer must itself resolve and record the stored business code.
Resolve the existing workspace using its actual `project_id` and directory;
the display name is not a replacement path and can differ in letter case.

`evidence` contains `organizations`, `assignments_export`, conditional `options`,
conditional `template`, `assignment_rest` keyed by the two groups, and conditional
`sets_rest`. Each source specification contains `path` and a `receipt` binding
the bytes to the same target, identity, run, task and actual capture timestamp.
Export receipts include data/template kind, successful original process/log
identity and hashes. REST page receipts include GET, HTTP 200, exact resource,
finder determinant/group and requested offset. Consult the adapter's validation
messages and tests for the complete machine contract; do not invent missing
provenance, fabricate successful status or substitute a static set list.

Receipt field names are:

| Scope | Required fields |
|---|---|
| Every source | `status: completed`, `result: success`, `target`, `identity`, `task`, `run_id`, `sha256`, timezone-aware `captured_at`, `kind` |
| Original data export | `kind: data_export`, actual `process_id`, decimal-string export `request_id`, `process_log_path`, `process_log_sha256` |
| Original template export | Same original process/log fields, `kind: template_export` |
| Assignment GET page | `kind: rest`, `method: GET`, `http_status: 200`, exact declared `resource`, integer `request_offset`, `finder: {DeterminantValue: "<independently resolved ID>", ReferenceGroupName: "<group>"}` |
| Set LOV page | Same REST fields, exact set LOV `resource`, `finder: null` |

Keep the actual raw finder/query in the provenance record and derive its structured
finder fields without changing the values. REST GET does not have a Fusion export
ProcessId; do not invent one. Each REST page path references its original JSON
response and each ZIP path its original downloaded file. Paths in the bundle are
resolved from the process working directory; use absolute paths or repository-root
paths when running from the repository root. Log bytes must independently match
their recorded hash and the successful final export request result.

For a live original-file output, use `evidence_mode: current_run` and the actual
current host-local business date; first verify it matches the selected business
timezone/date context. Capture timestamps must fall between the recorded run start
and the current time on that date. A historical capture with a newly written
receipt is not a fresh read. Use `historical_offline` only for controlled dry-runs.

From the repository root:

```bash
python3 pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/scripts/prepare_assignments.py \
  --input project/<project_id>/artifacts/<task>/request-evidence.json --dry-run \
  --project-root project/<project_id> \
  --result-output project/<project_id>/artifacts/<task>/validation-<run_id>.json

python3 pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/scripts/prepare_assignments.py \
  --input project/<project_id>/artifacts/<task>/request-evidence.json \
  --project-root project/<project_id> \
  --output project/<project_id>/artifacts/<task>/original-input-<run_id>.zip \
  --result-output project/<project_id>/artifacts/<task>/preparation-<run_id>.json
```

Create the project-owned destination directory through the workflow first. Output
is exclusive-create and cannot overwrite another artifact. A new request, target,
source state or mapping needs new validation and a new original source file.
`--candidate-zip` is the supported local candidate-contract check against the
independently resolved intent and current template, not a submission command.

Read/export and verified no-op return no package. A dry-run reports
`PREPARATION_VALIDATED`; actual original-file creation reports
`ORIGINAL_INPUT_PREPARED`. Retain its permitted preparation trace and original
artifact provenance as project outputs. These outputs do not establish a saved
configuration, import success or Data Loader approval.

For this project workflow, retain every original producer result with
`--result-output`, including read/no-op and rejection paths. It exclusive-creates
a mode-0600 JSON inside the selected project and records the preparation checks
actually reached. Result persistence failure
is a blocker: preserve the reported original status and any already-created
package/checksum, resolve storage/path issues, and validate a new attempt rather
than claiming a missing audit or overwriting an existing artifact.

## Data Loader handoff and execution

Use `core/data-loader/SKILL.md` and `core/data-loader/task-hook/SKILL.md` for
the active Run Book task **Manage Project Unit Set Assignments**
(`PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS`). The commands run from the repository
root. Use the selected project's actual paths and the exact positive sequence in
its generated `artifacts/shared/runbook/current/task-context.json`. Keep the
project, authorized environment and authenticated profile consistent throughout
the workflow. Use the owning Data Loader project evidence workflow to preflight
private paths inside that project for its internal files.

1. Run Data Loader's task-routed preflight with the unchanged original ZIP.
   Keep its approval-required output internal until Task Hook validation passes.

   ```sh
   python3 core/data-loader/scripts/upload_and_initiate.py "$ORIGINAL_ZIP" --task-routed --preflight-envelope-output "$PREFLIGHT"
   ```

   Require a newly retained preflight that shows FSM, `taskRouted: true`,
   `mappingComplete: true`, the selected environment and active Run Book ID.
   Resolve `FINAL_ZIP` from its `approvedArtifactPath` inside the selected
   project. Verify that the artifact bytes, preflight SHA-256 and original
   producer checksum agree. Stop if preflight or any binding is missing or
   inconsistent.

2. Resolve the exact task through Task Hook.

   ```sh
   python3 core/data-loader/task-hook/scripts/task_hook.py data-load --task-context "$TASK_CONTEXT" --task-name "Manage Project Unit Set Assignments" --sequence "$SEQUENCE"
   ```

   Require the exact task code and a ready rule plan. Follow the returned
   execution guide and evaluate the applicable nodes against the final preflight
   ZIP and current task evidence. Use the declared fresh reads at the execution
   gate to compare the current assignments with the baseline. A mismatch
   blocks the preview. The task's `--dry-run --candidate-zip` check can validate
   the final ZIP against the resolved intent and current template before
   approval. Retain actual evidence and one ordered result per planned
   resource. The preparation trace covers preparation checks.

3. Build the Task Hook preview with `taskContextPath`, `taskName`, `sequence`,
   the evaluated `ruleResults`, and `finalData.archiveSha256` from preflight.
   Include the target, unit identity, both current and proposed groups, and
   applied defaults in the approval evidence. Check the preview's project,
   environment and Run Book binding against the preflight and selected task.
   Present the owning Data Loader approval feedback only after these checks pass.

   ```sh
   python3 core/data-loader/task-hook/scripts/task_hook.py build-data-load-preview --input-stdin < "$PREVIEW_INPUT"
   ```

4. After the owning workflow obtains approval for that exact operation and
   artifact, pass its returned preview to the approval command, then pass the
   returned preview and approval to archive verification.

   ```sh
   python3 core/data-loader/task-hook/scripts/task_hook.py approve-data-load-preview --input-stdin < "$PREVIEW_RESULT"
   python3 core/data-loader/task-hook/scripts/task_hook.py verify-approved-data-load-archive --input-stdin --archive "$FINAL_ZIP" < "$APPROVAL_RESULT"
   ```

   Keep the returned `taskValidationEnvelope` unchanged for Data Loader.
   Follow the owning skills' project evidence rules for internal envelopes,
   redacted diagnostics and cleanup.

5. Confirm the verified Task Hook envelope and retained preflight still agree
   on the artifact digest, target and active Run Book. Require the envelope to
   identify the selected task. Submit with both internal files and the same
   explicit environment or Run Book configuration options as preflight when
   applicable.

   ```sh
   python3 core/data-loader/scripts/upload_and_initiate.py --approved-preflight-envelope "$PREFLIGHT" --task-validation-envelope "$TASK_VALIDATION_ENVELOPE" --approve-upload
   ```

   The approved submission uses the retained artifact and context. Changes to
   the artifact, task, target, Run Book or known current state require fresh
   validation and approval. Reconcile uncertain acceptance without replaying
   the load or switching transport.

Retain the initiation identifiers and return the Data Loader report at
acceptance.

## Post-import verification

1. Use Data Loader's status/error/log workflow to confirm terminal success for
   the original import.
2. Through `shared.setup-export.task-level-export`, run fresh populated setup
   data exports for the assignment task and the owning project-unit options
   task in the same environment. Retain each export and its process ID, terminal
   status and available log in the project workspace.
3. In the assignment CSV, match the verified project-unit name in `Name` and
   each expected `ReferenceGroupName` (`PJF_DEFINITION` and
   `PJF_TRANSACTION_TYPES`). Require exactly one row for each group and the
   exact expected `SetCode` in both rows, including a group omitted from the
   request whose baseline value must be preserved.
4. Compare all non-target assignment rows and the owning options/default
   against the before-state. When a default row was absent before the import,
   confirm it is still absent in the successful options export.
5. Record expected and actual values and the export references. Mark verification
   incomplete if either export fails or is unavailable, or if a required row is
   missing, duplicated or conflicting, or a preserved value changed. Release
   downstream setup dependencies only after the export comparisons pass.

Use the task's offline comparison command after confirming both exports
completed successfully. Supply the retained baseline ZIPs, the fresh ZIPs,
the verified unit name and both expected Set Codes from the approved intent.
Retain its result with the export references in the project workspace.

```bash
python3 pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/scripts/verify_assignment_exports.py \
  --before-assignments "$BASELINE_ASSIGNMENTS" --after-assignments "$FRESH_ASSIGNMENTS" \
  --before-options "$BASELINE_OPTIONS" --after-options "$FRESH_OPTIONS" \
  --unit "$UNIT_NAME" --definition-set "$DEFINITION_SET" --transaction-types-set "$TRANSACTION_TYPES_SET"
```

Assignment GETs may supplement the export results with internal Set IDs when
needed. The populated exports supply the acceptance evidence.

## Controlled tests

`historical_offline` evidence is for deterministic contract tests and dry-runs.
It does not establish current target eligibility or live parity and must not
produce a live original input through `--output`. Synthetic cases can exercise
conflicting sources, eligibility boundaries and native duplicate/mislabeled rows
without manufacturing invalid target state. Report that level separately from
current-run reads, submission and post-import export evidence. Missing code, explicit
clearing, unknown sets and stale guards remain normal refusal paths; do not waive
them merely to obtain a green test result.
