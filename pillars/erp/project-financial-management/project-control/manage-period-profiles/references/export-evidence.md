# Period Profiles export qualification

After approved task exports complete, use `scripts/qualify_export_evidence.py` to
adapt the owning shared exporter's retained download logs and native ZIPs into a
local evidence handoff. It makes no network calls, creates no export jobs and
never renews an export's acquisition time.

Invoke it only after the owning workflow establishes the exports' approval,
complete unfiltered scope and current use, with no known or uncertain intervening
Fusion mutation. This is an assisted workflow check, not a new user approval.
The helper checks consistency of retained execution evidence; it cannot authenticate
conversation approval or prove that no unrelated actor changed Fusion afterward.

From the repository root, with actual project paths:

```sh
python3 pillars/erp/project-financial-management/project-control/manage-period-profiles/scripts/qualify_export_evidence.py \
  --project-id PROJECT --environment https://selected-fusion-origin \
  --template project/PROJECT/exports/template_PROCESS_ID.zip \
  --baseline project/PROJECT/exports/baseline_PROCESS_ID.zip \
  --request project/PROJECT/artifacts/request.json \
  --max-age-seconds WORKFLOW_FRESHNESS_WINDOW \
  --output project/PROJECT/artifacts/export-evidence.json --dry-run
```

The owning workflow chooses the positive freshness window for the operation;
there is no task default. Remove `--dry-run` to create a new, non-overwriting
handoff under that project's artifacts. Its parent directory must exist. Pass
that file to `evaluate_task_rules.py --export-evidence` with the same request and
exports. Neither command requires another export merely to create the handoff.

For each template/baseline ZIP the helper requires exactly one retained shared
exporter FileContent download-log entry matching task, artifact, process ID,
template/data mode and zero criteria. It validates native completed status, CRC,
member/schema/relationship coverage and compatible releases/headers. A template
must be header-only. It records original conservative export-activity start time,
ZIP hash, decoded-native-content hash, log-entry hash, selected target/project,
request fingerprint and qualification time. File mtime is never acquisition time;
observed ZIP hashes are qualification-time hashes, not independently retained
original-download hashes.

Runtime consumes these bindings against the preloaded independent exports and
request, then evaluates the declared graph against core's exact final immutable ZIP and its verified digest. Node
outcomes and sanitized evidence are returned as `taskRuleEvidence`; their hashes
are included in core's ordered rule results, binding them to the immutable
preview without printing native rows. Failed checks follow PP_ERROR/RETURN_ISSUES;
unknown sources, actions, missing nodes or prerequisites receive no pass.

Missing/ambiguous logs, wrong target/task/mode, incomplete or filtered exports,
expired/future times and changed ZIP/native hashes block before preview. Resolve
through the owning acquisition/status/result workflow; do not manufacture a
receipt or retry an uncertain POST. Local request corrections may reuse exports
that remain current: requalify against the corrected request without changing the
original acquisition times. Known/uncertain Fusion mutations invalidate the
baseline. Qualification expiry before approval blocks the load;
reacquire as needed and complete fresh validation, preview and approval.

For a bulk request, qualify the original complete profiles envelope as one request. Its hash binds every profile, selected calendar and group. Changing any entry requires fresh qualification of the revised request and a new validation/preview; an otherwise current unchanged export may be reused only through the owning workflow’s freshness rules. Task-local preflight does not inspect OAuth configuration; core validates its configured target and canonical Run Book during its preflight.
