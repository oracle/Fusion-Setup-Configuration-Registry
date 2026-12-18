# Learning Catalog Run Book handoff

## Intent and ownership

Read this contract when planning a Learning Catalog Run Book or handing a task
to Data Loader. It applies to Self-Paced Learning, Events, Courses, Learning
Paths, Official Communities, Categories and Topics. CAP retains its dedicated
execution contract.

An unqualified request to create a runbook for one of these skills means an
Oracle Fusion Run Book. Enter through `router.implementation-router`, reuse
the selected project or use `core.project-mgmt.project-workspace-initializer`,
and delegate creation from the canonical project plan to `core.runbook`.
Follow those owners' current lifecycle, permissions and dashboard contracts.
Do not generate DOCX, PDF or a written procedure unless explicitly requested.
An explicit document request does not authorize creation of an Oracle Run Book.

For Official Community, Topic and Category project or CRUD Run Book requests,
apply the [template presentation gate](community-workbook-intake.md#template-presentation-gate)
in the first substantive response. Deliver the generic offline workbook alongside
the required Run Book dashboard; preserve dashboard content and sequencing.
This local delivery does not authorize setup execution.

Carry the user's requested scope into the plan. Run Book creation, sample
preparation, load initiation and verification are different completion states.
Missing tenant values or load privileges may block a setup task's execution
while planning continues; record the dependency and next action. Run Book
creation still requires its owner's own project, access and plan prerequisites.
Do not claim an item was created because its Run Book or task was created.

## Community Run Book scope default

Within an established HCM Learning context, an unqualified request such as
“create a runbook for communities”, “community CRUD runbook”, or “create a local
project and runbook for communities” selects all three community tasks below.
Do not default to Official Communities or ask the user to choose a subtype just
to create this Run Book. State the selected scope and continue through the
existing initializer and core.runbook workflow. If Learning context is absent
or another product's community is intended, let the implementation router
resolve that context first; this default is not a cross-product keyword rule.

| Selected scope | Required task code | Task skill |
|---|---|---|
| Official Communities | CUSTOM_OFFICIAL_COMMUNITIES | manage-official-communities/SKILL.md |
| Topics | CUSTOM_TOPICS | manage-topics/SKILL.md |
| Categories | CUSTOM_CATEGORIES | manage-categories/SKILL.md |

Explicit subtype requests, exclusions, supplied task lists and previously
confirmed scope take precedence: “Official Community runbook” selects only
Official Communities; “Topics and Categories” selects those two. Invoking the
Official Communities skill alone must not narrow an otherwise unqualified
community Run Book request. Naming an actual community record does not select
its subtype.

For the generic three-type request:

1. Resolve each task against the effective task catalog and hierarchy, including
   HCM ownership, `ORA_LEARNING_MANAGEMENT` (Learning Management), and
   `ORA_LEARNING_CATALOG` (Learning Catalog). Keep three distinct mapping rows,
   stable IDs, the original request as source reference, the requested phase,
   and the corresponding skill path. Record the scope basis as the community
   Run Book default. Never deduplicate tasks by their shared business object.
2. Generate setup-task-plan, task-context and runbook-plan through the existing
   initializer. Before creation, verify all three expected task codes and their
   exact skill paths survive in task-context and runbook-plan, with no unresolved
   catalog matches. If one is missing, stop before the external create and report
   a catalog/metadata mismatch; do not silently create a partial Run Book.
3. Create one Oracle Run Book containing the three tasks. They have independent
   planning scope; do not invent dependencies or create three separate Run Books.
   Preserve core.runbook's lifecycle and approval ownership. Show its complete
   dashboard and the shared Community request workbook link without asking the
   user to approve this default scope separately.
4. At later setup execution, route each record to its exact subtype's task using
   explicit retained intent, workbook Type, or authoritative existing-record
   evidence. Ask for type only if a concrete mutation remains ambiguous. Run Book
   coverage never permits guessing a subtype, running all tasks, or bypassing
   operation-specific validation and approval. “CRUD” does not enable unsupported
   community object deletion.

This rule applies to new planning requests. A skill update does not expand an
existing live Run Book. When the user asks to expand one, retain its active
binding, update the project mapping and planning artifacts, and use core.runbook's
explicit merge workflow. Local plan refresh alone does not add live tasks and
must not trigger another create.

## Task identity and shared registration

| Skill | Task code | Business object | Required record identity |
|---|---|---|---|
| manage-self-paced-learning | CUSTOM_SELF_PACED_LEARNING | learningSelfPacedItems | Target-supported self-paced item type |
| manage-events | CUSTOM_EVENTS | learningEvents | Target-supported event type |
| manage-courses | CUSTOM_COURSES | learningCourses | Target-supported course type |
| manage-learning-paths | CUSTOM_LEARNING_PATHS | learningPaths | Target-supported path type |
| manage-official-communities | CUSTOM_OFFICIAL_COMMUNITIES | learningCommunities | Exact Official Community subtype |
| manage-categories | CUSTOM_CATEGORIES | learningCommunities | Exact Category subtype |
| manage-topics | CUSTOM_TOPICS | learningCommunities | Exact Topic subtype |

Preserve the selected skill ID, task code, environment, operation and parent/child
row selection throughout planning, Task Hook validation and verification.
For the three community tasks, also bind the target-resolved
`learningItemSubType` and its evidence. The shared `ORA_COMMUNITY` type and a
registration display name such as Learning Topics do not select a task or subtype.
Do not reverse-map the business object to the first matching skill.

Use the existing core Data Loader registration resolver. Repeated finder rows
with the same registration ID and discriminator are one registration; distinct
IDs remain ambiguous. One registration may serve all three tasks when its
template and operation support their required values. Do not create three
registrations merely to obtain three task names. Resolve target capabilities
at execution time; do not embed a tenant registration ID or hostname here.

For a task-routed load, pass the selected task context to the existing Task Hook.
Its approved envelope supplies `runBookTaskCode` when the live initiation action
supports that parameter. Preserve the core loader's `runID` and parameter
capability rules; never infer the task code from the shared business object.

## Readiness evidence

### Events create graph

For Events, read the [source-confirmed create contract](../manage-events/references/create-contract.md).
Every create, including Draft, requires a scheduled activity in the same create
operation. Parent dates/timezone are derived from activities; activity create
identifiers must be omitted despite Describe non-null flags. Run the Events
offline checker while evaluating input and loader readiness in the assisted
Task Hook workflow, using the final artifact graph and current core loader
mapping evidence. A root-only template or sequential parent/child create route
blocks approval and upload. Do not create a parent first and add its first
activity later, or substitute Direct REST for the missing loader graph support.
Run Book planning can still proceed with this execution blocker disclosed.

### Shared readiness distinctions

Registration found, template available, authoring graph ready, execution ready
and persisted success are separate claims. Before load approval require the
selected task's exact runtime values, required fields/DFFs, privileges and
applicable profile/CAP evidence. Optional child failures block only those rows
unless the user made them mandatory; revise selection before approval.

For community creation, invoke the shared read-only resolver in
[community-create-contract.md](community-create-contract.md). Source-confirmed
subtype/status/visibility mappings are known contracts requiring target checks.
Use live Describe and resource connection metadata for lookup service routing,
not a guessed HCM base. Preserve explicit subtype and contribution intent.
The skill plain-text summary maps to learningItemDescription; current Redwood UI equivalence is checked only when explicitly requested. communitySummary is never writable text.

A shared learningCommunities registration may serve all three tasks; distinct
matching registrations are ambiguous. The resolver reports exact create/template,
required-field, profile, CAP readability/usability/association and security checks.
Established source facts are evaluated directly. Only unresolved applicable checks block their dependent scope; use the preparation-only community_create_handoff.py after full_request_ready. Successful
GETs and unchecked permission helper returns do not establish authorization.
A ready result permits preparation only, with no upload or load initiation.

## Approval and completion ownership

Courses use the [Course live-session workflow](../manage-courses/references/session-workflow.md):
validate captured inputs and complete business evidence before Core's single
live approval and retain its process. After accepted submission, follow
[automatic Learning monitoring](../../learning-management-common/references/data-loader-monitoring.md)
through full Core diagnostics and independent receipt-bound readback, unless
the user explicitly requested submit-only. Saved artifact/envelope
directions below do not apply to new Course sessions. Other children retain
their declared contracts.

For Data Loader parent/component operations, all task rules referring to fresh
reads, immediate preflight or current-state validation apply during preapproval
validation of the final immutable upload artifact. Complete any separately
approved prerequisite profile change and its readback before that validation.
Use core Data Loader conversion/validation, then Task Hook validation and its
retained preview. The loader's exact-artifact approval is authoritative once;
the Learning task does not add a second approval for the same load.

On later approval, the core loader checks only the retained artifact/envelope
integrity and environment/Run Book context. Do not refresh live metadata, repeat
reference/duplicate checks or rerun task rules then. An explicitly changed
request, artifact or context requires a new validation/approval cycle. The
task's fresh-state checks immediately before a write continue to apply to
separately approved Direct REST exceptions and profile-option operations.

Show the loader's accepted-initiation report unchanged, then follow
[automatic Learning monitoring](../../learning-management-common/references/data-loader-monitoring.md).
The Learning orchestrator invokes the owner's read-only status workflow every
30 seconds without another user prompt. Announce the stop option and honor
submit-only. After terminal load processing, use the task's declared parent
readback. Keep the task in progress until persisted state and exact subtype
match the approved request; monitoring never authorizes dependent child writes.
Only after parent verification may separately scoped, approved child work
proceed. Report partial or uncertain outcomes without replaying the load.

This lifecycle interpretation governs the accompanying task resource rules;
it does not change the core loader's authorization or retry contract.
