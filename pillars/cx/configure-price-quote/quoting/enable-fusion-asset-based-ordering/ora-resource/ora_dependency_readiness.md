# Dependency Readiness

On the allowlisted missing/null/empty catalog, insert
[ora_initial_full_publish.md](ora_initial_full_publish.md) before continuing
selective preparation. Exact Full load/job success and fresh ABO catalog
presence permit a new selective proposal. Initialization cannot satisfy the
final enabled-entity readiness or ESS gate.

| Order | Dependency | Required evidence |
|---|---|---|
| 1 | Target and process | Exact selected environment and verified Standard Process. |
| 2 | CPQ/ABO opt-ins | Both expected COMBO feature flags true; otherwise separately approve one shared update. |
| 3 | Subscription/Coverage | Check only after stage 2; both flags true. |
| 4 | CPQ preparation permission, only when a change is required | Full ABO template and exact normal/function-only proposal approved before workbook generation/Core startup; current scope rechecked and two-hour one-use permission consumed. |
| 5 | CPQ preparation | Fixed normal/function-only workbook, Core persisted preflight, actual frozen-content matching and ordered task rule checks. |
| 6 | CPQ load approval | Second, independent current Core preview approved over the exact validated archive. Preparation consent cannot upload. |
| 7 | CPQ submitted | Exact receipt checkpoint; pause for explicit user status request. |
| 8 | CPQ verified | Exact imported load success and fresh business readbacks, or complete fresh existing-settings proof without an import; see ora_cpq_verification.md. CPQ-only stages 4–7 apply only when a change is needed. |
| 9 | Companion preparation permission | Full ABO template and fixed selective proposal approved; CPQ/Fusion readiness rechecked and one-use permission consumed before workbook/preflight preparation. Parent stays cpq_completed. |
| 10 | Companion preparation | Fixed selective pair, entity metadata, concurrency, actual frozen-content matching and persisted task rule checks. |
| 11 | Companion load approval | Independent current Core preview approved on its exact validated archive; preparation approval cannot submit. |
| 12 | Companion submitted | Pause for explicit user load-status request. |
| 13 | Publish readiness | Verified exact load; one exact-job check, then explicit monitoring choice if pending. Repeated 15-second checks only on current consent; check-later stops. Require pinned job success and both entities enabled. |
| 14 | ESS approval/monitoring | Separate exact-payload approval, one submission, bounded exact-request monitoring. |

Submitted never means completed. Pending/unknown dependencies block later
mutations. Companion Data Loader IDs remain private; workflow checkpoints
contain only permitted non-executable provenance and status evidence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ABO.PREFLIGHT | step | 30 | resolve_dependency | ready->ABO.CPQ_PREPARATION_APPROVAL;blocked->ABO.RETURN_ISSUES;already_configured->ABO.CPQ_VERIFICATION;requires_prerequisite_update->ABO.RETURN_ISSUES | ABO.READ_PREFLIGHT | stop | Classify the existing read-only preflight result. Ready means the declared normal or function-only CPQ load is needed. Missing prerequisites return the existing one-feature shared handoff. Already-configured requires complete fresh preexisting_settings proof and continues to CPQ verification without CPQ preparation/import stages. It does not complete Adaptive Search or ESS; never invent an import receipt. |
