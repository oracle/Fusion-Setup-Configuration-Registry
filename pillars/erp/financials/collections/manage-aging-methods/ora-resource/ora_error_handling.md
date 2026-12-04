# Error Handling

Task: IEX_MANAGE_AGING_METHODS / Manage Aging Methods. Business outcome: group receivables into agreed aging periods. Keep header, ordered lines and their translations associated. Run Book owns orchestration and Data Loader owns candidate assembly, preview, approval and writes.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or ambiguous identity | Ask for the exact bucket name, set, line sequence or language; no fuzzy match |
| Missing resolver or field evidence | Retain evidence-unresolved status; identify the missing contract and hold the affected material request without declaring the business value invalid |
| Failed, partial or unknown import | Stop. Use selected status/read-export route to establish persisted state before considering a fresh separately approved attempt; never automatically resubmit |
| Read-back unavailable | Report verification limitation; no verified live PASS or successful cleanup claim |
| No-op update | Report no change when every requested value already matches; no duplicate import |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design | Complete normalized header/line/translation design, preserved values, unresolved inputs and report dependency |
| Execution | Active core exact target, immutable candidate/binding, counts, validation and cleanup/retained-state plan; obtain its specific approval |
| Outcome | Terminal process result, failures/warnings and fresh header/every-line reconciliation including boundary-day business results |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Referenced method | Do not delete referenced buckets; supported disable/restoration requires separate evidence and approval |
| Uncertain outcome | Do not replay approvals or reuse failed candidates |
| Unsupported route | Do not substitute direct REST/browser writes or historical test authentication |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX.RETURN_READY | terminal | 60 | terminal | none | none | stop | validated design |
| IEX.RETURN_ISSUES | terminal | 70 | terminal | none | none | stop | invalid or unresolved design |
