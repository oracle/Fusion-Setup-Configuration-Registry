# Manage Invoice Formats Error Handling

## Error Situations
| Situation | What Should Happen |
|---|---|
| MISSING_CONTEXT | Stop before preparation and request routed context. |
| REFERENCE_UNAVAILABLE | Stop; do not infer absence from failed export/read. |
| REFERENCE_AMBIGUOUS | Stop and request a unique exact identifier. |
| INPUT_INVALID | Return field-level findings; do not prepare package. |
| SCHEMA_MISMATCH | Stop and refresh native FSM+CSV template. |
| EXECUTION_UNCERTAIN | Preserve receipt and reconcile status/readback; do not submit a replacement automatically. |

## Error Classifications
| Result Category | When Used | Next Action |
|---|---|---|
| MISSING_CONTEXT | Required target is absent | Provide routed context |
| REFERENCE_UNAVAILABLE | Read fails or is incomplete | Restore approved read path |
| REFERENCE_AMBIGUOUS | Exact resolution is not unique | Clarify identifier |
| INPUT_INVALID | Field or business rule fails | Correct request |
| EXECUTION_UNCERTAIN | Outcome cannot be proven | Reconcile through owning workflow |

## Refusal Rules
| Situation | What Must Not Happen |
|---|---|
| Unsupported operation | Do not construct an alternative route. |
| Missing reference | Do not fabricate target data. |
| Unapproved package | Do not bypass owning core workflow. |
| Uncertain execution | Do not create a duplicate submission. |

## Task Nodes
| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBIF.EXECUTION_GATE | decision | 80 | execution_gate | create_ready->PJBIF.DONE_CREATE;update_ready->PJBIF.DONE_UPDATE;blocked->PJBIF.ISSUES | PJBIF.DESIGN | stop | Valid request with immutable approved package |
| PJBIF.DONE_CREATE | terminal | 90 | terminal | none | PJBIF.EXECUTION_GATE | stop | Create package delegated to core.data-loader |
| PJBIF.DONE_UPDATE | terminal | 91 | terminal | none | PJBIF.EXECUTION_GATE | stop | Update package delegated to core.data-loader |
| PJBIF.ISSUES | terminal | 99 | terminal | none | none | stop | Any issue |