# Encumbrance Carry Forward Rules Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm rule identity | Check the requested operation against current Name identity and selected chart |
| 2 | Confirm filter intent | Reconcile the qualified filter representation, exact operands and intended child identities |
| 3 | Check update boundaries | Confirm preservation of existing values and isolate unqualified changes before preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Parent create or update | Error | resolve_encumbrance_baseline | Create finds an existing Name, or update cannot identify exactly one requested Name in the matching chart. The DB uniqueness index includes chart ID, but the native match uses Name alone | Use the authoritative complete inventory. Do not treat the same Name in another chart as safe | User corrects the intended identity |
| Chart change | Error | resolve_encumbrance_baseline | The saved rule has one or more account filters and the candidate changes its Chart of Accounts | Keep the saved chart for this rule. A new rule requires explicit create intent | User revises scope |
| Rename, clear or identity-changing update | Error | resolve_encumbrance_baseline | Requested rename, explicit blank description clear, filter removal or replacement, or another update relies on unqualified native matching or omission behavior | Retain exact parent and child identities and present the requested change for separate qualification. Treat a changed aggregate as a different child key | No silent substitution |
| Existing rule update | Error | resolve_encumbrance_baseline | Update candidate lacks the complete saved baseline, drops a retained rule/filter value, or includes duplicate child match identities | For an ordinary description-only case, carry the saved parent and all linked filter rows with their exact match keys. Replace only Description with the requested nonblank text. A waived header-only child test retained the existing filter. Continue to carry all saved child rows in ordinary updates | Rebuild from the current baseline |
| Equality or range operand | Error | resolve_encumbrance_segment_value | A requested value is missing, belongs to a different set, is ambiguous or inactive, or range ordering is reversed or cannot be established using the eligible set's ordering | Resolve operands as exact textual codes and check range order with native value-set semantics. A waived test showed that an unknown Equals operand could persist without native warnings. Require the active assigned-set match before ordinary previews | Correct the input |
| Last-descendant operand | Error | confirm_encumbrance_tree_node | Current evidence cannot establish the selected node in the chart segment's assigned tree and one active effective version | Obtain exact native lookup evidence for the selected context | Correct the input or evidence |
| New or changed account filter | Error | | Requested behavior depends on unverified XML operator or grouping semantics, blank-XML reconstruction, or another unqualified transport change | Keep unqualified behavior pending. Preserve unrelated compatible saved filter representations as opaque data during a supported update | No implicit rewrite |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_encumbrance_baseline | Each candidate parent | Match status, Name, chart and complete child inventory | ora_reference_lookups.md |
| resolve_encumbrance_segment_value | Qualified equality and range filters | Exact eligible values and their assigned set | ora_reference_lookups.md |
| confirm_encumbrance_tree_node | Qualified last-descendant filters | Exact native node match and effective tree evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ECF.DESIGN | decision | 50 | design_enforcement | pass->ECF.READY;blocked->ECF.DIAGNOSE | ECF.DEFAULTS | stop | Enforce source-backed business policy and hold unresolved candidates before preview |
