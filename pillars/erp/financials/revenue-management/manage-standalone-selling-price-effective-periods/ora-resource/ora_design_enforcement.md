# Effective period design rules

This file contains task policy and source-backed design checks. It does not require a separate design handoff.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Review period and translation intent | Apply task policy after input, lookup and dependency checks |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Period supplied | Error |  | EndDate is earlier than StartDate | Use an inclusive period with EndDate greater than or equal to StartDate; source EO validation | No automatic repair |
| Existing period update | Error |  | Requested change alters either date key | Treat old-key/new-key behavior as unresolved; do not relabel an update as create | No |
| Translation supplied | Error |  | Translation parent date pair differs from intended period | Keep parent references exact and preserve other translations | No automatic reassignment |
| Overlap validation | Error |  | Proposed resulting periods overlap, including shared dates for inclusive ranges | Stop before import; identify both periods, their date ranges and the intersection; request corrected dates. UI reports VRM-3765140; FSM enforcement is not yet qualified | No automatic date shifting |
| Continuity validation | Error |  | A gap exists between adjacent periods in the intended continuous coverage | Stop before import; report the missing date range and request correction. UI message requires contiguous ranges; do not infer a required outer coverage boundary | No automatic date shifting |
| Deletion or end-date requested | Error |  | No qualified FSM delete or old-key/new-key operation | Report unsupported authoring route; do not infer delete from omitted rows or key edits | No |
| In-use or seeded period mutation | Review |  | UI restrictions exist but FSM protection is unverified | Disclose the difference and require governed operation-specific validation | No bypass |

## Overlap and continuity behavior

User-supplied UI evidence `SRC-SSP_EFF_PRD-UI-3765140` shows: "You must enter effective periods that don't overlap and have contiguous date ranges. (VRM-3765140)". The shown ranges 2030-03-01 through 2031-03-31 and 2030-10-01 through 2030-12-31 overlap. The message covers both overlap and continuity; this screenshot demonstrates the overlapping case, not an isolated gap test.

Before import, compare the proposed resulting period set against the relevant fresh exported periods, replacing same-key updates rather than appending duplicates. For inclusive date ranges A and B, an overlap exists when A.StartDate <= B.EndDate and B.StartDate <= A.EndDate. Report the overlapping interval from max(start dates) through min(end dates). For adjacent periods sorted by start date, a contiguous next period starts the day after the preceding end date. Do not silently trim, split, merge or shift periods. If the exported comparison scope is incomplete, report that validation cannot be completed rather than claim no conflicts.

These are skill prevalidation instructions grounded in UI behavior. The parent-period validator implements overlap and continuity checks on normalized complete baseline data. The implementor must verify that these inputs match the actual prepared artifact. These checks do not prove that the FSM importer raises the same error or rolls back atomically. A rejection from Fusion must preserve its actual message and process status.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.DESIGN | step | 50 | design_enforcement | success->SSP_EFF_PRD.EXECUTION_GATE;failure->SSP_EFF_PRD.RETURN_ISSUES | SSP_EFF_PRD.DEFAULTS | stop | always |
