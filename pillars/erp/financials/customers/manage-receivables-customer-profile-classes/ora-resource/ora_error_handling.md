# Customer profile class errors and handoff

Task guidance and its offline runtime do not submit imports. Use the active Run Book and core.data-loader contracts for preview, approval, submission, monitoring and verification. A task-node success means validation returned, not that setup changed.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing input, bad type, overlength or invalid closed-domain code | Stop before candidate generation; show entity, key, field, actual constraint failure and requested correction. |
| Unresolved lookup or configured flexfield | Show affected field, resolver and evidence gap; retain known rules and stop the affected operation. |
| AR_API_INVALID_LOOKUP or required-attribute diagnostic | Report exact affected field and sanitized Fusion diagnostic; review source/input before a new preview. |
| AR_RESERVED_SEED_DATA_PREFIX | Request a nonreserved business name; never silently rename. |
| Dependent billing, statement, credit or late-charge validation | Explain the related values and source-backed rule in design enforcement; obtain a corrected design. |
| Import failure or partial success | Retrieve process status/log through the selected workflow; preserve errors and partial-success evidence; stop before retry. |
| Timeout or uncertain mutation | Record task, environment, process ID, last status and elapsed time; reconcile by safe reads before another submission. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before handoff | Exact environment, task, operation, business keys, changed and preserved values, defaults, unresolved evidence and immutable package identity. |
| After execution | Observed process result plus fresh exact-task export reconciliation; process completion alone is not persisted-state proof. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Incomplete compiled plan | Do not claim execution readiness, invent missing authority or bypass a blocker. |
| Live writes | No task-local REST/SQL/browser writes; only the selected Run Book/Data Loader execution path. |
| Failure retry | No automatic replay of import or uncertain writes. |
| Secrets and customer data | Never include credentials, tokens or real customer configuration in reusable task files; keep authorized export evidence in ignored project workspace. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARPC.GATE | step | 60 | execution_gate | pass->ARPC.RETURN_VALIDATED;fail->RETURN_ISSUES | ARPC.DESIGN | stop | Return validated task results to active Run Book/Data Loader; this gate grants no mutation authority |
| ARPC.RETURN_VALIDATED | terminal | 70 | terminal | none | ARPC.GATE | stop | Validation completed; return to invoking workflow without claiming an import |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | A prior rule failed; return sanitized issues and safe next action |

<!-- E2E-DISCOVERY:DISC-AR-PROFILE-AMOUNT-PARENT-TRANSPORT-20261120 -->
## Missing parent transport row

When FSM reports that an amount row was skipped because its parent row is missing in AR_CUSTOMER_PROFILE_CLASS.csv, treat the attempt as unsuccessful even if failed-row counts are zero. Preserve the native warnings and candidate, obtain a fresh exact-task export to assess partial persistence, and correct the owning package hierarchy and validator. Do not resubmit the rejected package or start a reverse update before persistence is known. The warning is a package dependency finding; do not ask for an unrelated business-value change.
