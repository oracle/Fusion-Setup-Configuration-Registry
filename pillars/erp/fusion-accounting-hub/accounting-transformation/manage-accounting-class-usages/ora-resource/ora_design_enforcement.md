# Accounting Class Usages Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Ownership/operation | Verify native operation support and immutable identity |
| 2 | Final state | Check uniqueness, relationships and enabled scope against baseline plus intent |
| 3 | Core handoff | Return validation separately from approval/completion |

## Design Rules

This FSM export/import workflow is scoped to customer-owned processes and usage
definitions; predefined processes and usage definitions are excluded from its
exports and prepared import changes. Check the captured native ownership evidence
before preview; no additional seeded-process export is required.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| FSM import scope, including update/delete | Blocker | resolve_acu_owner_context | A proposed change targets a predefined process or usage definition, or customer ownership cannot be established from the captured native evidence | Stop before preview and prepare only customer-owned changes within the authorized export scope | No predefined update/delete or owner-code substitution |
| Existing natural key/process application | Blocker | resolve_acu_fsm_contract | Insert-only identity proposed as in-place edit | Propose separate create/copy; review old setup separately | No silent rename/reparent |
| Process name | Blocker | resolve_acu_program | Duplicate Name within ProgramOwnerCode in final state | Choose a distinct name within the owner scope | User correction |
| Assignment identity/name | Blocker | resolve_acu_assignments | Duplicate full assignment key or usage name in the proposed final state for the same owner and process | Resolve intended row or use distinct customer usage | User correction |
| Class membership | Blocker | resolve_acu_assignments | Duplicate AccountingClassCode under full assignment key or orphan parent | Check class membership under the exact parent usage | No silent deduplication |
| Enabled usage, ledger change or active switch | Blocker | resolve_acu_assignments | More than one Y for ProgramCode, ProgramOwnerCode and exact LedgerId bucket, with null its own bucket | Review affected siblings. Global/specific buckets differ. Valid final state does not prove native switch ordering; establish supported sequencing | No automatic disabling |
| Disable transition | Blocker | resolve_acu_fsm_contract | Native context rejects/does not support transition | Verify the requested disable transition against the target FSM operation | Diagnose before new attempt |
| Native preparation | Blocker | resolve_acu_fsm_contract | Invented topology/reference/null/delete semantics or unrelated setup presented as requested changes | Prepare exact identities before preflight, retaining required native structural metadata distinctly from changes | Correct the source and repeat preflight, task validation and approval |
| Delete/removal | Blocker | resolve_acu_fsm_contract | Delete support, cascade or affected rows unproven | Missing import row is not deletion; preview exact native destructive effect | No inferred cascade |
| Concurrent change | Blocker | resolve_acu_assignments | Current state differs from proposal baseline, including restore | Refresh/revalidate without overwriting concurrent edits | No blind restore |

Verify the affected rows after import using the scoped FSM readback.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_acu_owner_context | Ownership checks and creation | Existing ownership and verified customer creation context | ora_reference_lookups.md |
| resolve_acu_fsm_contract | Native operations and identity | Supported operations, field updateability, native representation and sequencing | ora_reference_lookups.md |
| resolve_acu_program | Process uniqueness | Exact process/application and complete name scope | ora_reference_lookups.md |
| resolve_acu_assignments | Relationship, uniqueness and concurrency | Before-state for the requested operation and enabled usages in the affected ledger | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACU.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->ACU.VALIDATED;blocked->ACU.HANDLE_ERROR | ACU.APPLY_DEFAULTS | stop | Apply design rules to final state independently of execution approval |
