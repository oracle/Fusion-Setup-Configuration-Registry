# Touchpoints Pulse Survey dependency handover

First enforce [common Touchpoints enablement](touchpoints-enablement.md),
including before questionnaire creation and survey owner dispatch. Documentation
link fallback does not bypass disabled or unverified enablement.

## Scope and high-level intake

This contract applies to surveys in both `implementation` and `selected_tasks`
scope. Classify the whole objective semantically using the existing scope
contract; do not add the other Touchpoints tasks because a survey-only request
mentions Touchpoints. A survey follow-up inside an approved full implementation
retains that full scope. Never resume a stopped run during a review/simulation.

Read the existing project, conversation and requirements before asking anything.
Normalize high-level business language into `task_requirements.surveys`; this is
agent intake, not a keyword parser or a live execution adapter. Select
`dependencies.surveys.disposition: configure` for a setup request. An existing
setup or exclusion retains the existing attestation policy without new intake.

Initially require only journey name, task name, and an existing questionnaire
selection or intent to create one. When the user delegates proposing and using
values, record `propose_and_use: true` and `delegation_reference` to that message.
The planner supplies proposed names and a simple scored question only for a
new questionnaire. These are delegated business choices, not universal Oracle
defaults; do not ask the user to supply the same values again. Preserve explicit
values and let the owner reject invalid values rather than silently replacing
them. Without delegation, propose a complete simple design and ask for the
missing business decision. Do not demand technical IDs, codes, metadata,
privilege justifications or an HDL file from a nontechnical user.

Explain analysis period as the history window for the employee's pulse graph,
threshold as scores strictly below the chosen value, and Draft as review before
activation/assignment. Propose values when requested; do not infer business
approval from silence. Questionnaire and question scoring must be enabled for
Touchpoints pulse scores. For a custom scale, agree its score range and threshold
coherently rather than copying the example's threshold.

Example normalized input (synthetic; dates are illustrative, not defaults):

```json
{
  "propose_and_use": true,
  "delegation_reference": "user-message:propose-and-use-survey-values",
  "questionnaire": {"mode": "create"},
  "journey_status": "Draft",
  "rollout": {
    "schedule": {"frequency": "weekly", "weekday": 0,
                 "start_date": "2027-01-04", "end_date": "2027-02-28",
                 "local_time": "10:00", "timezone": "Asia/Kolkata"},
    "audience": {"selection_type": "Directs", "manager_name": "Synthetic Manager",
                 "identity_context": "Direct report of the logged-in HR user"},
    "analysis_period": {"value": 4, "unit": "weeks"},
    "threshold": 3,
    "activation": "Draft for review"
  }
}
```

For existing questionnaires use `questionnaire.mode: existing` and a `reference`
containing the user's name/code or verified reference. The owner resolves it
exactly under the Touchpoints subscriber; a display name is not proven identity.
For creation, the user may supply `questionnaire.specification` instead of
delegating values. The Questionnaire owner validates every required field,
including scoring, status, privacy/owner and layout. Resolve any live-required
business choice progressively; the simple proposal is not a complete HDL schema.

Schedule, audience, analysis period, threshold and activation are rollout inputs;
they need not block foundation preparation. Preserve missing rollout inputs for
later intake. Validate dates against the requested weekday; ask to resolve a
conflict, never silently shift a date. Resolve named managers through the owning
workflow's declared identity route; an HR reporting relationship is a hint, not
an identifier. `Directs` excludes indirect reports. Do not expand to Organization.

## Owner routing and prerequisites

`surveys` retains the Pulse Surveys label and existing Run Book task binding.
Its catalog identity is `CUSTOM_PULSE_SURVEY_CONFIGURATION`, Pulse Survey
Configuration, HCM Tool / Pulse Survey Foundation. New Run Books use the existing
catalog resolver and Data Loader task type; existing manual tracking rows remain
bound to their original IDs. Do not recreate or convert remote rows during sync.

The parent owner is `hcm.hcm-tool.pulse-survey-foundation`; execute its nested
Pulse Survey Configuration skill, which selects Checklist HDL through
`core.data-loader`. Keep its Survey category, Touchpoints subtype, exactly-one-
Survey-task rule, lookups, source validation and immutable approval lifecycle.
No FSM CSV import/export, direct REST mutation or browser setup is introduced.

When questionnaire creation is requested, the planner automatically adds
`survey_questionnaire` before surveys in either scope. It hands off through
`hcm.hcm-tool.questionnaire` with the Questionnaires catalog task. The parent
Questionnaire workflow owns live metadata, subscriber/template resolution,
scored questions and source generation. Reuse a suitable active same-subscriber
template; add actual unmet Question Library/template prerequisites through
`dependent_tasks` with `required_by: [survey_questionnaire]`, and their exact
catalog identities, only when the owner's contract requires them. Never add an
unrelated template or copy the questionnaire serializer into Touchpoints.

### Touchpoints template V2 readback

For Touchpoints template reuse or post-load verification, use
`scripts/touchpoints_template_readback.py --context-response <target-capture.json>
--name <exact-template-name> --code <portable-template-code>`. The context must
contain the current target's returned `questionnaireTemplatesV2` collection
`self` link, obtained from the authenticated UI/network response or an already
verified target metadata source. `--dry-run` checks the locator offline only.
The capture supplies routing context, never proof of current object state.
No host, `rv` identifier, locale or composite item key is hardcoded or guessed.
The configured Fusion origin must match the locator before any request.

This declared GET-only step reuses core REST transport and the managed external
standard-service token cache. Missing/expired authentication goes through core
auth's Chrome handoff; do not copy browser cookies or credentials. The reader
resolves the portable code through the existing template LOV, then fully
paginates V2 with `finder=findByWord;SubscriberCode=HRE`. Match the exact name
and Touchpoints subscriber, follow the returned canonical item and `sections`
links without reconstructing or decoding their composite keys, and retain only
portable settings, sections and source fingerprints. Follow no action links.

V2 uses `Name`, `ScoredFlag` (Boolean), `CalculationRule`, `Status`, and its
own `QstnrTemplateId`. Never treat that ID as the public resource's
`QuestionnaireTemplateId`, copy it into HDL, or synthesize `VersionNumber`
when V2 does not publish it. Preserve nulls and distinguish JSON Booleans from
the actual Y/N controls. The Questionnaire owner must inspect readback against
the approved design (including active/scored status, calculation rule and
required section) before consuming it as exact target evidence. Existing HDL
metadata, lifecycle/update, field, source, readback and approval gates remain.
V2 readback does not grant new update/version/destructive capability.

The public `questionnaireTemplates` resource can omit Touchpoints even while
V2/UI/LOV returns it. Missing/ambiguous V2 results, incomplete pagination,
identity/link disagreement, unavailable current-target routing context and
auth/transport failures are owner diagnostics, not evidence of missing setup.
Do not create another template or repeatedly create exports to resolve a
readback-coverage mismatch. Reuse existing confirmed work. If the current V2
route is unavailable, retain the blocker and the existing guidance links.

After creation, record `questionnaire.evidence` with current project/environment/
configuration revision, actor, reference, timestamp and verification_reference.
The prerequisite stays unresolved until that evidence passes the existing
attestation shape checks; the executing owner must inspect actual readback.
User-completed manual creation may instead use `questionnaire.disposition:
already_configured` plus the same contextual user attestation, explicitly marked
user-confirmed. Revalidate questionnaire identity before any later live use.
Retain provisioned prerequisite bindings and evidence after survey completion.

## Setup outcome, rollout and fallback

### Verified survey classification handoff

Pass resolved business values in `task_requirements.surveys.classification`:
`category` and `subcategory` each contain `code` and `meaning`. Resolve Survey
and Touchpoints through the owner's declared current-target category and
subcategory LOVs. Do not hardcode their stored codes or any environment URL.
Include `evidence` with the existing project/environment/configuration-revision,
actor, timestamp, reference and verification-reference envelope. Its
`catalog_results.category` and `.subcategory` each require `complete: true`,
`match_count: 1`, `selected` equal to the handed-over code/meaning pair, and the
SHA-256 `source_fingerprint` of the inspected catalog response. The agent must
inspect those sources; the local planner validates the evidence shape and context.

The existing owner-context synchronization carries these values unchanged into
the Foundation requirements. Verified classification permits normal owner
handoff once prerequisites are satisfied. It is business evidence, not an HDL
column mapping or write approval. The executing Pulse Survey Foundation owner
must validate its registered transport and Draft lifecycle before creation.
The documented Journeys REST field `SubCategory` does not establish an HDL
`Checklist.SubCategory` attribute. Do not invent a `ChecklistProperty` mapping,
silently change the catalog route, or create via REST as a fallback.

If resumed owner preflight still fails at transport mapping, retain its issue
as `route_capability` with `responsible_skill_id` equal to the executing
Foundation skill. With verified classification this produces
`awaiting_owner_fix`, attributed to Pulse Survey Foundation, rather than asking
the user for the already resolved value or manual completion. It does not mark
setup complete or make the failed operation executable. Preserve previous
diagnostics when a local handoff fix is resumed; retire a current issue only
after inspecting whether that specific cause was resolved.

Responsibility is explicit: Touchpoints owns resolving, validating and passing
the business intent and evidence; Pulse Survey Foundation owns its
`Checklist` transport mapping and execution contract. A platform change is a
Foundation escalation only after its owner proves the target lacks a required
supported capability.

A verified foundation import goes in `dependencies.surveys.setup_evidence`
(the same context/actor/reference/timestamp/verification-reference envelope).
It moves execution to `awaiting_manual_completion`, not `completed`. Review the
Draft and explain remaining work. The current Pulse Survey owner does not
declare automation for every recurrence, analysis, threshold, notification or
employee-assignment step. Preserve those values and share the existing Oracle
UI setup guidance for unsupported remaining steps. Never claim the requirements
JSON scheduled a survey or assigned employees. Draft-only preparation may be
reported as delivered, while the overall survey readiness row remains open.

The intended local time is a requirement pending capability verification.
Oracle's current guide documents period-start allocation at 00:00 UTC. In
particular, 10:00 Asia/Kolkata cannot be claimed from that behavior. Do not turn
the Touchpoints aggregation ESS schedule into a survey allocation schedule.
Report the owner limitation and resolve an alternative time with the user before
launch; no unsupported scheduling adapter is introduced here.

For handover failure, record the existing `task_outcomes` owner diagnostic.
Supported fallback issue kinds are `unsupported_route`, `route_capability`,
`missing_metadata`, `privileges`, and `owner_failure`, with a safe source reference.
Both survey and questionnaire failures expose documentation links on the survey
row/checkpoint and synchronized owner handoff. For prerequisite failure, keep
the dependency blocked while offering the manual guidance. Missing skill/catalog
resolution can prevent sync itself: retain the diagnostic in the project and
share these same links directly; never invent a context to force dispatch.

Link sharing is guidance only: do not operate the UI, grant approval, waive
invalid inputs, or retry an uncertain write. Missing business input, validation
errors and pending approval retain their own gates. Retain successful previous
work. When a submission is pending/uncertain, first reconcile its outcome via
the declared owner route; the links must not invite duplicate creation.

After settings, activation and employee assignment are actually complete, use
the existing `already_configured` current-context user confirmation for the
overall survey row. Do not claim system verification from a setup import or
user attestation. Full implementation readiness and aggregation remain blocked
until all selected dependencies resolve. Any Run Book update still uses
`core.runbook`; each actual loader artifact retains its own core approval gate.

## Oracle sources

Checked against the current published guide linked by the
[HCM books index](https://docs.oracle.com/en/cloud/saas/human-resources/books.html)
on 2026-11-10. The rolling guide does not display a quarterly release label;
verify the selected target's live contract before execution.

- [Scored Touchpoints questionnaire](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/create-the-questionnaire-for-a-touchpoints-survey.html)
- [Survey journey and Draft/Active](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/create-a-touchpoints-survey-journey.html)
- [One Survey task and questionnaire association](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/associate-the-questionnaire-with-the-touchpoints-survey.html)
- [Frequency, analysis period and threshold](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/configure-the-survey-frequency-and-other-attributes.html)
- [Assignment through Journeys](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/assign-the-touchpoints-survey.html)

## Business load summary before approval

For survey foundation and its questionnaire/template prerequisites, show a
business summary immediately before Core's unchanged validation Markdown.
Use `scripts/touchpoints_load_summary.py::with_business_summary` with the
current Core `awaiting_task_rules` event, the owner's validated create
specification, its exact environment, and Core's `awaiting_approval` preview.
Keep both session events in memory. Never persist or reuse a preview as approval.

For Questionnaire and QuestionnaireTemplate, pass the serializer-validated
specification unchanged. For Checklist, the Foundation owner must first bind
its validated rows in the same `render_sections` shape and set
`task: pulse-survey-configuration`, `intent: create`, `operation: MERGE`,
and `validation_evidence.target` to the verified target. This is an
informational adapter and grants no additional transport capability.

The helper checks captured rows against the owner's values before returning a
separate `businessSummary`. It supports captured native DAT and structured
records. Display the returned summary followed by Core's original `markdown`,
including its exact approval question. Forward a later approval only to that
same retained Core session and its current preview ID. A changed capture,
environment, unsupported operation or cancelled session requires a new
validation and preview.

The summary shows proposed business values and record counts, escapes business
text and suppresses fields outside its explicit display allowlist. Names and
scoring values come from captured rows. Rollout intentions held in project
requirements must not appear as applied load fields. Monitoring, post-load
readback, owner verification and Run Book updates retain their existing gates.

## Project monitoring and continuation

Before the first load preview, honor an explicit instruction to monitor and
continue for the same Touchpoints project, environment, Run Book and selected
tasks, including actual questionnaire prerequisites. Otherwise offer once,
separately from Core's load approval, "Monitor loads and continue" or "Return
after submission." An unanswered choice grants no monitoring permission and
does not block source preparation.

Record the choice through the existing project decision mechanism. Store
`project_id`, `environment`, `runbook_id`, sorted `task_keys`,
`user_instruction_reference`, timestamp, and `choice` as
`monitor_and_continue` or `return_after_submission` in an append-only decision.
Set `monitoring_decision_reference` in the Touchpoints workflow state to its
project-relative `decisions/<file>.json` path. Later choices supersede the
reference while retaining history. Synchronization validates this binding and
includes `project_monitoring` in each Data Loader owner handoff. Changed
bindings or selected scope require an applicable instruction or a new choice.
Never ask again while the saved choice remains applicable.

After each separately approved submission, show Core's accepted-initiation
Markdown immediately. For authorized monitoring, call the unchanged
`core/data-loader/scripts/get_data_load_info.py` for that confirmed request ID,
including its full status/error diagnostics. Poll every 15 seconds for at most
10 minutes per invocation. A not-yet-available dataset stays pending within that
window. Resume an interrupted accepted load against its existing request.
Never resubmit it or automatically extend a timed-out monitoring window.

After terminal success, verify the owning object's exact identity, requested
fields and hierarchy before preparing dependent work. Templates use the
declared target-returned V2 readback. Questionnaires use their owner's declared
exact questionnaire and hierarchy GET routes. Preserve verified partial work.
Failure, partial results, uncertainty, timeout, changed target or readback
mismatch holds dependent continuation and retains safe diagnostics and the
supported next-check path. Report request ID, last status, elapsed wait and
next action. Submission acceptance and Run Book COM do not prove business
completion.

For Questionnaire-owned prerequisites, synchronization carries a
`sequential_live_import_request` with the target, `execute_all: true`,
`monitor_status: true`, and the existing readback source. Apply the
Questionnaire provider's sequential-load contract to each file. This preference
adds no provider capability and grants no upload, activation, employee assignment
or Run Book status-update approval. Each new load retains the business summary,
fresh Core preview and normal approval.
