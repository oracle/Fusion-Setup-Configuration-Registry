# Error Handling

Use parent Fixed Assets failure classes, previews, approval, persistence and
retry rules. Apply these task-specific diagnoses without reproducing the shared
workflow.

## Error Situations

| Situation | What Should Happen |
|---|---|
| FA_SHARED_BOOK_NOT_EXIST | Report the selected missing book; stop before account or package work |
| Account Eligibility rejects the supplied full combination | Show the selected book, supplied account and confirmed missing/wrong-COA/ineligible finding. Ask the customer to provide a valid full combination; stop package preparation until corrected |
| Account lookup or package mapping is unverified | Report the failed technical stage and safe next action. Do not present an API/coverage/encoding gap as an invalid customer combination or request a replacement account to conceal that gap |
| Missing/inactive Assets location | Identify the affected line and unresolved full location/structure; do not accept valid segments as an existing combination |
| FA_DISTSET_NAME | Reconcile global Name uniqueness and book before any update proposal |
| FA_DISTSET_BAD_UNIT_PERCENT | Report exact final total, every affected set and the reviewed scale boundary; no automatic rounding or rebalancing |
| FA_SHARED_FROM_TO_DATE | Report the conflicting DPIS bounds; do not silently swap them |
| Employee resolver returns missing_input or unverified | Use its Employee Resolution finding to request the missing business clarification or report the technical mapping/coverage gap. Preserve completed line findings and resume the resolver after correction |
| Child account/location cannot be resolved by importer | Compare the approved concatenation and structure/application references with current contract and exact target evidence; retain accepted process identity and reconcile before retry |
| Parent read-back differs | Return every header/line difference, including extra/missing lines; import acceptance or a matching total alone is not verified completion |

## Result Disclosure

Show set Name, selected book, Description, DPIS range and business line values:
percentage, full expense account, full location and requested employee reference.
Keep numeric keys, technical application/structure identifiers, audit fields and
agent fields out of business previews. Report validation readiness separately
from accepted submission, terminal success and parent-verified saved state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DS.HANDOFF | decision | 110 | execution_gate | ready->DS.READY;not_approved->DS.APPROVAL_PENDING | DS.FINAL_READINESS | stop | Return validation readiness and immutable artifact to the parent/Data Loader approval workflow; no direct writes. |
| DS.READY | terminal | 810 | terminal | none | DS.HANDOFF | stop | Return validated_for_import; not completed execution. |
| DS.MATCHED | terminal | 850 | terminal | none | DS.CLASSIFY_OPERATION | stop | Return the completed comparison or no-change result from operation classification. |
| DS.HANDLE_ISSUES | step | 900 | error_handler | reported->DS.BLOCKED | none | stop | Apply Error Situations and Result Disclosure; return shared failure handling to the parent. |
| DS.BLOCKED | terminal | 920 | terminal | none | DS.HANDLE_ISSUES | stop | Return precise findings and safe resume stage. |
| DS.APPROVAL_PENDING | terminal | 930 | terminal | none | DS.HANDOFF | stop | Return pending parent/Data Loader approval without a mutation. |
| DS.INPUT_PENDING | terminal | 950 | terminal | none | none | stop | Return missing business inputs from the reached request node. |
