# Matching-rule dependency readiness

Authority: Oracle Fusion FSM metadata and the reviewed service AM/VO/shared EO at FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S; latest reviewed Financials Help is 26D. These are source contracts, not persisted-state qualification for another release. Run Book owns intake/orchestration; core.data-loader owns immutable preview, approval, processing and writes. This resource performs no direct Fusion write.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact-task source pair | Obtain genuine same-task template and fresh current export through the shared exporter; validate identity, environment, release compatibility, members, types and header order |
| 2 | Target and conditional evidence | Resolve only the requested rule, grouping/profile/advanced evidence; never create prerequisite masters implicitly |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| exact_task_baseline | Template/current matching-rule source | Yes | Every candidate | Satisfied | Verified Oracle FSM exact-task packages, not a different task or area export |  | Owns package schema and current target state | Refresh stale evidence; do not guess target identifiers | MatchingRuleName and unrequested baseline values |
| profile_evidence | Journal reconciliation profile | Conditional | Journals enabled or ORA_GL grouping selected | Blocked | Current environment-bound UI/approved read-only profile evidence |  | Source predicate explicitly checks CE_GL_RECON_ENABLED=Y | Obtain evidence for the target environment, or revise the requested journal option | Profile applicability decision only |
| downstream_assignment | Rule set/bank assignment | No | Customer also asks to use the matching rule in autoreconciliation | Satisfied | Separate task scope and business decision |  | A rule is later assigned to a rule set and bank; these are not columns in this task | Route a separately confirmed downstream task; do not invent bank/account/BU prerequisites here | No field in this package |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact authoritative evidence is available | Only declared read-only routes; no implicit creation |
| Needs clarification | Target, applicability or material business input is unresolved | Ask bounded follow-up; no candidate |
| Blocked | Required selected-environment evidence is unavailable | Stop affected request; never invent a resolver or prerequisite |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CE.RMR.DEPENDENCIES | step | 30 | resolve_dependency | pass->CE.RMR.LOOKUPS;fail->CE.RMR.RETURN_ISSUES | CE.RMR.DEFAULTS | stop | Selected matching-rule task validation |
