# Transaction Account Definitions Design Enforcement

## Accounting lifecycle boundary

Under the developer-confirmed task policy, ledger-assigned TADs are handled by downstream accounting. This skill does not activate, compile or poll a TAD compiler and does not require a separate activation result before returning validation readiness. Preserve and report saved status; import completion does not claim accounting execution or success.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and maintenance eligibility | Evaluate exact scope, duplicates, lock/seed protections and relevant usage |
| 2 | Assignment compatibility | Apply output mode, COA, segment/value-set and source-eligibility checks for every slot |
| 3 | FSM preparation and saved-state verification | Validate portable mappings and exact imported header/details without a separate activation/compiler gate |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New definition | Error | find_tad_definition | Existing scoped code or name, including case-insensitive name conflict | Require unique code/name in application, context and owner scope; disclose exact conflict | No silent rename or create-to-update conversion |
| Update a saved TAD or its owned assignment or translation rows | Error | find_tad_definition | Developer-confirmed task boundary: seeded TADs are read-only. The exact saved parent must resolve with AccountDefinitionTypeCode C for any update | Reject before preview if the saved parent is seeded or customer ownership cannot be established. Apply the check to header, COA, detail, and translation changes. Use the saved TAD owner as evidence and resolve referenced rule ownership independently | No owner conversion or update-through-create |
| Update a locked definition | Error | find_tad_definition | Current target evidence identifies the saved definition as locked | Reject the affected change using the returned status semantics | No implicit unlock |
| Add a COA to an existing generic TAD | Error | resolve_tad_ledger_usage | The exact custom TAD is ledger-assigned, ledger usage is unproven, the proposed COA is unavailable, or the target does not match the qualified update shape | With complete target evidence of zero ledger assignments, an enabled target COA and a matching scoped baseline, use the qualified native FSM COA-only update | No automatic reassignment |
| Add a COA to an existing generic TAD with whole-account assignments | Error | resolve_tad_account_rule | An existing assignment falls outside the verified shape of enabled generic mode-A ALL rules with no transaction or accounting COA restriction | Validate all retained rules and preserve their exact slots and rule tuples | No implicit substitution |
| Replace or clear a populated COA | Error | find_tad_definition | Task-specific FSM behavior for replacing or clearing a previously populated COA remains unverified | Keep the saved COA until the separate transition is qualified. A successful add to a generic TAD does not establish these transitions | No implicit clear or substitution |
| Whole-account ALL slot | Error | resolve_tad_account_rule | Rule mode is not A, or accounting COA is neither generic nor the definition COA | Select an enabled detailed whole-account rule with compatible COA | No automatic rule substitution |
| Individual segment with selected COA | Error | resolve_tad_segment_context | Slot, qualifier or value set cannot be resolved in the selected target structure | Resolve exact slot, qualifier and value set before rule comparison; readable COA identity/describe alone does not prove eligibility | No guessed segment code |
| Individual segment without selected COA | Error | resolve_tad_segment_context | Generic qualifier authority or canonical identity is unresolved | Obtain the supported generic qualifier contract before choosing a rule | No inferred qualifier from a display label |
| Individual segment with selected COA | Error | resolve_tad_account_rule | Rule is neither matching COA-specific mode S for that segment, generic mode S for its qualifier, nor generic mode V for its value set | Apply all applicable application, owner, enabled, detail and source checks as well | No inferred eligibility |
| Individual segment without selected COA | Error | resolve_tad_account_rule | Rule is not generic mode S matching the selected qualifier | Require the documented generic qualifier case; do not borrow the selected-COA V alternative | No |
| Existing mode-S constant detail | Error | verify_tad_segment_constant | Assigned value set or exact active member is unresolved, conflicting or unsupported | Validate the constant through its assigned segment value set; check condition sources independently | No invented source tuple or member substitution |
| Rule assignment | Error | verify_tad_rule_source_eligibility | Any direct/input/condition source tuple is absent from the selected definition-application/account-type inventory, evidence is incomplete, or a value/dependency branch is unsupported | Require an occurrence-level receipt for every selected rule detail and both condition operands. Existing ordinary-source rules use the verified membership contract; do not certify mapping-set, referenced-rule or formula branches without their complete supported contract | No implicit substitution, token omission or eligibility bypass |
| FSM package preparation | Error | | Package uses the draft REST registration hierarchy, item-key controls or numeric source identities instead of the current FSM specification | Preserve FSM mode and portable parent/translation/detail structure; a REST read is not a routing change | No registration conversion or direct REST fallback |
| FSM import | Error | resolve_tad_coa | Nonempty COA or rule-application mapping is missing/ambiguous, or intended COA would be lost | Treat missing mapping as preflight failure even where importer lacks explicit skip; resolve rule application independently | No source numeric ID reuse |
| Existing-key description update or rule replacement | Error | find_tad_definition | Task-specific FSM behavior for the selected fields or preservation of owned rows is unresolved and the request does not qualify for controlled verification | Use prior target-relevant evidence for ordinary updates. For first verification, require explicit developer confirmation that Description and the selected existing-slot rule reference are updatable, a designated nonproduction test definition, and a reconciled native candidate containing the complete owned baseline with only the approved changes. Use normal Data Loader preview and qualify persisted behavior only after terminal completion and complete readback | No assumed replacement semantics |
| Delete a saved TAD or remove any of its assignment rows | Error | | Developer-confirmed task boundary: deletion of the whole TAD, an individual segment row, an ALL whole-account row, or all assignment rows is unsupported | Reject before preview or submission. Preserve the saved definition and assignment rows. Treat a replacement as an update to the existing slot with a complete rule tuple. Reject blank rule tuples or omitted owned rows when presented as a removal request | No alternate write, partial removal or cascading cleanup |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_tad_definition | Duplicate, existing-state and saved-state checks | Composite identity, names, details, ownership/status and returned links | ora_reference_lookups.md |
| resolve_tad_ledger_usage | Qualified blank-to-populated COA update | Complete assigned ledger and COA/use evidence | ora_reference_lookups.md |
| resolve_tad_account_rule | Rule compatibility and current-rule constraints | Exact tuple, enabled/detail/context and mode/COA evidence | ora_reference_lookups.md |
| resolve_tad_coa | COA identity and portable mapping checks | Enabled target structure-instance number and portable code, distinct from StructureInstanceId | ora_reference_lookups.md |
| resolve_tad_segment_context | Individual segment eligibility only | Canonical segment, qualifier and value-set evidence; complete generic/COA-specific mapping contract | ora_reference_lookups.md |
| verify_tad_rule_source_eligibility | Each assignment eligibility check | Complete type inventory and direct/input/condition source occurrence receipts for the selected rule | ora_reference_lookups.md |
| verify_tad_segment_constant | Existing selected mode-S constant detail | Assigned segment value set and exact active member receipt | ora_reference_lookups.md |
| resolve_tad_account_type | Every assignment or requested coverage check | Complete scoped enabled account-type inventory | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAD.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->TAD.RETURN_READY;blocked->TAD.HANDLE_ISSUES | TAD.CHECK_DEPENDENCIES | stop | Evaluate every applicable documented runtime design rule; passed means validation readiness only |
