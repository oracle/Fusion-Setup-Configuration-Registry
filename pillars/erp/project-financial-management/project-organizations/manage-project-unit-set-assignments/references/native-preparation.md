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
configuration, import success, session approval or full UI parity.

For this project workflow, retain every original producer result with
`--result-output`, including read/no-op and rejection paths. It exclusive-creates
a mode-0600 JSON inside the selected project and records actual reached checks;
it does not capture any Data Loader session object. Result persistence failure
is a blocker: preserve the reported original status and any already-created
package/checksum, resolve storage/path issues, and validate a new attempt rather
than claiming a missing audit or overwriting an existing artifact.

## Data Loader handoff and execution

Supply that original ZIP unchanged to the existing persistent Data Loader session
with the selected project's task-context, exact task name and real positive
sequence. This original workflow file is allowed to persist under its producer's
rules. Once captured, keep Data Loader's source bytes/records, mappings, full
preview, approval objects and generated submission payloads in its live session.
Do not save or reconstruct them as acceptance artifacts.

At `awaiting_task_rules`, validate the captured records/native sources, current
registry and actual rule resources. Do not reopen the load-source ZIP or mistake
the producer trace for completed Task Hook evaluation. Use declared fresh reads
to recheck current state at the execution gate; a mismatch invalidates the
candidate/approval. Aggregate one ordered resource result per planned resource
and follow Data Loader's preview and contextual authorization protocol. Preserve
the live process handle; submit once through that session only.

Keep the initiation receipt, perform the explicitly requested status/error/log
checks through Data Loader, and require terminal success. Independently export
and GET both final assignments, compare the owning options/default and every
baseline assignment, then reopen the saved configuration in UI for acceptance.
Never retry an uncertain upload/import or switch transport to complete the task.

## Controlled tests

`historical_offline` evidence is for deterministic contract tests and dry-runs.
It does not establish current target eligibility or live parity and must not
produce a live original input through `--output`. Synthetic cases can exercise
conflicting sources, eligibility boundaries and native duplicate/mislabeled rows
without manufacturing invalid target state. Report that level separately from
current-run reads, submission and saved-state/UI evidence. Missing code, explicit
clearing, unknown sets and stale guards remain normal refusal paths; do not waive
them merely to obtain a green test result.
