# Resource Class Errors and Execution Handoff

## Error Handling Rules

| Situation | What Happens | Next Action |
|---|---|---|
| Invalid or incomplete input | Return class/unit/field and proposed corrective guidance without import | Supply missing or supported values |
| Missing/ambiguous reference or failed read | Hold dependent change for a failed read or unresolved reference. Seed omission from a completed unfiltered export follows the seeded FSM update rule | Restore the declared read contract and resolve exactly one eligible reference |
| No qualified caller date for a uniquely identified changed spread | Return currentEligibility deferred_to_fusion and preparation pending native validation; no guessed date or verified eligibility | Disclose native SpreadCurvePVO SYSDATE validation in the existing immutable FSM preview; terminal result/logs and independent readback remain mandatory |
| Supplied date malformed or outside exported curve range | Hold before preview; never discard supplied evidence to reach deferred mode | Obtain corrected qualified input or preserve the current assignment |
| Additive seeded-class reference or current-organization qualification fails | Hold before preview; no guessed date, default/COMMON set, replacement, type or unit creation | Refresh four qualified owning exports and current task baseline; resolve exact new pair or supply qualified evaluation evidence |
| Existing class/project-unit pair requested as additive | Hold rather than append duplicate or silently update | Preserve the existing pair; updates are outside enabled additive scope |
| Material usage lock | Refuse populated-reference change/clear | Preserve existing reference; no automatic usage removal |
| Native group failure | A bad parent or child reference can reject its entire class-default group while others succeed | Retain per-group/child diagnostics, reconcile all groups and approve a corrected failed-scope artifact separately |
| Timeout, lost response or failed receipt persistence | Report unknown outcome; no second submission | Recover process IDs and inspect process/business state before proposing any retry |
| Partial native groups or readback mismatch | Hold completion and downstream setup; retain per-class matched/no-op/mismatch results and sanitized errors; partial_readback/readback_mismatch exit nonzero | Compare all requested and preserved fields, reconcile terminal logs and independently read state before a separately approved correction; no automatic retry/rollback |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview binding | Supply selected target/release/task, operation, class/unit keys, old/new and preserved values, final native artifact checksum and applicable eligibility/usage evidence to the installed Loader workflow; let that owner persist and verify its protected artifact and approval evidence. Retain deferred_to_fusion and pending native validation when caller date absent. The user-facing preview follows core.data-loader's display contract; do not add task-specific columns, require a retained process or bypass its artifact-specific approval gate |
| Outcome | Accepted, terminal and independently verified are separate; include process IDs, per-group results, errors and preservation comparison |
| Durability | Allocate private receipt before submission and persist every returned identifier immediately; redact tokens and credentials |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Incomplete readiness | No readiness override, live import or browser fallback solely because FSM/CSV is supported |
| Unsupported operation | No class create/rename/delete, hidden-field change, automatic prerequisite/master creation, item-reference change/clear, existing-child update/remove, other-parent mutation or mixed spread/additive request |
| Changed target/payload/state | No reuse of stale preview/approval |
| Unknown outcome | No blind retry or compensating write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFRC.HANDOFF | step | 70 | execution_gate | ready->PJFRC.FSM_READY;blocked->PJFRC.ERROR | PJFRC.DESIGN | stop | Return selected spread or additive seeded-class preserving native preparation with explicit eligibility ownership to normal FSCR preview/approval; no import in this node |
| PJFRC.FSM_READY | terminal | 80 | terminal | none | PJFRC.HANDOFF | stop | Native preparation ready for immutable preview; deferred native eligibility is not verified; not approved, submitted or business-verified |
| PJFRC.ERROR | terminal | 90 | terminal | none | none | stop | Return blocked or failed findings and safe next action without mutation |
