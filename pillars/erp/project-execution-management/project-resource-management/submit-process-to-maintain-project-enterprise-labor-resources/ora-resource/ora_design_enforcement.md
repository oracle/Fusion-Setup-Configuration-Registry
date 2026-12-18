# Maintain Labor Resources Design Enforcement

## Mandatory accepted-request retention

Follow [the split Core ESS handoff](../references/ess-request-retention.md).
The validated approved envelope must use the supported public Python submit-once mapping first. Persist its
positive request ID and selected target before any status read. Resume only
through request-id tracking with no submission payload; polling authentication
refresh, timeout or receipt uncertainty must never replay a submission.


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLR.DESIGN | step | 60 | design_enforcement | allowed->MLR.GATE;invalid->MLR.ISSUES | MLR.DEPENDENCIES | stop | Selected actions after preparation assessments |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fixed parameter scope | Keep Create/Remove/Personal/Additional choices distinct and exactly ordered |
| 2 | Complete impact preview | Disclose native defaults, all applicable condition scope and requested side effects |
| 3 | Actual findings | Separate option/payload errors from observed native job/read failures; deduplicate established runtime causes |
| 4 | Approved ESS handoff | Use the supported core ESS envelope/workflow once; approval remains exact and current |
| 5 | Follow-up evidence | Reconcile parent, report and automatic/existing index work; never automatically submit a duplicate index request |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New submission | Error | | Job/application/product differs from this task, parameter names/order/types differ, or an unsupported selector is added | Correct the exact four-choice request before approval | Input correction only |
| Ambiguous generic update wording | Error | | User has not distinguished personal from additional updates | Ask whether personal, additional, or both changes are intended; do not silently enable both | Business clarification only |
| Native defaults applied | Review | | None; this is a mandatory disclosure, not a new validation blocker | Show all four materialized choices including default Create=Y and Remove=Y before runtime approval | No silent substitution |
| All choices N | Information | | None; return NO_ACTION without submission | Explain that no operation was selected; do not turn choices back on | No automatic fix |
| Availability removal selected | Review | | A failed read is being used as proof that an HCM assignment is inactive | Keep unavailable eligibility distinct and review full product-side impact; do not infer inactivity | No automatic fix |
| Personal update selected | Review | | Additional updates are being enabled merely because personal refresh was requested | Preserve separate choices; disclose any independently selected additional effects | Input correction only |
| Additional update selected | Review | | Condition-derived pool/role/calendar/rate effects are omitted from impact preview | Disclose the native update branch and any already supplied existing/condition context | No automatic fix |
| Prior outcome uncertain | Error | | A new submission is proposed instead of reconciliation | Follow the owning core recovery/status workflow; retain existing accepted identity | No automatic replay |
| Search-index follow-up | Error | | Another standalone index submission is inferred merely from parent completion or missing child linkage | Inspect the automatically launched or already-running index work first; this task does not approve a duplicate job | No automatic submission |
| Runtime route | Error | | Request bypasses core.fusion-api.ess-job-submitter or calls private Python/REST submission logic | Delegate the approved immutable contract through the documented core workflow | No alternate adapter |
