# Official Communities Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Parent subtype/status, tenant summary rule, privilege evidence, or required DFF contract is unresolved | Stop the parent before mutation and name the exact missing runtime authority |
| An applicable profile option cannot be read or its trigger cannot be evaluated | Stop the dependent proposal or operation; preserve the current value and identify the Application Profile Option Foundation evidence needed |
| Unified listing applies but Catalog Administration Profile readiness is missing | Return the precise delegated CAP prerequisite; delegate supported validation to the integrated CAP owner; do not create or modify CAPs implicitly |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is absent | Do not propose a value; request evidence for the current release's supported control and community-management surface |
| Search-mode tuning lacks a decision or supported stored value | Preserve the current ORA_WLF_SS_CATALOG_SEARCH_MODE value and ask for broader recall, balanced matching, or tighter precision only when the trigger applies |
| A profile change is absent from exact approval or its readback differs | Do not submit it or continue dependent community work; refresh values, rebuild the proposal, and obtain new approval |
| Person, learning selector, membership, group, assignment, skills/qualifications, contribution, or moderation contract is unavailable | Block only dependent rows, preserve unrelated valid rows, and do not substitute another route |
| Optional asset, forum, related-material, translation, or DFF child is unsupported or invalid | Exclude or fail only that child unless the user made it mandatory; keep parent outcome separate |
| A removal, reconciliation, required-membership change, assignment cancellation, or moderation action has learner impact | Show the exact impact and require a revised exact approval before mutation |
| Parent, manager set, capability, or selected relationship changes after preview | Skip the affected action, invalidate approval, and rebuild the proposal |
| A write outcome is uncertain | Stop later submissions; do not retry; reconcile through confirmed read routes first |
| An asynchronous group, assignment, upload, or processing action times out | Return the operation, sanitized process identity, last status, elapsed time, and safe next-check guidance |
| Parent or child readback differs from the approved preview | Report partial, failed, or indeterminate verification without hiding independently verified success |
| Applicable profile evidence is missing, wrong-scope or stale | Block the dependent operation; report the exact code, trigger, scope and missing evidence; do not invent values or prompt for already-satisfied options |
| CAP is readable but contributor authorization or learner audience is unverified | Retain the unresolved access gate; CAP identity validation does not establish contributor privileges or private learner access |
| An exact loader artifact was already approved through core.data-loader | Consume the loader approval for that unchanged artifact once; do not ask for a duplicate parent or task approval |
| An operation has only offline acceptance evidence | Report the recorded capability classification and remaining target checks; do not claim live certification |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, approval, applicable profile/CAP/access evidence, exact identity, resolver, capability, or runtime value is unavailable | Supply or resolve the named blocker and issue a new proposal |
| UNSUPPORTED | Generic upsert, Draft, deactivate, reactivate, delete-object, or an unregistered child operation is requested | Select a supported operation or defer only the affected row |
| FAILED | Validation, execution, polling, or verification fails | Review sanitized row-specific diagnostics before another attempt |
| PARTIAL | A parent or independent child verified while another approved child failed or remains indeterminate | Preserve verified results and reconcile only unresolved rows |
| ALL_GOOD | Every selected approved parent and child row is verified | Return row-specific results and the completed run record |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before proposal | Exact target, operation, parent/child rows, applicable profile triggers and effective values, satisfied options omitted from the dialog, delegated CAP blockers, generated/defaulted values, and excluded optional rows |
| Before mutation | Exact environment, Official Community identity or create key, subtype/status evidence, manager count, relationship and learner impact, every proposed profile option name/level/old/new value, row selection, proposal version/fingerprint, and approval status |
| After profile mutation | Configured and effective value readback, intended-administrator access result when applicable, representative search result when search mode changed, verified side effect, and safe next action |
| On capability block | Requested operation, missing registered method/schema/readback authority, affected rows, and one concrete next action |
| On failure or timeout | Failure class, affected parent/child row, current rule, sanitized evidence, verified side effects, process status when applicable, and one safe next action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval is absent, stale, or bound to a different proposal | Do not call parent or child mutation routes |
| An already-correct profile option is found | Do not ask the user to reconfirm it or submit a no-op profile write |
| Applicable CAP readiness is absent | Do not implement CAP setup or set ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD to Site Y |
| ORA_WLF_COMMUNITIES_REDWOOD_ENABLED is absent from the current tenant/release | Do not hard-code it, propose a value, or manufacture another option as its replacement |
| A profile change is not bound to exact approval or readback is incomplete | Do not submit the change, retry it automatically, or execute its dependent community operation |
| Official Community subtype, Active status code, profile/access evidence, summary rule, or required field is unresolved | Do not infer a code/property or create the parent |
| Person, learning, group, assignment, skill, qualification, or moderation authority is absent | Do not convert a label or unrelated child into a write identifier or route |
| A manager or membership action leaves zero active managers or mixes selection methods/states | Do not stage or submit it |
| Generic upsert, Draft, deactivate, reactivate, or delete-object is requested | Do not expose or invoke it under this story |
| A child requires parent identity | Do not call it before verified parent readback |
| A fingerprint exists | Do not describe it as ETag, If-Match, or atomic concurrency protection |
| A write result is uncertain | Do not automatically replay the write or continue dependent submissions |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress; verification follows the selected Learning automatic monitoring and declared
readback workflow unless the user stops monitoring or requests submit-only. Direct REST exceptions retain
their own immediate pre-write checks and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| OCM.EXECUTION_GATE | decision | 6 | execution_gate | evidence_available->OCM.EVALUATE_RESULT;blocked->OCM.HANDLE_ERROR | OCM.ENFORCE_DESIGN | stop | A validation-only result or exact approved profile-change, parent, and child row set is ready for evaluation |
| OCM.HANDLE_ERROR | step | 8 | error_handler | disclosed->OCM.RETURN_ISSUES | none | stop | An applicable profile dependency/change or Official Community parent or child row is blocked by validation, dependency, lookup, design, approval, execution, timeout, or verification |
| OCM.RETURN_SUCCESS | terminal | 9 | terminal | none | OCM.EVALUATE_RESULT | stop | Every selected profile change and valid parent and child row is verified and row-specific results are available |
| OCM.RETURN_ISSUES | terminal | 10 | terminal | none | OCM.HANDLE_ERROR | stop | One or more profile dependencies/changes or Official Community parent or child rows cannot safely complete |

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

## Parent helper failure boundary

`official_community_workflow.py` exposes no mutation command. A failed preparation
can retain partial diagnostic files but cannot return an approval-ready preview.
Use a new output directory after correction. Never retry an uncertain Fusion
write through this helper. Readback status `business_state_verified` is combined
with the exact core row outcome, not treated as proof of loader completion.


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
