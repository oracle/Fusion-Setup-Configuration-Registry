# Topics Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Title or existing Topic identity is missing | Ask only for the missing identity and perform no write |
| Profile, access, subtype, value, DFF, or parent contract is unresolved | Stop the affected operation before proposal or mutation and identify the exact gate |
| An applicable profile option is unread, wrong-scope, stale, or not at its required approved value | Block the affected dependency; show the exact code and trigger, and do not substitute a cached or similarly named option |
| A Single Catalog Listing change lacks applicable CAP readiness | Block that conditional dependency and delegate existing CAP validation to its integrated read workflow and route explicit CAP creation separately to its owner; use the integrated CAP owner without performing implicit CAP writes here |
| A child route is unregistered or unsupported | Block only that child operation; never invent a route or payload from a similar resource |
| Category, learning, person, skill, qualification, rating, asset, or related-material reference fails | Report the child row separately and preserve valid independent rows |
| A membership action would leave no manager | Refuse the action and show the current and proposed manager counts |
| A row creates self-reference, duplicate association, or graph cycle | Mark the edge blocked and require a corrected proposal |
| A Topic, manager set, capability, or relationship changes after proposal | Skip the stale action, invalidate its approval, refresh evidence, and re-propose |
| A write outcome is uncertain | Do not retry; reconcile through confirmed read routes before offering another mutation |
| An asynchronous group, criteria, media, or child process is incomplete | Return sanitized process identity, status, last check, elapsed time, and safe next-check path |
| Parent succeeds and an optional child fails | Report partial configuration and every verified result; do not claim full success or roll back unrelated work |
| Readback differs from the approved proposal | Return failed verification with the exact affected parent or child row |
| Applicable profile evidence is missing, wrong-scope or stale | Block the dependent operation; report the exact code, trigger, scope and missing evidence; do not invent values or prompt for already-satisfied options |
| CAP is readable but contributor authorization or learner audience is unverified | Retain the unresolved access gate; CAP identity validation does not establish contributor privileges or private learner access |
| An exact loader artifact was already approved through core.data-loader | Consume the loader approval for that unchanged artifact once; do not ask for a duplicate parent or task approval |
| An operation has only offline acceptance evidence | Report the recorded capability classification and remaining target checks; do not claim live certification |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required identity, approval, lookup, privilege, DFF, route, or reference is unavailable | Supply or resolve the named blocker and issue a new proposal when required |
| UNSUPPORTED | Lifecycle/delete, Category-as-learning, self-reference, cycle, or operation without a registered capability is requested | Select a supported operation or exclude the affected child row |
| FAILED | Validation, execution, polling, persistence, or readback fails | Review sanitized diagnostics and reconcile before another attempt |
| PARTIAL | Parent or independent rows succeeded while one or more optional child rows failed or remain in process | Preserve verified successes and address only the unresolved rows |
| ALL_GOOD | Every selected approved parent and child result is verified | Return persisted IDs, row-level outcomes, and completed run record |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before proposal approval | Exact environment, operation, Topic create key or persisted identity, subtype, Active behavior, visibility, applicable profile-option decisions or changes and prerequisite evidence, generated and defaulted values, standalone or relationship behavior, selected rows, impacts, execution order, exclusions, and fingerprint |
| Before mutation | Fresh applicable profile-option reads and change readbacks, conditional CAP readiness, access and HCM data-role result, capability, current-state and manager evidence, exact proposal version, and approval status |
| On failure | Failure class, affected parent or child row, current rule, sanitized evidence, verified side effects, and one safe next action |
| On partial result | Persisted parent identity, every attempted child outcome, asynchronous status, excluded rows, and remaining configuration |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval is absent, stale, or bound to another proposal | Do not call POST, PATCH, DELETE, upload, group, contribution, moderation, or Data Loader write routes |
| A profile-option change is absent from exact approval or lacks foundation-provider readback | Do not change the option or continue into dependent Topic execution |
| Catalog Administration Profile readiness is missing | Do not create CAPs implicitly or bypass the delegated readiness check; use the existing integrated CAP read workflow |
| Topic subtype or lookup value is unresolved | Do not infer a code from generic Learning Topics labels, another object, or a display meaning |
| Category relationship capability is absent | Do not substitute communityLearningCatalogItems or a Product UI action |
| Person, skill, qualification, or optional-child selector is unavailable | Do not persist a display label or manufacture a technical ID |
| Last manager would be removed | Do not execute the individual or bulk membership change |
| Draft, deactivate, reactivate, or Topic delete is requested | Do not expose or invoke root DELETE or an unsupported status transition |
| A fingerprint exists | Do not describe it as ETag, If-Match, or atomic concurrency protection |
| A write result is uncertain | Do not automatically replay the write |
| Diagnostics are returned | Do not expose credentials, bearer tokens, opaque identifiers, or full request and response bodies |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress; verification continues through
automatic Data Loader status monitoring under the Learning contract. Direct REST exceptions retain
their own immediate pre-write checks and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TOP.EXECUTION_GATE | decision | 6 | execution_gate | evidence_available->TOP.EVALUATE_RESULT;blocked->TOP.HANDLE_ERROR | TOP.ENFORCE_DESIGN | stop | A validation-only result or exact approved Topic parent and child row set is ready for evaluation |
| TOP.HANDLE_ERROR | step | 8 | error_handler | disclosed->TOP.RETURN_ISSUES | none | stop | A Topic parent or child row is blocked by validation, dependency, lookup, design, approval, execution, timeout, or verification |
| TOP.RETURN_SUCCESS | terminal | 9 | terminal | none | TOP.EVALUATE_RESULT | stop | Every selected valid Topic parent and child row is verified and row-specific results are available |
| TOP.RETURN_ISSUES | terminal | 10 | terminal | none | TOP.HANDLE_ERROR | stop | One or more Topic parent or child rows cannot safely complete |

## Shared create contract

For parent creation, use the shared executable contract: plain-text summary maps to learningItemDescription (source limit 4000, tighter live limits apply); never write communitySummary. Named IDs, numbers, effective dates and audit attributes are server-generated. Official contributions use Y/N; Topic enablement needs current capability evidence; Categories exclude contributions. A supplied CAP requires administration_context or association intent. Context does not write an association; unsupported requested association blocks full-request readiness. Needs Processing and UI profile absence alone are not REST parent blockers. Authorization delegates to the task-local early preflight: functional access and object scope remain required; loader access alone may be assessed under the documented compatibility policy, with unverified grants disclosed and all other approval gates retained. CAP runtime policy is unchanged. Deployed DFF requirements and complete intended payload are checked before preparation. Creator-manager assignment is attempted after commit and requires separate readback.

See [shared evidence and executable interface](../../references/community-create-contract.md).

## Readiness evidence failures

A failed or incomplete role read, unknown custom-role inheritance, wrong principal,
wrong target or stale evidence is unverified, not proof of a missing grant. Report
missing only for an explicit denial or confirmed absent prerequisite. A successful
GET is read evidence only. Keep the exact affected scope and provider next action;
never grant security, change profiles, widen learner visibility or omit fields to
clear a blocker. See ../../references/preflight-contract.md.

Loader-access-only `assessed` is a disclosed compatibility outcome, not an error
or verified permission. It never overrides another blocker, an explicit denial,
or invalid supplied audit evidence; retain all exact-load approval gates.


## Association add/remove validation route

For existing-parent learning-item or Category-to-Topic/Official association requests, use the
[shared association workflow](../../references/association-workflow.md). Its
strict input excludes parent edits, profile changes, UI setup, dates, memberships
and other child operations. Apply this resource's association rules through that
adapter; unselected parent-create and UI/profile rules are not triggered.
The adapter records source-specific validation evidence before Task Hook preview.
A passed preparation rule means validation passed; upload, approval, process
completion and association readback remain pending and must not be reported as
completed. New rule resources block until their evaluator coverage is added.

## Combined creation

For create-with-associations, follow [the combined contract](../../references/combined-community-create-contract.md) and its task-owned evaluator. Require the complete parent/child request, source-backed LOCAL/PARENT staging mapping, current creation access, exact immutable approval, and separate parent/child readback. No existing-parent manager assertion or automatic fallback applies.

Preserve metadata/auth diagnostics and partial results. Reconcile generated identities using the approved baseline and exact item/graph reads. Zero or multiple new candidates require reconciliation; never replay uncertain creation. State verification does not establish load provenance.

Supported individual member and manager operations use the dedicated session evaluator in `community_membership_live.py`, following [Community membership workflow](../../references/community-membership-workflow.md). Each operation remains limited to its own source evidence, role safeguards and Data Loader mapping; association rule results cannot substitute for membership validation.

Apply the shared [association target contract](../../references/association-workflow.md#target-format-and-hierarchy-contract) for owner/catalog format mapping, subtype compatibility, qualified title discovery and retained child-content checks. New Self-paced Learning and Category-to-Official requests use disclosed parent-first staging. Unqualified title search requires exact number/ID selection.
