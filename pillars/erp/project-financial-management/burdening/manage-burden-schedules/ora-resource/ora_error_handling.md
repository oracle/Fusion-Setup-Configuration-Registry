# Burden Schedule Errors and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input/package or known invalid reference | Return exact affected key and evidence; hold candidate until corrected |
| Unexposed server-only eligibility/build facts | Delegate validation to Fusion and disclose verification limits; no custom report prerequisite |
| Missing or failed mandatory native export | Block preparation, or leave post-import configuration unverified; never infer absence/preservation |
| Fusion validation/import/build error | Retain actual process/row diagnostics; reconcile saved state because prior commits may remain |
| Accepted/running request | Poll original ID within a finite limit; execution is not completed |
| Warning or unavailable error details | Report review_required, retain receipts and investigate; never silently treat warnings as success |
| Timeout or uncertain prior write | Retain IDs and last status; reconcile original request; never resubmit automatically |
| Terminal success and matching fresh export | Report completed_with_verification_limits; exported configuration is verified, compiled rates/global effects are not independently verified |
| Terminal success but export mismatch | Report failed verification and reconcile; no automatic repair or retry |
| Old report-only block before submission | Preserve history, reload current manifest/registry and rerun standard checks with the same name/project |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target/task, operation, exact values/defaults and ZIP hash; available reference checks; Fusion-owned validation/compilation; possible global builds and unverified compiled effects |
| Outcome | Original request/process/content IDs; actual status and reviewed errors; fresh native export/comparison; separate configuration and exported-preservation results; explicit compilation/global-effect limits |

scripts/execution_result.py classifies already reviewed receipts and comparisons.
Its enums are a local result contract, not a guessed Core API schema. The
caller must map the owning workflow's actual terminal status and inspect its
available error artifacts. It must independently compare standard exports
before supplying verified configuration/preservation outcomes; the classifier
does not authenticate receipts, compare exports or authorize execution.

No direct SQL, custom Publisher deployment/run, browser write, private helper,
alternative build service or standalone ESS action substitutes for the native
workflow. No statement that active compiled rates or zero collateral builds
were verified from standard export/status alone.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBSC.HANDOFF | step | 70 | execution_gate | ready->PJFBSC.FSM_READY;prepared->PJFBSC.PREVIEW_READY;blocked->PJFBSC.ERROR | PJFBSC.DESIGN | stop | Evaluate verify_burden_schedule_contract using current supported scope, standard evidence and verification-limit disclosure; never require custom reports or compiled grids; no upload at this node |
| PJFBSC.PREVIEW_READY | terminal | 75 | terminal | none | PJFBSC.HANDOFF | stop | Return draft_prepared with exact values, available evidence, disclosed limits and immutable hash; no upload |
| PJFBSC.FSM_READY | terminal | 80 | terminal | none | PJFBSC.HANDOFF | stop | Candidate may enter installed Loader validation and immutable preview/approval; terminal proves no import or compilation |
| PJFBSC.ERROR | terminal | 90 | terminal | none | none | stop | Return exact blocked/failed findings and safe next action; no mutation |

A planner result is structural only. No task-owned approval file or persisted
process replaces installed Loader controls. Known changes in target, artifact
or relevant standard evidence require fresh validation and approval.
