# Qualify downloaded export evidence

The shared exporter already records successful FileContent downloads in the
selected project's token-usage log. Use scripts/qualify_export_evidence.py after
export acquisition to adapt that retained execution evidence and the native ZIPs
to this task's reference receipt format. It does not change the shared exporter,
call Fusion, create jobs, poll, authenticate, upload or import.

Absolute log paths may retain the validated artifact's original spelling or its
canonical spelling, including macOS `/var` versus `/private/var`. Windows path
separators are normalized for comparison. Logged traversal and unselected aliases
are rejected; log bytes are never rewritten. Qualification checks the project
container as well as the project leaf. Task evidence reads are bounded regular
single-link snapshots; new outputs are exclusive. Task-owned persistence pins
ancestors through I/O using no-follow directory descriptors on POSIX and native
non-delete-sharing, reparse-rejecting handles on Windows. Lookup responses are
written to an already pinned new file through Core's public `--output` argument.
On POSIX that argument is an inherited `/dev/fd` descriptor. A host that denies
descriptor access blocks the acquisition; there is no unsafe path fallback.

Inputs are the active project ID and exact target origin, its Financial Plan
Types template and unfiltered baseline ZIPs, an applicable Period Profiles ZIP,
and an explicit positive freshness window chosen by the owning workflow.
All ZIPs must be under that project's exports directory. The helper verifies:

- The project state has an active Run Book bound to the selected target.
- Native task/environment/release/schema and complete member/header contracts.
- A header-only template, compatible baseline and matching profile release.
- Exactly one retained shared.setup-export.task-level-export download-log entry
  per artifact, matching the exact project artifact path, task, process ID,
  template/data mode, CriteriaCount=0 and Retrieved=FileContent.
- Freshness measured from the logged export activity start. That is an older,
  conservative bound, not an asserted download timestamp. No ZIP mtime,
  qualification time, filename alone or metadata ProcessId placeholder can
  establish acquisition time or a real process ID.

The receipt combines the real logged process ID, native COMPLETED status,
active-project target context, original conservative timestamp and a fingerprint
of the actual decoded native sources. exportQualification retains evidence hashes
and ZIP hashes observed during qualification. The exporter did not retain an
original-download ZIP hash, so this adapter does not claim one. This is local
consistency qualification, not independent authentication of the log or files.
The owning workflow still establishes genuine acquisition, privilege, approval
and absence of a subsequent known/uncertain configuration mutation.

## Local handoff

Run from the repository root, with absolute artifact paths or paths relative to
that working directory. Example freshness below is illustrative; choose
it for the actual operation and do not enlarge it simply to make stale data pass.

```sh
python3 pillars/erp/project-financial-management/project-control/manage-financial-plan-types/scripts/qualify_export_evidence.py \
  --project-id selected-project \
  --environment https://example.fa.oraclecloud.com \
  --template project/selected-project/exports/template.zip \
  --baseline project/selected-project/exports/baseline.zip \
  --period-profiles project/selected-project/exports/profiles.zip \
  --context project/selected-project/artifacts/reference-context.json \
  --max-age-seconds 900 \
  --output project/selected-project/artifacts/qualified-context.json \
  --dry-run
```

Omit --period-profiles when no G/P profile evidence is needed. --context is
optional: it merges existing non-secret reference collections, receipts and
business-choice evidence without renewing their timestamps. The supplied target
must match. Without --context the output is an export-evidence fragment; obtain
and combine remaining declared lookup evidence before package preparation.
Never put credentials or tokens in any context bundle.

After a successful dry-run, remove --dry-run to write a new, non-overwriting
context file under the same project's artifacts directory. Use that output as
prepare_import.py --context. Retain the baseline ZIP as its separate --baseline
input. The adapter records baseline/template receipts and includes profile native
sources and their receipt when supplied. Existing task/runtime validators remain
unchanged and independently compare the fingerprint against the actual sources.
Do not rerun qualification during a captured session; retain the qualified
objects separately in memory as required by the capture contract.

## Missing or stale evidence

Missing/ambiguous log, wrong target/task/mode, filtered export, corrupt/incompatible
ZIP, stale timestamp or unsafe path blocks qualification. This is an evidence
handoff failure, not proof that the exporter or Data Loader route is unavailable.
Do not manufacture a log entry from a filename or set capturedAt to now.

If an older recovery helper did not retain the required download log, its ZIP
alone cannot qualify. Resolve acquisition through the framework's existing
task-export workflow and its documented result handling. Do not manufacture
an exporter-shaped log, automatically create another process, import a shared
Python helper, copy framework internals into this task, or modify core/shared
to introduce a missing evidence contract.

The historical `--template-recovery-receipt`, `--baseline-recovery-receipt`, and
`--period-profiles-recovery-receipt` inputs now return the explicit blocker
`OWNING_EXPORT_WORKFLOW_REQUIRED`; no receipt content is read or accepted by
this branch. Ordinary qualification still requires the actual exporter log,
matching native metadata, full-content binding and original conservative age.
Missing framework evidence contracts remain blockers, without weaker checks.

Further process creation still requires its normal approval. A qualified export
bundle closes only this receipt dependency, not all task readiness or import
approval. If runtime capture was already started, correct inputs before a fresh
capture and approval rather than repairing captured data.
