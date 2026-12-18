# Error Handling

Source IDs resolve in ../references/source-register.json.

## Error Situations

| Situation | What Should Happen |
|---|---|
| ZX_DEF_ORDER_SKIP | Identify first missing order before a populated later order; user supplies correction |
| ZX_MIN_ACCOUNT_UNIT_INVALID | Show precision/MAU and EO rule; no rounding or truncation |
| ZX_REQUIRED_VALUE | Identify classification/hierarchy context or missing required service field from exact diagnostic; do not guess defaults |
| ZX_INVALID_VALUE | Identify field and actual code/domain using detailed FSM log |
| ZX_APPL_OU_UNIQUE | Refresh exact identity; distinguish full database key from EO duplicate-query scope |
| JBO-27023 or generic transaction failure | Retrieve business-object detail logs; a successful detail row count does not prove business-object completion |
| Missing BU warning | Report skipped/not created; prerequisite BU must exist before any newly approved attempt |
| Submission/status uncertain | Retain request/process identity; poll original attempt; do not resubmit |
| Successful import but readback differs | Report verification failure or documented expected canonicalization; never claim uploaded means persisted |
| Run Book synchronization failure after verified import | Report Fusion result separately; leave synchronization pending rather than rerun import |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact scope, source hashes, create/skip counts, preserved baseline values and requested create values, blanks and omitted defaults, known gaps, candidate hash |
| In progress | Show running state and original process ID; meaningful progress updates |
| Completion | Created/skipped/rejected/failed/unverified per row, process result, fresh readback proof, remaining blockers; no credentials |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Explicit existing-record create-only request | Do not change it even if requested values differ |
| Failed export | Do not infer no profiles/options exist |
| Scope/approval changes | Do not reuse approval for changed package or environment |
| Prerequisite absent | Do not create BU/application/event master implicitly |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ATO.GATE | decision | 6 | execution_gate | approved->ATO.PREPARED;missing->ATO.BLOCKED | ATO.DESIGN | stop | Current framework approval; terminal PREPARED hands package to Data Loader, not a success assertion |
| ATO.PREPARED | terminal | 7 | terminal | none | ATO.GATE | stop | PREPARED_FOR_AUTHORIZED_EXECUTOR; import and fresh reconciliation remain separate |
| ATO.BLOCKED | terminal | 8 | terminal | none | none | stop | MISSING / FAILED / UNSUPPORTED with concrete safe resume action |
