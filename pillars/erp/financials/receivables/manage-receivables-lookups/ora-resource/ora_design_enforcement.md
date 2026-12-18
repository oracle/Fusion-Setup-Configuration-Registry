# Create-only policy

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed parent | Blocking | | System, unknown, outside Receivables scope or Insert Lookup Code denied | Use the resolved parent context and require authorized insertion under an existing User or Extensible type | Yes |
| Every proposed code | Blocking | | Missing set, ambiguous set or target lookup view does not support that set | Select an eligible set using the resolved target context | Yes |
| Every prepare or preview | Blocking | | Repeated or existing code, repeated or existing meaning, incomplete duplicate coverage, or existing-row edit intent | Resolve evidence or select a distinct code and meaning within the exact parent and set | Yes |
| Every Data Loader preview | Blocking | | Exact archive comparison or concurrent-writer protection is missing, stale or inconclusive | Complete the target requirements before preview | Yes |

Code identity is `(LookupType, ViewApplicationId, SetCode, LookupCode)`.
Meaning is unique in the same type, view, set and source language. Detect both
forms of collision within the proposed rows and against the qualified target.
SetCode is the migration representation of the resolved set ID. Preserve
exact text. Use product comparison semantics when qualified target evidence
shows case or locale variants compare as equal. Date or Enabled choices do
not release a key reserved by an existing row. The owning application and
ViewApplicationId represent separate dimensions. Compare the implementation
against the current task metadata when the target shows additional policy.
[Oracle lookup configuration and visibility](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/overview-of-lookups.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARLOOK.DESIGN | decision | 70 | design_enforcement | valid->ARLOOK.PACKAGE;blocked->ARLOOK.ERROR | ARLOOK.CONTEXT | stop | Check type policy, set eligibility and exact key and meaning absence for every requested row |
