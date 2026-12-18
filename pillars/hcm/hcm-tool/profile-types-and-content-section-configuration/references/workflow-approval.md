# One approval for a complete Profile workflow

This skill-level policy applies only to these HCM Tool skill families and their
child tasks:

- `profile-management-content-library-configuration`
- `profile-management-data-load-migration-and-maintenance`
- `profile-rating-model-configuration`
- `profile-types-and-content-section-configuration`
- `talent-profile-notifications-and-alerts-configuration`

For these workflows, one explicit approval of the complete execution scope also
authorizes its declared ESS follow-up steps. Automatically carry that approval
into each applicable ESS handoff; do not prompt again per job or index. This is
the user-requested skill-level override of the repository's additional
immediate-before-each-ESS approval prompt. It does not change other skills'
approval rules or make an entire session, environment or project auto-approved.

## Prepare the complete execution scope before asking once

Finish the applicable task/source, mapping, catalog, target and execution-route
checks. Determine the needed ESS contracts before the final workflow approval;
a read-only prerequisite or local package does not itself authorize a write.

Show Core Data Loader's final immutable preview unchanged. Alongside it, present
one companion workflow scope that identifies:

- The current workflow and exact task(s), target environment/base URL, and
  validated load or import preview(s). Core still owns each load's live-session
  validation, pending preview ID and execution approval semantics.
- Every required or conditional ESS step: purpose, triggering condition,
  verified job definition/application, complete payload or bounded payload
  template, affected index or business-object scope, and execution order.
- All fixed parameters, including the exact index name and any `Use Existing
  Index` value. Explain when a reviewed initial-ingest step processes an entire
  index. Do not defer these decisions to a later prompt.
- Any generated-ID bindings: an explicitly named parameter may take the Content
  ID or DataSetId from the successful receipt of a specific reviewed load on the
  same target. Identify that load and binding source in the scope. This is not
  permission to use an arbitrary data set, parameter, job, index or environment.
- The declared monitoring/stop behavior and the existing prohibition on blind
  mutation retries. Conditional paths should include efficient existing/HDL
  ingestion first and the applicable initial-ingest alternative where supported.

Ask for approval of this complete workflow once. A contextual affirmative to
that combined preview supplies the load approval under Core's normal rules and
approval for all listed ESS branches. Do not ask first for load-only approval
and then present a predictable ESS follow-up as a new approval question.

The user's request to change this policy is not approval to execute an
unspecified live workflow. An ordinary create request still follows the normal
final-preview approval, except where Core's existing request-specific
same-request bypass rules actually apply. Never manufacture a user approval.

## Continue automatically within the approved scope

After approval, execute the validated load/import through its owning Core route.
Reuse successful applicable ingestion when it covers the new records. Otherwise,
select and execute the applicable already-reviewed ESS branch without another
approval prompt. Moving between reviewed conditional branches is not a scope
change, and each of several approved indexes does not need another approval.
No UI visibility check or user-run Scheduled Process is required.

Immediately before each ESS handoff:

1. Recheck the approved target, task, step condition, job/application and fixed
   parameters. Bind generated IDs only from the successful same-target receipt
   of the reviewed load. If coverage cannot be established, do not substitute a
   nearby or recent data set.
2. Materialize the exact payload from that reviewed step/template. A change to
   an allowed generated-ID value is expected resolution of the approved scope,
   not a reason for another prompt.
3. Validate the normal `approved_submission` envelope against
   `schemas/ess-delegation-contract.schema.json` version `1.0`. Set
   `approval.explicit_submission_approval=true` from the existing workflow
   approval, and set `approval.approved_payload_sha256` to the SHA-256 of the
   exact materialized payload. Canonicalize JSON as UTF-8 with sorted keys,
   compact separators, `ensure_ascii=False` and `allow_nan=False`.
4. In `audit_context`, carry the workflow identifier, actual workflow-approval
   reference and step identifier. The same approval reference can cover several
   ESS payload hashes; do not pretend the user approved each job in a separate
   message. Core ESS still submits only the exact approved payload.
5. Delegate submission/status tracking to Core ESS and retain returned request
   IDs and sanitized outcomes. Check existing requests and reconcile unknown
   outcomes before any new write. Preserve the owning workflow's serial
   execution, timeout, failure and no-duplicate rules.

Core ESS does not obtain user approval itself. The pillar supplies the
workflow-derived approval in its unchanged contract; do not disable Core
validation, invent an adapter flag or implement an alternate REST submitter.

Keep native source, Core previews, approval material and materialized payloads
in the live workflow's memory under Core's persistence rules. Do not save them,
source fingerprints or approval envelopes as a reusable project authorization.
Retain only permitted sanitized execution references/results. Resuming tracking
of an accepted request does not require submission approval or another POST.

## Changes and stopping conditions

Stop and obtain one revised complete-workflow approval when an unreviewed task,
target, source/preview, job, index, fixed parameter, schedule, scope expansion or
new write retry becomes necessary. Reuse of the original approval is not valid
for those changes. A missing/changed execution contract is a blocker, not
permission to ask for a series of speculative job approvals.

A failed or uncertain submission does not authorize replay. Diagnose and
reconcile it through the owning route; an already-reviewed different conditional
recovery step can proceed when its stated condition is established. Respect a
user stop. Keep successful creation separate from pending/failed indexing and
report concrete request IDs and the next agent-owned action.

This policy changes approval orchestration only. It does not establish new ESS
requirements for Rating Models, Profile Types, Content Subscribers or Talent
Notifications, enable unsupported creation providers, change Fusion privileges,
modify profile options/loader configuration or waive Core validation.
