# Feedback Templates HDL Data Loader Execution

## Routing and ownership

For create/update, omitted transport (`AUTO`) and explicit `HDL`, `DATA_LOADER`,
`Data Loader` or `HDL Data Loader` select `core.data-loader` first. Internally
this is the FSCR registered `ADF_REST` loader, not native FeedbackRequest HDL.
Use **HDL Data Loader** in user messages. Do not expose the internal provider
name in routine output. Read-only operations retain their declared GET route.
Explicit REST mutation requests are unsupported; REST is read-only.
A loader limitation blocks the write until resolved. It never enables another
write transport.

Use `scripts/run_feedback_workflow.py` as the common task entry point. Its
`loader_preflight_required` result delegates discovery to the existing Core
Data Loader metadata helpers. Resolve the exact Feedback Templates registration,
its type `ADF_REST`, supported method/fields, components, keys and real UCM
METADATA template. Do not guess the discriminator, use sample-only synthesized
metadata as load authorization, or substitute runtime `FeedbackRequest`.
Keep generated FSM catalog flags separate from this registered-object route.
This task declares one template per handoff, create or update only, no delete,
batch, child mutation, native-HDL or new endpoint implementation.

The owning agent assembles `loader_evidence` only from current Core results.
It uses the existing evidence envelope (`context`, `source_ref`, `verified`,
`conflicting_evidence`, `checked_at`, `expires_at`) plus:

- `task_code=ORA_HRA_FEEDBACK_TEMPLATES`, `scope_sha256` from
  `feedback_loader_route.scope_digest(spec)` and `dispatch_state=not_submitted`;
- `state=available|unavailable|failed`; a failure/unavailability needs `reason`;
  failure also needs `failure_class` (the normalized task failure category);
- available `registration`: exact `business_object`, `object_type=ADF_REST`,
  `resource=feedbackTemplates`, `task_code`, supported `operations` (POST/PATCH),
  actual template `attributes`, and metadata-backed `field_mapping` from each
  requested business field to its loader attribute. PATCH also needs verified
  `key_attribute` and `key_source=FeedbackReqTmplId`;
- `template_validated`, `keys_verified`, `relationships_verified`, and
  `value_semantics_verified` must be true. Verify
  that blank/clear/update semantics preserve the requested business change;
  matching column names alone do not prove equivalent behavior. Ordinary HDL
  updates use the registered key and changed fields; a REST read ETag does not
  require an HDL concurrency column. If require_atomic_concurrency=true, require
  a current token plus verified concurrency_attribute/concurrency_contract_ref
  and matching conditional_headers. No atomic-concurrency claim is made for
  ordinary HDL updates.


## Shared validation and captured-source gate

Both transports call `_business_plan`; HDL cannot bypass questionnaire
compatibility/content, manager resolution, payload fields/types/enums, required
values, identity, lifecycle, activation impact, safe paths, profile readiness,
or target-bound evidence checks. The selected provider's capability check is
transport-specific; REST write capability is not a prerequisite for HDL.
Evaluate every applicable input, dependency, lookup, design and error rule,
including the parent SITE-profile prerequisites, for either route. Do not accept
an override, skipped validation, or a caller document's claimed passed result.

General Feedback may use an existing eligible questionnaire or hand new creation
to `hcm.hcm-tool.questionnaire.questionnaires`. Performance Goal Feedback must
resolve existing seeded `PERF_GOAL_QSTNR_V1`; never create, clone or substitute it.
The handoff verifies consumer compatibility; it does not prove provider presence.
If the Questionnaire provider is absent, return `PROVIDER_SKILL_UNAVAILABLE`
before provider execution, retain the reviewed handoff, and continue independent
existing-questionnaire work. Do not implement questionnaire CRUD here.

1. On `data_loader_handoff`, pass the exact mapped `record` and registered object
   to Core's existing source preparation/validation workflow. Preserve supplied
   sources; do not invent columns. POST maps to `RestAction=POST`; PATCH to
   `RestAction=PATCH` plus the verified key. No unrequested changes are allowed.
2. Start Core `scripts/upload_and_initiate.py --interactive-session <source>
   --task-context <selected-task-context> --task-name "Feedback Templates"
   --sequence <selected-sequence>` in one persistent process. Follow
   `core/data-loader/references/session-protocol.md`. Do not prepare a generated
   ZIP before approval or use the retired task-validation-envelope flow.
3. At `awaiting_task_rules`, evaluate the ordered task resources using the event's
   captured `records` and `nativeSources`. In the host's memory, call
   `run_feedback_workflow.plan(spec, live_client, loader_event=event)` to repeat
   shared business checks and compare that captured source to the mapped record.
   Do not reopen source files or persist/replay session events. The
   `FEEDBACK_TEMPLATES.LOADER_READY` gate requires `source_business_validation=passed`.
   One registered MERGE record is allowed; COMMENT/BOM/blank lines are accepted.
   Use the registered DAT filename (not a browser download suffix). Extra columns,
   including blank read-only or unrequested columns, block the load: prepare a
   minimal writable source and start fresh instead of silently dropping fields.
4. Send ordered `rules` results then `preview` on the same retained process handle.
   Display the validated handoff's separate `businessSummary` immediately before
   Core's returned Markdown on every initial, follow-up or refreshed preview.
   A pre-capture DESIGN review does not replace this captured-data summary.
   Rebuild it by repeating step 3 for each fresh session; do not cache/replay it.
   Show the environment, template, business record count and proposed changes,
   with current → proposed only from verified matching current state. Do not
   claim the prepared change has been applied. This is informational: do not
   add an approval question, alter Core's Markdown or persist its preview.
   Present Core's exact Business Object Validation Markdown and approval question.
   Forward the later contextual affirmative with the pending `previewId` only to
   that same session. Core owns frozen inputs, integrity checks, post-approval
   in-memory serialization, upload and one-shot initiation. Changed source or
   expired business evidence requires cancellation and fresh validation/approval.
   No persisted ZIP hash or approval envelope substitutes for a live session.
5. Record dispatch state before forwarding a submission; retain Core IDs and
   outcome. Submission acceptance is not a verified create/update. Follow Core's
   status/error contract when completion checking is requested, and reuse exact
   template readback to verify requested and preserved fields. Never replay a load.
   Apply the project monitoring choice below before dependent continuation.


## Project monitoring and continuation

Before the first Core preview, honor an explicit monitoring instruction for the
same project, environment, Run Book and approved Requested Feedback Template
scope. Consult existing project decisions, including `post-submit-monitoring.md`
when present; do not ask again for a choice already authorized within that binding.
Otherwise offer this once, separately from Core's approval prompt:

> For this Requested Feedback Template implementation, should I monitor the
> approved Feedback Template loads and scoped Questionnaire prerequisite loads,
> verify their results, summarize the changes, and prepare the next required step?
> Each new submission will still require its normal approval.

Offer **Monitor loads and continue (recommended)** or **Return after submission**.
An unanswered or declined choice does not authorize monitoring. Record the
instruction/choice, provenance, answer (including not provided), project,
environment, Run Book, approved task/provider scope, bounded monitoring and
continue-after-verified-success intent through the existing project decision
mechanism. Reuse the decision across tasks and resumed sessions in that binding;
a changed binding or expanded scope needs an applicable instruction or new choice.
A later user change supersedes the preference without rewriting its history.
This choice is not a load approval and is not an additional execution blocker.

For authorized monitoring, return Core's accepted-initiation Markdown immediately,
then invoke only the owning Core status/error helpers for each confirmed request
ID. Use `core/data-loader/scripts/get_data_load_info.py` and its full declared
endpoint/error contract; do not infer completion from submission acceptance or
Run Book COM. Repeat the existing helper at 15-second intervals for at most
10 minutes per monitoring invocation (or a shorter explicit user limit). A
not-yet-available data set remains pending within that window. Do not add a
scheduler, direct REST polling implementation or automatic submission retry.

Persist terminal status and sanitized diagnostics in the active project. After
terminal success, use the existing exact-template GET to verify identity and all
requested and preserved fields, including questionnaire association, manager
sharing, requested status and performance-document/goal settings when applicable.
Report verified business changes separately from the earlier prepared summary.
Reconcile every accepted request before advancing its dependent work. A failed,
partial, uncertain or timed-out load, changed target, incomplete diagnostics or
readback mismatch stops dependent continuation. Preserve partial successes and
report environment, operation/task, known request ID, last status, elapsed wait,
failure class and the supported next-check path. Resume against the same request;
never reset dispatch guards, replay a load or automatically extend the timeout.

Continue preparing the next approved operation or task only after the current
operation's business postconditions and dependencies pass. A successful create
alone cannot complete a requested association or activation outcome. Questionnaire
loads remain under the installed Questionnaire provider's validation, monitoring,
content verification and approval contract; this choice does not create a missing
provider route or authorize work outside the approved prerequisite scope. Seeded
Performance Goal Feedback questionnaire restrictions remain unchanged. Missing
provider monitoring support blocks dependent continuation rather than permitting
an alternate route. Every new load retains Core's fresh preview/approval; final
task review and any Core Run Book status-update gate remain authoritative. Do not
reopen/recomplete a remote COM task to simulate local business verification.

## Loader failure handling

For an observed loader limitation/failure, retain its actual stage/category and
reason. Missing registration is unavailable; timeout/auth errors are failures,
not proof of unsupported capability. The selector returns `blocked` with
`LOADER_UNAVAILABLE`. Resolve that failure through the owning Core workflow
before new validation. There is no direct REST write fallback, including when
an old `rest_choice` or REST preview approval is supplied.

For accepted, failed, partial, timed-out or uncertain submission, reconcile the
original request and target records before a separately reviewed correction.
The selector blocks any dispatch state other than `not_submitted`, and any
existing attempt marker. Never reset state or delete a marker to escape this
guard. Prior successful records must not be loaded again. Do not automatically
retry a submission.

## Transport-specific concurrency

Ordinary HDL updates use the live registered
key, RestAction=PATCH and minimal changed fields without inventing an IfMatch
column. Retain fresh identity/state checks during live planning and captured-source
validation, Core approval, one-shot submission and post-load readback. These
checks are not atomic protection against changes while a load is queued.
An explicitly requested `require_atomic_concurrency=true` still requires a proven
loader mapping and concurrency_verified=true; fail closed when it is unavailable.
