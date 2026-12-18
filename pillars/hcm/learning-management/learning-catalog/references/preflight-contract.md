# Early access and foundation assessment

> **Current import route:** Core Data Loader uses a live `--interactive-session`. Saved preflight envelopes, ZIP handoffs and file-based approval previews are retired. The file-based commands below are historical design context and must not be executed. Select the current task and source in the Learning interactive import workflow.


Applies to Categories, Courses, Events, Learning Paths, Official Communities,
Self-Paced Learning and Topics. CAP is a read dependency only; its runtime
creation/approval policy is unchanged. This is a workflow gate, not a new
authorization service or a replacement for Fusion's enforcement.

## Sources and evidence boundaries

- Learning Catalog task behavior contracts: authorized operator, applicable
  prerequisites, exact approval, request-scoped validation and verification.
- [Oracle Learning Catalog Items REST security](https://docs.oracle.com/en/cloud/saas/human-resources/farws/11578Learning_Catalog_Items.html)
  establishes the Self-Paced delivered-role mappings recorded in its task contract.
- [Unified catalog access](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25d/lear-25d/25D-learning-wn-f40048.htm)
  supplies default-CAP, contributor and all-items alternatives. These are scope
  checks, not evidence of learner audience membership or Data Loader permission.
- [Community create source review](community-create-contract.md) distinguishes
  REST parent creation, UI readiness, subtype and attempted creator-manager assignment.
- Each task's access-contract.json owns exact resource/operation mappings;
  foundation-contract.json owns triggers, providers, read routes, evidence and
  failure behavior. Existing ora rules still own product capability and safety.
- [Courses access evidence](../manage-courses/references/course-access-evidence.md)
  records source-backed read/create/update mappings for the Learning Specialist
  and HCM Integration Specialist delivered roles, plus course-specific default-CAP
  scope. These use the same verified-identity and complete SCIM-role workflow as
  Self-Paced Learning; they do not infer Courses grants from a sibling resource.

Do not infer other resources' REST grants from Self-Paced privileges, UI privilege
names, role display labels or a visible item. Empty delivered-role mappings mean
unverified, not no permission. The core role-access-check skill is a contract,
not an executable grant service. HCM role/profile mappings establish person-data
scope only. DFF deployment guidance is not a runtime segment-value validator.

## Learning Path creation in the current loader

For Learning Path final creation validation, use the task's
[interactive captured-record contract](../manage-learning-paths/references/interactive-final-validation.md).
The final assessment consumes the same session's in-memory captured records
and fresh per-path evidence. Use `assess_batch` for bulk creation. Saved archive
hashes and preflight envelopes do not establish readiness for this route.
Other task contracts retain their own validation requirements.

## Workflow and invocation

Normalize task/operation/target and retained business intent first. Run early
identity/access and applicable foundations before asking detailed setup questions.
Do not wait for every required business field before this early assessment.
Continue an initial proposal with clearly labeled unresolved checks; never turn
that proposal into execution-ready approval until required checks pass.

From the catalog directory, the read-only entry point is:

```text
python -B scripts/catalog_preflight.py --request REQUEST.json --execute-read --project-root PROJECT
python -B scripts/catalog_preflight.py --request FINAL_REQUEST.json --evidence PROVIDER_EVIDENCE.json --stage final
```

For a worktree whose default environment differs from the active project, pass
`--properties <selected-core-properties>` and `--token-cache <existing-core-cache>`.
Both identity and foundation reads use those paths; target and Run Book binding
checks still apply. Do not copy credentials into the worktree.

The first command uses the existing OAuth session, verifies its user subject,
attempts a bounded exact-user SCIM role read, and calls unchanged foundational
read transports. It does not log in, grant roles or submit loads. Missing session
or identity verification support routes back to authentication.

Add --no-proxy only when the selected internal provider destinations and the
existing [Learning transport recovery guidance](../../learning-management-common/references/transport-and-import-checks.md)
justify that bypass. The option wraps all provider calls and restores the
original environment afterward; it is not the default or a per-URL PAC resolver.
For mixed destinations, use the owning transport's configured exclusions rather
than a wildcard bypass. External learner content checks run separately using
their own configured environment/system proxy decision. For Self-Paced URLs,
follow the [assisted URL-check procedure](../manage-self-paced-learning/references/url-reachability.md).
This guidance changes neither the core clients nor their proxy behavior.
The CLI prints a sanitized readiness report; exit 2 means not approval-ready.
Persist it only through the active project workflow, not in tracked skill files.

The final assessment consumes provider evidence already collected before approval.
It does not collect approval. The existing executor owns the one exact-artifact
approval and initiation. Courses use the live-session exception below and stop at
accepted submission unless monitoring or verification was requested. Other children
retain their declared monitoring policy; honor submit-only and stopped monitoring.
No post-approval refresh is added to unchanged Data Loader submissions. Existing
Direct REST exceptions retain their immediate pre-write checks. No atomic stale-
state protection is claimed for changes occurring after loader approval.

## Request adapter contract

Required: environment, host, principal, task slug, operation and runbook_ref.
For live collection, principal may initially be empty and is resolved from the
verified session; a supplied different principal blocks. Include row_id for each
batch member, exact object_key for existing objects, cap_number when selected,
all retained inputs and parent/child scope. Legacy artifact preparation adds
artifact_sha256; new Course sessions omit it or use null and validate captured input.

The task adapter must derive boolean scope triggers from actual requested intent,
using its foundation-contract.json. This is not a user checklist that may omit
inconvenient dependencies. Preserve raw inputs in the request fingerprint. Derive
private_audience from private visibility or an audience association; person_references
from person lookups; new_children only for new/replaced children; assignment_impact
from an existing-item change affecting learners; enablement only for first-time
enablement/migration; content_readiness from content creation/replacement; language
and questionnaire from supplied content; and the appropriate UI, contribution,
moderation, membership, relationship, resource and synchronization triggers.
New recognized operations do not gain capability: the task's existing rules and
final validator must still establish a supported route.

For new Course sessions, final assessment instead receives the live Core event
through `assess(..., course_event=event)`. It requires independent all-section
registration, exact captured-input validation and every applicable business check.
No hash or saved final artifact is required or fabricated. See the
[Course session workflow](../manage-courses/references/session-workflow.md).

For Self-Paced Learning only, a new parent with one Web URL content row uses
`self_paced_content_contract` for child eligibility instead of the blanket
LC-CHILD backlog rule. Its applicability is derived from retained content intent
even if `new_children` or `content_readiness` is omitted or false. The collector
reuses the same-run loader/Describe reads and follows the exact content-type LOV
link in current Describe; it never invents a Web URL code. See the
[task input and evidence contract](../manage-self-paced-learning/references/web-url-create-contract.md).
At final assessment supply the actual immutable DAT/ZIP through `--artifact`;
the validator binds the selected number, URL, type, create actions and exact
one-parent/one-content shape to those bytes. Passing this check does not satisfy
other foundations or replace Task Hook and Data Loader approval. Other tasks'
child policies are unchanged.

For Events parent create, `event_activity_contract.collect_observation` verifies
registered activity mapping through existing owner reads, even when new-child
scope flags are omitted. Final preflight checks the exact DAT/ZIP graph against
`inputs.event` and its fingerprint. See the task
[activity eligibility contract](../manage-events/references/activity-create-eligibility.md).
Final artifact validation invokes core `task_artifact_facts.py` against the
persisted `preflight_envelope`; no separate backend-source assertion is required.
Existing-parent child operations retain
task-owned checks. Event graph, resource, loader and final-artifact checks still
apply; classroom identity is not availability or activity eligibility.

For Learning Paths parent creation, `inputs.activities` selects
`learning_path_activity_resolver` even if new-child scope flags are omitted.
It resolves Course titles through the supplied owner query and verifies both
Course and Self-Paced selections through the fixed Learning Path finder plus
the VBCS-confirmed query field. Complete typed title results, consistent owner
identity and no repeated item IDs are required. Existing item ID/number evidence
is separate from the new path/section/activity identities. A Public path with
no selected/default CAP intent does not have a CAP-association dependency;
object scope still requires all-items access or independent CAP/object evidence.
Explicit CAP, Private audience and unified-listing intent preserve CAP checks.
Loader correlation, immutable artifact checks and exact approval remain required.

For Courses, existing SPL add/retain intent uses
[the Course selector contract](../manage-courses/references/spl-eligibility.md).
`inputs.activities` triggers selection assessment even with omitted/false
`new_children`. Verified retained membership is distinct from a new addition.
The collector uses exact Self-Paced owner GET reads and a fixed read-only POST
search through core transport; it exposes no generic POST capability. Evidence
and per-candidate outcomes use the existing envelope and expiration rules.
`association_execution` remains unsupported for new/unsupported child changes:
selection success does not waive loader binding, archive checks or any other gate.

For an Event Draft, activation-only resource gaps are informational unless its
requested schedule/provider/resource fields actually require those checks.
Requested optional children remain individually visible and blocked, not removed.
Use assess_batch for independent selected rows; a ready subset requires explicit
selection and its own exact artifact. Never silently drop blocked work.

## Evidence contract and provenance

Every evidence envelope binds environment, host, verified principal, task,
operation, Run Book and the canonical fingerprint of the entire request. It has
timezone-aware checked_at and expires_at, at most fifteen minutes apart. Reuse
only matching, unexpired evidence; never renew an old audit by rereading metadata.
A changed target, operator, operation, inputs, scope or artifact invalidates it.

Evidence is obtained by the owning skill or independently reviewed security
provider. A JSON file is not a signed capability; these validators check structure,
binding and findings, not the honesty of its author. Do not accept user-authored
verified flags or manually manufacture provider findings to clear blockers.

Functional access accepts either an exact documented delivered role in a complete
SCIM result or a reviewed effective-access audit. The latter has owner hcm-security,
an attributable report_reference and rows containing userName, exact resource,
operation and allow/deny decision. An explicit deny wins. Custom roles or unresolved
inheritance require the audit. A reviewed row may identify an applicable scope
privilege; it must not be inferred from successful reads. An available Data Loader
audit is checked separately for resource core.data-loader and the exact operation.
REST functional permission and loader registration do not prove that permission.

Distinguish an empty task mapping (implementation gap), a complete role read with
no supported match (effective access unverified), and unavailable/incomplete
identity or role evidence (collection gap). None establishes a permission denial.
Route missing mappings to the task owner; request security-owner evidence only
where effective access cannot be established by the documented workflow. Do not
ask the user to manufacture audit rows or verified flags. Explicit denials remain
blocking. A satisfied access result is not final readiness or submission approval.

When no independent loader audit is supplied, the catalog-local loader assessment
may return `assessed`, with `grantsVerified: false`, `knownDenial: false` and
`enforcement: core.data-loader`. This requires verified identity, fresh matching
request/target/Run Book evidence, successful owner-collected registration/template
metadata and no recorded failed prerequisite reads or authorization denial. A valid
functional-access audit without a loader row is not a loader audit. A supplied
malformed, expired, mismatched or wrong-operation loader audit remains blocking;
the collector must not silently discard it to obtain an assessed result.

Only this loader-access result may be nonblocking under the compatibility policy.
Show its warning: write grants remain unverified and Fusion enforces the exact
approved operation. All functional-access, object-scope, operation/template,
content, final-artifact and Task Hook requirements still apply before the single
exact-load approval. Explicit denials block. No probe uploads, automatic submission
or retries are introduced. Direct REST exceptions keep their existing gates.

The foundational Role Access Check currently defines a contract without an
executable effective-access provider. Do not require users to manufacture an audit
or claim that a metadata read verifies write permission. CAP and Core Data Loader
retain their existing implementation and policies.

Object scope uses current complete active CAP facts and exact contributor identity,
the source-confirmed default-CAP privilege, documented all-items evidence, or an
exact object/action access audit. CAP readability alone is insufficient. Community
parent creation is a new-object case; attempted creator-manager assignment must
be verified separately after creation. It does not grant existing-object scope.

Foundation evidence is under foundations keyed by requirement ID, with its own
envelope, exact provider and source. DFF evidence contains the full deployed Describe;
Learning Paths additionally requires a provider-confirmed context_children mapping
for WLF_LI_SPECIALIZATION. Do not invent that child's endpoint. Required global
segments are checked even with no supplied custom values. Selected/defaulted
context metadata and supplied value-set/type/artifact mapping must be resolved
through task-owned validation; the generic helper never declares them validated.

Profile observations retain code, configured site and signed-in effective value
separately. Reference findings require a complete unique active technical match
and applicable version/subscriber/purpose/type constraints. Provider evaluations
contain every contract-named check with pass/fail and evidence_ref, not a single
verified boolean. Final artifact evidence identifies the task provider, exact
artifact hash, source validator report, checks_executed, validation_result passed
and no blocking_findings. Obtain it from the existing task validator/rule workflow;
never turn a compiled ready graph or an offline schema result into live validation.

## Read-first provider routing

catalog_foundations.py automatically attempts applicable deployed Describe,
effective/Site profile reads, exact loader registration/template reads and the
CAP read workflow. Loader and CAP observations are retained for their task-owned
semantic checks; they are not promoted into permission or operation support.

For remaining declared routes, the task workflow invokes the existing owner before
requesting technical evidence from the user: questionnaire exact-version reads,
languagesLOV, type-routed instructor/supplier references, event resource and provider
validation, HCM person-data scope, and current-state/usage reads. If an owner lacks
an executable contract, report that precise gap; do not invent a generic service.
Task contracts enumerate required findings and failure behavior for each route.
Required profile changes, migrations, role grants and CAP changes are separate
requests, never automatic repair actions.

The statuses are satisfied, missing, unverified, not_applicable, unsupported and
the assessed state described above. Learning Path section deletion also permits
the narrowly scoped functional-access/object-scope assessment documented in
[section deletion guidance](../manage-learning-paths/references/section-deletion-evidence.md).
The analogous existing-path section-add assessment follows
[the child POST contract](../manage-learning-paths/ora-resource/ora_input_validation.md#add-a-section-to-an-existing-path).
Neither assessment establishes child write grants or applies to other mutations.
Missing means an explicit denial or confirmed absent/failed prerequisite. Incomplete
pagination, unavailable role reads, absent metadata, ambiguity, expired evidence and
unknown mappings are unverified. Unsupported contracts stay unsupported even if an
audit says the user is privileged. Every result records source, evidence time,
affected scope and next action; no assessment authorizes a write.

## Acceptance identity and reporting

Use [catalog_person_preflight.py](../scripts/catalog_person_preflight.py) only
after the routed person/security preflight selects its declared Workers and
SCIM readers. Preserve supplied identifiers as strings and require the exact
PersonId/PersonNumber pair; correlate the username through SCIM worker information.
Unique identity, active assignment and visibility are separate from an
operation-specific access decision. A person read never clears membership or
assignment capabilities, object access, payload validation or approval.

[The acceptance report renderer](../scripts/catalog_acceptance_report.py) binds
current versioned inputs to operation-specific evidence. It must not derive
case results from task prefixes or rewrite prior observations. Only complete
case evidence permits a complete acceptance pass; partial successes remain
explicit and reports are written to new versioned folders.

For PATCH preparation see [the date-effective loader boundary](date-effective-loader-boundary.md).

## Parent-only Course recovery

One numberless Course create without activities uses course_parent_create through
the foundation collector and course_write_preflight for final bytes. Intent, not
scope flags, selects this mandatory gate. Follow [the bounded contract](../manage-courses/references/parent-only-create.md);
title uniqueness is a functional-owner clarification, not a loader-returned key.

For bounded Draft field updates, follow [the field update contract](../manage-courses/references/field-update.md).
The actual wire-field guard uses fresh baseline counterparts, and final-byte
validation/readback bind all unchanged supported defaults and descriptions.


## SPL snapshots and completion

Every SPL mutation requires the Catalog-local self_paced_state snapshot and
actual-byte validation. Draft creation, separate Draft activation and public
Draft/Active scalar updates use self_paced_write_handoff for core preparation
and preview; self_paced_readback separates loader, identity, lifecycle, content,
changed/preserved fields and processing outcomes. The content_readiness flag
no longer selects the create-only content checker for an existing item.
See [SPL state and verification](../manage-self-paced-learning/references/state-and-verification.md).
Unsupported scopes and live qualification limits remain explicit blockers.
