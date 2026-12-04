# Manage Collections Scoring and Strategy Assignments

## DFF context and segment errors

Reference preparation uses DEPENDENCY_BASELINE_REQUIRED for missing current data,
DEPENDENCY_EVIDENCE_REQUIRED for missing/ambiguous operation-bound records,
DEPENDENCY_EVIDENCE_IDENTITY for wrong target/value/environment/baseline/context
or provenance shape, DEPENDENCY_REFERENCE_NOT_READY for incomplete/zero/many/ineligible
reads, DEPENDENCY_REFERENCE_UNVERIFIED for blank/sentinel intent, and
DEPENDENCY_CURRENCY_REQUIRED for an amount branch without explicit currency.
Independent candidate errors use DEPENDENCY_CONTEXT_INVALID. Correct the exact
input/evidence through the owner; do not create prerequisites or retry a submission
from these diagnostics. Unavailable automated owners remain blocked; requested
Profile Classes creation follows the explicit manual user route. Its automation
availability is not required, but manual completion and fresh reference evidence
remain prerequisites for the affected assignment.

DFF_CONTEXT_EVIDENCE_REQUIRED requests operation-scoped target proof.
DFF_EVIDENCE_IDENTITY rejects wrong DFF/environment or missing source reference/hash.
DFF_EVIDENCE_AMBIGUOUS and DFF_SEGMENT_EVIDENCE reject conflicting/malformed maps.
DFF_CONTEXT_NOT_VERIFIED, DFF_CONTEXT_REQUIRED and DFF_SEGMENT_NOT_VERIFIED request
the exact effective context or column evidence. DFF_CLEAR_UNVERIFIED preserves the
omitted-versus-clear distinction and existing governed update-validation option.
Independent candidate errors use DFF_CONTEXT_SEGMENT_INVALID. No error authorizes
prerequisite creation, a live retry or a reservation reset.

Evidence: refreshed PT source label FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261102.1801.S; deliverable 26.10. Target export observed 27A; deployed compatibility remains unverified. SRC-ADE-REFRESH-VERIFIED and SRC-DEVELOPER-HELPER-CONFIRMATION establish source applicability and trusted framework results; helper internals were not independently reviewed.

## Task Nodes

|Rule ID|Node Type|Sequence|Action Type|Transitions|Prerequisites|On Failure|Applies When|
|---|---|---|---|---|---|---|---|
| ASSIGN-GATE | step | 60 | execution_gate | success->ASSIGN-DONE | none | stop | Every requested create or update |
| ASSIGN-DEPENDENCY-HANDOFF | terminal | 21 | terminal | none | none | stop | MISSING: confirmed prerequisite absence; return proposed owning-task handoff or requested manual PROFILE user step with retained parent request to the durable workflow; no candidate or mutation |
| ASSIGN-DEPENDENCY-BLOCKED | terminal | 22 | terminal | none | none | stop | MISSING: unresolved, ambiguous, ineligible or uncertain dependency; disclose evidence gap and safe next action; no candidate or mutation |

## Task Nodes

|Rule ID|Node Type|Sequence|Action Type|Transitions|Prerequisites|On Failure|Applies When|
|---|---|---|---|---|---|---|---|
| ASSIGN-DONE | terminal | 70 | terminal | none | none | stop | Task validation and disclosure complete; no mutation performed by this graph |

## Error Situations

|Situation|What Should Happen|
|---|---|
| Migrator processing error | Stop and retain sanitized import evidence; do not blindly retry |
| Uncertain submission | Reconcile observed state before any new candidate |
| Reference or field failure | Report exact row, field and cause; retain valid rows without silently importing them |
| UI-only restriction | Do not misrepresent it as an enforced FSM rule |

## Error Classifications

|Result Category|When Used|Next Action|
|---|---|---|
| BLOCKED | Missing required contract or eligibility | Obtain evidence and revalidate |
| FAILED | Validated failure from service | Report and correct approved input |
| UNVERIFIED | Static source only or deployment mismatch | Keep live qualification open |

## Disclosure Rules

|Gate|What Must Be Shown|
|---|---|
| Preview | Exact task, operation, key, proposed values, preserved values, unresolved conditional contracts and reference verification |
| Confirmation | Obtain design confirmation separately from immutable candidate approval |
| Execution | Use active task-bound Run Book and core.data-loader; resource graph itself performs no writes |
| Reconciliation | Compare fresh export values against approved intent; import success alone is insufficient |

## Refusal Rules

|Situation|What Must Not Happen|
|---|---|
| Unapproved candidate | No upload or import |
| Missing reference | No prerequisite master-data creation inside Assignments; return the supported owning-task handoff, or the manual user step for requested Profile Classes creation, from ora_dependency_readiness.md; verify completion before resuming |
| Manual profile completion reported | Do not mark the dependency ready from a user statement alone; obtain fresh exact-profile and eligibility evidence, then rerun affected parent checks |
| Prerequisite execution incomplete or uncertain | No parent continuation, replay, reservation reset or reuse of an earlier candidate approval |
| Absent source-backed behavior | No guessed currency, -1 sentinel, DFF value, lifecycle restriction or deletion |
| Source-only evidence | No claim of live qualification or release parity |
