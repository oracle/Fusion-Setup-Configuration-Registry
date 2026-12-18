# Matching-rule errors and recovery

Authority: Oracle Fusion FSM metadata and the reviewed service AM/VO/shared EO at FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S; latest reviewed Financials Help is 26D. These are source contracts, not persisted-state qualification for another release. Run Book owns intake/orchestration; core.data-loader owns immutable preview, approval, processing and writes. This resource performs no direct Fusion write.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing name/source/group/profile/typed criteria | Ask a bounded follow-up for only the missing facts. Keep request unresolved; create no candidate |
| FND_CMN_OBJECT_NAME_EXISTS | Report the exact target and duplicate identity; fresh export before a new design. Never convert duplicate create into update silently |
| FND_CMN_INVALID_ATTRB_API_SERV for MatchType | Report the invalid code and source-backed choices; preserve failed attempt and obtain fresh export to check persistence |
| CE_TRX_SOURCE_REQUIRED / CE_STMT_GROUP_ATTR_REQUIRED / CE_TRX_GROUP_ATTR_REQUIRED | Report affected row and missing source/group requirement. Repair only task-owned artifacts if they caused the defect; a new candidate needs a new approval |
| Import failure, warning or unknown outcome | Stop. Preserve process/log/error evidence; obtain fresh exact-task export to detect partial persistence. No automatic resubmission or reuse of a failed candidate |
| Cleanup unavailable | Report retained rows explicitly. Do not represent deactivation as deletion or assert restoration without fresh export evidence |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing, invalid or contradictory design | Clarify or correct before candidate creation |
| Transport/environment | Authorized route unavailable | Record failure; do not infer zero matches or retry mutations |
| Fusion validation/process | Terminal failure or unresolved warning | Preserve evidence and inspect fresh state before a separately approved new attempt |
| Approval blocker | Missing or changed exact candidate authorization | Return to active Data Loader preview/approval contract |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before candidate handoff | Exact environment/task, complete normalized requested/defaulted/derived design, prerequisite evidence and unresolved limits |
| Candidate approval | Active Data Loader immutable preview, filename/SHA, row counts, exact changes, validation and recovery plan |
| After execution | Terminal process status, row results/warnings/errors, fresh-export requirement matrix, preservation and recovery outcome. Upload confirmation alone is not success |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing source or exact input | No invented SQL, lookup IDs, business source, scope, accounting values, defaults or operations |
| Mutation | No direct SOAP/UI/import shortcut; use active Run Book/core.data-loader only |
| Unknown import outcome | No candidate resubmission, cleanup assumption or silent rollback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CE.RMR.RESULT | step | 60 | execution_gate | pass->CE.RMR.DONE;fail->CE.RMR.RETURN_ISSUES | CE.RMR.DESIGN | stop | Validation disposition only; no dependency on future load approval or completion |
| CE.RMR.DONE | terminal | 70 | terminal | none | CE.RMR.RESULT | stop | Applicable validation checks passed; downstream execution still governed |
| CE.RMR.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return bounded clarification or validation errors; no candidate while material facts unresolved |
