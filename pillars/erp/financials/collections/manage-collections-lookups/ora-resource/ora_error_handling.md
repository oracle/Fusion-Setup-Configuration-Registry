# Collections Lookups errors and handoff

Run Book owns business input/orchestration and core.data-loader owns immutable package processing, preview, approvals and every Fusion mutation. These rules do not authorize a direct write. Source IDs resolve in ora_input_validation.md.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input validation | Clarify missing material values; reject known-invalid values and conflicting bulk operations before candidate |
| Auth/authz or unavailable read | Record the exact failure; selected auth workflow only; do not equate unavailable preflight with absent data |
| Import warning/partial failure | Require terminal counts/logs; missing-set warning and removed rows are not PASS; establish saved state before another candidate |
| Unknown/timeout | Status-only follow-up using original process identity; no automatic write retry |
| Restoration/cleanup | Use supported separately approved exact restoration, disable or end-date; retain/report rows if no supported cleanup; never remove seeded codes |
| Run Book sync | Keep Fusion persisted outcome separate from bookkeeping; never replay business action to repair sync |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design | Environment, actor, task, exact type/code/view/set/language keys, before/after values, defaults, counts, preservation and cleanup limitations |
| Execution | Active Core-produced immutable candidate preview/binding and validation results; separate business design and one-candidate execution approval |
| Outcome | Accepted initiation, terminal job result, saved-state readback and cleanup are distinct statuses; unexecuted checks remain NOT RUN |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Blocked evidence or missing approval | No direct REST/service/browser write, generic upload fallback or unguarded route |
| Completion | Do not treat catalog flags, valid ZIP, successful upload or accepted initiation as verified setup |
| Uncertain state | No retry, deletion or cleanup until actual persisted state and separate approval are established |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLOOK_GATE | step | 6 | execution_gate | success->CLOOK_READY;failure->CLOOK_ISSUES | CLOOK_DESIGN | stop | Applicable checks passed; handoff only, never mutation here |
| CLOOK_READY | terminal | 7 | terminal | none | CLOOK_GATE | stop | Task validation passed; no write authorization or execution claim |
| CLOOK_ISSUES | terminal | 8 | terminal | none | none | stop | Return exact missing/unsupported/failed finding and safe next action |
