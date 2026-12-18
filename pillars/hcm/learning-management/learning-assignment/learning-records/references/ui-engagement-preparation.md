# Learning engagement UI preparation

Owner: Learning Records, with assignment-profile semantics owned by
[Learning Assignment](../../references/administrator-create-contract.md).
Execution is assisted preparation only, selected by an explicit user browser
request. It is independent of the native HDL operation and ends with an unsent
form. No enrollment or profile creation, Save as Draft, ESS, notification,
completion, withdrawal, permission change or native-readiness waiver is selected.

## Preconditions and route

1. Begin with the implementation router and existing project. Record the exact
   environment, origin, expected principal, active Run Book, learner/item pair,
   requested assignment type/status and user-selected preparation boundary.
   Reconcile fixture reservations without changing other workstreams' state.
2. Use the bounded reader's unchanged Core identity and Run Book checks when
   refreshing those facts. A failed check stops dependent UI preparation; do not
   use the browser to evade that failure. Record dates of reused observations.
3. Use the user's selected browser and an isolated task tab. Verify its origin
   and signed-in identity. Do not switch another person's session, accept broader
   access, manipulate OAuth tabs or infer UI rights from a successful REST call.
4. Navigate visible My Client Groups > Learning and Development > Learning
   Assignment Profiles, or Learning Assignments > Assign Learning. Require the
   actual page and enabled preparation controls. Tenant layouts may differ;
   follow visible labels, not guessed URLs or hidden application state.

## Prepare and hand off

Use exact course/item number and independently resolved learner identity to
disambiguate names. Select only the requested individual and voluntary/required
type. For a voluntary Active draft, select one-time processing and Active initial
status only when the UI exposes them. Record displayed defaults, attribution,
start date and any uneditable status rule. Do not silently create renewals, due
dates, completion data, additional audiences or replace existing assignments.
If a required choice is materially ambiguous, preserve the form and ask the user.

Review the fields before advancing each wizard step. Advance only controls that
clearly navigate or stage local selections. Stop before Save, Save as Draft,
Submit, Create, Assign, enrollment confirmation or any control that can persist
the assignment. If a prerequisite step itself persists business data, stop there
and record the exact unmet boundary. This workflow never supplies submission
approval; a later creation request needs its selected owning route and exact
operation approval.

Retain a private screenshot and minimal field summary in the ignored project run
when private fixture evidence is authorized. Record the visible page, selected
pair, verified fields, defaults, missing fields and whether submission was
attempted (must be false). Leave the task tab available. A generated number or
filled form is not a persisted record, successful load, Active outcome or
duplicate clearance. UI search omissions do not prove absence or Deleted-state
coverage. Never refresh a stale form as if it were completed; inspect it first.

## Failures and evidence

Classify target/identity mismatches and denied controls as auth/authz; unsupported
fields/routes as catalog mismatch; connection/session failures as
transport/environment; missing input as input validation; and screenshot/run
write failures as artifact persistence. Preserve a partial result and the next
action. Do not retry any uncertain submission. Keep secrets, callbacks, session
URLs and credentials out of screenshots/diagnostics; do not capture a whole
browser inventory as evidence. Log token estimates in the existing project.

## Source and limits

The current [Oracle assignment guide](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-and-manage-learning-assignments.html)
documents the administrator assignment-profile UI, voluntary assignments,
individual audiences, and Assign Learning navigation. The current cumulative
[books portal](https://docs.oracle.com/en/cloud/saas/talent-management/books.html)
and unversioned guides were checked on 2026-11-10 (Manage Oracle Learning
assignments and recommendations G52635-03). This supports the manual preparation
route; actual tenant fields and permissions require visible verification.
It does not document native HDL identity mapping, full grant scope, index
freshness or deleted/historical coverage. Those remain separate qualification
requirements in the bounded reader and native record contract.
