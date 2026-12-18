# Accounting Methods: Design checks

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Compatibility | Check all affected assignments. |
| 2 | Preview | Return the scoped delta to the invoking workflow. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Method uniqueness | Blocking | find_accounting_method | Create conflicts on type/code or type/name in the target's name and language scope. | Check both independently. Application is assignment scope and does not qualify the parent key. | No |
| Method ownership and usage | Blocking | verify_method_ledger_usage | Customer operation would edit/delete a seeded root or disable/delete a ledger-assigned method, or ledger usage cannot be proven for a usage-sensitive change. | Respect seed ownership. Resolve usage and route ledger changes separately. | No |
| Seeded assignment | Blocking | find_accounting_method | Customer operation would remove a persisted seeded-method/seeded-JERS assignment or change anything other than permitted EndDateActive. | Verify the target allows end dating and evaluate the full replacement timeline. | No |
| Assignment eligibility | Blocking | resolve_jers | Rule set is missing or mismatches application, DEFAULT context, eligible event or COA. Eligible JERS accounting COA must equal the method's COA or be blank. | Resolve exactly one eligible persisted JERS. Preserve separate eligibility and activation states. | No |
| Effective coverage | Blocking | find_accounting_method | The projected timeline has an overlap or gap. | Apply the full delta to persisted siblings. Include ALL in each applicable specific-type group within the same application and event class. | No |
| Date boundaries | Blocking | find_accounting_method | In a group with multiple rows, an interior boundary is null or the next start differs from the prior end plus one calendar day. | Sort intervals. Same-day boundaries overlap and a missing calendar day is a gap. Null outer bounds and single-row open ranges are allowed. | No |
| Exclusion | Blocking | resolve_event_model | ExcludeAccountingFlag is being turned on without explicit exclusion intent and resolved event coverage. | Include the affected application, class, type and dates in the preview. | No |
| Ledger and COA compatibility | Blocking | verify_method_ledger_usage | Setting or clearing COA conflicts with an assigned ledger or invalidates an affected JERS. | Verify complete ledger usage and affected JERS before either change. | No |
| Activation or duplicate action | Blocking | verify_accounting_method_contract | An operation assumes a custom compile, activate or duplicate REST action, or reports accounting-ready based on EnabledFlag or save alone. | Use a separately supported activation workflow and verify JERS validation and compiler results. For a reviewed copy, map exact assignment references and review exclusion intent. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_jers | Each assignment | Exact rule set and compatibility | ora_reference_lookups.md |
| find_accounting_method | Assignment changes | Current assignments, event coverage and dates | ora_reference_lookups.md |
| resolve_coa | Ledger and method COA comparison | Exact COA and ledger binding | ora_reference_lookups.md |
| verify_method_ledger_usage | Disable, delete, or ledger-sensitive COA change | Complete exact method usage and ledger COAs | ora_reference_lookups.md |
| resolve_event_model | Assignment event and exclusion changes | Eligible application, class, type and All coverage | ora_reference_lookups.md |
| verify_accounting_method_contract | REST preparation or requested lifecycle feature | Target operation and loader capabilities | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->AM.HANDOFF_GATE;blocked->AM.HANDLE_ERROR | AM.APPLY_DEFAULTS | stop | Check business rules before preview |
