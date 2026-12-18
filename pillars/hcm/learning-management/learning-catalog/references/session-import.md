# CAP and Community imports through the current session

This is the current execution route for core-compatible input files, including
sources staged from reviewed CAP/Community business intent. It supersedes older instructions to generate execution ZIPs, save preflight or
approval envelopes, or invoke a separate submit command. Core is unchanged.

## Supported boundary

| Input | Current route |
|---|---|
| Existing user-supplied native DAT or loader-compatible spreadsheet | Catalog launcher, current metadata and captured-record business-rule validation |
| Native archive | Existing Learning launcher and a qualified archive/business-rule evaluator; the catalog intent comparator does not qualify archive members |
| Reviewed conversational input | Resolve with the existing task workflow; stage its resolved fields through `catalog_intake_source.py`, then use the same session and captured-row checks |
| CAP business workbook or versioned Community workbook | Parse and resolve every selected input row with the existing task workflow; stage only resolved loader fields for each qualified unit |
| Generated subsequent staged inputs | After verified parent/association identity, resolve the next unit and stage a fresh source; each stage needs a new session and approval |
| Saved previews, approved hashes and approval envelopes | Cannot resume execution; fresh supported input/session/approval required |

The pillar may stage a private, mode-0600 native DAT solely as the public core
session's input. Build its sections from the task resolver's reviewed loader
fields. `catalog_intake_source.stage` refuses unsupported components, malformed
rows and ambiguous actions. Keep the file only until core's task-rules event
confirms the source was captured; then call `discard`. Do not place execution
sources, ZIPs or approvals in the project or version control. Never treat
staging or a matching row as permission to upload. Current metadata, identity,
privilege, duplicate/no-op and operation checks still run in the task adapter.
Do not call internal session factories, restore retired APIs, bypass core via
REST, or relabel execution payloads as sample deliverables.

## Start the session

For compatible existing-parent Community content and access additions, prefer
the [consolidated addition host](community-workbook-sessions.md#consolidated-additions-preferred).
It uses this same session, one native DAT with separate component sections and
one conditional processing decision. Existing single-component callers remain
supported. Parent creation, updates and other operations retain their adapters.

For Required/Voluntary member and Manager additions, use the
`community_membership_session_runner.py` host described in
[the membership workflow](community-membership-workflow.md#automatic-post-load-continuation).
It starts this same Catalog/Core session and carries its accepted receipt into
conditional ESS processing and exact role readback. Other operations keep the
launcher below.

From the repository root:

```text
python3 -B pillars/hcm/learning-management/learning-management-common/scripts/catalog_import.py \
  --source <selected-or-privately-staged-source> \
  --task-context <selected-project-task-context.json> \
  --task-name '<exact-task-name>' --sequence <selected-sequence> \
  --properties <selected-target-properties> --run-config <selected-run-config>
```

The catalog launcher verifies one of the exact CAP, Official, Topic or Category
skill/task-code pairs, then replaces itself with the unchanged core session.
It does not parse business content, grant permission or submit on its own.
This entry does not enable readiness waivers. Retain the live process handle and
stdin/stdout connection. Do not redirect session events or inputs to files.

## Evaluate captured data

At `awaiting_task_rules`, use the event's `records` or `nativeSources`, not a
second read of the input file. Existing business intent must be resolved through
its declared workflow. The pure `catalog_import.compare_captured` helper checks
that **every** supported captured section, header, row and value matches that
intent in order. It accepts in-memory structures only and returns counts, never
approval or passing rule results. A mismatch requires cancellation/correction.

This comparison is an additional input-integrity check. Evaluate each returned
rule resource in order and apply its identity, metadata, permission, eligibility,
no-op, relationship and operation checks. Do not fabricate passed rules. Do not
infer membership/association permissions from matching input or read access.
The host assembles the actual rule findings using the normal core contract.

For CAP retain sparse PATCH semantics, `effectiveOf=RangeMode=UPDATE`, lifecycle
qualification/default/provider/usage restrictions, contributor identity and
profile mapping. For Communities retain administrative creation context,
subtypes, import keys, parent/target separation, POST/PATCH differences, feature
dates and Required/Voluntary semantics. Unverified manager/type-change operations
remain unverified. No unsupported date-clearing encoding is introduced.

Send `rules`, then `preview`; render core's approval Markdown verbatim. After
current user approval, send `approve` and its exact preview ID to the same
process. Core alone generates and uploads payloads in memory. Never preserve an
approval for a replacement session. Cancellation, expiry, process loss and input
changes require fresh validation and approval. Unknown outcomes require
reconciliation before a new attempt.

## Results and staged operations

For single-parent creation with dependent work, select the maintained
[parent session and identity continuation](community-parent-session.md) before
submission. It captures a complete pre-create baseline and verifies the accepted
receipt in the current Core session contract. Do not use a temporary parent-only
host or the retired saved-ZIP reconciliation wrapper for this handoff.

Return accepted initiation immediately. The Learning orchestrator then follows
[automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md)
for this accepted receipt, with 30-second checks for up to 30 minutes and an
announced stop option. The shared membership runner performs this continuation
for additions; follow the Process User Access decision flow in
`community-membership-workflow.md`. A successful criteria load is not proof of
an active role. Submit or track the process only through
`core.fusion-api.ess-job-submitter`, using an established job contract, an
approved immutable payload, and the exact target environment. If the job
contract or prior automatic submission outcome is unknown, stop for the
documented manual handoff; never guess a job ID or submit a duplicate.

Staged creation is a business sequence, not an atomic import:

```text
Supported parent input -> session -> approval -> accepted initiation
  -> automatic status/readback -> verified parent identity
Supported association input -> new session -> approval -> accepted initiation
  -> automatic status/readback -> verified association
Supported feature input -> new session -> approval -> accepted initiation
  -> automatic status/readback -> verified feature dates
```

Do not fabricate generated identities or replay parent creation. A verified
stage may prepare the next private source through the same task resolver, but
must not initiate that next stage without its own preview and approval. Persist
only permitted redacted business/status evidence. Session payloads, approval
snapshots, source hashes and execution ZIPs are not project artifacts.

## Acceptance status

Local route/comparator tests do not establish live metadata, privilege or load
acceptance. Retired file-handoff tests have been replaced with current session coverage and
explicit scope retirements; see the test migration ledger. The new private
source preparation needs its own live acceptance; local tests do not qualify
retries or pending live operations.

## CAP sparse-update rule adapter

For an existing CAP basic PATCH, use `manage-catalog-administration-profiles/scripts/cap_update_session.py::evaluate`
with the current session event and independently established current update evidence.
It reuses `cap_update_validation.validate_evidence`, environment/Run Book binding,
exact captured-row comparison and the compiled update graph. It returns the ordered
core `ruleResults`; it does not approve, upload, generate payloads, or reread the
workbook. The host sends those results to the same session, requests its preview,
and obtains approval normally. Evidence must be independently checked; do not refresh
old timestamps or promote GET results into mapping or grant evidence. Historical
runtime acceptance may support mapping only with attributed source review and current
schema corroboration. No-op, missing evidence, source drift, or a known denial stops
preparation. Legacy file-based executors remain outside this route. A generated
next-stage source requires independently verified prior-stage identity.

## Operation adapters

These evaluators return rules for the active session. They do not submit or grant
approval. The host must obtain evidence through the declared domain workflow;
caller-supplied assertions are not independent verification.

| Operation | Evaluator | Local coverage |
|---|---|---|
| CAP create | `cap_create_session.evaluate` | Existing create contract and exact captured root rows |
| CAP name/description/visibility PATCH | `cap_update_session.evaluate` | Sparse updates, duplicate-name checks, effective context |
| CAP disposable lifecycle | `cap_lifecycle_session.evaluate` | Scoped authorization, eligibility, exact status PATCH and profile reservation |
| Community manager addition | `community_relationship_session.managers` | Current userAccess mapping and duplicate roles; after successful load, use the shared Process User Access decision flow and verify the active role |
| CAP contributors | `cap_contributor_session.evaluate_batch` for multiple CAPs; `evaluate` for one CAP | One child-only source/session for all compatible CAPs; per-parent person inspection, schema qualification, complete criteria and duplicate checks; see the [contributor batch contract](../manage-catalog-administration-profiles/references/contributor-data-loader.md#multiple-caps-one-contributor-session) |
| Community create and scalar updates | `community_update_session.evaluate` | Official, Topic and Category resolution, fields and readiness |
| Association add/remove/feature | `community_relationship_session.association` | Parent, target and association identity, supported loader mapping |
| Date-free combined creation | `community_relationship_session.combined` | Parent import key or explicit number and exact child rows |
| Required/Voluntary member addition or type change | `community_relationship_session.membership` | Existing supported inspector operations and mapped rows; after additions, use the shared Process User Access decision flow and verify the active role |

For parent operations, resolve the in-memory intent with `community_parent_workflow.resolve`,
obtain the current core project Run Book binding, then pass the proposal, selected
row ID, provider, binding and original session event to the evaluator. It re-resolves
and compares current state, managers, principal, fields and metadata. No-op, drift,
known denial, incomplete identity evidence and extra payload fields block preview.
Parent children must be deferred/excluded; use the combined evaluator for supported
combined creation. Feature-bearing creation retains the staged workflow.

Relationship evaluators likewise re-resolve current domain evidence before returning
ordered rule results. Membership acceptance is separate from Process User Access
completion and resulting access. The shared runner selects the member or manager
addition evaluator and continues after the accepted load. Manager removal now has an exact `userAccess` PATCH route and requires another active manager; live removal passed across all three types; concurrent last-manager acceptance remains open. Replacement is staged: add and verify first, then remove.

For an existing-parent course addition using the established number-based route,
retain explicit `add_by=number` in the association intent. The captured child row
uses `ParentCommunityNumber` for the parent and `learningItemNumber` for the target,
with `RestAction=POST` and no `effectiveOf`. Do not silently change that intent to
the default ID route. Current registration and writable-number checks still apply.
For child-only XLSX input, retain the empty root sheet and the requested child
sheet; omit unrelated empty component sheets rather than introducing DFF inputs
or bypassing their validation. A load is not verified when object error counts
are nonzero, even if its dataset status says Success.

Use `scripts/catalog_session_plan.py --list` (under Learning Management) for local
operation/input readiness. Live acceptance must be checked against the selected
project’s dated execution evidence; the static planner does not certify it. `next_stage` only plans from an independently verified
outcome; it neither performs readback nor automatically submits the next stage.

### Explicit remaining boundaries

- General CAP lifecycle rollout remains unqualified. Manager removal passed live across all three types with a retained manager; concurrent last-manager protection remains unqualified.
- Chat and workbook intent may stage a private native input after existing task
  resolution. The next stage still needs verified prior identity and its own
  approval; no unattended multi-load chain is qualified.
- Legacy execution entry points reject immediately. Saved approvals cannot resume;
  existing and newly staged native inputs use the new session. Cross-session
  contributor retry orchestration remains unqualified.

### Completion scope

Report only the selected load and independently verified business results.
Historical acceptance of another execution route does not establish current
processing, membership or access. Preserve partial outcomes and unresolved gaps.

## Disposable CAP lifecycle session

Use `cap_lifecycle_session.start` with the existing native source arguments and
explicit disposable qualification authorization. The generic catalog launcher
still rejects readiness waivers. The dedicated launcher validates the exact CAP
task and reserves the same profile lock used by legacy lifecycle routes before
starting the public core session. No payload or approval is saved in that lock.

At `awaiting_task_rules`, call `evaluate` with fresh attributed mapping and current
project binding. It independently inspects eligibility twice, requires the exact
status-only PATCH including RangeMode=UPDATE, and reports the existing queue-time
protection exception as **overridden**, never passed. Core retains the override in its bound validation findings and requires exact
approval of the standard preview in the same process.

Keep a `SessionOutcome` host object alive after core initiation. Retain the evaluator's independently read observation with `retain_evaluation`, then capture the actual
core success event with `accept_initiation`. Neither state is written as an execution
snapshot. On a separately requested check, `SessionOutcome.verify` correlates the actual initiation IDs,
loader counts/errors and independent state/unchanged-field readback. Verified
success releases the reservation. For a lost host baseline, explicit
`allow_missing_baseline=True` reconciliation requires terminal correlated loader
success and exact identity/status readback. It reports
`state_verified_preservation_unverified`; it never claims preserved settings.
Unknown outcomes or mismatched identities cannot release the reservation. An unknown result, cancelled session or lost
process leaves it reserved for reconciliation; never remove it just to retry.
General rollout, migration and queue-time concurrency protection remain unqualified.

## Community manager addition

Use `community_membership_session_runner.py` with `operation=add_manager` for 1–20
exact individual selectors against one Official, Topic or Category community. Its rule
adapter uses the same membership inspection as `community_relationship_session.managers`, with
`add_manager` and explicit manager role, current `userAccess` POST registration,
parent/person keys, and an active-manager operator check. When an effective access audit is supplied, it must identify the exact
`membership_operation=add_manager` and community `object_key`. Without one,
the shared active-manager/identity path applies; Core and Fusion enforce writes.

Existing active managers are no-ops. Multiple, inactive or pending manager rows
require reconciliation. Existing member roles are preserved. Removal/replacement
and last-manager transitions are outside this add-only integration. Core preview
approval, actual load acceptance and independent manager readback remain required.
Local synthetic tests do not establish the qualification environment permission or deployment acceptance.

## Legacy entry-point retirement

The former CAP create/update/contributor/lifecycle and batch file handoffs, and
Community parent/association/combined/member/workbook prepare entry points, now
reject immediately before reading inputs, creating artifacts or invoking core.
Use the operation adapters above with the public session launcher. This is an
explicit retirement, not an automatic conversion of a saved preview into approval.
Pure intent resolution, mapping and readback helpers remain available.

Historical tests demanding saved approval envelopes or a separate upload command
have explicit dispositions in the migration ledger. Their obsolete expectations
are replaced by current adapter tests and core-owned session tests. Independent
multi-load continuation and saved contributor-retry orchestration are retired
scopes, not silently counted as equivalent passing coverage. Reviewed chat and
workbook fields may now be staged privately, but this does not qualify automatic
unattended continuation or prior saved approvals.

For a qualified CAP composite key, ADF REST serialization preserves supplied
date text. The existing verified Date-helper contract uses `yyyy/MM/dd`; its
backend registration must convert that to the ISO URL key. String helpers use
`yyyy-MM-dd`. Core does not infer this conversion from a Date label. Number-only
CAP updates are unaffected; no deployed composite mapping is inferred here.

### CAP datasets

The CAP create evaluator accepts 1–20 compatible captured root rows with separate,
ordered evidence for each row. All rows must share target, registration and header
shape. Duplicate identities, invalid rows, incompatible omissions or captured-row
drift block the whole dataset. This is one session and one dataset; independent
load orchestration is a separate, unqualified scope.

## Multiple parent records

Use [bulk parent imports](parent-batch-import.md) for CAP creation/updates and
Official, Topic and Category parent creation/updates. Existing single-row entry
points remain unchanged. Select `evaluate_batch` for an explicitly planned group.

## Workbook content and member batches

Follow [Community workbook sessions](community-workbook-sessions.md) for typed
individual memberships, compatible association/member additions, and consultant
Category/Topic dependencies. Each captured row retains its owner validation;
Core owns the preview and approval, and the existing runner owns conditional ESS.
