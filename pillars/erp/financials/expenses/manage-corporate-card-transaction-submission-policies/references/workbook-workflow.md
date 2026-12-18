# Workbook intake and FSM preview

Use an initialized project and an explicitly selected Fusion target. Keep
exports in the project's exports directory and other generated artifacts in
its artifacts directory. Use a new output path for each attempt.

## Provide the input workbook

Run the task's reference capture under the selected workflow. It uses the
shared Fusion REST client, pages through both responses and retains only
reference fields. Generate a blank workbook from the resulting snapshot.
If a reference read fails with an authorization error, stop and use the
selected core authentication workflow before starting a fresh reference capture.

```sh
python3 "$TASK_SCRIPTS/refresh_references.py" --project-id "$PROJECT_ID" \
  --environment "$ENVIRONMENT" --properties "$FUSION_PROPERTIES" \
  --output "$WORKBOOK_REFERENCES"
node "$TASK_SCRIPTS/create_workbook.mjs" --project-id "$PROJECT_ID" --environment "$ENVIRONMENT" \
  --references "$WORKBOOK_REFERENCES" --output "$INPUT_WORKBOOK"
```

Use the installed spreadsheet authoring runtime. If the module is outside
Node's normal module search, set `FSCR_ARTIFACT_TOOL_MODULE` to the artifact
tool module in that runtime. `--dry-run` validates without creating a workbook.

Give the workbook to the implementor. It contains one optional global policy
row and a table for specific business units. The reference sheet is a
convenience for Excel validation and is never consumed as business input.
Leave unused rows blank. Use Yes with explicitly entered whole days. Use No
with the days cell blank to request an explicit disable. Select the inherited
option only when the unit should use the global policy.

## Validate the returned workbook

Get fresh task template and current exports through the declared task-level
export route. Capture both target reference collections again with
`refresh_references.py`, passing `--baseline "$CURRENT_FSM_EXPORT"`. The
capture validates the exact completed export, binds its hash, and publishes
only after completing both reference collections. Prepare the offline package.

```sh
python3 "$TASK_SCRIPTS/policy_runtime.py" prepare --project-id "$PROJECT_ID" --environment "$ENVIRONMENT" \
  --workbook "$RETURNED_WORKBOOK" --template "$TEMPLATE_FSM_EXPORT" \
  --baseline "$CURRENT_FSM_EXPORT" --references "$CANDIDATE_REFERENCES" \
  --candidate "$CANDIDATE_ZIP" --report "$CANDIDATE_REPORT"
```

Review the reported row issues or the exact list of changed policies. A
blank workbook or unchanged request yields `no_changes`. Scope or validation
failures prevent candidate publication. Treat stale references, unsafe paths,
duplicate identities and malformed packages as hard preflight failures.

The candidate carries only `CC_TRX_AGE_LIMIT` rows, even when the same-task
baseline exports other organization settings. The global row uses blank
`BuName`. An explicit No uses a policy row with blank setting values.
Inheritance means absence of a per-unit row. Restoring inheritance where an
override exists is a Fusion UI operation. The workbook flow can recognize
inheritance that is already in effect. It does not request physical deletion.

## Handoff and verification

The offline candidate and its report are review artifacts. Keep them in the
active project. Pass the exact candidate to the native Run Book and Data Loader
preview flow. Follow the current core approval state and do not store an
interactive approval session or payload outside its declared runtime.

After an approved import, get a fresh exact-task current export and reconcile.

```sh
python3 "$TASK_SCRIPTS/policy_runtime.py" reconcile --project-id "$PROJECT_ID" --environment "$ENVIRONMENT" \
  --baseline "$CURRENT_FSM_EXPORT" --after "$POST_IMPORT_FSM_EXPORT" \
  --report "$CANDIDATE_REPORT" --output "$RECONCILIATION_REPORT"
```

Reconciliation verifies requested and retained policies plus unrelated
business attributes from the shared export. A difference requires review.
Report validation, loader process status, persisted state and Run Book status
separately. Source-reviewed create/update and null serialization still require
nonproduction qualification before claiming live readiness.

Register produced artifacts and record the run and token usage in the
active project according to the skill manifest. Record classified errors
and redacted diagnostics in that same project without raw URLs or credentials.
