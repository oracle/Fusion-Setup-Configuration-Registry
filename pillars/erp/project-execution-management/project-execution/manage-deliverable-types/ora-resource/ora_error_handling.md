# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid name, length or date order | Return VALIDATION_FAILED with field, rejected value and correction; no executable change |
| Required creation-date context is missing, invalid, unconfirmed or belongs to another target | Return BLOCKED with the context field and next action; request confirmed context or an explicit From Date. Never invent a default or prepare a subset of a blocked request |
| Required lookup or import mapping is unknown | Return BLOCKED with the missing contract; preserve the reachable rule and its readiness blocker |
| Exact duplicate Name | Report the conflict; product diagnostic key PJE_DELV_TYPE_NOT_UNIQUE when returned. Preserve actual localized wording rather than inventing it |
| From Date is after To Date | Report the date relationship; preserve actual returned diagnostics FND_CMN_FRM_ERLY_EQ_TO_DATE or FND_CMN_TO_ERLY_EQ_FRM_DATE when available |
| Authentication or authorization fails | Delegate diagnosis to the selected workflow; do not switch environment, profile, scope or transport |
| The authorized project profile cannot be confirmed or the intended account is uncertain | Return BLOCKED at PJE.DT.IDENTITY_GATE before reference acquisition or at the handoff recheck. Resolve the authorized target and profile, and use Authentication recovery when the intended account has changed or another account may be signed in on that profile |
| Framework handoff cannot establish the trusted checkout or selected environment | Return BLOCKED before starting the delegated process, including validation or preview; apply the Framework handoff disclosure gate and retain only safe evidence references |
| Upload rejects the file as not relevant to an offering or functional-area selection | Diagnose package scope through verify_deliverable_type_task_schema and record the actual selected import action. A task CSV package presented to an offering or functional-area importer is a scope mismatch; do not assert that cause from message wording alone when the selection or uploaded artifact is unknown. Apply Native CSV package and import scope below before any new attempt; preserve the original archive |
| Native row processing returns JBO-28204 for DeliverableTypeEO AltKey | Classify the terminal failure as process_failed. Explain that Fusion's class and enterprise key matched multiple rows during native processing. Preserve the exact diagnostic and key under Native row-processing evidence. Apply the matching pre-preview blocker in ora_design_enforcement.md |
| Load outcome is uncertain | Reconcile the same Data Loader request before dispatching any further package in that plan. Retain the process reference and evidence; an accepted upload, timeout or missing status is insufficient for a retry or route change |
| A prior request is selected for result lookup or reconciliation | Before starting the owning workflow, confirm that the approved properties resolve to the environment and origin in its retained receipt. If they differ or cannot be established, return BLOCKED with the retained request reference and the required target context |
| A native package fails or finishes partially | Stop the remaining dispatches in an ordered one-row plan. Reconcile the submitted package through Data Loader and fresh LOV readback; report verified, failed, unverified and unsubmitted rows in request order. Preserve confirmed successes. Any revised plan for eligible missing rows needs fresh validation and approval |
| Readback is unavailable or differs | Apply the LOV Verification Contract; do not return VERIFIED from stale, incomplete or differing reads. Disclose expected versus observed state and next safe action |
| Delegated polling times out | Return task, target, process reference, last status, elapsed wait and owning workflow's next-check route; no automatic resubmission |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid required inputs or field shape | Correct input and rebuild affected proposal |
| catalog_or_metadata_mismatch | Wrong task, native headers, package/import scope, release or field coverage | Resolve exact task/target and selected import contract |
| auth_authz | Login, scope or privilege failure | Use owning authentication/authorization workflow |
| transport_environment | Target inaccessible or read failed | Restore access; absence remains unproven |
| fusion_api | Service rejects the operation | Retain safe diagnostic details; correct the actual cause |
| process_timeout | Owning workflow's polling window expires | Reconcile the known process identity |
| process_failed | Terminal business-process failure | Review retained diagnostics and actual saved state |
| artifact_persistence | Immutable artifact or durable receipt cannot be retained | Stop affected handoff; reconcile any already accepted submission |
| approval_blocker | Exact target/action/artifact approval is missing or stale | Follow the owning workflow's approval step after validation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task-rule result | Exact task identity, status, current rule, completed path, missing facts, held changes and next action; retain supplied versus defaulted date origin and confirmed creation_date_provenance for every defaulted row |
| Load handoff | Validated task identity, native TASK package scope and exact immutable FSM artifact; core.data-loader owns its source review, Task Hook, preview, approval, submission, status and report contracts. A sourceType=FSM classification alone does not establish offering/functional-area UI compatibility or successful row creation |
| Native row-processing evidence | Use the owning Data Loader request's terminal result and native process log. Confirm the exact task, target, release, entity, alternate-key name and reported class and enterprise. Bind the diagnostic to its original archive and request ID, and retain failed-row counts and a safe log reference. A duplicate name, upload rejection, shared class and enterprise in a snapshot, or unknown job outcome provides no evidence of this terminal failure |
| Approved create plan | Present the exact target, requested rows and all immutable ZIPs in one preview before asking for one approval. Data Loader and Task Hook must complete normal validation and bind each ZIP individually. For an ordered one-row plan, require a documented Data Loader workflow that binds every ZIP to the approved plan and supports an explicit status step and fresh independent readback between submissions. If that workflow cannot be established, return BLOCKED before preparing ZIPs or requesting approval. Where the workflow is established, require terminal success and matching readback before submitting the next ZIP. A plan, context or archive change invalidates affected approval; there is no switch from a submitted bulk ZIP to one-row imports under that ZIP's approval |
| Execution identity | Confirm the project's authorized Fusion target, profile and intended account. Use the exact approved absolute --properties path and the owner's managed cache (--token-cache auto) for standard REST, task export and Data Loader preflight, approved submission, status, readback and resume. Use normal managed authentication so a valid token for the same authorized profile can be reused across delegated commands when the signed-in account context has been established. Resolve an uncertain account through Authentication recovery. Do not add --force-login to routine calls, supply --access-token, --auth-code, --redirect-url or a custom cache path, or inspect token contents. Recheck the authorized target and profile before each handoff. A changed account, target or profile invalidates affected reference evidence and pending load approval. Keep only non-sensitive context and diagnostic references |
| Authentication recovery | Let the owning workflow handle initial sign-in, an expired token or a rejected cached token through its documented authentication and retry rules. If the intended account changes or the currently signed-in account is uncertain, stop protected work and resolve the intended account with the user. Use the owning workflow's documented fresh sign-in for that account before proceeding. A known account or profile change requires fresh validation and approval for any pending write. On authorization failure or callback timeout, preserve the owner's diagnostic and follow its recovery route. When a submission may have occurred, reconcile its existing process through the owner before considering any retry |
| Framework handoff | Use only the framework's defined skill workflows and Codex directives; never import or call framework Python functions directly, including public functions. Before starting any standard REST client, task export or Data Loader process, the invoking Codex workflow must establish the selected trusted FSCR checkout independently of FDOS_ROOT, using the checkout containing this selected task. Require the delegated skill and its helper locations to resolve canonically inside that same trusted checkout; reject escaping symlinks. Require FDOS_ROOT to be absent or canonically equal to that checkout; a different, blank, relative, unresolvable or unverified override returns BLOCKED before process startup. Select the documented core.data-loader workflow from that checkout and its declared working directory. Carry the selected environment through its documented --properties option with the exact approved absolute properties-file path for both preflight and approved submission; retain the same Run Book context. Let the owning authentication workflow validate environment and profile identity without exposing credentials. Recheck this gate before each new process, including resume, status and retry; a changed checkout, override, environment or profile invalidates the affected validation and approval. Record only pass/fail, safe context references and next action; never load a helper merely to test its origin |
| Verification | Requested versus read-back values, preserved state and separately identified unverified fields |
| Diagnostics | Safe artifact references only; no credentials, tokens, authorization headers or protected payloads |
| Identity assurance limit | The managed cache is bound to an OAuth profile. If the selected environment requires machine-verifiable proof of the signed-in account and the owning workflow cannot supply it, return BLOCKED with that capability gap |

## Native CSV Package and Import Scope

The selected task export supplies a task-scoped CSV ZIP with these root members:

```text
PJT_PROJECT_DELIVERABLE_TYPE.csv
PJT_PROJECT_DELIVERABLE_TYPE_TRANSLATION.csv
ASM_SETUP_CSV_METADATA.xml
```

Use the exact headers and date representation from that target export, retain
both CSV members even when a member has only its header, and preserve the native
metadata. A header-only translation member follows the current preparation
contract; it does not certify successful creation or translation initialization.
The scope resolver in ora_reference_lookups.md owns the metadata checks.

For separately requested manual UI import guidance or acceptance testing, select
Project Execution Management > Project Execution in Setup and Maintenance,
locate the Manage Deliverable Types task, and use that task row's Actions >
Import from CSV File > Create New. Show the task Actions column if necessary.
Verify that the import details identify the intended task before submission.
This guidance does not add browser execution or a fallback to the skill's
automated workflow, which continues to use core.data-loader.

An offering or functional-area CSV import needs a package natively exported at
that scope. The implementation-project configuration-package import is a
different route as well. Do not rename the ZIP, add a containing folder, change
ObjectType or ObjectShortName, remove metadata, or wrap this archive in another
ZIP to make it look like a different package. Select that other workflow and
obtain its native export if that is the intended operation.

If the correct task action rejects an unchanged same-task export, retain the
artifact identity, selected action, environment/release and exact diagnostic;
the cause remains unresolved and belongs with the FSM owner. Passing the scope
check only permits subsequent import validation; it does not resolve a prior
terminal row-processing failure or authorize resubmission.

Oracle's [CSV package import guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
documents task-row actions, preservation of CSV members and the pre-submission
scope check. Its [task CSV import](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-setup-task-csv-imports.html)
and [offering CSV import](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-setup-offering-csv-imports.html)
contracts describe the separate scopes. 26D was the latest published
Applications Common guide verified for this correction; public 27A guidance
was unavailable. Verify the target's native export rather than assuming
cross-release compatibility.

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Planner or task contracts are incomplete | No load proposal may be represented as validated or ready |
| Target, operation or artifact changed after validation | Do not reuse the previous approval binding |
| Reference lookup failed | Do not treat the failure as absence or a no-op match |
| Save accepted without independent readback | Do not claim VERIFIED or complete saved-state verification |
| Prior matching alternate-key failure or a pending, failed or partial import | Do not replay the failed or uncertain artifact, change class or EnterpriseId, edit native headers, add speculative translations, use a browser fallback or assume a rollback. Apply the task's evidence, reconciliation and pre-preview rules |
| Framework handoff gate is failed, unavailable or stale | Do not start Data Loader, return READY_FOR_LOADER, substitute an installation, silently change FDOS_ROOT, fall back to default environment properties, or bypass the owning workflow with direct function calls. Return BLOCKED and request correction of the invocation context; keep the approved artifact and existing process identity for reconciliation |
| Authorized profile or required account assurance is missing, failed or stale | Return BLOCKED before acquiring reference evidence, starting the next protected operation or returning READY_FOR_LOADER. Resolve the authorized context through the owning workflow. Preserve any accepted or uncertain process for reconciliation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJE.DT.IDENTITY_GATE | decision | 15 | execution_gate | ready->PJE.DT.REFERENCES;blocked->PJE.DT.RETURN_ISSUES | PJE.DT.VALIDATE | stop | Confirm the authorized project target and profile under Execution identity and Framework handoff before reference acquisition. Delegate authentication to the owning workflow, including reuse of valid managed credentials for the same authorized profile. Missing or unconfirmed authorization context follows blocked |
| PJE.DT.HANDOFF_GATE | decision | 60 | execution_gate | ready->PJE.DT.READY_FOR_LOADER;blocked->PJE.DT.RETURN_ISSUES | PJE.DT.DESIGN | stop | Require the selected create plan, exact target/operation/artifact binding and the Framework handoff gate in Disclosure Rules; recheck Execution identity before any Data Loader process. Carry the Approved create plan requirements into the owning workflow. Missing or stale handoff context follows blocked |
| PJE.DT.READY_FOR_LOADER | terminal | 70 | terminal | none | PJE.DT.HANDOFF_GATE | stop | Return READY_FOR_LOADER for task validation only; no submission or business completion claim |
| PJE.DT.ALREADY_MATCHES | terminal | 80 | terminal | none | PJE.DT.DESIGN | stop | Return ALREADY_MATCHES from complete requested-field comparison; no Data Loader handoff, defaulted update or submission |
| PJE.DT.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return validation failures, blocked contracts or unsupported requested changes without configuration side effects |
