# Common Touchpoints enablement prerequisite

## Scope

Before any Touchpoints configuration or new execution, verify
`ORA_HRE_ENABLE_TOUCHPOINTS = Y` through
`core.fusion-api.apps-common.profile-options`. This applies to complete
implementation and every selected setup task: Check-Ins, Feedback, Pulse
Surveys, Nudges, other Touchpoints profile updates, Full aggregation and daily
Incremental scheduling. Actual owner prerequisites, including questionnaire
creation and Feedback profiles, also wait for this common gate. A caller need
not name the profile in its prompt.

Planning, simulation, local artifact preparation and status review may continue
without enabling anything. Pure profile reads and explicit enable/disable
administration go through the existing provider directly; do not add a
self-prerequisite. Normalize those requests into `task_requirements.profiles`
with `code`, `requested_value` for a change, or `operation: read` / `status` for
a read. A standalone enable request uses that existing profiles row. An explicit
disable combined with configuration/execution is a scope conflict: stop for
resolution, never silently replace N with Y or perform enable then disable.

## Evidence and declared read step

Use the same provider/evidence discipline as
[Feedback prerequisites](feedback-profile-prerequisites.md). During authorized
execution, before final task mapping and again immediately before live owner
dispatch, invoke:

```bash
python3.12 scripts/touchpoints_enablement.py --input <workflow-state.json> \
  --live-read --base-url <exact-environment-url> --reference <provider-read-reference>
```

This is the declared enablement read operation. It reuses the existing shared
transport/cached-authentication adapter, allowlisted to two GETs: the exact
profile definition and its SITE values. It performs no write, login, refresh,
or retry of a mutation. Missing authentication follows the routed Chrome handoff.
Stopped/paused/abandoned runs cannot access the tenant. Do not invoke this read
as an exploratory shortcut outside the active project workflow.

Persist returned `state` through the existing artifact/state managers, rerun
the authoritative planner and synchronize owner handoffs. The evidence field is
`touchpoints_enablement_evidence`, containing project, environment, configuration
revision, provider, SITE level, actor, timestamp, reference,
verification_reference and `values.ORA_HRE_ENABLE_TOUCHPOINTS`. The expected
provider is `core.fusion-api.apps-common.profile-options` and the required
verified value is literal `Y`. Default product behavior, user confirmation,
an enabled Feedback profile, or another environment's evidence is insufficient.
Validate the live profile definition and supported level before any mutation;
do not treat this baseline as proof of updatability, privileges or approval.

On read/write/refresh failure, preserve the diagnostic in
`task_outcomes.touchpoints_enablement.issue`, using the existing issue-kind
classification and a sanitized source reference. That issue invalidates a
previous successful receipt for continuation. Do not fall back to cached Y.
A subsequent successful provider refresh replaces the receipt and clears the
current issue. Preserve historical failures in project diagnostics/run records.

## Planner, owner and Run Book behavior

- Verified Y: no extra task when no enablement row is already bound.
- Disabled, absent or unknown evidence: exactly one automatic
  `touchpoints_enablement` prerequisite, displayed as **Enable Oracle Touchpoints**.
  Unknown evidence requires a provider read first, not an inferred write.
- Failed or ambiguous read: retain the blocker, resolve the technical issue or
  report the limitation. Do not ask the consultant to certify a profile value.
- Use the existing profile provider to read before preview, skip already-Y
  values, preview the exact required SITE change, obtain its exact approval,
  execute once and read back. Neither a Run Book approval nor general task
  approval authorizes that write. This adapter never writes profiles.
- After verified enablement, synchronize completion through `core.runbook` and
  refresh the snapshot. A bound enablement task remains in the plan as verified
  Completed, preserving task ID and ordering.

The catalog identity is Manage Administrator Profile Values
(`FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`) under Global Human Resources /
Global Human Resources Common, as declared by the effective catalog. Its
execution route is profile-provider and tracking type is manual, never Data
Loader/CSV. This association distinguishes it from Feedback's Performance
Management / Performance Management Common profile task in the same Run Book.
Do not fabricate a catalog entry or rename/recreate an existing remote task.
Existing requested profile rows/bindings are preserved; the provider's fresh
read avoids writing the same enabled value twice.

The automatic key/requirements cannot be supplied or overridden by caller
`dependent_tasks` or `task_requirements`. All selected tasks and actual owner
prerequisites depend on this row when present. Every synchronized handoff
includes `mandatory_touchpoints_baseline` and
`refresh_touchpoints_enablement_before_execution`. Refresh before executing the
next owner operation; changed/disabled values reopen the gate. An enabled
profile never proves that task's write privilege or grants write authorization.

Feedback's two mandatory profiles remain separate and gate Feedback only after
common enablement. Survey failure links remain available as guidance, but never
permit live handover or manual creation to bypass this gate. Existing ESS
handoff checks consume the same plan, so disabled/unverified enablement blocks
Full submission and Incremental scheduling even in standalone scope.

## Sources and validation

Oracle's current published [Enable Profile Options](https://docs.oracle.com/en/cloud/saas/talent-management/fatau/enable-touchpoints-profile-option.html)
requires `ORA_HRE_ENABLE_TOUCHPOINTS` enabled to use Touchpoints and describes
Manage Administrator Profile Values with value Y. Reviewed on 2026-11-10 against
the rolling documentation; verify the selected target's live profile definition.
This common enforcement is an FSCR implementation policy using that documented
product prerequisite. VB Studio visibility properties are outside this scope.

Local tests cover each selected task, complete setup, enabled/disabled/absent/
invalid evidence, failed refresh, stale/wrong-target receipts, separate Feedback
profiles, questionnaire ordering, retained bindings, exact provider GETs,
override rejection, administrative enable/disable exceptions, stopped runs and
the existing ESS submission boundary. `--dry-run` makes no external calls.
