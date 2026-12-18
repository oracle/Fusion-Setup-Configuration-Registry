# Guarded task exports

When the Lookups or Profile Options workflow selects a task export, invoke
[guarded_task_export.py](../scripts/guarded_task_export.py) in its own CLI process.
This entry point accepts only `AP_MANAGE_PAYABLES_LOOKUPS` and
`AP_MANAGE_PAYABLES_PROFILE_OPTIONS`. Supply the selected project explicitly;
keep the target environment and remaining options selected by
[Task-Level Setup Export](../../../../../shared/setup-export/task-level-export/SKILL.md).
Apply the [authenticated-account preflight](authenticated-actor.md). The adapter
checks the account behind the token before task discovery and retains that
token and context through creation, polling and download. Supply
`--expected-username` for the account already selected or resolved by the workflow.

```bash
python3 pillars/erp/financials/payables/scripts/guarded_task_export.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS --project-id '<selected-project>'
```

The Shared workflow still owns authentication, catalog checks, export creation,
polling, download and naming. Template/spec mode remains the default; add
`--data` only for an explicitly requested setup-data export. This guard does not
authorize an export or replace the invoking task's prerequisites.

Before authentication, validate the existing project, export destination and
token-usage log destination.
Project IDs must be single directory names. Reject traversal, symlinked project
or destination directories, a symlinked token-usage log, and an `--output-dir`
outside that project's exports.
Treat `--output-dir` as the parent for a fresh private run directory; existing
exports are preserved. Return the actual saved path, including that run directory.

The guard holds the fresh directory open, checks its identity before and after
the one Shared writer call, and restores the working directory and wrapped
functions on success or failure. When Shared records an export dispatch and
process binding, the guard checks those files against the selected task, mode,
environment and submitted ProcessId. It permits one ZIP or ProcessLog beside
those records. Other directory entries block publication.
Bind Core's token-usage append to the same
selected project and verified log directory; retain a completed export if that
separate append fails. Run it only as a dedicated single-threaded CLI;
do not import it into a concurrent service. Unsupported filesystem operations
stop before authentication. A changed destination or failed write is an
`artifact_persistence` failure. Retain the remote ProcessId and the verified
Shared dispatch and process binding when present. Use the existing-process
recovery route for the same export.

These protections apply to the two declared Payables routes. They assume a
trusted workspace owner and do not claim protection from a privileged process
modifying an already-open private directory. Do not bypass the guard through a
direct Shared writer or another task's export helper.
