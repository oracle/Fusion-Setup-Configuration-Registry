# Financial Plan Types load handoff

Use the installed [core Data Loader](../../../../../../core/data-loader/SKILL.md)
and [Task Hook](../../../../../../core/data-loader/task-hook/SKILL.md) workflows.
The installed provider uses a retained preflight artifact and Task Hook preview,
approval and archive verification. It does not provide an interactive session,
an `awaiting_task_rules` event, or `rules`/`preview` commands on stdin. Do not pass
source-provider flags to the installed core or import its Python internals.

## Retain independent evidence

Finish routed preparation and reference acquisition first. Select the active
project, exact PJO_MANAGE_FINANCIAL_PLAN_TYPES task context and positive sequence,
configured environment, native ZIP, complete baseline, qualified context and
returned intent. For a batch, intent.records covers every exact parent name.
Preserve original timestamps, hashes and request origins. Present each record's
input-origin summary before load preflight. Missing Run Book or configuration
remains an owning-workflow prerequisite; never invent a binding.

## Preflight, then Task Hook

The optional `scripts/run_load_session.py` filename is retained for compatibility.
Its `--dry-run` checks local task paths, project identity, task selection and a
new project-local preflight-envelope destination. It performs no Fusion calls,
task-rule evaluation, approval or writes. `--prepare-load` delegates only the
installed public Data Loader read-only preflight; it does not upload or initiate.
The old `--interactive-session` mode is unsupported and rejected.

```sh
python3 scripts/run_load_session.py --project-id PROJECT \
  --source project/PROJECT/artifacts/proposed.zip \
  --task-context project/PROJECT/artifacts/shared/runbook/current/task-context.json \
  --sequence SELECTED_SEQUENCE --operation create --environment https://TARGET \
  --baseline project/PROJECT/exports/baseline.zip \
  --context project/PROJECT/artifacts/evidence.json \
  --intent project/PROJECT/artifacts/retained-intent.json \
  --preflight-envelope-output project/PROJECT/artifacts/load-preflight.json \
  --dry-run
```

At the declared core preflight step, replace `--dry-run` with `--prepare-load`.
Supply `--properties` or a project-local `--run-config` only when selected by the
owning workflow. Core receives one source, `--task-routed`, `--project-root` and
`--preflight-envelope-output`, without approval or unsupported session flags.
Core owns target, Run Book, privileges, live metadata, immutable artifact and
preflight checks. A successful local dry-run does not establish core readiness.
Core's read-only preflight may return a nonzero approval-required result while
successfully retaining its envelope. Inspect its actual report and retained
artifact through the owning workflow; do not treat that result as an uncertain
submission or automatically repeat preflight.

Only after core retains its final immutable artifact, follow Task Hook's
`data-load --task-context ... --task-name 'Manage Financial Plan Types'
--sequence ...` route. Validate that exact archive with this task's
`validate_import.py --archive`, retained intent and independent qualified
baseline/context. Evaluate every compiled task node in graph order. One blocked
or not_ready record holds the entire bulk package; never pass a subset.

Resource references to capture, nativeSources and `awaiting_task_rules` describe
the source provider's validation stages. On this installed provider, bind their
input/reference/default/design/gate checks to the final immutable archive and
its retained evidence before Task Hook preview. These labels do not select an
interactive provider. The pure stdin capture evaluator remains available for
offline source-contract regressions; never synthesize a live core event or
treat an offline event as installed execution evidence. See
[maintenance handoff](maintenance-handoff.md).

## Preview, approval and submission

When every applicable rule closes, call Task Hook's `build-data-load-preview
--input-stdin` with the actual task context/name/sequence, final artifact digest
and evaluated findings. Core resolves the active Run Book binding. Display its
prescribed approval feedback and any applicable separate cost/revenue or
revenue-source caution. Recheck evidence freshness before preview/approval;
expired evidence requires acquisition and new validation, never redating.

Follow core's same-prompt auto-approval rule when explicitly authorized for this
load, or obtain contextual approval of the exact current preview. Then use
`approve-data-load-preview` and `verify-approved-data-load-archive --archive`.
Persist and pass the returned taskValidationEnvelope unchanged. Never fabricate
an envelope or reinterpret an earlier blanket approval as task validation.

The owning core workflow submits with `--approved-preflight-envelope`,
`--task-validation-envelope` and `--approve-upload`, using the same explicit
configuration if applicable. Do not pass original source/mapping inputs on that
approved invocation. The task launcher does not perform this step. Any changed
artifact, target, task or binding requires new validation and approval.

Report accepted initiation separately from terminal results or business
acceptance. Never retry an ambiguous submission. Later explicitly requested
status/log and fresh export/readback checks use their owning workflows.
