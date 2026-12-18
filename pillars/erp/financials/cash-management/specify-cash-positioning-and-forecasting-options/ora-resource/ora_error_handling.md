# Errors and governed handoff


## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous intent or target | Ask a bounded follow-up; never fabricate a business value or candidate |
| Auth/transport/preflight unavailable | Classify evidence unavailable rather than invalid business data; no implicit mutation |
| Import timeout/failed/unknown outcome | Preserve process ID, logs/errors and partial success; fresh exact-task export before deciding any new candidate; no automatic retry |
| Terminal import success | Require zero failed rows/no unresolved warnings and reconcile fresh persisted values; upload confirmation is insufficient |
| Cleanup | Reverse-update options only with fresh evidence and exact approval. No demonstrated CSV deletion of calendar association; disclose retained data |
| Evidence unresolved | Disclose exact uncertainty and expected application failure surface; active governed exact-field acceptance cannot waive a proven-invalid rule, key/audit boundary or candidate approval |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Malformed/contradictory design | Clarify/correct before candidate |
| Catalog mismatch | Task/package/target differs | Stop with exact mismatch |
| Auth/authz or transport/environment | Supported request could not be qualified | Restore authorized access; no mutation retry |
| Fusion API/process failed or timeout | Import reached remote processing | Retain identity/logs; fresh export; new decision |
| Artifact persistence or approval blocker | Immutable evidence or required approval absent | Stop; do not reconstruct evidence |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design | Complete normalized business changes, preserved values, references, conditions and limitations |
| Candidate | Exact environment/task, filename, SHA-256, rows, validation and cleanup/retention plan; selected core owns approval |
| Result | Terminal process result, warnings/errors, fresh-export reconciliation, cleanup/retention and release boundaries |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval absent | No import, direct REST write, database write or automatic cleanup |
| Unknown outcome | No reused/resubmitted candidate or guessed success |
| Service fields | No user audit edits or lock/unlock |
| Scope | No GL master-data creation, cube deletion, cross-task import or invented CSV delete |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPO.ERROR_GATE | decision | 60 | execution_gate | valid->CPO.DONE;invalid->CPO.ISSUES;missing->CPO.ISSUES | none | stop | create or update |
| CPO.DONE | terminal | 70 | terminal | none | CPO.ERROR_GATE | stop | create or update |
| CPO.ISSUES | terminal | 80 | terminal | none | none | stop | create or update |

## Explicit audit-null diagnosis

Included empty audit cells can enter the framework explicit-null XML path. The source-backed options candidate representation omits those five service-owned columns and requires all business columns. This is not proof of the original masked NULL-column identity or successful server defaulting. Preserve failed candidates and logs, reject their reuse, and qualify any corrected representation through a fresh approved attempt and exact-task export. Never populate protected audit/key/version values to work around a database failure. Sources: SRC-FSCORE-CSV-EXPLICIT-NULL-15; SRC-FSCORE-MODEL-EXPLICIT-NULL-15; SRC-FSCORE-MIGRATOR-READ-15.

## Association representation and verification failures

A wrong populated/empty candidate header shape fails before import. A fresh full export missing the created identity or persisting LockFlag other than N fails reconciliation. Removed or changed derived lock requirements fail the deterministic requirement contract. Preserve raw evidence and process identity; do not waive a lock mismatch, synthesize a persisted default, or resubmit automatically. Sources: SRC-TIME-EO; SRC-UI-AM.
