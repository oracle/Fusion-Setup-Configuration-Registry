# Resource Management Options Design Enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRMIO.DESIGN | step | 50 | design_enforcement | allowed->PRMIO.GATE;needs_input->PRMIO.ISSUES | PRMIO.DEFAULTS | stop | Native candidate and requested option representations collected |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Match exact task, target enterprise, native fields and requested changes |
| 2 | Preservation | Keep unrequested source settings and shared target unchanged |
| 3 | Handoff | Use the current Data Loader/Task Hook workflow and exact-artifact approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any import | Error | | Source changes the selected task/target identity or bypasses core.data-loader | Correct the native source/context; use the owning workflow | Input correction only |
| Partial business request | Error | | Candidate resets a supplied unrequested field or changes EnterprisePercentage without explicit coordinated intent | Retain source/verified values and show only requested changes | Input correction only |
| Known code/domain conflict | Error | | Explicit value contradicts a known static domain or a performed authoritative lookup | Reconcile the actual conflicting value; do not pick the first reference | Input correction only |
| Non-template field requested | Error | | Candidate adds profile/travel-section fields absent from the native14-column member | Keep the package limited to its actual field surface | Input correction only |
| Pool-security option | Information | | No automatic operational access test follows a stored flag change | Preserve actual import results without asserting unperformed user-access verification | No implicit job |
| Requester FYI disabled | Information | | Suppressing notification does not remove requester decision authority | Preserve business authority; no role change | No implicit role change |
| Actual-hours source changed | Information | | Source selection does not execute actual-hours import | Keep that process separately routed and authorized | No implicit process |
