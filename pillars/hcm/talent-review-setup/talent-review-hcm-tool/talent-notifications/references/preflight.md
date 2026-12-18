# Talent Review notification preflight

## Prepare the project task binding

The shared task code is also used by Profile Management. When preparing this project's setup-task plan, select the catalog-matched `pillars/hcm/talent-review-setup/talent-review-hcm-tool/talent-notifications/SKILL.md` explicitly for `Talent Review Setup` / `Talent Review HCM Tool`. Retain the generic resolver's candidates as provenance. Use `core/runbook/scripts/task_context.py`'s `build_task_context_from_setup_task_plan` to construct the context from that explicit plan; retain the task code, name, sequence and business objects. Update only the selected project's local planning artifacts through the project artifact/state services. This local binding is not a Run Book creation, merge, task update or import approval. Never accept the Profile Management alias merely because it sorts first. Preflight blocks a wrong selected skill.

## Validate before export

Use the existing notification workflow context pattern: a project-owned JSON
document carries the selected environment origin. Before export, populate only
the environment fields from the active routed workflow's selected environment
context; do not copy OAuth configuration, credentials or tokens. Retain the same
profile selection for the shared executor. The environment name must match
`--environment`, and the HTTPS origin must match the active Run Book target.

```json
{"environment_name":"<selected-environment>","environment":"https://example.test"}
```

This is local routing input, not proof of configuration trust, authentication
or privileges. Do not derive it from an uploaded archive or pasted host hint.
Use the same environment origin in the existing review/selection context after
the approved export, adding its independently validated export fingerprint.

Run the offline domain helper from the repository root:

```text
python -B pillars/hcm/talent-review-setup/talent-review-hcm-tool/talent-notifications/scripts/notification_preflight.py --project-root project/{project_id} --context project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-hcm-tool/talent-notifications/current/context.json --environment <selected-environment> --sequence <positive-task-sequence> --dry-run
```

`--context` is required and must resolve inside the selected project. It replaces
the former `--properties` input. The helper checks the Talent Review
offering/functional area/task and flags against both effective catalogs, exact
project task identity/sequence, active Run Book binding and matching workflow
HTTPS target. It does not load Core authentication modules, read OAuth
configuration or trust storage, authenticate, write files or call the network.
A local failure exits 2 with a redacted diagnostic; do not continue to export.
Exit 0 returns `ready_for_export`, the checked `target_environment`,
`configuration_trust=not_tested`, `authentication=not_tested`,
`authorization=not_tested`, and `external_calls=0`.

There is no separate mandatory role-access-check capability or guessed role
list. Local readiness does not validate OAuth configuration or prove access.
The shared task-level export executor must use the same selected environment
profile and compare its configured target with the preflight target and active
Run Book before dispatch. Core retains required configuration, OAuth trust and
authentication validation; local context or `ready_for_export` cannot waive
those checks. If the route cannot establish the same profile/target or any Core
check fails, block execution. Present that exact target and request at the
existing export approval gate and retain the single-submission contract.
An accepted request establishes permission for that operation only; it does
not establish import permission or completion. Preserve classified
authentication/authorization errors from the executor. Do not repeat a live
POST to test permissions or retry a denied or uncertain mutation. Apply the same
profile/target binding and Core checks through Data Loader for import and
through the shared executor for readback export.

After export completion use the shared validator and exact HRR inventory resolution. Only the confirmed notification and explicit requested state may reach package preparation. The existing Data Loader preview/approval remains authoritative. A new project must finish Run Book creation and display its dashboard before any downstream action. Missing routes, failed/unknown Run Book creation, target conflicts or invalid task contexts block execution.
