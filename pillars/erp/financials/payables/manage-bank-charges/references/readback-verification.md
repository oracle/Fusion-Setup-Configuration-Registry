# Post-import verification

The agent coordinates Core Data Loader, Core REST Client and Shared Task Level
Export. The Bank Charges adapter runs offline: it compares values and checks
recorded evidence, without authenticating, polling or creating exports. Import
completion and saved-value verification are separate outcomes.

## Observe the import and export

1. Retain the approved candidate, original baseline, Core preflight envelope and
   upload/initiation result. Through `core.data-loader`, check the exact request,
   content ID and `ORA_AP_MANAGE_BANK_CHARGES` task. Require `ORA_SUCCESS`, zero
   dataset/object errors and the FSM import process ID. Record the observation
   time and source files; do not reconstruct missing execution evidence.
2. Use `shared.setup-export.task-level-export` for a task **data** export in the
   same environment. Present its target and payload and follow its approval gate
   before a new export. Import approval does not authorize a new export. For an
   existing export, retain its task, process ID and recorded start time; a
   requested status/download check must not create another export.
3. At this read-only step, use `core.fusion-api.rest-api-client` to retrieve the
   process and its specific result. Follow that client's standard Fusion REST
   instructions, configured target and OAuth authentication. These are the
   declared diagnostic/result GET paths:

   ```text
   /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/{TaskCode}/child/SetupTaskCSVExportProcess/{ProcessId}
   /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/{TaskCode}/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}
   ```

   Use `TaskCode=ORA_AP_MANAGE_BANK_CHARGES` and the actual export process ID.
   Supply `onlyData=true` through the client's query option if needed. The agent
   interprets responses under the rules below; no task-owned live observer runs.
4. Once the specific result has a successful status, invoke Shared's existing-process
   download through `scripts/download_export_artifact.py`. Supply `--project-root`,
   `--properties`, `--process-id`, `--kind data` and an absolute `--output` under
   the project's `exports/financials/payables/manage-bank-charges/` directory.
   Select an initialized project under this checkout's `project/` directory.
   The wrapper forwards its exact project ID to Shared, overriding ambient project
   selection. It gives Shared a new pathname in an owner-only directory inside
   that project's exports, so Shared's normal path and no-overwrite checks apply.
   The private download pathname is separate from the final destination.
   The wrapper checks staging-directory identity, private single-link file identity,
   nonempty content and ZIP format, then copies from the held source descriptor
   into its separately reserved output. Final publication remains atomic and
   refuses existing destinations. Successful downloads remove their temporary
   directories; failures retain private partial files for diagnosis.
   Do not call Shared's pathname-based download
   directly for this task. Use `--kind template` for a previously approved template
   export or `--kind log` for ProcessLog. Both use the same guarded destination.
   Authentication and retrieval remain with Shared; the wrapper does not poll,
   interpret result status, start an export, or retry a failed request.
   On failure, retain its structured `diagnostic` in the project run: failure
   category, HTTP status when identifiable, process/task identity, child exit
   code, timeout and recommended action. Raw stdout/stderr, URLs, headers and
   response bodies are deliberately omitted. Unknown failures remain explicitly
   unclassified rather than being assigned an invented cause.
5. Record the observation below from actual responses and files, then run the
   existing comparison. Report requested-value and row-preservation differences.

## Interpret export responses

- Require returned process IDs to match the requested export ID; numeric and
  string forms of the same ID are equivalent. Missing or conflicting process
  identity is a blocker.
- Bind the task using the selected environment, original export request and
  task-scoped URL. A missing or null response `TaskCode` does not conflict with
  that binding. An explicitly different task code is a blocker. Preserve raw
  null/omission in diagnostics; do not claim Fusion returned the task code.
- An empty result collection does not prove no result exists. Retrieve the
  specific result by process ID. A completed process flag alone is not a
  successful result status. Preserve both observations when collection and
  detail differ; do not invent a result or select an unrelated export.
- Require process completion and result `COMPLETED` or `COMPLETED_WARNINGS`
  before downloading for comparison. Report warnings. For `COMPLETED_ERRORS`,
  `ERROR` or `FAILED`, obtain the supported ProcessLog and report failure.
- If result status is missing or pending, check the same process and direct
  result for at most 60 seconds with 10-second intervals. Then report verification
  pending, last responses and the next read-only check. Do not automatically
  repeat the import or create another export.
- On authentication, API or identity failure, report the exact sanitized stage,
  endpoint, HTTP status and failed field/check, rather than a generic validation
  message. Credentials and tokens never enter artifacts.

## Record the workflow observation

Write `readback-observation.json` from the observed responses. This is a workflow
record, not a server attestation. Retain source response references in the project
run and compute hashes from actual bytes. Use the task's `artifact_io.artifact_scope`
with the selected project and `fsm_task_adapter._write_json` to publish this record
without following linked paths or replacing an existing file.

| Field | Value/source |
| --- | --- |
| `schemaVersion` | `payables.readback-observation.v1` |
| `producer` | `payables.bank-charges-workflow` |
| `taskCode` | Task bound by the original request and scoped GET |
| `environment.name`, `environment.host` | Selected environment and HTTPS origin |
| `baselineSha256`, `candidateSha256`, `exportSha256` | SHA-256 of original baseline, approved candidate and downloaded ZIP |
| `import.requestId`, `import.contentId`, `import.processId` | Matching Core request, UCM content and FSM import process IDs |
| `import.status`, `import.observedAt` | Successful import status and its recorded UTC observation time |
| `import.preflightSha256`, `import.initiationSha256` | Hashes of the original Core evidence files |
| `export.processId`, `export.status` | Matching export ID and actual specific-result status |
| `export.startedAt`, `export.observedAt` | Recorded export start and completed download observation times, in UTC |
| `export.enclosure` | `FileContent` |

The adapter computes the observation fingerprint; workflow records need no
self-hash. Historical `payables.shared-export-observer` records remain readable
with their original fingerprint. Never relabel old records or replace their
timestamps to make them current. A fresh observation of an existing export does
not prove no setup changes occurred since generation; obtain a new approved
export when current state is required.

## Compare the requested values

Use `prepare_charge_group_create.py --before baseline.zip --snapshot readback.zip`
for a create, or `fsm_task_adapter.py update --snapshot baseline.zip
--after readback.zip` for an update, with the existing intake/request arguments.
Add:

```sh
--candidate submitted.zip \
--readback-evidence /absolute/path/to/readback-observation.json \
--import-request-id CURRENT_REQUEST_ID --target-url https://TARGET_HOST
```

The All-scope inspector's before/after mode accepts the same arguments. Existing
range, charge and row-preservation comparisons remain authoritative. The offline
adapter checks task, target, import ID, package hashes, successful statuses and
ordered observation times. Observations older than 24 hours remain stale;
candidate/baseline archives cannot substitute for the downloaded export.

`PASS` and `persistenceVerified: true` require matching values and valid recorded
evidence. Missing evidence is `PENDING`, invalid evidence is `BLOCKED`, and value
differences are `FAIL`. Report import success separately while verification is
pending. Persist results and source references using the skill's project run and
token-usage policies.
