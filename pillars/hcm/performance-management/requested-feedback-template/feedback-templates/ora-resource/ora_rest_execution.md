# Feedback Templates Read-Only REST and Data Loader Validation

## Execution boundary

All Feedback Template create/update operations use `core.data-loader` through
[the HDL handoff contract](ora_loader_execution.md). REST is read-only.
Explicit REST writes and a REST replacement after loader failure are unsupported.
A saved REST preview, approval envelope or `rest_choice` never authorizes a write.
`scripts/run_feedback_workflow.py --execute` fails closed before authentication,
reads, attempt-marker creation or mutation. The task's CoreClient accepts GET
with no request body only. No direct POST/PATCH execution exists in this task.

Declared GET validation and verification run without consultant approval.

## Read operations

Use the configured target and
`/hcmRestApi/resources/11.13.18.05/feedbackTemplates` through
`core.fusion-api.rest-api-client`. Send `REST-Framework-Version: 9`.
`list_templates` and `get_template_by_exact_name` are the only REST operations
in `ora_rest_execution.json`. GET has no body. Pass `q`, `fields`,
`onlyData=false` and `limit` as separate query parameters, encoded once.
Escape single quotes with `literal`. Exact-name reads require exactly one match
for an update and zero matches for a create; do not use a default item or
collection representation to infer that a field is absent. Preserve returned canonical links
and ETags for fresh identity/state validation. Do not copy runtime UUID routes.
A 401/403, host mismatch, incompatible shape or incomplete pagination blocks
validation; do not invent an alternate endpoint or write-privilege receipt.

## Loader field contract

`loader_operations` declares enabled create/update business-field schemas and
Core `RestAction` values, not HTTP endpoints. Each entry delegates execution to
`core.data-loader`. The existing shared business checks consume these schemas.
General feedback maps to `TemplateType=ORA_GENERAL`; goal feedback maps to
`ORA_PERF_GOAL`. Active/Inactive maps to `StatusCode=A/I`. Resolve the current
questionnaire ID. Manager selection All maps to `ShareWithManagers=ALL` and
requires no supervisor-type lookup. Specific selections require the complete
`PER_SUPERVISOR_TYPE` lookup through `core.fusion-api.apps-common.lookups`.
Map only requested goal attributes and preserve their source order.

A target-bound strict ADF_REST registration, real UCM template, supported
operation, keys, field mapping, relationships and value semantics are required.
A compatible REST GET does not establish loader capability. Core validates the
captured source and owns its immutable preview, approval and one-shot submission.
No task-local REST approval or payload digest substitutes for the live Core session.

## Mandatory task entry point

For conversational creation, run offline `plan_requirements` with
`template_type`, `questionnaire_intent` (`unspecified`, `existing` or `create`),
`requested_questionnaire` name/code, `requested_channel` and `business_values`.
AUTO/HDL/Data Loader select Core; unsupported channels do not silently convert.
Business fields are `name`, `status`, `manager_types` and applicable goal attributes.
Missing business values return `clarification_required`, `missing_business_fields`,
`follow_up_questions`, confirmed values, `next_action=ask_user`, and no executable
tasks. Merge explicit replies and rerun. A source CSV/BRD does not select transport.

Every intake result retains both mandatory SITE prerequisites:
`HRA_REQUEST_FEEDBACK_ENABLED=Y` and `ORA_HRA_REQ_FEEDBACK_REDWOOD_ENABLED=Y`.
The parent profile workflow verifies them before dependent writes. Unknown or
non-Y values block the dependent change until its owning approved route verifies Y.

General Feedback permits the existing Questionnaire provider creation route.
Performance Goal Feedback requires seeded `PERF_GOAL_QSTNR_V1`; custom creation,
cloning, renaming or replacement returns `unsupported_request`. A missing seed
is a prerequisite failure, never a creation fallback.

For questionnaire creation use `questionnaire_handoff` at
`before_questionnaire_creation`. Preserve the complete `provider_specification`,
its digest, exact subscriber/template restrictions, requested components and
`questionnaire_task_context` with `HRT_MANAGE_QUESTIONNAIRES` before
`ORA_HRA_FEEDBACK_TEMPLATES`. Only `handoff_ready` with the same-checkout provider
permits provider validation. An absent provider returns `PROVIDER_SKILL_UNAVAILABLE`.
Handoff does not submit a questionnaire or mark creation complete.

For association use `associate` at `before_association`. A newly created
questionnaire requires target-bound `provider_outcome` with status `verified`,
`candidate_code`, `candidate_id` and `specification_sha256=digest(provider_specification)`.
Its `content_verification` must bind that same design and identity, prove requested
content, and contain equal SHA-256 expected/observed content digests. These checks
are mandatory before the Data Loader handoff, not just at completion. Failed,
partial or uncertain provider outcomes block association. Existing-questionnaire
selection requires current eligibility and exact association readback; content
verification is `not_required` because this workflow did not create its content.

For ordinary edits use `update_template` at `before_template_update`, with
`operation=patch_feedback_template`. Preserve questionnaire/type and include only
requested changed fields. In-use templates allow Name/Comments only. No change
returns `NO_CHANGE`. Goal activation retains the target-bound impact review;
General Feedback activation does not use that goal-only policy.

All evidence envelopes contain the same target/resource-version/run `context`,
`source_ref`, `verified=true`, `conflicting_evidence=false`, and timezone-aware
`checked_at`/`expires_at`. Record actual evidence; never extend timestamps without
rechecking. `preflight` includes the environment alias, collection path, current
complete template for updates or `name_available=true` for creates, and the
shared inputs, identity, authenticated_access, catalog, manager_type, artifact_paths
and lifecycle checks. `attempt_file` remains an absolute project marker path;
an existing marker blocks another handoff until reconciliation.

Run Python 3.10+ from the task folder:

```sh
python3 scripts/run_feedback_workflow.py --input /absolute/project/spec.json --dry-run
```

`--live-read` performs declared GET checks only. Successful loader planning returns
`loader_preflight_required` or `data_loader_handoff`; it never authorizes submission.
At Core's `awaiting_task_rules`, evaluate captured records in memory using
`plan(spec, live_client, loader_event=event)`, then require
`source_business_validation=passed`. Present Core's preview and obtain approval
in that retained session. Changed source/evidence requires fresh validation.

## Verification and recovery

After approved loader submission, follow Core's status contract. Exact-name GET
must verify every requested field and preservation of unchanged fields. For
status changes, compare the requested status code and allow its derived meaning
to change. `GoalAttributeList` and `GoalAttributeListCount` must match. Verify newly created questionnaire
content through its owner before consumer association. An unsuccessful readback
is failed/partial; never retry or report completion without verification.
Persist sanitized outcomes under the active project, with target, operation,
request IDs, stage, failure class and safe next action. Redact secrets. Retain
accepted/uncertain submission markers and reconcile exact identities before any
separately approved correction. Core owns timeouts, import logs and submission;
no direct REST write is a recovery option.

## Questionnaire metadata recovery

Apply this procedure only to General Feedback custom questionnaire creation
after consumer compatibility and the refreshed Questionnaires task handoff
are ready. The existing Questionnaire provider owns every metadata and build
step below; this wrapper does not invoke a loader or parse DAT files.

| Situation | What Happens |
|---|---|
| A supplied Questionnaire DAT contains METADATA | Treat it as dated reference evidence. Preserve its artifact identity and hash in the project; obtain the current target contract through the provider before generation. Do not embed its path, columns, names, defaults or UCM ID in reusable code. |
| A prior inspection or sample helper failed | Preserve the exact diagnostic, then have the provider evaluate the existing strict core Data Loader metadata path with attribute-schema fallback disabled. Resolve the exact Questionnaire business object and freshly retrieve the UCM template referenced by its current detail. Do not require sample generation to succeed before this check. |
| Fresh strict metadata validation passes | Record the resolved target and release, business-object identity, current UCM content ID, template filename and SHA-256, retrieval time, schema source UCM_TEMPLATE, requested components, and applicable attribute, key and operation evidence in a new provider run. Continue provider validation from that evidence; retain the older failure as history. A schema pass alone does not verify creation or authorize import. |
| An unused optional component has no attribute rows | Preserve the observed response and requested scope. With a valid current UCM template, let the strict provider/import checks determine applicability; do not synthesize its schema or make an earlier sample-fallback exception the creation result. Missing evidence for any requested or target-required component remains blocking. |
| The current UCM template has no METADATA, has the wrong root, or fails strict validation | Stop generation and report the current provider/core failure. A supplied local DAT cannot override this failure. Record any returned Oracle generation error and route remediation to the provider owner; do not refresh the business object, upload, retry a write, or change execution routes here. |
| The design does not request a questionnaire template or translation | Resolve those dependencies only if the current provider contract requires them. Do not make QuestionnaireTemplate or its translation generation a prerequisite solely because reference files were supplied. If a template is requested or target-required, its exact active compatible identity remains mandatory. |

Once all provider gates pass, use its existing DAT construction procedure with
the selected attributes in current-template order. Include only requested and
target-required components and values; retain portable keys and approved
business values. The core Data Loader still validates the immutable artifact,
task context and approval before submission. Creation readback and the separate
before_association compatibility check remain required before Feedback Template
preview. Preserve existing attempt markers and approval boundaries when resuming.

Source: [Oracle HCM Data Loader: Generate and Use Template Files](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/generate-and-use-template-files.html).
Regression coverage: tests/test_questionnaire_metadata_recovery.py exercises
the existing strict core reader with synthetic target responses and no live calls.
