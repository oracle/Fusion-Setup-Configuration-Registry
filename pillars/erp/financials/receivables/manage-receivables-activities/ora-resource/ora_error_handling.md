# Receivables Activity Error Handling

Task AR_MANAGE_RECEIVABLES_ACTIVITIES. Source-level behavior is distinct from release and live qualification. Source IDs refer to the external reviewed evidence register; no tenant values or credentials are packaged. Executable create/update scope remains intended; unresolved canonical contracts block planning and do not downgrade the product operation.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing input, ambiguous identity or unresolved evidence | Stop affected work before candidate/preview; distinguish business invalidity from evidence_unresolved |
| Import row errors or partial success | Report per-row statuses and process result; completed job alone is not success; independent readback is required |
| AR CCID wrapper returns 0 | Stop the account path; disclose that false combines invalid/disabled accounts and underlying wrapper exceptions. Do not diagnose a unique cause or replay automatically. Source SRC-RA-DB-ARPT-SQL |
| Uncertain write outcome | Stop; reconcile through authorized safe reads before considering another mutation; no automatic POST replay |
| Physical delete or invented cleanup | Refuse through this authored contract; physical-delete behavior is unestablished, not source-proven impossible |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required business fact or approval absent | Obtain only missing fact; regenerate preview if materially changed |
| FAILED | Contract/readiness/import/verification failure | Preserve sanitized diagnostics and exact safe resume stage |
| UNSUPPORTED | Outside reviewed task mutation contract | Route to separately authored contract |
| ALL_GOOD | All intended persisted effects independently verified | Return verified effects and retained-state summary |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before mutation | Exact task/environment, resolved identity, operation, full normalized design, induced clears, immutable package/checksum, current approval and ready compiled plan |
| Execution boundary | Verify the exact task package members, ordered headers and declared types; reject ambiguous target identity, key/audit mutations, source-proven unsupported changes and unapproved effects. When a target has linked children or child content changes, require evidence-backed linkage and preservation checks; missing evidence stops that affected request before submission. Disclose account-creation and sentinel effects when applicable. Retain current approval bound to the immutable candidate and normal loader diagnostics/readback. A live E2E cleanup or retained-state strategy is a separate test requirement, not a default prerequisite for every ordinary update. |
| After import | Process IDs/status and per-row errors, exact changed/created state and absence of unintended changes; no tenant values in shipped artifacts |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Readiness blocked | No planner override, fabricated adapter, hand-built loader bypass or alternate execution route |
| Approval differs from artifact | No stale approval reuse; no prerequisite/account creation from ordinary activity approval |
| Failure diagnostics | Never expose secrets/tokens/credentials or protected payloads in shipped files |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RA.EXECUTION_GATE | step | 6 | execution_gate | ready->RA.RETURN_PREPARED;blocked->RA.RETURN_ISSUES | RA.ENFORCE_DESIGN | stop | Before handoff to authorized loader; this gate performs no Fusion write |
| RA.RETURN_PREPARED | terminal | 7 | terminal | none | RA.EXECUTION_GATE | stop | Return prepared design only; never represent preparation as persisted success |
| RA.RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Return exact missing, unsupported or failed condition without replay |
