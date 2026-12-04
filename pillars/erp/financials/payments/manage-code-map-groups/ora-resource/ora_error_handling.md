# Error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Length/required/enum failure | Identify entity, field and exact violated constraint; request corrected text. Never truncate. |
| FND:::FND_CMN_RCRD_VAL | Report duplicate alternate key with business context; do not select first match. Sources: SRC-IMPL-044/046/048 |
| IBY:::IBY_RESERVED_SEED_DATA_PREFIX | Request customer code outside reserved ORA_ prefix. Source: SRC-IMPL-048 |
| Lookup/auth/pagination failure | Mark evidence unresolved; correct scope/access before a new candidate. |
| Failed or partial import | Preserve diagnostics; fresh-export entire affected scope before another decision. Do not assume package rollback. Sources: SRC-IMPL-003; SRC-FW-MIGRATOR |
| Unsupported lifecycle | No established task CSV delete/end-date control; do not invent a marker or SQL action. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before handoff | Exact identities, operation, field changes, untouched-value preservation, explicit clears, reference evidence, translation effects and unresolved candidate-specific facts |
| Submission | Use active core.data-loader and Task Hook immutable preview and approval contract; submit once and reconcile. Resource nodes never issue writes. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMG.GATE | step | 60 | execution_gate | pass->CMG.SUCCESS;fail->CMG.ISSUES | CMG.DESIGN | stop | Selected task create or update |

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMG.SUCCESS | terminal | 70 | terminal | none | CMG.GATE | stop | Task validation complete |
| CMG.ISSUES | terminal | 80 | terminal | none | none | stop | Any failed task rule |
