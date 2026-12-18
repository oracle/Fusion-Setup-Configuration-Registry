# Goal Management loader validation

For create/update, [provider capability routing](mutation-routing.md) is authoritative: use supported Core Data Loader providers and follow the declared pre-submission HDL recovery. Direct REST mutation and recovery are disabled.

Applies to Review Period, Goal Plan and both Library Goal owners. This is an
internal owning-workflow guard, not a new loader or standalone write CLI.

During owning DESIGN, before Core capture, present the
[business review before Data Loader approval](approval-convention.md#business-review-before-data-loader-approval).
This is required for all four owners and both native and FSCR loader routes.
State the current business action, environment, affected names/counts, material
values and expected result from the prepared data. Explain the meaning of
Passed / Errors: None without claiming checks have already passed. Refresh
the review when prepared data changes; it adds no approval or execution step.
Once Core captures the source, retain the captured-source validation rules below.

1. Resolve current project binding, exact task and queue through existing Core
   and Goal Management controls. Start the selected Core persistent session.
   Evaluate its captured records/native sources, never a reopened source file.
2. Follow the owning registry from INTAKE through applicable dependencies,
   lookups, defaults and design, then loader validation. Perform every applicable
   business check, including current privileges, writable metadata, exact keys,
   duplicates, merged update state, status codes, date bounds, child relations,
   usage/delete restrictions and concurrency requirements. Unsupported required
   concurrency protection blocks the load; do not silently omit it.
3. For native Goal Plan/Library Goal HDL, run existing execution preflight on the exact
   captured content, using protected temporary copies where its file API requires
   them. Verify all captured members, not just the first record. Keep its report
   in memory as validation evidence; do not replace Core's execution plan with
   a legacy finalData envelope. FSCR Goal Plan/Library Goal and Review Period
   sources use Core's registered ADF_REST schema validation and the owning
   business rules, never the native DAT validator.
4. Construct `GuardedApproval(context=..., send=..., refresh=...)` from
   `scripts/goal_management_loader_guard.py`. Context contains Core's `plan`,
   resolved `task`, current `control_inputs` for `resolve_controlled_next_task`,
   ordered `node_results` (`id`, declared `outcome`, nonempty `evidence`), ordered
   Core `rule_results`, and complete relevant `preconditions`. Node results end
   just before HDL_READY/LOADER_READY. Skipped/overridden guidance, missing nodes,
   changes to captured data and validation failures block. Nonapplicable checks
   are explained inside the evidence of their evaluated node, not waived.
5. `send(command)` forwards JSON to the same retained Core process and returns
   its parsed event; no retry, alternate session or alternate mutation path.
   `refresh()` reruns owning business validation and Core project/task binding
   checks with fresh declared reads and returns the same context arguments.
   Compare business values, environment/binding, metadata/concurrency, identity,
   duplicates, usage, rule outcomes and payload-derived validation. Keep actual
   read timestamps in runtime diagnostics outside the comparison, so unchanged
   data read later compares equal. Never echo cached evidence as a refresh.
6. Call `guard.preview()`. Display its separate `businessSummary` immediately
   before Core's returned Markdown on every preview, including follow-up and
   refreshed sessions, without waiting for a user request. Present Core's
   Markdown verbatim as the sole loader approval prompt and retain this
   guard and Core process in memory. Only after the user's contextual approval,
   call `guard.approve(preview_id)`. It refreshes before forwarding approval,
   cancels on failed/changed evidence, and consumes its handoff once. If cancelled,
   create a fresh source/session/preview and obtain new approval. Never replay
   approval after losing either process or guard. Do not directly send `approve`
   from a Goal Management workflow. This adds no second approval question.
7. Core alone serializes/uploads/initiates. Retain existing no-retry, status,
   error reconciliation and post-load verification rules. Verify requested and
   protected fields before claiming completion.

## Project monitoring choice

The owning Goal Management workflow offers this choice once, before the first
Core approval preview for the current Run Book project, including when entered
through a task-local skill. Honor an already explicit monitoring instruction
without asking again. Use this consultant-facing question:

> For this Run Book project, should I monitor all Goal Management Data Loader
> and ESS submissions, verify their results, and prepare the next required step?
> Each new submission will still require its normal approval.

Offer **Monitor all submissions and continue (recommended)** or **Keep existing
behavior**. Explain that existing behavior returns after Data Loader initiation;
ESS retains its own submission-and-monitoring contract. Keep this preference
question separate from, and before, Core's unchanged approval Markdown. Never
interpret an answer to this question as approval to upload, load or submit ESS.
If declined or unanswered, do not infer monitoring consent or weaken ESS's
existing monitoring requirement. Local preparation may continue while awaiting
the preference; this optional choice does not introduce a new execution blocker.

Persist the offered choice or existing explicit instruction through the existing
project decision mechanism. Record its provenance, answer (including declined
or not provided), project, environment, Run Book, approved Goal Management
scope, monitor-until-terminal and continue-after-verified-success intent.
Retain the decision reference on continuation; consult it across tasks and
resumed sessions rather than asking repeatedly. Do not copy approval objects
or infer consent from a plan approval, load approval, default selection or
silence. A changed project/environment/Run Book or expanded scope requires an
applicable explicit instruction or a new choice; an explicit later user change
supersedes the preference without rewriting its history.

An affirmative choice is the user's explicit status/progress/results request
for every current and later submission within that binding. It covers both
Library Goal variants, Review Periods and Goal Plans, every supported native
or FSCR loader route, and their requested child loads, External ID finalization
and lifecycle stages. It does not add provider capability, approve optional
operations or authorize delegated Common-provider work outside that scope.

Return Core's accepted-initiation Markdown immediately after each separately
approved submission. When the explicit monitoring instruction applies, then
use only the existing Core status helpers for its confirmed request. For
multiple accepted loads, reconcile every request before
advancing dependent work. Keep checking a not-yet-available status record within
the bounded monitoring window; it is neither success nor proof of failure.
Persist terminal status and sanitized diagnostics, then perform the owning
object's fresh business verification before preparing the next permitted
operation/task preview. Preserve the businessSummary immediately before Core's
verbatim approval Markdown on every new preview. Monitoring never bypasses a
new submission approval, final task review or Run Book status-update gate.

Use the owning workflow's bounded timeout and polling settings; do not wait
indefinitely. Failure, timeout, uncertain dispatch, changed state or failed
business verification stops dependent continuation with the environment,
operation, known request ID, last status, elapsed wait and supported next-check
path. Preserve partial successes. Resume by checking the same known request;
never resubmit or extend a timed-out monitoring run automatically. ESS keeps
its existing durable checkpoint, separate approval, Core polling and assignee
reconciliation requirements. No new loader, scheduler or polling engine is added.

For provider classification follow the shared provider-specific schema rule in
[mutation-routing.md](mutation-routing.md#provider-specific-schema-compatibility).
When supplying `providerSchemaEvidence`, bind `capturedLoaderSchemas` from all
immutable Core session schemas, including separate DAT members. Refresh current
provider metadata through the existing callback; preserve raw types and every
existing child/package preflight. The guard reuses the capability selector,
rather than making an independent type classification.

This is trusted workflow enforcement, like the REST owning callbacks, not an
OS security boundary. The generic Core APIs remain callable. Do not change Core
override behavior for other products. A future server change between fresh reads
and asynchronous application still requires supported server concurrency and
post-load reconciliation; local checks cannot eliminate that race.

REST batches retain every owner check and the REST executor. FSM setup imports
retain setup-data validation and may not substitute for entity CRUD. ESS
assignment and Common provider mutations retain their provider-specific gates;
the loader guard neither authorizes nor implements those operations.


### Goal Plan create permission capture

Before Core capture, resolve every new HR performance plan-goal's
`AllowKeyAttrUpdateFlag` using `resolve_goal_edit_permission`: omitted is false,
explicit boolean choices are preserved. Native HDL uses the Goal component;
FSCR uses its verified registered object mapping. Never copy a library default.

The Goal Plans host must supply `preconditions.goalPermissionCapture` from the
same immutable Core source: `sourceFingerprint`, `complete: true`, `rows`, and
current `semanticFields` / `fieldMetadata`. Include all captured plan-goal rows
with `operation`, `object`, `values` (transport fields), and `requestedValues`
(explicit semantic user intent only). Use an empty rows list for header-only
or association-only captures. Mapping metadata must include create support,
allowedValues and a valueMap to actual JSON booleans. Do not manufacture intent
from enriched defaults. The guard rejects omitted or mismatched captured flags
and rechecks the entire evidence before approve. Unsupported mappings block;
never switch transport to bypass this check.

Show the resolved permission in the owning business review before Core capture.
Preserve Core's returned approval Markdown unchanged. After execution, freshly read
stored goals, map permission to a boolean, and call
`verify_goal_edit_permission(actual, approved)` before task completion or
assignment. Missing/mismatched values are failures, not successful completion.

### Classify supplied templates before preparation

For `libraryGoals`, `goalPlans` and `reviewPeriods`, a DAT containing only
COMMENT/METADATA lines is a schema reference, not populated load data. Check its
exact sections and columns against Core's current strict registered schema;
download suffixes such as `(1)` do not change the object discriminator. Keep
native `ContentItem`/`GoalPlan` contracts separate from these ADF_REST objects.

An Oracle ADFDI workbook with `_ADFDI_Parameters`, `_ADFDI_Metadata` and empty
visible sheets is not a Core editable loader workbook. Preserve the supplied
file; do not rename its generic sheets or interpret hidden integration metadata
as business rows. Use Core's existing sample-generation workflow to prepare an
editable workbook when requested, then populate approved business values.

Template columns do not establish writability. Retain schema sections (including
DFFs) as references, but populate only operation-supported fields and requested
children after the normal identity, relationship, date and permission checks.
Keep FSCR date strings and `RestAction` semantics; resolve omitted HR plan-goal
`AllowKeyAttrUpdateFlag` to false through the existing business rule. A successful
schema comparison does not authorize a load or establish business verification.

## Library Goal reference prerequisite

For both Library Goal variants, apply [shared reference resolution](library-goal-reference-resolution.md)
before preparation and again during approval refresh. Capture all resolved
values against the actual transport rows; the immutable artifact/source
fingerprint and active run identity must agree.

## Review Period and Goal Plan references

Apply [the object reference contract](goal-object-reference-resolution.md).
Review Period and Goal Plan loader captures are mandatory; REST payloads with
reference fields require matching fresh object evidence. Existing target,
usage, permission, capability, concurrency and approval checks remain required.

## HDL failure handoff

On any provider failure, including timeout, follow [mutation-routing.md](mutation-routing.md).
Record sanitized failure evidence through `record_hdl_failure`. After a native
failure with confirmed non-submission, pass that evidence to the shared selector
for independent FSCR HDL preflight. Reconcile accepted, unknown or partial
submissions before a new attempt. Direct REST recovery is disabled.
Keep exact owner, package profile, child target and scope binding in the evidence.
Any future supported loader attempt must rerun this guard and Core's approval.
Saved REST choices cannot authorize a loader submission or bypass these checks.
