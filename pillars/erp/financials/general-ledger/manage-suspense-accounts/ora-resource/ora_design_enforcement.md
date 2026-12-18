# Manage Suspense Accounts Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Operation and identity | Separate create/update/review and original selectors from proposed values |
| 2 | Eligibility | Require target chart, full account/KFF evidence and protected-pair compliance |
| 3 | Preservation | Preserve unrelated rows, unrequested values and all export columns; do not validate DFF |
| 4 | Handoff | Require an existing eligible combination; hand only a changed, reviewed immutable artifact to core.data-loader; no_change ends without handoff |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Error | find_suspense_row | Existing tuple collision, incomplete affected scope or uncertain earlier submission | Do not let alternate-key import convert create to update; resolve current state first | Before candidate capture |
| Update | Error | find_suspense_row | Zero/multiple original matches, ledger reassignment or source/category key rename proposed | Preserve original internal triplet; key changes can target another row or create a row rather than rename | No automatic identity rewrite |
| Existing Other/Other | Error | find_suspense_row | Proposed source/category change or deletion of protected pair | Keep protected selectors. Eligible Account edits remain permitted; EO deletion message is GL:::GL_SUSP_OTHER_SRC_AND_CAT_DEL | No protected-key change |
| Deletion or clearing by omission | Error | inspect_suspense_package | Candidate assumes absent rows delete existing setup, or relies on unverified empty-cell clearing semantics | Preserve existing setup; obtain a separately supported operation contract | No inferred deletion/clear |
| Account eligibility | Error | resolve_suspense_account | Wrong chart, summary/control account, disabled or non-detail-postable account, invalid balancing-context value, or missing eligibility evidence | Require the full UI/KFF eligibility policy. Bulk existing-match SQL checks fewer flags, so do not claim import enforces every UI filter | Correct before preview |
| Native account result | Error | verify_suspense_ui_eligibility | Missing/stale/inconclusive native-task Search Results receipt, wrong account/context or unsupported validation-date mode | Acquire through the explicitly selected assisted procedure and resume its local evaluation node. Oracle owns context evaluation; do not infer unset GL_GLOBAL values or treat generic LOV membership as passed | Repeat native search without saving; no fully unattended claim |
| Missing combination | Error | resolve_suspense_account | No exact existing eligible combination | Return UNSUPPORTED missing_existing_account_combination before preview/import. Importer CREATE_COMBINATION behavior is source provenance, not permission to create an account here | No implicit creation or unnamed dependency routing |
| Account mapping/length | Error | resolve_suspense_account | Physical order guessed from UI labels, mismatched chart or above-255 vector with unresolved compatibility review | Use chart metadata and preserved LF positions; never truncate or infer end-to-end support from staging precision 800 | Resolve before preview |
| Candidate scope | Error | inspect_suspense_package | Unrelated export rows carried into import, unresolved keys, guessed technical IDs or changed immutable bytes | Prepare only intended rows, preserve metadata and restart loader validation after any change | Before loader capture |
| DFF supplied | Informational |  | Skill would validate DFF requiredness, context, value sets, datatype/length or defaults | Do not validate DFF. Preserve unrequested fields; carry supplied values. Fusion/FSM may reject its own invalid input | Skip skill-side DFF validation |
| Executor | Error |  | Proposed direct FSM service/PLSQL invocation, guessed writable REST route or browser entry bypasses selected framework | Keep FSM import through core.data-loader and its Task Hook/approval protocol | No bypass |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_suspense_row | Identity, collisions and preservation | Original exact tuple, operation-specific match count and state evidence | ora_reference_lookups.md |
| resolve_suspense_account | Every account change | Target chart/physical mapping, combination state and Reference3 control result | ora_reference_lookups.md |
| verify_suspense_ui_eligibility | Native balancing/control eligibility | Fresh exact native-search receipt, target/principal/ledger/chart/account/date scope and capture time | ora_reference_lookups.md |
| inspect_suspense_package | Candidate scope and artifact integrity | Task/environment/specification, intended rows and immutable digest | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.ENFORCE_DESIGN | decision | 50 | design_enforcement | pass->MSA.EXECUTION_GATE;blocked->MSA.HANDLE_ERROR | MSA.APPLY_DEFAULTS | stop | Apply policy to resolved current evidence and final candidate; do not interpret UI editability as import rename support |
