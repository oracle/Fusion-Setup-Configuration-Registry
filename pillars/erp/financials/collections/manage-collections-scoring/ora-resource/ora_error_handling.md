# Scoring failures and governed handoff



## Error Situations

| Situation | What Should Happen |
|---|---|
| Incomplete rule, identity or reference | Stop affected package handoff with exact unresolved field/dependency and source gap; retain requested business values. Do not invent an endpoint, value or prohibition. |
| Malformed or mismatched package | Reject wrong task/object/schema/environment, nonuniform row width, stale baseline, tampered candidate or unresolved target identity before submission. |
| Import row errors | Helper records row errors and attempts row/containee restoration; the root importer can commit after the helper returns. Whole-package atomic rollback is not established. Obtain terminal process/error evidence and fresh exact-task read-back. Sources: SRC-VIEW-26D-SCORING-IMPORTER; SRC-BIN-26D-MIGRATOR. |
| Unknown outcome or failed submission | Stop before retry or another submission. Reconcile through governed Run Book/Data Loader and fresh evidence; do not infer success from upload/request acceptance. |
| Scoring calculation differs from sample | Production uses inclusive single-row range mapping, per-contribution rounding, bounds and error fallback. Inspect eligible component values and available history/logs; UI sample and synthetic arithmetic are not a live outcome. Source: SRC-26D-PRODUCTION-SCORING. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before Data Loader handoff | Exact requested task/operation/scope, current field/reference blockers, preserved baseline, candidate identity and active design/approval requirements. These resources own no payload or Fusion write. |
| After execution | Terminal process result plus fresh requested-value, preservation and unrelated-record verification. Report partial/unknown results without automatic retry. |
| Release provenance | Inspected source is 26D; available target export reports 27A. Structural field-name/hierarchy coverage is not behavioral parity or native 26D qualification. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCORING.ERRORS | step | 60 | error_handler | success->SCORING.HANDOFF;failure->SCORING.RETURN_ISSUES | SCORING.DESIGN | stop | Requested create or update |
| SCORING.HANDOFF | step | 70 | execution_gate | success->SCORING.DONE;failure->SCORING.RETURN_ISSUES | SCORING.ERRORS | stop | All reached contracts ready; return to governed orchestration without writing Fusion |
| SCORING.DONE | terminal | 80 | terminal | none | SCORING.HANDOFF | stop | Task-rule validation completed |
| SCORING.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | A reached rule failed or remained incomplete |
