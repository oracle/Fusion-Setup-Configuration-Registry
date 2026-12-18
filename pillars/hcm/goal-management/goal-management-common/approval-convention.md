# Goal Management Approval Convention

Use this convention for Goal Management REST mutations, ESS submissions, and
other live operations whose owning workflow requires explicit approval. When a
request is routed through `core.data-loader`, its approval contract remains
authoritative.

## Business review before Data Loader approval

For Review Periods, Goal Plans, and Performance and Development Library Goals,
show a concise business review during owning DESIGN, before Core source capture.
Use the resolved prepared data to state:

- the target environment and specific action: create, update, associate, or activate;
- the affected business names and number of business records or associations;
- the material values being set, such as dates, status, profile-to-plan or
  goal-to-plan mapping, and the resolved assignee edit permission; and
- the expected result of this load, distinguishing plan setup from employee assignment.

Lead with the action, for example: "Prepared two eligibility profile associations
on <environment>." Use a compact table for multiple targets or mappings. Count
business records or associations explicitly; do not substitute file counts or
HDL component-row counts. Derive names and values from the prepared data, not
from filenames. Identify the current stage within its existing Goal Management task and state
any remaining required business outcomes. Refresh the review if that data changes. This review is informational and must not ask for another approval.

Explain the upcoming standard prompt in the business review:

> In the following validation table, Passed and Errors: None mean the checks
> succeeded. The load then awaits your approval before submission.

Do not claim validation passed before its result is available, or describe a
prepared, validated, or submitted load as successfully applied or verified.
For an actual blocker, state the failed check and corrective next action.

Core's approval Markdown remains verbatim and separate from this owning review.
Do not prepend or append text inside the returned approval message, rename its
heading or columns, replace its question, or add a renderer or second approval.
Core continues to own capture, preview binding, contextual approval, expiry,
submission, and reporting. The general approval preview below applies to
operations whose approval is owned by Goal Management, not Core Data Loader.

### Default summary at the approval handoff

The earlier DESIGN review does not replace the summary at approval time.
For every initial, follow-up or refreshed load preview, the Goal Management
loader guard returns a separate `businessSummary`, built from its validated
captured business rows, reference evidence and available verified current state.
The host must display this summary immediately before Core's unchanged Markdown;
the user need not request it or open DAT/XLS files. Never present only the file
validation table. Keep the summary outside Core's approval message and ask only
Core's existing approval question. This informational formatter does not replace
Core's renderer or approve any operation.

Show the action, environment, business targets/counts and proposed values;
show current → proposed when a matching fresh current record is available.
If a reference has no verified name, show its captured reference rather than
inventing a name. Redact employee identifiers and omit credentials, source
fingerprints and authentication material. Include only actual required next
stages from the approved task plan; optional activation must remain optional,
and explicit inactive intent must not promise activation. If those stages are
not known, make no follow-up claim. A fresh preview needs a fresh summary.
Do not persist Core approval messages or additional payload copies for display.

## Approval Preview

Immediately before the live operation, show one current preview containing:

- the exact Fusion environment or hostname;
- the operation, target, and business effect;
- the exact payload, immutable import artifact, or ESS parameters, as applicable;
- the relevant current state, proposed state, and expected impact; and
- whether the approval covers one operation or a clearly enumerated batch.

Retain the complete SHA-256 fingerprint or structured approval envelope
internally to bind approval to the preview. Do not require the consultant to
copy or repeat a fingerprint, and do not expose an internal hash or artifact
path solely to collect approval. Show it only when the user explicitly requests
technical integrity details or when it is needed for a diagnostic.

Use this consultant-facing prompt by default:

> Reply `Approve`, `Yes`, or `Go ahead` to continue.

## Accepted Approval

Accept a clear contextual affirmative such as `approve`, `approved`, `yes`,
`go ahead`, `proceed`, or `submit it` when all of these conditions hold:

1. The response immediately follows the approval preview.
2. Exactly one unchanged preview is pending, or the response unambiguously
   identifies one pending operation or an explicitly combined batch.
3. The response is unconditional and contains no requested payload, target,
   environment, route, or sequencing change.

Do not require a fixed keyword. A request to create, update, activate, assign,
submit, or execute that precedes the final preview is not approval for the live
operation.

## Approval grouping versus transport

Keep approval cardinality separate from transport cardinality. “One approval,”
“approve all,” “single approval gate,” and similar language may select one
approval group for a fully enumerated ordered plan. They do not select an ADF
batch endpoint, a `parts` envelope, or any other HTTP transport. Resolve every
operation's current supported method, path, media type, concurrency contract,
and body shape independently after classifying the business operation.

When batch transport is unsupported but each item operation advertises PATCH,
render one approval group containing the ordered independent PATCH requests.
Disclose that the group is not transport-atomic, verify after every request,
and stop on the first failure or changed precondition. Never fall back from a
rejected batch to PATCH, or from PATCH to batch, without a newly resolved
preview and fresh approval. If any operation has no authoritative contract,
block the complete group before the first write.

## Invalidation and approval groups

Invalidate approval and produce a new preview when the environment, operation,
target identity, current state, payload, artifact, ESS parameters, expected
impact, or operation order changes. Reject negative, conditional, ambiguous,
stale, and different-preview responses.

Immediately before execution, recompute the canonical fingerprint from the
actual environment, route, operation, identity, payload or ordered steps and
preconditions. Comparing two cached hash strings is insufficient. Builders
snapshot caller input; runners use the exact preview and the applicable
`approval_is_current` helper. Re-read and compare state-dependent preconditions;
a changed target/state requires a new preview. For a Library Goal status update,
pass the fresh full `current_state` to `approval_is_current`; absent or changed
precondition values invalidate approval. For Library Goal verification,
pass current metadata (including localized availability meanings when resolved)
to `verify_created_goal`; compare every approved field and verify any declared
generated GoalId/GoalExternalId relationship before completion.

When several operations are pending, either:

- request approval for each labeled operation separately; or
- show one complete, ordered approval-group preview and request one approval
  for that exact plan. The preview must distinguish one transport request from
  multiple transport requests.

Never infer that approval for one operation authorizes a different mutation,
an automatic retry, a fallback route, or a later Run Book status change.

Direct REST mutations are disabled under [rest-execution.md](rest-execution.md).
Existing REST preview approval helpers remain offline validation only and cannot
approve execution. For supported writes, preserve the owner business checks and
use Core Data Loader's exact artifact preview and approval contract. Old REST
approvals and recovery decisions cannot authorize a new loader submission.

## Final task completion review

Apply [business-completion evidence](task-completion-evidence.md). After every
required business outcome is verified, obtain one final task completion decision,
or honor a previously approved conditional completion only after its conditions
are verified. This is not a second approval for a Data Loader load. Record the
business decision using existing project services. Invoke Core Run Book for any
requested status change and follow its own approval contract. Never rewrite a
Core dashboard's COM value or reopen a remote task merely to align its display
with unfinished local verification.
