# Manage Parse Rule Sets Error Handling

For an unavailable source/target lookup choice on 26.10, identify the affected field, supplied choice and supported release domain, then ask the implementor to select a supported field. Do not construct or submit a candidate, substitute a different code, seed a lookup or retry the import. A statement-line column or later-release design does not establish 26.10 lookup availability. Resolve the design before repeating whole-request preflight. See references/parse-field-release-compatibility.md.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing mandatory/conditional business input | Ask the smallest bounded question; do not create a candidate until resolved |
| Application validation failure | Preserve the error and attempt; obtain a fresh export for partial persistence; repair only the owning defect |
| Unknown import outcome, timeout or stale baseline | Stop; determine outcome and refresh exact-task evidence before a new candidate; never resubmit the failed/uncertain artifact |
| Upload acknowledged | Do not claim success; require terminal import success, zero failed rows and no unresolved warnings |
| Import completed | Obtain a fresh exact-task export, reconcile every request and preservation requirement; a UI view is supplemental proof |
| Cleanup requested | No qualified FSM physical-delete route exists. Ordinary ActiveFlag changes are not physical deletion; report retained rows explicitly if later approved |
| Run Book synchronization failure after successful import | Keep Fusion outcome and Run Book progress distinct; do not repeat the import |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design review | Complete normalized business design, environment, exact task, supported field scope and unresolved limitations |
| Loader preview | Filename, SHA-256, parent/child row counts, business changes, validation result and cleanup plan under active loader rules |
| Completion | Terminal process/request identity, errors/warnings, fresh export and requirement-by-requirement reconciliation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRS.GATE | decision | 50 | execution_gate | ready->RETURN_SUCCESS;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | PRS.DESIGN | stop | Static preparation is valid; handoff only under current loader approval |

## Terminal Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RETURN_SUCCESS | terminal | 90 | terminal | none | none | stop | Static preparation completed; no Fusion completion inferred |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Material missing input, invalid request or unqualified capability; clarify before proceeding |
