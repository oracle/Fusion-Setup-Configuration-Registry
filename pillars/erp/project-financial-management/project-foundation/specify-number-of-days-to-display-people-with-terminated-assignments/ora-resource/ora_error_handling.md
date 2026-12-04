# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid or out-of-range desired days | Stop and report the canonical integer requirement and range |
| Required schema child or field unavailable | Report the exact provider capability gap; do not guess paths, fields or a replacement client |
| Parent capability aliases absent but schema-confirmed child evidence complete | Use the child mapping; missing aliases alone are not a blocker |
| Parent aliases conflict with child evidence | Stop with inconsistent capability evidence; do not choose the favorable value |
| Profile, Site level or Site value unreadable/missing/ambiguous | Stop with the exact failed lookup stage; do not create a value |
| Site disabled or not updatable | Block a changed update and report the capability restriction; a view/no-op remains read-only. Do not infer a missing user privilege |
| REST provider authorization check has no supported workflow | For REST update only, stop with an unresolved provider prerequisite; do not invent a privilege lookup or request administrator attestation as a substitute. FSM import uses Data Loader's own checks; a view/no-op does not require write privilege |
| FSM package or comparison evidence missing/inconsistent | Block task-rule validation, do not upload; repeat fresh-export preparation in the declared workflow. Do not invent a package, reopen source files in the hook or return passing results without evidence |
| FSM Data Loader validation, authorization or process fails | Report the owning stage and safe diagnostic; do not switch routes, retry or claim completion. Missing REST write-privilege evidence alone is not an FSM failure |
| Provider returns an authorization denial | Preserve the safe status and diagnostic; do not assert a specific missing role or privilege without evidence; do not retry the update automatically |
| Approval absent, stale, changed or declined | Do not update; a preview is not approval |
| Current value or capabilities changed since preview | Invalidate approval and refresh the preview; an exact desired value already present is a read-only no-op |
| Provider update or independent readback fails | Report failed or uncertain state and diagnostic reference; never claim verified persistence or retry automatically |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Invalid desired days or scope | Correct input |
| Catalog mismatch | Schema/profile/level/value missing, ambiguous or inconsistent | Resolve the exact source or provider capability gap |
| Auth/authz | Provider authorization denial or unresolved required authorization check | Report the provider stage and evidence; investigate access without assuming a specific missing privilege |
| Fusion API | Provider request or readback fails | Inspect sanitized diagnostic; no automatic write retry |
| Approval blocker | Fresh exact update not approved | Preview and approve, or stop |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Environment, route, fixed profile, existing Site identity, current and desired days, unresolved prerequisites; REST shows exact method/resource/body; FSM uses Data Loader's exact-archive preview for the reviewed native package |
| Provider gap | Exact failed lookup or missing authorization workflow; mutation_dispatched=false when no write was sent |
| Result | View/no-op, pending preview, blocked, failed/unknown or independently verified update; never combine these statuses |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTERM.HANDLE_ERROR | step | 10 | error_handler | handled->PJFTERM.RETURN_ISSUES | none | continue | Any blocked or failed rule |
| PJFTERM.RETURN_VALIDATED | terminal | 11 | terminal | none | PJFTERM.ENFORCE_DESIGN | continue | View/no-op or validated preview only; no mutation dispatched by this graph |
| PJFTERM.RETURN_ISSUES | terminal | 12 | terminal | none | PJFTERM.HANDLE_ERROR | continue | Correctable issue, unresolved provider prerequisite or execution failure |
