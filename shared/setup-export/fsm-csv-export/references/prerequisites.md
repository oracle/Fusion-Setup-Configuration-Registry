# FSM Run Book prerequisite exception

Applies to export operations, including direct invocation and exports delegated
by setup comparison:

- `shared/setup-export/`
- Export/comparison work under `shared/baseline-assessment/setup-compare/`

These export operations do not require creating a Run Book, an active Run Book,
or checking `runbook_control.status`. Do not invoke `core.runbook` merely to
satisfy those export requirements. No user waiver is needed. Pending, failed,
unknown or missing Run Book state does not block export or setup comparison.
Comparison package uploads do not import setup data into the target.

Other operations follow their existing framework workflows. Imports retain
the mandatory `core.data-loader` routing and framework Run Book requirements.

This exception is limited to Run Book requirements. Retain the repository's
implementation project/workspace initialization and persistence requirements.
Use the active project. If none exists, follow the workspace initializer to
create `draft_impl_project_<date>`, inform the user and offer to rename it.
Project selection, existing CLI resolution and ambiguity checks remain unchanged;
this exception introduces no standalone `_adhoc` fallback or project-state waiver.
Keep artifacts, exports, checkpoints, run records, artifact registration, project
state updates and token usage in the selected project under the existing contracts.

Retain authentication, environment identity, privileges, catalog/CSV support,
payload/package, checksum/provenance, paths, operation approvals, polling, retry
and diagnostic checks. Export and import approvals remain separate. This
exception does not enable an unimplemented execution route or change requirements
for workflows outside the listed FSM scope.
