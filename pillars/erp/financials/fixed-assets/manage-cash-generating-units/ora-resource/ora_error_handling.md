# Error Handling

Use the parent Fixed Assets error classifications, previews, approval, retry
and persistence contracts without duplicating their shared rules.

## Error Situations

| Situation | What Should Happen |
|---|---|
| FA_CGU_EXISTS or conflicting exact CGU identity | Reconcile the exact name/book or unassigned scope with resolve_cgu_existing; show differences and the intended operation |
| Book lookup fails or is ambiguous | Return the missing exact selection or unresolved owning-book evidence; do not switch books or create prerequisites |
| Status format rejected | Compare the current FSM datatype and lexical value with Status Mapping; do not flip Enabled/Disabled to make the import pass |
| Missing or incompatible target template | Stop package construction and obtain the same-task contract; do not call the legacy SOAP service or BOSS write as a fallback |
| Imported unit differs from approved design | Return exact field differences from the parent read-back resolver; retain accepted process identity and report verification incomplete |
| Unexpected duplicate after import | Resolve exact same-key scope and export coverage before proposing recovery; do not resubmit the import |
| FA_SHARED_CANT_DEL_USED | Report the source usage protection and excluded delete scope; do not remove assignments or bypass validation |

## Result Disclosure

Show CGU name, business book selection or explicit Unassigned, Description,
Enabled state and exact differences. Keep numeric CGU identifiers, audit and
agent fields out of business previews. Return validation readiness separately
from accepted submission, terminal success and fresh verified completion.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGU.HANDOFF | decision | 90 | execution_gate | ready->CGU.READY;not_approved->CGU.APPROVAL_PENDING | CGU.FINAL_READINESS | stop | Return validation readiness and the immutable artifact to the parent under its approval workflow; no direct write. |
| CGU.READY | terminal | 810 | terminal | none | CGU.HANDOFF | stop | Return validated_for_import; this is not execution completion. |
| CGU.MATCHED | terminal | 850 | terminal | none | CGU.CLASSIFY_OPERATION | stop | Return the completed comparison result; distinguish no change from validate-only differences. |
| CGU.HANDLE_ISSUES | step | 900 | error_handler | reported->CGU.BLOCKED | none | stop | Apply Error Situations and Result Disclosure; delegate shared error policy to the parent. |
| CGU.BLOCKED | terminal | 920 | terminal | none | CGU.HANDLE_ISSUES | stop | Return findings and the safe resume stage. |
| CGU.APPROVAL_PENDING | terminal | 930 | terminal | none | CGU.HANDOFF | stop | Return the applicable parent or Data Loader approval blocker. |
| CGU.INPUT_PENDING | terminal | 950 | terminal | none | none | stop | Return the business inputs requested by the reached input-request node. |
