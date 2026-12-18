# Resource Management Options Errors and Handoff

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRMIO.GATE | step | 60 | execution_gate | prepared->PRMIO.READY;needs_input->PRMIO.ISSUES | PRMIO.DESIGN | stop | Native source reviewed; core owner retains exact runtime approval |
| PRMIO.READY | terminal | 80 | terminal | none | PRMIO.GATE | stop | Return normal handoff; runtime process results are reported when actually obtained |
| PRMIO.ISSUES | terminal | 90 | terminal | none | none | stop | Return concrete missing/conflicting input or actual process issues |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Genuinely missing business value | PJR_IO.MISSING_CHOICE: ask once for the exact option/value, not technical research |
| Invalid static shape, code or datatype | PJR_IO.INPUT_FORMAT: show member, row, field, expected domain/type and correction |
| Actual target key disagreement | PJR_IO.KEY_MISMATCH: reconcile existing source/context rather than changing the target silently |
| Performed complete lookup finds no match | PJR_IO.REF_NOT_FOUND: report only the verified scope/result; do not invent a reference |
| Performed complete lookup finds conflicting identities | PJR_IO.REF_AMBIGUOUS: reconcile actual keys or one genuinely missing business discriminator; never choose first |
| Native import rejects a value | PJR_IO.NATIVE_ERROR: retain the real code/message, affected fields/rows and supported recovery |
| Submission response uncertain | PJR_IO.OUTCOME_UNKNOWN: retain the actual owner receipt and reconcile before retry |
| Optional code check not performed | Retain supplied native code and proceed without representing that check as passed; native import validates it |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Actual missing choice, conflicting intent or malformed known field | Correct the stated business/source value |
| catalog_or_metadata_mismatch | Actual task/key/package disagreement | Reconcile the existing source and selected target |
| auth_authz | An actual selected operation is denied | Let the owning auth/access workflow handle it |
| transport_environment | An actual service call fails | Retain actual diagnostics; do not infer missing reference |
| fusion_api | Native service rejects request | Retain real native error separately from task codes |
| process_timeout | Owner's bounded wait ends | Report actual target/task/request identity, elapsed wait, last status and next-check path |
| process_failed | Import process fails or returns row exceptions | Retrieve supported logs/output and preserve successful rows |
| artifact_persistence | Exact source/envelope cannot be retained safely | Diagnose before further external action |
| approval_blocker | Exact artifact/target approval missing or mismatched | Use core owner's normal approval workflow after source review |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Concrete input issue | Actual missing/conflicting field, evidence and correction needed |
| Import handoff | Exact task/target/source, requested values and source values retained; no optional-reader prerequisite |
| Actual runtime result | Separate accepted initiation from terminal native result; do not claim an unperformed saved-state or operational test |
| Partial or uncertain process | Retain actual successful/failed/unknown units and owner recovery; no blind replay |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Import execution | No internal framework Python function call, direct mutation or alternate importer bypassing core.data-loader |
| Changed approved artifact or unknown result | No silent rebuild or replay; use owner integrity/reconciliation and approval rules |
| Sensitive diagnostics | No credentials, tokens, private keys or sensitive payloads in task artifacts |
